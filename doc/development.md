# Сборка и разработка

## Требования

Сверяйте версии с [`app/build.gradle.kts`](../app/build.gradle.kts) и Gradle Wrapper:

- JDK 17;
- Android SDK с платформой API 36;
- Android NDK `28.2.13676358`;
- CMake `3.22.1`;
- `curl` для получения sherpa-onnx AAR.

Gradle Wrapper использует Gradle 8.13. Сборка приложения — Android application-модуль `:app`; native-часть собирается через CMake из `app/src/main/cpp/CMakeLists.txt`.

## Подготовка зависимостей

sherpa-onnx AAR размером около 52 МБ не хранится в репозитории. Один раз скачайте его скриптом:

```sh
./tools/fetch-sherpa-onnx.sh
```

Скрипт загружает sherpa-onnx 2.0.3 с GitHub в `app/libs/sherpa-onnx-2.0.3.aar`. При отсутствии файла требуется доступ в интернет. В Android Studio задайте путь к Android SDK в `local.properties` в корне проекта, например:

```properties
sdk.dir=/путь/к/android-sdk
```

Не добавляйте `local.properties` в документацию с локальным абсолютным путём разработчика.

## Debug-сборка и установка

```sh
./gradlew assembleDebug
```

APK появится в `app/build/outputs/apk/debug/app-debug.apk`. У debug-сборки идентификатор приложения `pro.ivol.keyboard.debug`, поэтому её можно поставить рядом с релизной. Установка на подключённое устройство:

```sh
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell ime enable pro.ivol.keyboard.debug/com.android.inputmethod.latin.LatinIME
adb shell ime set pro.ivol.keyboard.debug/com.android.inputmethod.latin.LatinIME
```

Либо включите IVOL Keyboard и выберите её основной клавиатурой в настройках Android. Первый запуск можно сделать через экран настройки из лаунчера.

### Локальные значения для ИИ в debug

Необязательно создать `ai-dev.properties` в корне проекта:

```properties
ivol.ai.baseUrl=https://api.example.invalid/v1
ivol.ai.apiKey=replace-with-local-key
ivol.ai.model=example-model
ivol.ai.reasoning=
```

Это локальные начальные значения для debug; они не встраиваются в release. Не публикуйте файл, ключ или реальные адреса внутренних сервисов. Без него пользователь заполняет подключение модели в настройках приложения.

## Release-сборка

Для подписи положите `key.properties` в корень проекта. Файл должен ссылаться на keystore и задавать `storePassword`, `keyAlias` и `keyPassword`; пример формата и команда есть в разделе [«Сборка» README](../README.md#сборка). Без настроек подписи Gradle может собрать APK без подписи.

```sh
./gradlew assembleRelease
```

Результат: `app/build/outputs/apk/release/app-release.apk`. Альтернативная команда:

```sh
./build.sh
```

`build.sh` сначала скачивает отсутствующий AAR, затем запускает `assembleRelease` и сообщает, подписан ли результат согласно наличию `key.properties`. Для публикации релиза используйте подписанную release-сборку и стабильный ключ подписи; пользовательский updater принимает пакет `pro.ivol.keyboard`.

## Модели речи и ресурсы

Готовые модели распознавания не включены в APK. Приложение загружает выбранную модель при первом использовании микрофона или из настроек в приватный каталог приложения: `files/gigaam/`, `files/gigaam4/` либо `files/fluid/`. Для этого нужна сеть и свободное место в объёме модели. После загрузки распознавание выполняется на устройстве. Имена файлов, размеры и доступные контрольные суммы закреплены в `GigaAmVoice.kt`.

Встроенные словари лежат в `app/src/main/res/raw/`; дополнительные языковые и расширенные словари скачиваются отдельно. Таблицы `assets/ivol/touch_lm_ru.bin` и `touch_lm_en.bin` используются умной коррекцией попадания. Раскладки задаются XML-ресурсами в `app/src/main/res/xml/` и квалифицированных каталогах ресурсов для разных размеров/ориентаций.

## Изменение проекта

- Java/Kotlin-код клавиатуры — `app/src/main/java/com/android/inputmethod/`.
- IVOL-специфичная логика — `latin/ivol/`; точки интеграции также встречаются в AOSP-классах и помечаются `IVOL:`.
- Нативная часть — `app/src/main/cpp/`, общий build target CMake — `jni_latinime`.
- Интерфейс и системные конфигурации — `app/src/main/res/`; объявления сервисов и разрешений — `app/src/main/AndroidManifest.xml`.
- Вспомогательные скрипты и отдельный `dicttool` — `tools/`.

Перед изменениями раскладок учитывайте наборы ресурсов `xml-land`, `xml-sw600dp` и `xml-sw600dp-land`: один файл базовой плотности может иметь варианты для альбомной ориентации и планшетов. Список особо защищённых файлов и требования к работе с ними находятся в корневом [`AGENTS.md`](../AGENTS.md).

## Проверки

Этот проект собирает Java, Kotlin и C++ в одном APK, поэтому полезная базовая проверка после изменений — соответствующий Gradle build variant (`assembleDebug` либо `assembleRelease`). Утверждайте об успешной сборке или запуске тестов только после фактического запуска команды. Отдельные тестовые материалы `dicttool` находятся в `tools/dicttool/tests/`; они не заменяют проверку клавиатуры на устройстве.

См. также [архитектуру](architecture.md), [пользовательское руководство](user-guide.md), [описание функций](features.md) и [выпуск и безопасность](release-and-security.md).
