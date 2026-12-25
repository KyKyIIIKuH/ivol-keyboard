# Objective

Keep text after a period lowercase while a typed fragment may be a domain, while preserving sentence auto-capitalization for ordinary text.

# Step-by-step implementation

1. Treat the pending-period state as not having a real space for auto-capitalization, so the first domain suffix letter is not shifted.
2. Record whether sentence auto-capitalization was active when the period was typed.
3. When the following fragment is resolved, leave domains unchanged; for ordinary text, insert the deferred space and capitalize its first code point only when the recorded sentence mode was active.
4. Clear both pending values on explicit spacing, deletion, cursor movement, and input reset; build the debug APK.

# Files to modify

- `app/src/main/java/com/android/inputmethod/latin/inputlogic/InputLogic.java`
- This plan file

# Potential edge cases

- A user-entered space right after the period must use normal sentence capitalization and must not be duplicated.
- Auto-capitalization disabled or manual shift must not be overridden.
- Domain suffixes and subdomains remain lowercase; ordinary fragments recover their expected capitalization after resolution.
- No app-level keyboard input test source set or working ADB device is available, so use the debug build and source-level scenario review.
