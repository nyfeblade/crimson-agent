"""Bounded Crimson sessions. Public receipts omit the private inputs needed for replay."""
import hmac
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit


class Refused(RuntimeError):
    """An operation failed or fell outside the client's capabilities."""


def _pack(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def _warning(reply):
    if reply.get("warning") is not None:
        return reply["warning"]
    receipt = reply.get("receipt")
    if reply.get("settled") is False or (receipt and receipt.get("settled") is False):
        return "pending_work"
    if reply.get("empty") is True:
        return "empty_result"
    return None


def _origin(url):
    if not url.isascii() or re.search(r'[\s\x00-\x1f\x7f\\#]', url):
        raise ValueError('invalid URL')
    parsed = urlsplit(url)
    host = parsed.hostname or ''
    public = (parsed.scheme == 'https' and parsed.netloc == host and
              re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,63}', host))
    local = (parsed.scheme == 'http' and host == '127.0.0.1' and (parsed.port or 0) >= 1024
             and parsed.netloc == f'{host}:{parsed.port}')
    if not (public or local):
        raise ValueError('expected canonical HTTPS URL or test loopback URL')
    return parsed.scheme + '://' + parsed.netloc


class _Site:
    def __init__(self):
        self.lock = threading.Lock()
        self.next = self.retry = 0.0


_sites = {}
_sites_lock = threading.Lock()


class _Wire:
    """One synchronous, ordered JSONL stream. A timeout invalidates the stream."""
    def __init__(self, sock, timeout, process=None):
        self.sock, self.timeout, self.process = sock, timeout, process
        sock.settimeout(timeout)

    @classmethod
    def start(cls, exe, timeout, *flags):
        host, child = socket.socketpair()
        try:
            env = None
            if sys.platform == "darwin":
                env = os.environ.copy()
                env.setdefault("MallocSpaceEfficient", "1")
            with child:
                proc = subprocess.Popen([exe, *flags], stdin=child, stdout=child,
                                        stderr=subprocess.DEVNULL, close_fds=True, env=env)
            return cls(host, timeout, proc)
        except BaseException:
            host.close()
            raise

    def close(self):
        self.sock.close()
        if self.process is not None:
            try:
                self.process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()

    def send(self, request, branch=False):
        if len(request) > 8 * 1024**2:
            raise Refused('request_limit')
        fds = []
        try:
            deadline = time.monotonic() + self.timeout
            self.sock.settimeout(self.timeout)
            self.sock.sendall(request + b'\n')
            line = bytearray()
            if branch:
                first, fds, flags, _ = socket.recv_fds(self.sock, 1, 1)
                if flags & socket.MSG_CTRUNC or (first in (b'A', b'B')) != bool(fds) or len(fds) > 1:
                    raise Refused('invalid_branch_handle')
                if fds:
                    os.set_inheritable(fds[0], False)
                if first == b'A':
                    # Confirm receipt on the new socket, never on the JSONL stream.
                    # Older hosts send B and require no acknowledgement.
                    if os.write(fds[0], b'A') != 1:
                        raise Refused('invalid_branch_handle')
                if not fds:
                    line.extend(first)  # Plain JSON error from a build without branching.
            while not line.endswith(b'\n'):
                self.sock.settimeout(max(0., deadline - time.monotonic()))
                part = self.sock.recv(65536)
                if not part or len(line) + len(part) > 16 * 1024**2:
                    raise Refused('bad_response')
                line.extend(part)
            reply = json.loads(line)
            if branch and 'error' not in reply:
                if len(fds) != 1 or reply.get('result') is not True:
                    raise Refused('missing_branch_handle')
                return _Wire(socket.socket(fileno=fds.pop()), self.timeout)
            return reply
        except (OSError, ValueError, Refused) as err:
            self.close()
            if isinstance(err, Refused):
                raise
            raise Refused('session_transport_failed') from None
        finally:
            for fd in fds:
                os.close(fd)


class Client:
    """One trust boundary, one optional site, no grant for script or form writes."""
    def __init__(self, exe='crimson', *, allow_get=(), keep_cookies=False,
                 allow_live_fork=False, interval=1., timeout=10., limit=64):
        if not (0.05 <= interval <= 60 and 0 < timeout <= 60 and
                type(limit) is int and 1 <= limit <= 64):
            raise ValueError('invalid limits')
        self.exe, self.timeout, self.interval = exe, timeout, interval
        self._fork = allow_live_fork is True
        self._cookies = keep_cookies is True
        self._urls = frozenset(allow_get)
        origins = {_origin(u) for u in self._urls}
        if len(origins) > 1:
            raise ValueError('one origin per client')
        self._site = None
        if origins:
            self._origin = origins.pop()
            with _sites_lock:
                self._site = _sites.setdefault(self._origin, _Site())
        self._limit = limit
        self._reader = None
        self._pages = {}
        self._key = os.urandom(32)
        self._lock = threading.RLock()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        with self._lock:
            pages = list(self._pages)
            self._limit = 0
            self._urls = frozenset()
            if self._reader:
                self._reader.close()
        for page in reversed(pages):
            page.close()

    def _check(self):
        if not self._limit:
            raise Refused('closed')
        if len(self._pages) >= self._limit:
            raise Refused('session_limit')

    def document(self, html, *, live=False, base=''):
        """Offline. Live pages may run inline JavaScript without network grants."""
        with self._lock:
            self._check()
            if not isinstance(html, str) or type(live) is not bool or not isinstance(base, str):
                raise TypeError('expected HTML and base strings and boolean live mode')
            opening = _pack(dict(op='open', html=html, base=base, mode='live' if live else 'static'))
            if len(opening) > 8 * 1024**2:
                raise Refused('request_limit')
            page = Page(self, opening, live)
            if live:
                try:
                    page._connect()
                except BaseException:
                    page.close()
                    raise
            return page

    def checkpoint(self, url, *, grant_script_origin, session_url=None):
        """Load trusted code once. The root stays sealed for offline forks and replay."""
        if not self._fork or not self._urls or grant_script_origin != self._origin:
            raise Refused('live_fork_denied')
        if session_url is not None and not self._cookies:
            raise Refused('cookie_denied')
        urls = [url] if session_url is None else [session_url, url]
        if any(u not in self._urls for u in urls):
            raise Refused('get_denied')
        site = self._site
        with site.lock, self._lock:
            self._check()
            if site.retry > time.monotonic():
                raise Refused('retry_after')
            pipe = _Wire.start(self.exe, self.timeout, '--origin', self._origin)
            try:
                for index, endpoint in enumerate(urls):
                    delay = site.next - time.monotonic()
                    if delay > 0:
                        time.sleep(delay)
                    site.next = time.monotonic() + self.interval
                    mode = 'live' if index == len(urls)-1 else 'static'
                    reply = pipe.send(_pack(dict(op='open', mode=mode, url=endpoint)))
                    if 'error' in reply:
                        if reply['error'] in ('http_429', 'http_503'):
                            site.retry = time.monotonic() + max(1, reply.get('retryAfterSeconds', 0))
                        raise Refused(reply['error'])
                # A random identity avoids persisting the session URLs. All
                # branches depend on this immutable process for offline replay.
                seed = Page(self, os.urandom(32), True, pipe)
                seed._revision = reply['revision']
                seed.last_warning = _warning(reply)
                seed._child = False
                seed._sealed = True
                return seed
            except BaseException:
                pipe.close()
                raise

    def fork_many(self, page, count):
        """Copy one consistent page state. Release partial batches on failure."""
        if page._owner is not self:
            raise Refused('foreign_page')
        with page._lock, self._lock:
            self._check()
            if type(count) is not int or not 1 <= count <= self._limit - len(self._pages):
                raise Refused('session_limit')
            pages = []
            try:
                for _ in range(count):
                    pages.append(page.fork())
                return pages
            except BaseException:
                for branch in pages:
                    branch.close()
                raise

    def fetch(self, url):
        """Capture the exact static response. Only the private reader retains cookies."""
        if url not in self._urls:
            raise Refused('get_denied')
        site = self._site
        with site.lock, self._lock:
            self._check()
            now = time.monotonic()
            if site.retry > now:
                raise Refused('retry_after')
            if site.next > now:
                time.sleep(site.next - now)
            if self._reader is None:
                self._reader = _Wire.start(self.exe, self.timeout, '--with-source', '--origin', self._origin)
            site.next = time.monotonic() + self.interval
            try:
                reply = self._reader.send(_pack(dict(op='open', mode='static', url=url)))
            finally:
                if not self._cookies:
                    self._reader.close()
                    self._reader = None
            if 'error' in reply:
                if reply['error'] in ('http_429', 'http_503'):
                    site.retry = time.monotonic() + max(1, reply.get('retryAfterSeconds', 0))
                raise Refused(reply['error'])
            if not isinstance(reply.get('source'), str):
                raise Refused('capture_unavailable')
            return self.document(reply['source'], base=url)


class Page:
    def __init__(self, client, opening, live, pipe=None):
        self._owner = client
        self._opening, self._live, self._pipe = opening, live, pipe
        self._lock = threading.RLock()
        self._history = []
        self._bytes = 0
        self.last_receipt = None
        self.last_warning = None
        self._revision = 0
        self._sealed = False
        self._source = None
        self._child = pipe is not None
        client._pages[self] = None

    def close(self):
        with self._lock:
            if self._opening is None:
                return
            if self._pipe:
                self._pipe.close()
            self._opening = None
            self.last_receipt = None
            self.last_warning = None
            self._history.clear()
            with self._owner._lock:
                del self._owner._pages[self]

    def _connect(self):
        if self._opening is None:
            raise Refused('closed')
        if self._pipe is None:
            sandbox = sys.platform == 'darwin' and not (self._live and self._owner._fork)
            flags = ['--offline-sandbox'] if sandbox else []
            pipe = _Wire.start(self._owner.exe, self._owner.timeout, *flags)
            try:
                reply = pipe.send(self._opening)
                if 'error' in reply:
                    raise Refused(reply['error'])
                self._revision = reply['revision']
                self.last_warning = _warning(reply)
                self._pipe = pipe
            except BaseException:
                pipe.close()
                raise

    def fork(self):
        """Live children have independent JS heaps. Static children parse on first use."""
        with self._lock, self._owner._lock:
            self._owner._check()
            if self._opening is None or self._child:
                raise Refused('branch_unavailable')
            pipe = None
            if self._live:
                if not self._owner._fork:
                    raise Refused('live_fork_denied')
                pipe = self._pipe.send(_pack(dict(op='branch', mode='ack', revision=self._revision)), branch=True)
                if isinstance(pipe, dict):
                    raise Refused(pipe['error'])
            page = Page(self._owner, self._opening, self._live, pipe)
            if self._sealed:
                page._source = self
            page._revision = self._revision
            page.last_warning = self.last_warning
            page._history = self._history.copy()
            page._bytes = self._bytes
            return page

    def call(self, op, **options):
        """Only local operations, never navigation or direct network writes."""
        if self._sealed:
            raise Refused("checkpoint_sealed")
        reads = {'text', 'links', 'extract', 'markdown', 'inspect', 'snapshot', 'wait'}
        if op not in reads and not (self._live and op in {'click', 'fill', 'fillAndEnter', 'select', 'press'}):
            raise Refused('operation_denied')
        if options.keys() - {'selector','fields','limit','flat','readable','visible',
                             'tableCaption','tableHeaders','target','value','wait','observe'}:
            raise Refused('argument_denied')
        with self._lock:
            if len(self._history) >= 1024:
                raise Refused('journal_limit')
            self._connect()
            request = _pack(dict(op=op, revision=self._revision, **options))
            if len(request) > 65536 or self._bytes + len(request) > 1024**2:
                raise Refused('argument_limit')
            self.last_receipt = self.last_warning = None
            answer = self._pipe.send(request)
            self.last_warning = _warning(answer)
            self.last_receipt = answer.get("receipt")
            self._bytes += len(request)
            self._revision = answer.get('revision', self._revision)
            # Older engines ignore unknown options. Never hand back DOM text
            # as a CSS projection, even if it equals the caller's expectation.
            failed = 'error' in answer
            if not failed and options.get('visible') and answer.get('visibility') != 'css_projection':
                self.last_warning = 'visibility_unsupported'
                failed = True
            self._history.append((op, request, failed, self._tag(_pack(answer))))
            if failed:
                raise Refused(answer.get('error', self.last_warning))
            return answer['result']

    def read_verified(self, op, *, expected, **options):
        """Verify a read against a trusted independent JSON value. Never dispatch actions."""
        if op not in ('text', 'links', 'extract'):
            raise Refused('verification_requires_read')
        if op != 'links' and not options.get('readable'):
            options.setdefault('visible', True)
        with self._lock:
            result = self.call(op, **options)
            if self.last_warning:
                raise Refused(self.last_warning)
            if _pack(result) != _pack(expected):
                raise Refused('answer_mismatch')
            return result

    def _tag(self, data):
        return hmac.digest(self._owner._key, data, 'sha256').hex()

    def trace(self):
        """Opaque per-client receipts. No URL, selector, input, page or result values."""
        with self._lock:
            if self._opening is None:
                raise Refused('closed')
            return dict(document=self._tag(self._opening), mode='live' if self._live else 'static',
                        events=[dict(step=i, op=op, request=self._tag(q), failed=failed, reply=tag)
                                for i,(op,q,failed,tag) in enumerate(self._history, 1)])

    def replay(self):
        """Re-execute the private request sequence offline. Compare complete replies."""
        with self._lock:
            if self._opening is None:
                raise Refused('closed')
            if self._sealed:
                raise Refused('checkpoint_sealed')
            if self._source is not None:
                other = self._source.fork()
            else:
                with self._owner._lock:
                    self._owner._check()
                    other = Page(self._owner, self._opening, self._live)
            try:
                other._connect()
                for i, (_, req, _, tag) in enumerate(self._history, 1):
                    if self._tag(_pack(other._pipe.send(req))) != tag:
                        raise Refused(f'replay_diverged_at_{i}')
                return len(self._history)
            finally:
                other.close()
