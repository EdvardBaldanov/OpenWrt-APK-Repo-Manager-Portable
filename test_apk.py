import subprocess
import os
import sys

def test_apk_call():
    # Путь к бинарнику в нашей структуре
    # В реальности мы будем определять его динамически через paths.py
    repo_root = os.path.dirname(os.path.abspath(__file__))
    apk_path = os.path.join(repo_root, "bin", "x86_64", "host", "bin", "apk")
    
    print(f"--- Тестирование вызова APK ---")
    print(f"Путь к apk: {apk_path}")
    
    if not os.path.exists(apk_path):
        print(f"ОШИБКА: Бинарный файл не найден по пути {apk_path}")
        return

    try:
        # Вызываем apk mkndx --help
        result = subprocess.run(
            [apk_path, "mkndx", "--help"],
            capture_output=True,
            text=True
        )
        
        print(f"\nКод возврата: {result.returncode}")
        print("\n--- STDOUT ---")
        print(result.stdout if result.stdout else "(пусто)")
        print("\n--- STDERR ---")
        print(result.stderr if result.stderr else "(пусто)")
        
        if result.returncode == 0 or "Usage: apk mkndx" in result.stdout:
            print("\n--- ТЕСТ ПРОЙДЕН (или частично пройден с кодом 1) ---")
        else:
            print("\n--- ТЕСТ ПРОВАЛЕН ---")
            
    except Exception as e:
        print(f"\nНепредвиденная ошибка: {e}")

if __name__ == "__main__":
    test_apk_call()
