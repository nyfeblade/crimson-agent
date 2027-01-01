# Branches for agent experiments

Run this Python 3.10+ client from a source checkout on macOS or Linux with a matching Crimson executable. It uses the standard library and a private JSONL stream. Each client belongs to one trusted caller. Use separate clients for separate identities.

The source client exposes `page.last_warning` for a missing stylesheet, pending work, or an empty text or Markdown result. `read_verified` refuses these responses even if the provisional value equals the caller’s expected string. For a delayed change, wait for a selector that appears only when the value is ready. Live opens and checkpoints expose pending work immediately. Forks inherit the warning, then update it independently on each call. An unsettled action also sets `pending_work` unless the response carries a more specific warning. Inspect `page.last_receipt` for the action’s local effects.

## Read the same signed-in response 50 ways

Network access defaults to off. A trusted host may grant exact GET URLs on one HTTPS origin. The loopback exception is HTTP on 127.0.0.1 at a port of 1024 or higher for tests. Grant only endpoints known to be safe to read. Even GET can change server state. No POST, checkout, message, deletion, navigation from a page or arbitrary JavaScript command is available.

```python
from scripts.crimson_sessions import Client

def inspect_account(exe, session_url, account_url):
    with Client(exe, allow_get=[session_url, account_url], keep_cookies=True) as client:
        client.fetch(session_url).close()   # Trusted endpoint sets a session cookie.
        account = client.fetch(account_url)
        copies = client.fork_many(account, 50)
        account.close()
        return [page.call("text", selector="h1") for page in copies]
```

`keep_cookies=True` opts one private reader into in-memory cookie continuity until the client exits. Otherwise each GET starts clean. There is no profile import. Each copy shares immutable decoded HTML and the base URL until first use, then parses independently in a fresh offline process. No cookies, network permissions or live server session transfer to those processes. Copies can read the returned account page, including private data in it. They cannot fetch another page or execute its scripts. Authentication, cookie validity and response completeness need application-specific checks.

GETs to one origin are serialized across clients in the same Python interpreter. The default spacing is one second between starts. HTTP 429 and 503 trigger a shared hold using Crimson's parsed Retry-After with a one-second minimum. No automatic retries. Other Python processes and independent CLI clients have separate budgets.

## Explore trusted inline JavaScript

```python
from scripts.crimson_sessions import Client

with Client("./bin/crimson", allow_live_fork=True) as client:
    root = client.document("""
        <button id="add">Add</button><p>0</p>
        <script>
        let n = 0;
        document.querySelector("#add").addEventListener("click", () => {
          document.querySelector("p").textContent = ++n;
        });
        </script>""", live=True)
    root.call("click", target="#add")
    branch = root.fork()
    branch.call("click", target="#add")
    assert branch.call("text", selector="p") == "2"
    assert root.call("text", selector="p") == "1"
    receipt = branch.trace()
    assert branch.replay() == 3
```

Native live branches inherit the current DOM, local JavaScript heap and revision through a process fork. Each gets a separate socket. A child cannot fork again. The client grants no network access to inline pages. Live mode permits local click, fill, select and press. Live branching requires explicit opt-in because it disables the macOS offline sandbox for the live worker. Use only trusted inline fixtures. Linux has no OS sandbox in this adapter. An offline permission policy does not protect against a compromised native engine. Never pass downloaded HTML to this mode.

### Live branch handoff

Use a matching client and executable for confirmed socket delivery. The client requests `mode="ack"` on a live `branch`. The parent sends a Unix socket with marker `A` and keeps its copy open. The client writes `A` to the new socket. After connecting its input and output, the child reads that byte and replies `R`. The parent consumes the reply before reporting success on the original JSONL stream.

Each native wait times out after two seconds. A failed handoff discards the child. The client never retries an action, and `fork_many` closes earlier copies if a batch fails. Older peers use marker `B` without delivery confirmation.

## Evidence and limits

