# Verify a list edit

This feature is in the source candidate. It requires a matching engine build. The public 0.4.5 preview predates it.

Use `commit` when an agent has permission to add **one item** to a known list. The caller states which end should change and supplies the exact expected text. Crimson checks the ordered contents before the edit and again after the page responds. A page that updates on input needs no Enter.

## Try it offline

Run the candidate as a JSONL worker. Send these two lines in order to a new process. In a running session, use the revision from the last reply. The MCP `browse` tool takes the same objects as arguments.

```jsonl
{"op":"open","mode":"live","html":"<input id=q><ol></ol><script>const q=document.querySelector('#q');q.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();const li=document.createElement('li');li.textContent=q.value;document.querySelector('ol').appendChild(li);q.value=''}})</script>"}
{"op":"commit","revision":1,"intent":"addItem","target":"#q","value":"Publish notes","expect":{"selector":"ol > li","change":"appendExactlyOne","text":"Publish notes"}}
```

Look for `result: true`, `receipt.phase: "verified"`, `receipt.route: "enter"`, counts 0 and 1, and `appended: "Publish notes"`. This example intentionally cancels the browser default. The app's listener still adds the item.

| Setting | Behavior |
| --- | --- |
| `intent: "addItem"` | Fill once, allow bounded page work to finish, then check the list. Only if it is unchanged and the target is still eligible may Crimson send one Enter and check again. |
| `intent: "fillOnly"` | Perform the same fill and verification. Never send Enter. This can still trigger input handlers. |
| `change: "appendExactlyOne"` | Previous texts stay in order. One new text must appear last. |
| `change: "prependExactlyOne"` | Previous texts stay in order. One new text must appear first. |

## Decide what to do with the receipt

- **Success** confirms the selected DOM texts with whitespace normalized. Equal labels count as separate rows. The check does not establish node identity, visibility, attribution, or persistence. `remoteConfirmation` is always null.
- **Error** can follow an edit. Check the latest revision, phase, route, counts and any pending work. Inspect the current state before deciding what to do. Never automatically retry a possible write. A stale revision is rejected. There is no rollback or deduplication across fresh revisions.
- **Uncertainty** includes changes to earlier entries, multiple insertions, a different label, a changed input, an unverified fetch, pending work or failure to see the requested change. A script or fetch failure can invalidate the document. `settled` concerns work visible to this engine within its limits.

Use one editable text or search input outside a form. Passwords, disabled and read-only fields, datalists, explicit form associations and common combobox controls are excluded. Use simple ASCII tag, class and ID selectors with descendant or child combinators. Targets also accept current element handles. Limits include 512 bytes per selector, 4,096 bytes each for the single-line value and expected label, 4,096 matched rows and 1 MiB of normalized text.

This is a narrow local check. Page handlers can perform other actions. Use only on trusted test data or with permission for the actual operation. Existing origin and write restrictions still apply. Do not use this as purchase, messaging or account-change authorization.

## When the key itself matters

Use `press` for Enter or Escape, or `fillAndEnter` for an explicit fill followed by Enter. A handled key alone cannot establish an outcome. Enter can produce an implicit button click, form validation and a submit event. Native navigation and submission from a key are refused in the agent. Check `defaultPrevented`, `retargeted` and any denial before continuing.

The implementation covers required fields, simple editing hosts and textarea line breaks. Full constraint validation, arbitrary caret positions, rich editors and IME composition remain incomplete. CDP supports plain Enter down/up and Escape. WebDriver supports a single trailing Return or Enter. Chords and arbitrary key sequences are outside this subset.

Run `python3 tests/commit.py /path/to/crimson`, `python3 tests/key_protocol.py /path/to/crimson` and `python3 tests/enter.py /path/to/crimson` for local regressions. With Playwright and its Chromium installed, `CB=/path/to/crimson PW=/path/to/playwright-core node tests/enter-probe.cjs` prints a differential report for synthetic offline pages. It uses Chromium only as a test reference.
