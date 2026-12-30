# Reading pages and confirming actions

These examples use the source build of Crimson Agent. The 0.4.5 preview predates these capabilities. Each line is a request to the JSONL executable. The same fields are available on the MCP browse tool.

## Choose what counts as an answer

| Request | Evidence | Limits |
| --- | --- | --- |
| Default JSONL text or extract | DOM text and attributes | Includes hidden text |
| `readable: true` | HTML with block boundaries and common non-content nodes removed | Ignores CSS |
| `visible: true` | Whitespace-normalized CSS text using the requested viewport | No pixel or hydration guarantee |
| `mode: "document"` | Server HTML with explicit same-origin link and restricted form actions | Scripts disabled |
| `mode: "live"` | Native JavaScript, timers and allowed network fetches | Unsupported scripts and missing modules can fail |

Use one text policy per request. Visible text is opt-in. The shell command `crimson text - --visible` reads stdin. A CSS projection returns `verified: false` over JSONL and MCP. A successful projection is evidence from the available DOM, styles and viewport. It cannot guarantee a match to another browser. Directly querying an element suppressed by display can yield its text content, as with innerText. Inspect controls before acting.

Stylesheet downloads require an explicit `--style-origin https://static.example.org` at launch. The resource grant is anonymous, limited to a single HTTPS origin, up to eight requests and 2 MiB of applied text. Linked CSS is applied before document styles. Missing sheets trigger a warning. Nested imports, complex CSS ordering, generated content, fonts and script-driven changes can affect results. CSS projection uses layout on demand for content-visibility auto. The viewport margin used to estimate deferred content is a heuristic.

The live engine keeps separate localStorage and sessionStorage within one approved origin and process. A reset clears both. Inline HTML cannot acquire that origin’s storage by specifying a base URL. Module URLs resolve relative to their script or document base. An unresolved import returns an error. No other browser runs on failure.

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

Pass the revision returned by the previous call. A property read can invoke a getter, so a check advances the revision even when the predicate returns false. Missing properties and mismatches return `not_ready`. A successful check returns `true`. Omit `value` to require boolean true, or give a nonempty string for exact comparison. The target accepts up to twelve dot-separated property names. It does not accept JavaScript expressions.

This supports static imports, re-exports and a limited form of top-level literal dynamic imports. The loader follows at most 64 distinct dependency URLs, with an 8 MiB script transfer budget after decoding. Computed imports, full browser scheduling and hydration of large documents remain incomplete. A check observes what the page reports. Verify critical actions by reading independently observable state, such as a new cart view.

## Inspect and act

```jsonl
{"op":"inspect","mode":"live","html":"<button onclick=\"document.querySelector('p').textContent='1'\">Add</button><p>0</p><button hidden>Undo</button>"}
{"op":"click","revision":1,"target":"button:not([hidden])","observe":"p"}
{"op":"inspect"}
```

Controls include a role, accessible name, hidden and disabled flags, and a document-scoped reference such as `@n1-4`. Use the returned reference or one unambiguous CSS selector. Reuse the reference only while that node remains attached in the same document. A new navigation invalidates it. Send the latest revision with each action. Duplicate matches, disabled or missing nodes and stale revisions fail. Hidden flags describe DOM and CSS visibility. They do not guarantee that an element is unobscured.

Live receipts report DOM mutation, pending timers and whether the bounded settlement loop reached quiescence. Crimson drains pending fetches and advances a few short timer or animation turns. `wait` requests an explicit selector when a later state matters. A recurring timer may leave `settled` false. A quiet page does not prove a server change. Use `observe` to compare a short region before and after a live action. Missing regions return null. Oversized text is omitted. The change flag compares these summaries. `selector` on an action returns the resulting text as the normal result.

## Verify a server form

Start a separate trusted JSONL process with a single origin and, only after the host approves the operation, one exact form target. For example, a disposable demo application could use `crimson --origin https://shop.example.org --allow-form https://shop.example.org/cart`.

```jsonl
{"op":"open","mode":"document","url":"https://shop.example.org/item"}
{"op":"click","target":"a.size","revision":1}
{"op":"text","selector":".price","visible":true}
{"op":"click","target":"form button[type=submit]","revision":2}
{"op":"text","mode":"document","url":"https://shop.example.org/cart","selector":"main","visible":true}
```

Check the selected item, quantity and price before sending the form click. This mode supports a limited URL-encoded POST with hidden inputs and an unnamed button. The host grants an endpoint, not a specific body. A page controls its hidden fields. The one-use grant is consumed before transmission, including on uncertain transport outcomes. Redirects are never followed automatically. HTTP success yields an unverified receipt. Check the resulting server state with an independent read. Never repeat a submission solely because its outcome is unknown.

Use the [session client](SESSIONS.md) to fork a trusted page, verify known answers, pace site access and replay private actions offline.
