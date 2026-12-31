# V117 fullscreen navigation repair

V116 explicitly changed the top-level document when selecting another WRC
stage, loading Open World, returning to the menu, choosing another stage car,
applying graphics, and retrying after errors. Native fullscreen belongs to a
document; full-document navigation exits it. Re-requesting from the replacing
document was unreliable because browsers require a fresh trusted gesture.
The previous one-shot automatic-attempt flag also did not distinguish explicit
OFF from platform-driven fullscreen exits.

## Repair

`index.html` keeps the exact existing game HTML and hashed entry for PWA,
deep links and diagnostics. The new same-origin `fullscreen-shell-v117.js`
runs immediately before it. In the outer document it creates just one
fullscreen-capable iframe and marks the document as owner. The bundled
runtime immediately returns in the owner, so there is no duplicate WebGL
engine, race, audio, or loading loop. The owner hides its original game DOM;
the actual game and controls live in the child. Child documents attach to
the verified owner and boot normally. QA query remains direct for existing
diagnostics.

All six real assignment paths, both reloads, the vegetation fallback replace,
and seven history replacements now use the owner interface. The parent
history retains the public route query/hash and mirrors child position/view
updates; push changes the child only, replace/retry does not add history
entries, Back/Forward changes the child only. No game rules, race physics,
rendering, stage initialization, or audio logic were edited.

The owner requests native fullscreen on the first genuine keyboard, touch or
mouse input; the existing capture-phase audio unlock executes before the
owner's bubble listener. The explicit button/F command can turn it OFF, and
that choice is saved across child and parent reloads. Browser/OS-enforced
exit is distinct: the desire remains ON and a subsequent real gesture can
restore it. Gamepad polling is not a substitute for the browser's activation
gate, and fullscreen cannot be guaranteed on unsupported browsers or against
their native Escape/F11/security policy.

PWA keeps the original same-origin index route and exact hashed asset
identity. New SW precaches the owner and PWA script with the generation;
both documents use the same offline descriptor selection, no alternate HTML
path. PWA installation remains a top-level browser offer, delegated to the
child's existing install control, while only the child reports real completed
drive assets. Cached unavailable-drive page links are routed within the
owner, and offline SW redirects mirror the corrected query to the address
bar.

## Verification

`node tools/fullscreen-v117/test.cjs` exercises the actual shell code
against event/history/Fullscreen API doubles and real complete hashed
game entry against the repository's existing instrumented DOM/GL setup.
It asserts real WRC, garage, graphics, World Map spawn and home route
handling; explicit OFF persists, browser exits recover only through activation,
no nested iframe, no duplicate runtime, and parent identity survives every
child transition. The companion offline test executes the real SW and reads
actual release files and Fafe loader descriptor.

These are deterministic contract/entry-point tests, not a claim of verified
native fullscreen or WebGL performance on a physical phone or PC. Browser
native fullscreen entry still needs a user gesture.
