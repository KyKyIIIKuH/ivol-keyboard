# Архитектура

IVOL Keyboard — Android-клавиатура (IME), основанная на AOSP LatinIME. Android подключает её как сервис ввода, а не как обычное экранное приложение: система создаёт сервис для поля ввода, передаёт сведения о редакторе и `InputConnection`, а клавиатура меняет текст через это соединение.

## Состав проекта

| Область | Где находится | Назначение |
| --- | --- | --- |
| Сборка приложения | [`app/build.gradle.kts`](../app/build.gradle.kts), корневые Gradle-файлы | Android/Kotlin-конфигурация, версии SDK, native build и зависимости |
| Android-компоненты | [`AndroidManifest.xml`](../app/src/main/AndroidManifest.xml) | IME-сервис, экран первого запуска, настройки, словарный сервис, receivers и разрешения |
| Базовая клавиатура | [`latin/`](../app/src/main/java/com/android/inputmethod/latin/), [`keyboard/`](../app/src/main/java/com/android/inputmethod/keyboard/) | Жизненный цикл `LatinIME`, состояние редактора, раскладки, клавиши, обработка касаний и подсказки AOSP |
| Дополнения IVOL | [`latin/ivol/`](../app/src/main/java/com/android/inputmethod/latin/ivol/) | Голосовой ввод, ИИ-запросы, перевод, языки, настройки, буфер обмена, тема и обновления |
| Ресурсы интерфейса | [`res/`](../app/src/main/res/) | XML-раскладки и конфигурация клавиатур, строки, темы, цвета, изображения и встроенные словари |
| Нативный движок | [`cpp/`](../app/src/main/cpp/) | C/C++-реализация работы с бинарными словарями и вычислений для подсказок, доступная через JNI |
| Вспомогательные инструменты | [`tools/`](../tools/) | Загрузка AAR, генерация таблиц умного попадания и инструменты словарей/эмодзи |

Сборка Gradle одна — модуль `:app`. В коде `namespace` равен `com.android.inputmethod.latin`, а идентификатор установленного приложения — `pro.ivol.keyboard`; debug-вариант добавляет суффикс `.debug`.

## Поток обработки ввода

```mermaid
flowchart LR
    Android[Android InputMethodManager] --> Service[LatinIME: InputMethodService]
    Service --> Layout[KeyboardSwitcher / KeyboardLayoutSet]
    Layout --> View[KeyboardView / MainKeyboardView]
    View --> Event[KeyboardActionListener и события ввода]
    Event --> Connection[RichInputConnection / InputConnection]
    Event --> Suggest[Словари и SuggestedWords]
    Suggest --> Java[Java-обвязка BinaryDictionary]
    Java --> JNI[JNI: jni_latinime]
    JNI --> Native[Нативный движок словарей и подсказок]
```

`LatinIME` связывает жизненный цикл Android-сервиса с клавиатурой, текущим редактором, настройками и подсказками. `KeyboardSwitcher` выбирает нужную раскладку, а `KeyboardLayoutSet` собирает клавиатуру с учётом типа поля, ориентации и доступных XML-ресурсов. `RichInputConnection` централизует операции изменения текста в приложении-хозяине.

Подсказки и словари используют Java-слой `DictionaryFacilitatorImpl` и `BinaryDictionary`; вычислительная часть бинарного словаря и близости клавиш находится в `app/src/main/cpp/` и экспортируется библиотекой `jni_latinime`. CMake собирает её из исходников `cpp/src/` и JNI-мостов. Это отдельная native-часть; распознавание речи использует библиотеку sherpa-onnx.

## Модули IVOL

| Компонент | Ответственность |
| --- | --- |
| [`IvolSettingsActivity.kt`](../app/src/main/java/com/android/inputmethod/latin/ivol/IvolSettingsActivity.kt), `IvolPrefs.kt`, `IvolTheme.kt` | Экран настроек, параметры внешнего вида/вибрации и выбор темы |
| `IvolSetupActivity.kt`, `MicPermissionActivity.kt` | Первичная активация IME и выдача разрешения на запись звука |
| `GigaAmVoice.kt` | Выбор и загрузка модели sherpa-onnx, захват звука и вставка распознанного текста |
| `IvolAi.kt`, `IvolAiPrefs.kt` | OpenAI-совместимый API для действий палочки и пользовательские промты |
| `IvolAiSuggest.kt` | Экспериментальные сетевые подсказки слов/продолжения фразы |
| `IvolTranslator.kt`, `IvolTranslatePopup.kt` | Определение языка и локальный перевод через Google ML Kit |
| `IvolLanguages.kt` | Включённые раскладки и загрузка словарей |
| `ClipboardHistory.kt`, `ClipboardPanelView.kt` | Локальная история скопированного текста и панель вставки |
| `IvolTouchBias.kt` | Коррекция выбора буквы на границе клавиш по локальным RU/EN таблицам |
| `IvolUpdater.kt` | Проверка GitHub Releases и установка выбранного пользователем обновления |

Часть интеграции IVOL находится в AOSP-файлах, включая `LatinIME.java` и `MainKeyboardView.java`; соответствующие изменения помечены комментариями `IVOL:`. Визуальные ресурсы темы находятся в `res/values/`, `res/values-notnight/`, `res/drawable/`.

## Конфигурация приложения

На текущей конфигурации `app/build.gradle.kts` задаёт `minSdk 24`, `targetSdk 30`, `compileSdk 36`, NDK `28.2.13676358`, CMake `3.22.1`, Java/Kotlin JVM 17 и ABI `arm64-v8a`. Версия приложения задаётся там же (`versionName` и `versionCode`); версия в AndroidManifest — историческое поле AOSP и не является источником версии Gradle-сборки.

Основные зависимости: AndroidX Core, Annotation и ViewPager, sherpa-onnx AAR, Google ML Kit Translation и Language Identification. C++-часть связывается с Android `log` через CMake.

Подробнее о сценариях функций см. [обзор функций](features.md); о локальной сборке — [руководство разработчика](development.md); о сети, разрешениях, подписи и лицензиях — [выпуск и безопасность](release-and-security.md).
