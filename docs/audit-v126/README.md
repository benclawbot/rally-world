# V126 — Browser console compatibility

The user reported a developer-console screenshot with a duplicated fullscreen
permission warning, legacy mobile-web-app metadata warning, and rejected
promises whose reasons were collapsed to generic Objects. Several messages
were attributed to pageProvider/content-script and an injected package's
localStorage policy: those are not identifiable Rally World source files.

## Changes

- Use the modern iframe permission declaration for fullscreen, gamepad and
  autoplay; set the legacy allowfullscreen attribute only when a browser
  does not expose the modern allow property. No duplicated declaration.
- Include modern mobile-web-app-capable metadata while retaining the Apple
  compatibility tag.
- New immutable fullscreen shell, PWA and worker files, so previous offline
  generations cannot inadvertently retain the old shell. The new hashed
  runtime differs from V125 only by a line of release-marker comment. No
  physics, rendering, input, saved-data or navigation logic changed.
- Fullscreen/offline regression follows the actual versioned shell references.

## Verified

In an isolated Chromium/SwiftShader browser with no extensions, serving the
complete shipping wrapper (not the QA bypass), V125 reproduced exactly one
redundant iframe warning and no app promise errors. V126 reproduced **zero
console warnings or errors, zero page errors and zero failed requests** across
startup, Setup, graphics, and WRC stage chooser. Modern permission string,
absence of redundant legacy flag, and mobile metadata were checked in the
actual browser. Fullscreen mode remains preferred; simulated owner/navigation
and offline checks passed (47 controller/navigation and 73 offline checks).
Headless Chromium is not a physical fullscreen or GPU benchmark.

The user's extension-attributed errors could not be reproduced in this clean
environment. They are not globally suppressed; if they recur, expand the
rejected Object and its stack in Developer Tools, or compare the console in
an extension-free browser profile. Do not modify a user's extensions or
privacy policies simply to remove console messages.
