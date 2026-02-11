import os
import subprocess
import glob
from pathlib import Path
import paths
import apk_utils
from logger_utils import logger

def ensure_keys():
    """Генерирует Ed25519 PEM ключи, если они отсутствуют."""
    secret_key = paths.KEYS_DIR / "secret.pem"
    public_key = paths.KEYS_DIR / "public.pem"
    
    try:
        if not secret_key.exists():
            logger.info("🔑 Генерируем секретный ключ Ed25519...")
            subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(secret_key)], check=True)
            
        if not public_key.exists():
            logger.info("🔑 Извлекаем публичный ключ...")
            subprocess.run(["openssl", "pkey", "-in", str(secret_key), "-pubout", "-out", str(public_key)], check=True)
    except Exception as e:
        logger.error(f"❌ Ошибка при генерации ключей OpenSSL: {e}")
        raise

    return secret_key, public_key

def run_all():
    """Основной процесс сканирования и индексации репозитория Alpine."""
    logger.info("🚀 Запуск процесса обновления Alpine репозитория...")
    
    # 1. Проверка ключей
    try:
        secret_key, public_key = ensure_keys()
    except Exception as e:
        logger.error(f"❌ Фатальная ошибка при работе с ключами: {e}")
        return

    # 2. Сканирование пакетов
    repo_dir = paths.REPO_STORAGE_DIR
    # Ищем все .apk файлы рекурсивно
    apk_files = glob.glob(str(repo_dir / "**" / "*.apk"), recursive=True)
    
    if not apk_files:
        logger.warning(f"⚠️ APK пакеты не найдены в {repo_dir}")
        return

    # Отфильтровываем пути, чтобы они были относительными или абсолютными корректно для mkndx
    # Обычно mkndx ожидает список путей к файлам.
    logger.info(f"📦 Найдено {len(apk_files)} пакетов.")

    # 3. Генерация индекса
    # В APK v3 индекс обычно называется APKINDEX.adb или Packages.adb
    # Мы будем использовать APKINDEX.adb как стандарт для Alpine
    index_name = "APKINDEX.adb"
    index_file = repo_dir / index_name
    
    success = apk_utils.generate_apk_index(str(index_file), apk_files, description="Alpine Repo Manager")
    
    if success and index_file.exists():
        # 4. Подпись индекса
        logger.info("✍️ Подписываем индекс...")
        if apk_utils.sign_apk_file(str(index_file), str(secret_key)):
            logger.info("✅ Репозиторий Alpine обновлен.")
        else:
            logger.error("❌ Ошибка при подписи индекса.")
    else:
        logger.error("❌ Не удалось создать индекс репозитория.")

if __name__ == "__main__":
    # Для ручного запуска
    paths.ensure_folders()
    run_all()
