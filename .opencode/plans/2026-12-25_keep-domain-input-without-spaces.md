# Objective

Keep manually typed domain names such as `vk.com`, `example.ru`, and `mail.google.com` contiguous while preserving automatic sentence spacing after a period. Users enter any trailing space themselves.

# Step-by-step implementation

1. Inspect the punctuation and separator handling in `InputLogic` and use Android's built-in domain pattern to recognize a completed hostname.
2. Defer the IVOL period-space decision while the next fragment is being typed. On a separator, retain the text when it forms a domain; otherwise insert one space after the last sentence period. Clear pending state on backspace or input reset.
3. Build the debug app and review the documentation and current version state. Increment the patch version and version code once if the app source change requires it and the baseline is unchanged.

# Files to modify

- `app/src/main/java/com/android/inputmethod/latin/inputlogic/InputLogic.java`
- `app/build.gradle.kts` if the version baseline permits the required patch bump
- `doc/release-and-security.md`
- This plan file

# Potential edge cases

- Explicitly typed trailing spaces must not double; `3.14`, email addresses, paths, and punctuation before Enter must keep their current behavior.
- Domain detection should cover subdomains and use the Android domain pattern without adding a dependency.
- The repository has no app-level input logic test source set, so verify with compilation and focused source review if no suitable device test is available.
