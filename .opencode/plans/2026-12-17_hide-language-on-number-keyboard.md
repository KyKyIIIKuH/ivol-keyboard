# План: скрыть подпись языка на цифровой клавиатуре

## Objective
Убрать только текст языка с пробела на обычной цифровой раскладке, сохранив работу пробела и подпись на буквенной раскладке.

## Step-by-step implementation
1. В `KeyboardSwitcher` определить обычную цифровую раскладку через `KeyboardId.ELEMENT_NUMBER`.
2. Для неё передавать `LanguageOnSpacebarUtils.FORMAT_TYPE_NONE`; для остальных раскладок оставить прежний формат.
3. Проверить diff, Gradle-компиляцию если доступна и текущие/HEAD версии по правилам проекта; обновить индекс.

## Files to modify
- `app/src/main/java/com/android/inputmethod/keyboard/KeyboardSwitcher.java`

## Potential edge cases
- Не скрывать подпись на буквенной и отдельной ivol-раскладке.
- Не менять функцию пробела, свайп-переключение языка и клавиши дат/времени.
- Не менять защищённый `MainKeyboardView.java`.
