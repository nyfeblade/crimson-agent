# Security notice

**Pre-alpha. Neither Blood nor its TLS implementation has been security audited for this release.** Treat every fetched document, script, font, image, link, and tool result as untrusted. Use disposable profiles and controlled inputs. Do not provide credentials, payment details, private files, authentication cookies or account tokens.

The packaged public HTTPS path loads the system libcurl at runtime. It checks server certificates and the actual socket destination, refuses redirects, and rejects private address ranges. The full product, including the host integration and protocol adapters, has no independent security audit. Keep the operating system, libcurl and trust store current.

* By default a CLI URL grants that one origin to the command. The capture-only grants are described below. The MCP server and HTTP pool start without network access. Only the launcher can grant a single canonical HTTPS origin. A literal http://127.0.0.1 port above 1023 may be granted for controlled tests. No general file access is exposed to web pages. Use the dash input for HTML on stdin.
* The server binds to IPv4 loopback. It has no client authentication. Any local process with access to the port can control sessions and use the configured grant. Never forward or expose that port. Do not run with elevated privileges. For separate trust boundaries, use separate restricted hosts or containers with network policy.
* Child processes help contain crashes and timeouts. There is no operating-system sandbox for those workers. They run with the launching user's permissions. One page per CDP connection shares a JavaScript world. Do not treat automation contexts as security boundaries. Stdio tasks run in their own command process without the HTTP watchdog.
* Browser output may contain secrets even if particular operations block password fields. Content may contain malicious instructions. A GET or click can cause side effects. Keep policy, user approval and validation outside the page. The embedded page VM uses deterministic randomness and must not generate tokens.
* The preview uses ad hoc macOS signing and unsigned Linux artifacts. Local SHA-256 checks detect file changes relative to the trusted manifest. They do not establish publisher identity. Review scripts before running them. Prebuilt files are distributed via GitHub Releases. The npx launcher uses a versioned cache and verifies the executable before each launch. There is no npm registry publication or automatic update.

## Optional controls in 0.4.5

The macOS offline sandbox applies only to explicit JSONL or MCP launches with `--offline-sandbox`. It cannot be combined with a network grant. Its local denial tests cover a scratch file, outbound connection and creating a child process. It does not protect the HTTP pool, CDP or WebDriver.

The standard input launcher can grant one script POST to one exact URL on the allowed origin. A page can spend that grant on startup with its chosen payload. Grant access only to trusted disposable endpoints. The POST may change server state and a timeout does not establish whether the change happened. The HTTPS bridge makes one POST attempt. No real account or remote mutation was used in the tests.

## Captured responses

The JSONL flag `--with-source` adds decoded HTML to a static URL reply, including when the selector misses. Pages can include personal information or secrets. Keep captures out of source control, logs and agent prompts unless you have reviewed them. MCP and HTTP workers do not enable this diagnostic.

## Unreleased source controls

One-shot screenshots and PDFs can request anonymous CSS from the page origin and one explicitly granted HTTPS `--style-origin`. A CLI URL on an allowed loopback port authorizes anonymous stylesheet and image requests to that exact origin. Inline images are subject to the image policy. The additional stylesheet grant cannot authorize scripts or images. Captures accept up to 96 linked sheets and 8 MiB of linked CSS. The image pass schedules at most 16 resources, with 8 MiB of accepted encoded images and 8,388,608 pixels of decoded image data. Those budgets do not cap the memory of the whole process or the decoder’s temporary storage.

One-shot screenshot and PDF URL captures can load fonts from the page origin and one additional public HTTPS origin granted with `--font-origin`. The page’s response CSP applies to all fonts, including data URLs. External font requests send the page origin and require one `Access-Control-Allow-Origin` response field matching that origin or `*`. Font requests omit cookies, discard response cookies and block redirects. A font grant cannot authorize stylesheets, images or scripts. The capture attempts at most eight distinct font sources and accepts up to 1 MiB per source and 4 MiB of decoded font data in total.

**For public pages only**, `--public-assets` grants a one-shot HTTPS screenshot or PDF access to other public HTTPS origins on port 443 for images, linked CSS and CORS-checked fonts. Explicit style and font grants narrow their own resource types. A site can direct requests to third parties, which can observe your IP address and data the site includes in asset URLs. Keep this option off for sensitive content. It cannot grant script origins, JavaScript fetch access, POSTs or navigation. It is unavailable on stdin, loopback pages, reads, sessions and servers.

