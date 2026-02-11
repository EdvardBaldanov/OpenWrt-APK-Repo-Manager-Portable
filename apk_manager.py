import os
import subprocess
import glob
from pathlib import Path
import paths
import apk_utils
try:
    import crypto_utils
except ImportError:
    crypto_utils = None
from logger_utils import logger

def ensure_keys():
    """Генерирует Ed25519 PEM ключи, если они отсутствуют."""
    secret_key = paths.KEYS_DIR / "secret.pem"
    public_key = paths.KEYS_DIR / "public.pem"
    
    try:
        if not secret_key.exists():
            logger.info("🔑 Генерируем секретный ключ P-256 ECDSA (OpenSSL)...")
            # Генерируем параметры и ключ prime256v1
            subprocess.run(["openssl", "ecparam", "-name", "prime256v1", "-genkey", "-noout", "-out", str(secret_key)], check=True)
            
        if not public_key.exists():
            logger.info("🔑 Извлекаем публичный ключ P-256...")
            subprocess.run(["openssl", "ec", "-in", str(secret_key), "-pubout", "-out", str(public_key)], check=True)
    except Exception as e:
        logger.error(f"❌ Ошибка при генерации PEM ключей (P-256): {e}")

    # Generate usign keys using crypto_utils
    if crypto_utils and not paths.USIGN_SECRET_KEY.exists():
        try:
            logger.info("🔑 Генерируем ключи usign (crypto_utils)...")
            # crypto_utils.generate_keypair (basename, comment)
            # It adds .key and .pub automatically, but our paths include them.
            # So we pass the basename.
            basename = str(paths.KEYS_DIR / "repo_key")
            crypto_utils.generate_keypair(basename, "Alpine Repo Manager")
        except Exception as e:
            logger.error(f"❌ Ошибка при генерации ключей usign: {e}")

    return secret_key, public_key, paths.USIGN_SECRET_KEY, paths.USIGN_PUBLIC_KEY

def run_all():
    """Основной процесс сканирования и индексации репозитория Alpine."""
    logger.info("🚀 Запуск процесса обновления Alpine репозитория...")
    
    # 1. Проверка ключей
    try:
        secret_key, public_key, u_sec, u_pub = ensure_keys()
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
        # 4. Подпись индекса (Embedded APK v3)
        logger.info("✍️ Подписываем индекс (APK v3)...")
        if apk_utils.sign_apk_file(str(index_file), str(secret_key)):
            logger.info("✅ Индекс APK v3 подписан.")
        else:
            logger.warning("⚠️ Ошибка при подписи APK v3 (OpenSSL PEM).")

        # 5. Подпись индекса (USIGN/OPKG compatibility)
        if crypto_utils and u_sec.exists():
            logger.info("✍️ Создаем подпись usign (.sig)...")
            try:
                crypto_utils.sign_file(str(index_file), str(u_sec))
                logger.info("✅ Подпись usign создана.")
            except Exception as e:
                logger.error(f"❌ Ошибка при создании подписи usign: {e}")
        
        logger.info("✅ Репозиторий Alpine обновлен.")
    else:
        logger.error("❌ Не удалось создать индекс репозитория.")

if __name__ == "__main__":
    # Для ручного запуска
    paths.ensure_folders()
    run_all()
