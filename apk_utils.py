import subprocess
import os
import logging
from typing import List, Optional
import paths

logger = logging.getLogger(__name__)

def get_apk_binary_path() -> str:
    """Возвращает путь к бинарному файлу apk в зависимости от окружения."""
    # В текущей структуре bin/x86_64/host/bin/apk
    # paths.BASE_DIR должен указывать на корень проекта
    return os.path.join(str(paths.BASE_DIR), "bin", "x86_64", "host", "bin", "apk")

def run_apk_command(args: List[str]) -> subprocess.CompletedProcess:
    """Выполняет команду apk и возвращает результат."""
    apk_bin = get_apk_binary_path()
    if not os.path.exists(apk_bin):
        raise FileNotFoundError(f"APK binary not found at {apk_bin}")
    
    cmd = [apk_bin] + args
    logger.debug(f"Running command: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False # Мы сами обработаем ошибки на основе returncode
        )
        return result
    except Exception as e:
        logger.error(f"Failed to execute apk command: {e}")
        raise

def generate_apk_index(output_file: str, package_files: List[str], description: Optional[str] = None) -> bool:
    """
    Генерирует индекс packages.adb из списка APK-пакетов.
    """
    args = ["mkndx", "--output", output_file, "--allow-untrusted"]
    if description:
        args.extend(["--description", description])
    
    args.extend(package_files)
    
    result = run_apk_command(args)
    if result.returncode == 0:
        logger.info(f"Successfully generated APK index: {output_file}")
        return True
    else:
        logger.error(f"Failed to generate APK index. Code: {result.returncode}, Error: {result.stderr}")
        return False

def sign_apk_file(file_path: str, key_file: str) -> bool:
    """
    Подписывает APK-пакет или индекс с помощью adbsign.
    """
    # -S - использовать файл подписи
    args = ["adbsign", "--sign-key", key_file, file_path]
    
    result = run_apk_command(args)
    if result.returncode == 0:
        logger.info(f"Successfully signed file: {file_path}")
        return True
    else:
        logger.error(f"Failed to sign file. Code: {result.returncode}, Error: {result.stderr}")
        return False

def dump_adb_to_json(adb_file: str) -> Optional[str]:
    """
    Экспортирует бинарный ADB в строку JSON.
    """
    args = ["adbdump", "--format", "json", adb_file]
    
    result = run_apk_command(args)
    if result.returncode == 0:
        return result.stdout
    else:
        logger.error(f"Failed to dump ADB to JSON. Code: {result.returncode}, Error: {result.stderr}")
        return None
