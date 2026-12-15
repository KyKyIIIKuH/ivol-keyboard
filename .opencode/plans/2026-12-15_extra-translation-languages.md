# Objective
Перенести функцию выбора дополнительных языков перевода через модель из GitHub-коммита b748e90 в текущую локальную версию, сохранив более новые изменения проекта и версию приложения.

# Step-by-step implementation
1. Расширить IvolAiPrefs каталог языков, хранение выбора и генерацию фиксированного промпта перевода на выбранный язык.
2. Добавить в раздел настроек перевода multi-choice список языков и описание флагов.
3. Расширить IvolTranslatePopup с обратной совместимостью attach, адаптивными рядами флагов и маршрутизацией выбора языка.
4. Подключить выбранный язык к существующему AI-потоку SuggestionStripView.
5. Обновить README и документацию пользователя/функций, затем выполнить сборочную проверку и обновить индекс кодовой базы.

# Files to modify
- app/src/main/java/com/android/inputmethod/latin/ivol/IvolAiPrefs.kt
- app/src/main/java/com/android/inputmethod/latin/ivol/IvolSettingsActivity.kt
- app/src/main/java/com/android/inputmethod/latin/ivol/IvolTranslatePopup.kt
- app/src/main/java/com/android/inputmethod/latin/suggestions/SuggestionStripView.java
- README.md, doc/user-guide.md, doc/features.md

# Potential edge cases
- Сохранённые неизвестные коды игнорируются при отображении.
- Пустой выбор оставляет меню LOCAL/LLM без языковых флагов.
- Старый трёхаргументный attach продолжает работать.
- Длинный список флагов переносится на новые строки с приоритетом точного hit-test над вертикальным запасом для свайпа.
- Текущая версия проекта новее коммита; не откатывать и не повышать номер повторно.
