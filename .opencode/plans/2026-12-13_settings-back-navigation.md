# Исправить возврат из подразделов настроек

## Objective
Обеспечить возврат по истории экранов `PreferenceActivity` при нажатии стрелки в панели действий, не закрывая всю Activity из вложенного подраздела.

## Implementation
1. В `SettingsActivity.onOptionsItemSelected` заменить прямой вызов `finish()` для `android.R.id.home` вызовом стандартного `onBackPressed()`.
2. Сохранить обработку стрелки и видимость согласно `EXTRA_SHOW_HOME_AS_UP`.
3. Проверить сборку и поведение возврата: подраздел → родительский экран; корневой экран → закрытие Activity; системная кнопка «Назад».

## Files to modify
- `app/src/main/java/com/android/inputmethod/latin/settings/SettingsActivity.java`

## Edge cases
- Если `EXTRA_SHOW_HOME_AS_UP` равен `false`, стрелка не должна становиться активной.
- Из корневого экрана стандартный возврат должен закрыть Activity.