`trace()` returns the mode, a document tag and ordered action receipts with operation names, failure flags and keyed SHA-256 tags for each request and response. Tags use a fresh secret per client. No raw URL, text, selector, cookie or typed value appears in a receipt. The sequence and equality of operations remain visible. Only completed engine replies are recorded, including engine errors. Local refusals and transport failures have no receipt.

`replay()` privately reopens the original document offline and repeats recorded requests, including inherited history, checking each full reply. A difference raises `Refused` with the first divergent step. Time-dependent scripts can diverge. The redacted receipt alone cannot restore private data. Replay requires the open page, a spare slot and the same client. Close pages promptly to release retained inputs and workers. No trace file is created.

There are at most 64 open pages per client plus its optional reader. Each page serializes calls. Parallelize across different copies. The journal accepts 1,024 calls, 64 KiB per request and 1 MiB total excluding the opening document. The opening request is limited to 8 MiB. Transport timeouts invalidate that stream.

Run `python3 tests/branches.py ./bin/crimson` for the synthetic cookie, isolation, throttle, replay and live branch checks.

## Branch a trusted, signed-in application

A checkpoint is a separate process that holds an untouched live page. It can create children and cannot itself dispatch actions. Use a disposable app that you control. The following example assumes that the test application sets a session cookie on its bootstrap GET.

```python
from concurrent.futures import ThreadPoolExecutor
from scripts.crimson_sessions import Client

def explore(exe, origin):
    bootstrap = origin + "/session"
    cart = origin + "/cart"
    with Client(exe, allow_get=[bootstrap, cart], keep_cookies=True,
                allow_live_fork=True) as client:
        seed = client.checkpoint(cart, session_url=bootstrap,
                                 grant_script_origin=origin)
        branches = client.fork_many(seed, 50)

        def trial(page):
            page.call("click", target="#increment", observe="#quantity")
            return page.last_receipt

        with ThreadPoolExecutor(8) as pool:
            changes = list(pool.map(trial, branches))
        assert branches[0].replay() == 1
        return changes
```

The optional bootstrap and the live URL must both be granted. The new checkpoint has its own in-memory cookies, independent of earlier `fetch` calls. Explicitly granting the script origin allows the checkpoint to load same-origin scripts and issue same-origin GETs while loading. Scripts cannot spend a POST grant. Only grant a site you trust, since GETs can have side effects. The checkpoint does not import another browser’s account.

Each child inherits local DOM, storage and JavaScript state at the checkpoint. It loses network grants and the HTTP cookie jar before accepting input. It can still read private data on the page. No branch receives a separate server-side session. A purchase, message, deletion or any other server change requires a separate host decision outside this API. Keep the seed open for replay. Replay creates another offline child from that seed. The native host requires a single thread and a local Unix socket, and refuses unsupported, busy or over-capacity forks.

## Validate a read

`page.call("text", selector="main", visible=True)` requests CSS-projected text. The Python client raises `Refused("visibility_unsupported")` if the engine returns data without confirming the projection. This includes the downloadable `0.4.5-preview`, which can silently ignore the option. This check applies to the client in this checkout. It does not change the preview executable. Inspect `page.last_warning` for a skipped stylesheet. When you have independent expected data, `page.read_verified("text", selector="#price", expected="$600")` refuses a warning or any difference. For links and extracted rows pass the full expected JSON value. This only checks what you supplied. Raw page contents cannot prove their own completeness.

The private `last_receipt` can contain page text from the requested observation. The public `trace()` omits it. Verification failures in the Python wrapper are separate from the recorded engine reply. Replay checks the original engine replies and never sends a form again.

## Long-lived workers on macOS

The source Python client and Node launcher set `MallocSpaceEfficient=1` for the child process on macOS when the caller has left it unset. This reduces retained memory on repeated large reads. It is an allocator preference, not a hard memory limit. For direct CLI use, start the executable with `MallocSpaceEfficient=1 bin/crimson --offline-sandbox` to use the same preference on offline reads. A plain native launch inherits the caller’s environment. The setting does not apply to Linux.
