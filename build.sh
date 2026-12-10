#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
AAR_PATH="${ROOT_DIR}/app/libs/sherpa-onnx-2.0.3.aar"
APK_PATH="${ROOT_DIR}/app/build/outputs/apk/release/app-release.apk"

if [[ ! -f "${AAR_PATH}" ]]; then
    echo "Библиотека sherpa-onnx не найдена. Загружаю её..."
    "${ROOT_DIR}/tools/fetch-sherpa-onnx.sh"
fi

if [[ ! -f "${AAR_PATH}" ]]; then
    echo "Ошибка: не удалось подготовить ${AAR_PATH}" >&2
    exit 1
fi

echo "Собираю release APK..."
"${ROOT_DIR}/gradlew" -p "${ROOT_DIR}" assembleRelease

if [[ ! -f "${APK_PATH}" ]]; then
    echo "Ошибка: Gradle завершился, но APK не найден: ${APK_PATH}" >&2
    exit 1
fi

if [[ -f "${ROOT_DIR}/key.properties" ]]; then
    echo "Готово: ${APK_PATH}"
    echo "Для подписи использованы настройки из key.properties."
else
    echo "Готово: ${APK_PATH}"
    echo "Внимание: key.properties не найден, APK собран без подписи."
fi
