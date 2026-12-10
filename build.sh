#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
AAR_PATH="${ROOT_DIR}/app/libs/sherpa-onnx-2.0.3.aar"
APK_DIR="${ROOT_DIR}/app/build/outputs/apk/release"
VERSION_NAME="$(sed -nE 's/^[[:space:]]*versionName[[:space:]]*=[[:space:]]*"([^"]+)"[[:space:]]*$/\1/p' "${ROOT_DIR}/app/build.gradle.kts" | head -n 1)"

if [[ -z "${VERSION_NAME}" ]]; then
    echo "Ошибка: не удалось определить versionName в app/build.gradle.kts" >&2
    exit 1
fi

APK_PATH="${APK_DIR}/app-release.apk"
VERSIONED_APK_PATH="${APK_DIR}/ivol-keyboard-${VERSION_NAME}.apk"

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

mv -- "${APK_PATH}" "${VERSIONED_APK_PATH}"

if [[ -f "${ROOT_DIR}/key.properties" ]]; then
    echo "Готово: ${VERSIONED_APK_PATH}"
    echo "Для подписи использованы настройки из key.properties."
else
    echo "Готово: ${VERSIONED_APK_PATH}"
    echo "Внимание: key.properties не найден, APK собран без подписи."
fi
