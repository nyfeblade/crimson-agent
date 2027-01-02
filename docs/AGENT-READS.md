# Reading pages and confirming actions

Run these examples from the repository root after [building this branch](../README.md#work-on-the-engine). The 0.4.5 preview can ignore `"visible":true` and other newer options. Each line is a request to the JSONL executable. The same fields are available on the MCP browse tool.

## Check a result before using it

The development CLI and MCP server identify themselves as `0.4.6-dev`. Check the version before sending new fields to a preview release. Unknown request or column keys fail on this build.

```sh
./bin/crimson <<'JSONL'
{"op":"text","mode":"live","selector":"#price","wait":".ready","visible":true,"html":"<main id='price'>Loading</main><script>setTimeout(()=>{const p=document.querySelector('main');p.textContent='$24';p.className='ready'},450)</script>"}
JSONL
```

Expect `"result":"$24"`. The ready class appears when the price changes. Waiting for `#price` alone only confirms that the container exists. A live read or action can run up to four timer turns within 320 ms of virtual time. Each timeout fires at its deadline. Animation frames use 16 ms boundaries. Waiting for a missing selector can advance farther, up to 80 iterations in total including fetches and automatic turns. A busy interval can exhaust that budget before the desired change occurs. Repeating the same read without a wait may never advance to a timer beyond 320 ms.

| Signal | How to handle it |
| --- | --- |
| `settled: false`, `pendingTimers` | Treat the value as provisional. For actions, check `receipt.settled`. Wait for the specific change you need and confirm the returned value. |
| `empty: true`, CLI `empty_result` | A text or Markdown result is empty. Check the selector, frames and required scripts. CLI exits with status 2. |
| `stylesheet_unavailable` | CSS is incomplete. Check origin, MIME type and limits. The CLI warns on stderr by default. Explicit one-shot `--visible` and guarded CSS reads withhold the answer. |
| `row_limit` | JSONL and MCP default to 256 rows. Retry a read with `limit` up to 4,096 or narrow the query. The CLI already uses 4,096. |
| `redirect_blocked` | GET navigation stopped at a redirect. Review the destination and grant the intended origin explicitly. |
| `network_timeout` | The four-second HTTPS transfer budget expired. JSONL and MCP include `timeoutPhase`. Discard partial data and check the outcome before repeating an action. |
| `script_limit` | JavaScript stopped partway through a turn. Crimson discarded the page. Open a fresh page for reads. Verify any external side effects before trying an action again. |
| `not_ready`, `no_match`, `script_error` | No verified answer. Inspect the page and required behavior before retrying. Never automatically repeat a write. |

The timeout phase describes the last observed step. `before_socket` includes name resolution, `connect` indicates a socket attempt, and `tls` indicates a completed TCP connection before request admission. `request` means the request may have been sent. `receive` means response headers or body bytes arrived. `unknown` means the transport could not distinguish phases. This describes one transfer, which may follow earlier requests in the same command. A worker or caller deadline can interrupt the process without a phase.

This experimental branch raises a JavaScript `RangeError` when nested calls or property operations exceed the VM’s call-depth limit. A page can catch it. An uncaught error during a live click returns `script_error` and discards the page. A callback may have made changes before it failed. Confirm the outcome independently before retrying.

For a trusted page, the CLI can run scripts and wait for a selector on `html`, `links`, `markdown`, `text` and `extract` reads.

```sh
./bin/crimson text - --live --require-settled --wait '#price.ready' --selector '#price' --visible < offer.html
```

`--wait` requires explicit `--live`. If the selector never appears, the CLI reports `not_ready` and exits with status 2. By default, the CLI can exit with status 0 and provisional data when the selector matches while timers remain. Check stderr for warnings, or use JSONL or MCP for machine-readable status.

For a one-shot `--live` read, add `--require-settled` to reject results when timers or animation frame callbacks remain pending. Crimson reports `not_ready` on stderr, exits with status 2 and writes no answer to stdout. This works with or without `--wait` and adds no extra waiting. A recurring timer can keep a page provisional even after the target appears. A successful read still needs an application-specific check.

For JSONL or MCP, set `"requireSettled":true` on a read to withhold an answer when a timer or animation frame remains pending. Try these two requests in the same process. Both use local HTML.

```sh
./bin/crimson <<'JSONL'
{"op":"text","mode":"live","selector":"main","visible":true,"requireSettled":true,"html":"<main>$99</main><script>setTimeout(()=>{const p=document.querySelector('main');p.textContent='$24';p.className='ready'},450)</script>"}
{"op":"text","selector":"main","visible":true,"requireSettled":true,"wait":"main.ready"}
JSONL
```

Expect `"error":"not_ready"` with no `result`, then `"result":"$24"`. The first read preserves the revision and pending count. The second waits for the price change on the same page. MCP marks a withheld answer with `isError: true`. Check for `requireSettled` in the MCP `browse` schema or run this example first. Older builds can ignore unknown options, even when development version labels match.

* This option applies to `text`, `extract`, `links`, `html`, `markdown` and `inspect`. It adds no waiting and does not switch on scripts. Omit it to keep the usual results with warnings.
* CSS checks apply to `text`, `extract` and `links` by default, as well as Markdown and inspection. A stylesheet warning becomes a `stylesheet_unavailable` error with the warning preserved. Raw HTML has no CSS check. The option grants no network access. With `--with-source`, failed guarded reads omit the original HTML too.
* Strict reads return `not_ready` for explicit `aria-busy="true"` on a selected node, row, ancestor or descendant. Whole-document reads check the entire document. Templates and live `noscript` content are excluded.
* With both `visible` and `requireSettled`, a hidden text target or extracted field returns `target_hidden` with no result. A missing field still produces `null`. Strict visible link reads omit hidden anchors before applying the limit. When projected styles cannot resolve visibility, a read can fail with `visibility_unresolved`.
* Check the expected value separately. The guard cannot prove a page is complete. It rejects action requests before dispatch. Live page scripts may already have run, so verify external effects before any retry.

The one-shot CLI accepts `--style-origin` on Markdown URL reads and on `text`, `links` or `extract` URL reads that use the CSS projection. Compare the receipt’s `before` and `after` values for the observed selector. `domRevisionChanged` may reflect focus alone. Even `changed: true` describes local evidence only.

## Fill a field and send Enter in one call

Use `fillAndEnter` on a live page when both actions are intended. It sends a real Enter event to the field. A page may submit a form, send a message or change server state. Only use the combined action with permission to do both steps. The same origin and one-use POST restrictions apply. Keep separate calls when a user needs to inspect or approve the value before Enter.

For example, a local task list might return revision 4 after loading. This single JSONL request, or the same arguments to the MCP `browse` tool, returns the ordered item labels after the edit.

```json
{"op":"fillAndEnter","revision":4,"target":"#new-item","value":"Check the release","selector":"#items li","fields":[{"name":"label"}],"flat":true}
```

Use the current revision and a nonempty value. The browser runs the input handlers and pending work before dispatching Enter. If the original control no longer matches, loses focus, changes value or becomes unavailable, the operation stops. Use `wait` to request a selector after Enter. Omit `fields` for a single text result, or omit both `fields` and `selector` for an acknowledgment. A successful call advances the browser revision once.

The operation cannot roll back a page handler. A receipt with `phase: "filled"` means the value was applied and Enter did not complete. A read error after Enter can still mean the edit succeeded. Inspect the returned revision, receipt and page state before deciding what to do next. Never automatically repeat a write after an error.

## Match a table when its ID changes

For a table you know, record its caption and the ordered names of its first row of header cells. If an old ID stops matching, request a new read using that identity and a row selector scoped to the table. Crimson never changes a selector automatically.

```json
{"op":"extract","tableCaption":"Warehouse A","tableHeaders":["Item","Unit price"],"selector":"tbody > tr","fields":[{"name":"item","selector":"td:first-child"},{"name":"price","selector":"td:nth-child(2)"}]}
```

Run the equivalent CLI request against a saved document.

```sh
crimson extract - --table-caption 'Warehouse A' --table-headers '["Item","Unit price"]' \
  --fields '[{"name":"item","selector":"td:first-child"},{"name":"price","selector":"td:nth-child(2)"}]' < page.html
```

Both options apply only to `extract`. The CLI defaults to `tbody > tr` when a caption is supplied. JSONL and MCP require an explicit selector. If the first row belongs to `tbody`, that selector still includes it.

* A nonempty `tableCaption` must match exactly one table. Missing and duplicate matches return `no_match` and `ambiguous`.
* Optional `tableHeaders` requires a caption and 1–24 nonempty names. Captions and names are limited to 512 UTF-8 bytes each. Comparisons preserve case and collapse ASCII whitespace in DOM text.
* The guard checks every first-row cell in order. A changed label, missing column, non-header cell, merged header or nested table returns `table_identity_mismatch`. Review the page before changing the identity.
* With ordered headers, each selected nonempty `tr` must have exactly one direct `th` or `td` per column, with no merged cells. Missing, extra or spanning cells return `table_row_mismatch` for the whole read. A row without cells remains in place, so its field selectors can return null.

Select rows directly to use this check. Other selectors and unselected rows are outside the row check. A matching table structure cannot prove the data is correct and never authorizes an action.

## Link labels

`crimson links -` and `{"op":"links"}` apply the CSS text projection to anchor labels by default. Without `requireSettled`, both modes keep duplicate destinations, links with empty labels and anchors in hidden containers. The projection omits hidden descendants of rendered links. Inside a collapsed `details` element, only the first direct `summary` is shown. Anchors in the rest of that panel keep their destinations and have empty labels. A `display:none` ancestor, including a closed HTML popover, gives an anchor its DOM label instead. Author CSS can override the initial popover display. Scripted popover opening is unsupported. Use `inspect` to check whether a control is actionable.

## Choose what counts as an answer

| Request | Evidence | Limits |
| --- | --- | --- |
| `visible: false` | DOM text and attributes | Includes hidden text |
| `readable: true` | HTML with block boundaries and common non-content nodes removed | Ignores CSS |
| Default or `visible: true` | Whitespace-normalized CSS text using the requested viewport | No pixel or hydration guarantee |
| `mode: "document"` | Server HTML with explicit same-origin link and restricted form actions | Scripts disabled |
| `mode: "live"` | Native JavaScript, timers and allowed network fetches | Unsupported scripts and missing modules can fail |

When opening a page, choose `"mode":"static"` to disable scripts or `"mode":"live"` for trusted scripts. The default `auto` mode can execute JavaScript. Use one text policy per request. The shell command `./bin/crimson text -` reads stdin and uses the CSS projection. Add `--visible` for a nonzero exit on missing CSS. A CSS projection returns `verified: false` over JSONL and MCP. A successful projection is evidence from the available DOM, styles and viewport. It cannot guarantee a match to another browser. Without strict checks, directly querying an element suppressed by display can yield its text content, as with innerText. Inspect controls before acting.

JSONL, MCP and HTTP workers default to CSS-aware reads. For legacy sessions use `crimson --dom` or `crimson mcp --dom`. The one-shot CLI also accepts `--dom` to restore its previous HTML filtering for text and its default extraction fields. Put the flag before `--origin` or `--offline-sandbox`. It applies to `text`, `extract` and `links`. Set `"visible":false` for a DOM read or `"readable":true` for HTML filtering on that request. Other operations and network permissions remain unchanged. Use `"requireSettled":true` when incomplete styles should withhold the result.

The projection can resolve a single CSS variable to a keyword, including an inherited custom property or a literal fallback. It can still return `visibility_unresolved` for missing or nested references. A projection can differ from the rendered page.

For public HTTPS pages, grant `--style-origin https://static.example.org` explicitly at launch to load linked CSS. Each grant allows anonymous reads from one origin, with up to eight requests and 2 MiB of applied text. Linked and inline sheets participate in document order. Repeated links reuse downloaded bytes but still count toward the eight linked-sheet placements and 2 MiB of applied CSS. Missing or over-budget sheets trigger a warning. Crimson does not fetch CSS `@import` dependencies. A parsed top-level import that applies at the requested viewport triggers `stylesheet_unavailable`, including inside a downloaded sheet. Changing the viewport or DOM rechecks the warning without another download. Complex CSS ordering, generated content, fonts and script-driven changes can affect results. CSS projection uses layout on demand for content-visibility auto. The viewport margin used to estimate deferred content is a heuristic.

For a trusted site that serves its own styles, grant the same exact HTTPS origin for the document and styles. An HTTPS document grant alone leaves linked styles disabled.

```sh
./bin/crimson --origin https://shop.example.org --style-origin https://shop.example.org
```

Open the URL in live mode and request `inspect` before acting. That inspection or an earlier CSS-aware read loads eligible sheets. Subsequent hit tests use the loaded styles. Sheet requests send no session cookies, and their responses cannot set session cookies. Stop on `stylesheet_unavailable` if the action depends on visibility. A script can change the active stylesheet links during a timer or an action. On the next CSS-aware read, Crimson checks the links after running eligible timers. New links can use the remaining anonymous request and byte budget for this page. Removing and reinserting a link reuses the saved CSS. A failed request consumes a slot and is never retried within the page. If an active link cannot be loaded, Crimson reports `stylesheet_unavailable`. A settled page can still have missing CSS.

**Local apps.** In interactive JSONL and MCP, an explicit `--origin http://127.0.0.1:8080` now also permits anonymous linked CSS for live pages fetched from that exact origin. Use the actual port of your trusted app (1024–65535). The first CSS-aware read can issue GET requests to that app. A live action can also trigger these requests when page scripts reference or have already called `getComputedStyle`. Use `inspect` with the URL, or start with a visible read, to install eligible linked styles before startup scripts run. A plain `open` defers loading. If JavaScript reads a computed value before the initial linked styles arrive, a later strict visible read reports `stylesheet_unavailable`. Reopen with `inspect` to start with the styles in place. A later download cannot undo an earlier script decision. A separate `--style-origin` replaces this local CSS permission. The page’s response CSP, CSS limits and MIME checks apply. Changes of port and redirects are denied. Inline HTML with a base URL, static reads, document mode, one-shot commands and HTTP workers do not receive this extra permission.

The live engine keeps separate localStorage and sessionStorage within one approved origin and process. A reset clears both. Inline HTML cannot acquire that origin’s storage by specifying a base URL. Module URLs resolve relative to their script or document base. An unresolved import returns an error. No other browser runs on failure.

**Cookies and time.** The network client can keep session cookies for approved requests. Page scripts cannot read or set them. `document.cookie` returns an empty string, writes have no effect and `navigator.cookieEnabled` is false. A site that relies on scripts reading a cookie can behave differently. Confirm the expected account or page state before acting.

Live URL loads seed JavaScript dates from the host clock. Inline HTML keeps the fixed January 2024 starting date for repeatable tests. Relative timer deadlines remain on the virtual clock. Local date operations currently use UTC.

### Check a live application

The source build loads same-origin JavaScript modules. If a trusted app imports modules from a CDN, the operator can add one public HTTPS origin at launch. Use JSONL or MCP. This example assumes the page creates a global named `app` with a boolean `ready` property.

```sh
bin/crimson --origin https://app.example.org --module-origin https://static.example.org
```

```jsonl
{"op":"text","mode":"live","url":"https://app.example.org/","selector":"h1"}
{"op":"check","revision":1,"target":"app.ready"}
{"op":"check","revision":2,"target":"app.route","value":"/"}
```

Pass the revision returned by the previous call. A property read can invoke a getter, so a check advances the revision even when the predicate returns false. Missing properties and mismatches return `not_ready`. A successful check returns `true` and may still have `settled: false` when background work is pending. A page that continually schedules zero-delay callbacks can remain provisional even when its readiness property matches. A getter that queues immediate work or a microtask can return `not_ready`. Crimson reads the getter once per check. Omit `value` to require boolean true, or give a nonempty string for exact comparison. The target accepts up to twelve dot-separated property names. It does not accept JavaScript expressions.

This supports static imports, re-exports and a limited form of top-level literal dynamic imports. The loader follows at most 64 distinct dependency URLs, with an 8 MiB script transfer budget after decoding. Computed imports, full browser scheduling and hydration of large documents remain incomplete. A check observes what the page reports. Verify critical actions by reading independently observable state, such as a new cart view.

## Read a same-origin response

A script can check `response.headers.get("Content-Type")` before choosing a decoder. The agent exposes this field for same-origin Fetch and XHR responses, including HTTP errors. Check `response.ok` as well. A missing type stays absent. Ambiguous duplicate types fail the request. The host keeps the cookie headers private.

The default `response.body.getReader()` reads a buffered response in chunks of up to 16 KiB. A reader holds the lock until released. Reading or canceling the body consumes it for other methods. Clone before reading if two consumers need the same body. A response without a body has `body === null`.

The host finishes the transfer first and passes decoded text to the runtime. Use this path for text and JSON. It cannot preserve arbitrary binary HTTP payloads or deliver a live event stream. Bring-your-own-buffer readers and a general `ReadableStream` constructor are unsupported.

## Inspect and act

```jsonl
{"op":"inspect","mode":"live","html":"<button onclick=\"document.querySelector('p').textContent='1'\">Add</button><p>0</p><button hidden>Undo</button>"}
{"op":"click","revision":1,"target":"button:not([hidden])","observe":"p"}
{"op":"inspect"}
```

Controls include a role, accessible name, hidden and disabled flags, and a document-scoped reference such as `@n1-4`. Use the returned reference or one unambiguous CSS selector. Reuse the reference only while that node remains attached in the same document. A new navigation invalidates it. Send the latest revision with each action. Duplicate matches, disabled or missing nodes and stale revisions fail. Hidden flags describe DOM and CSS visibility. They do not guarantee that an element is unobscured.

`inspect` derives names from explicit ARIA labels, associated labels and control content. A directly referenced label can be hidden. Control names omit scripts, styles and hidden descendants. Submit buttons can use their displayed value. Text fields and textareas keep their editable values out of the name.

Live receipts report document revision changes, pending timers and whether the bounded settlement loop reached quiescence. Crimson drains pending fetches and advances a few short timer or animation turns. `wait` requests an explicit selector when a later state matters. A recurring timer may leave `settled` false. A quiet page does not prove a server change. Use `observe` to compare a short region before and after a live action. Missing regions return null. Oversized text is omitted. The change flag compares these summaries. `selector` on an action returns the resulting text as the normal result.

## Verify a server form

Start a separate trusted JSONL process with a single origin and, only after the host approves the operation, one exact form target. For example, a disposable demo application could use `./bin/crimson --origin https://shop.example.org --allow-form https://shop.example.org/cart`.

```jsonl
{"op":"open","mode":"document","url":"https://shop.example.org/item"}
{"op":"click","target":"a.size","revision":1}
{"op":"text","selector":".price","visible":true}
{"op":"click","target":"form button[type=submit]","revision":2}
{"op":"text","mode":"document","url":"https://shop.example.org/cart","selector":"main","visible":true}
```

Check the selected item, quantity and price before sending the form click. This mode supports a limited URL-encoded POST with hidden inputs and an unnamed button. The host grants an endpoint, not a specific body. A page controls its hidden fields. The one-use grant is consumed before transmission, including on uncertain transport outcomes. Redirects are never followed automatically. HTTP success yields an unverified receipt. Check the resulting server state with an independent read. Never repeat a submission solely because its outcome is unknown.

Use the [session client](SESSIONS.md) to fork a trusted page, verify known answers, pace site access and replay private actions offline.
