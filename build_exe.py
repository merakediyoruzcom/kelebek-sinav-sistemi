"""
Kelebek Sınav Dağıtım Sistemi - PyInstaller ile .EXE Derleme Betiği
"""
import os
import subprocess
import sys

def build():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    main_script = os.path.join(current_dir, "main.py")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onedir",
        "--windowed",
        "--name", "KelebekSinavSistemi",
        "--collect-all", "customtkinter",
        "--collect-all", "reportlab",
        "--collect-all", "openpyxl",
        main_script
    ]

    print("PyInstaller derlemesi başlatılıyor...")
    print("Komut:", " ".join(cmd))
    res = subprocess.run(cmd, cwd=current_dir)
    if res.returncode == 0:
        print("\nDerleme BAŞARILI!")
        print("Çıktı klasörü:", os.path.join(current_dir, "dist", "KelebekSinavSistemi"))
    else:
        print("\nDerleme sırasında hata oluştu. Hata kodu:", res.returncode)

if __name__ == "__main__":
    build()