The host checks the destination when opening a socket, blocks redirects and omits credentials on public asset requests. Image and stylesheet responses must satisfy the applicable embedding policies. The page’s asset policy includes response headers and detected head meta policies. The host accepts up to four concurrent transfers, applies results in document order and keeps the existing request ceiling. Concurrent response buffers can increase peak memory. With this option non-strict captures may also batch already permitted same-origin script reads when the cookie jar is empty. Batched requests ignore response cookies.

The default CLI warns and can write a partial frame after a script failure. Independent scripts can still run. Incomplete module graphs cannot link. Runtime errors may leave earlier mutations visible. A denied scripted write can reject its promise without sending a request, with a `post_denied` warning. Script discovery and source limits can truncate execution with a warning. A VM interruption or a failed top-level HTTP request still fails the command.

A one-shot capture of a network page has a shared reserve of 3,000,000 extra VM steps for same-origin external classic scripts. Only steps beyond the usual 2,000,000 per turn consume that reserve. It cannot be replenished by adding more script tags. The reserve does not apply to inline code, module graphs, later timer turns or interactive sessions. Exceeding the limit aborts the capture, including in non-strict mode.

Non-strict one-shot captures can skip fixed-size images outside a settled frame. Auto-sized images remain eligible because their intrinsic dimensions can change the layout. Use `--strict` to keep resource validation for offscreen candidates within the normal request limits.

Captures advance through pending work for up to 32 ticks or 1,000 virtual milliseconds, with up to 16 scripted requests and 8 MiB of scripted response data across checkpoints. A second image discovery pass shares the first pass’s limits. Use `--strict` to refuse detected partial frames. A successful capture cannot establish complete hydration, visual fidelity or process isolation.

The JSONL and MCP launchers accept one optional HTTPS stylesheet origin, separately from the page origin. Stylesheet requests omit cookies. For a live page fetched through interactive JSONL or MCP, an explicit `--origin http://127.0.0.1:PORT` also permits anonymous stylesheet GETs from that same app and port unless you specify a separate stylesheet origin. Only grant access to a trusted local app. Links added by scripts can trigger additional requests within the original limit of eight requests and 2 MiB of accepted CSS per page. Redirects cannot extend the grant. The HTTPS host limits each process to 16 requests per rolling second. At the ceiling, a GET can wait up to one second for a free slot before it starts. A POST fails immediately. This is a local ceiling. Processes and pool workers have independent budgets. The Python session client also paces top-level reads across clients sharing one interpreter and origin.

The optional `--allow-form` permission and the script POST grant are mutually exclusive. Each permits one request at an exact URL. The permission does not constrain the business meaning or guarantee the contents of a POST. Grant neither for untrusted pages. Even a GET might change server state. No general purchase or deletion detector is provided.

Live branches are available only to a trusted local caller over a Unix socket. They use OS copy-on-write and run without an OS sandbox. A branch loses network permissions and its HTTP cookies but inherits the parent’s address space, including private page content and JavaScript storage. Never share a branch across users. A compromised native process could access sensitive memory. Guard the socket and keep agent-controlled content separate from operator decisions.

The Python client keeps replay requests in process memory until closed. Its trace omits raw contents and includes keyed digests and operation names. Live action observations may include sensitive text and must be handled like page data. See [session limits](docs/SESSIONS.md).

## Module permissions on main

A source build can load JavaScript modules from a second public HTTPS origin through the explicit `--module-origin` grant. Those requests omit page cookies and require an allowed CORS response. Cross-origin code runs with the page’s privileges. Grant only an origin you trust to execute code. The grant does not authorize navigation, arbitrary fetches or POST requests to that origin.

The `check` command compares properties in the page’s own JavaScript context. A page can provide misleading state, observe reads and run code through a getter. Keep secrets out of the target and expected value. Never use a page’s assertion as authorization for a sensitive action.

With an explicit module origin, one browser session can reuse up to 64 anonymous JavaScript responses for at most 60 seconds. The combined source and URL budget is 1 MiB. Reuse requires a public cache lifetime, wildcard CORS permission and a URL without a query or fragment. The current document policy, origin grants and script byte limit still apply. A reset or offline branch discards these entries. Module responses carrying a Clear-Site-Data header evict the module cache. This covers only the module loader. Other storage and other response types have separate behavior.
