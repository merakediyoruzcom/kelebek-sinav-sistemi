"""
Kelebek Sınav Dağıtım Sistemi - Tek Dosya (.EXE) ve ZIP Dağıtım Paketi Oluşturucu
"""
import os
import sys
import shutil
import subprocess
import zipfile

def package():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    desktop_dir = os.path.join(os.path.expanduser("~"), "Desktop")
    main_script = os.path.join(current_dir, "main.py")

    print("==================================================")
    print("1. Tek dosya (.exe) derleme baslatiliyor...")
    print("==================================================")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name", "KelebekSinavSistemi_Portable",
        "--collect-all", "customtkinter",
        "--collect-all", "reportlab",
        "--collect-all", "openpyxl",
        main_script
    ]

    res = subprocess.run(cmd, cwd=current_dir)
    if res.returncode != 0:
        print("HATA: PyInstaller derlemesi basarisiz oldu!")
        return False

    portable_exe = os.path.join(current_dir, "dist", "KelebekSinavSistemi_Portable.exe")
    if not os.path.exists(portable_exe):
        print("HATA: Portable exe bulunamadi:", portable_exe)
        return False

    print("OK: Tek dosya .exe basariyla uretildi.")

    print("\n==================================================")
    print("2. Dagitim paketi klasoru hazirlaniyor...")
    print("==================================================")

    package_folder = os.path.join(current_dir, "dist", "Kelebek_Sinav_Dagitim_Sistemi_Paketi")
    if os.path.exists(package_folder):
        shutil.rmtree(package_folder)
    os.makedirs(package_folder, exist_ok=True)

    # 1. EXE dosyasını kopyala
    dest_exe = os.path.join(package_folder, "KelebekSinavSistemi.exe")
    shutil.copy2(portable_exe, dest_exe)

    # 2. Örnek Excel Şablonunu kopyala
    sample_excel = os.path.join(current_dir, "eOkul_Ornek_Ogrenci_Listesi.xlsx")
    if os.path.exists(sample_excel):
        shutil.copy2(sample_excel, os.path.join(package_folder, "eOkul_Ornek_Ogrenci_Listesi.xlsx"))

    # 3. Resmi MEB Kelebek Sınav Sistemi Uygulama Rehberi PDF'ini kopyala
    rehber_pdf = os.path.join(current_dir, "Kelebek_Sinav_Sistemi_Uygulama_Rehberi.pdf")
    if os.path.exists(rehber_pdf):
        shutil.copy2(rehber_pdf, os.path.join(package_folder, "Kelebek_Sinav_Sistemi_Uygulama_Rehberi.pdf"))

    # 3. Kolay Kullanım Kılavuzu (Beni Oku) oluştur
    readme_path = os.path.join(package_folder, "KULLANIM_KILAVUZU.txt")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("""======================================================================
🦋 KELEBEK SINAV DAĞITIM SİSTEMİ - HIZLI KULLANIM KILAVUZU
======================================================================

Bu program, MEB liseleri ve okulları için sınav oturma düzeni hazırlamak,
kapı krokileri ve yoklama listeleri oluşturmak üzere geliştirilmiştir.
Kurulum gerektirmez. Flash belleğe atıp istediğiniz bilgisayarda çalıştırabilirsiniz.

----------------------------------------------------------------------
ADIM ADIM NASIL KULLANILIR?
----------------------------------------------------------------------

1. PROGRAMI AÇMA:
   - "KelebekSinavSistemi.exe" dosyasına çift tıklayarak programı açın.

2. ÖĞRENCİ LİSTESİ YÜKLEME:
   - "Öğrenci & Şube" sekmesine gelin.
   - e-Okul'dan aldığınız sınıf listesi Excel dosyasını "e-Okul Excel Yükle" 
     butonu ile seçin.
   - Program 9, 10, 11, 12. sınıfları ve şubeleri otomatik tanıyacaktır.
   - (İsterseniz "Örnek Şablon Oluştur" ile boş şablon alıp kendiniz de doldurabilirsiniz.)

3. SALON VE SINAV BİLGİLERİ AYARI:
   - "Salon & Sınav" sekmesinden okul adını, sınav tarihini ve ders adını yazın.
   - Sınav yapılacak salonları belirleyin (Örn: "Toplu Salon Oluştur" ile tek tıkla 
     yeterli sayıda salon açabilirsiniz).

4. KELEBEK DAĞITIMI BAŞLATMA:
   - "Kelebek Dağıtım" sekmesine geçin.
   - "Kelebek Dağıtımını Başlat" butonuna tıklayın.
   - Sistem çapraz ve yan yana kurallarını uygulayarak saniyeler içinde dağıtır.
   - İsterseniz krokiden öğrencilere tıklayarak manuel yer değişikliği yapabilirsiniz.

5. RESMİ ÇIKTILARI ALMA (PDF VE EXCEL):
   - "Resmi Raporlar" sekmesinden:
     * Salon Oturma Planı (Kapı Çıktısı PDF)
     * Gözetmen Yoklama ve İmza Tutanağı (PDF)
     * Genel Öğrenci Pano İlan Listesi (PDF)
     * Öğrenci Sınav Giriş Kartları (PDF)
     * Tüm Dağılım Excel Listesi (.xlsx)
   tek tıkla yazdırılabilir formatta bilgisayarınıza kaydedilir.

İyi çalışmalar ve başarılı sınavlar dileriz!
""")

    print("\n==================================================")
    print("3. Masaustune ZIP Arsivi ve EXE Kopyalaniyor...")
    print("==================================================")

    # Masaüstüne ZIP yap
    desktop_zip = os.path.join(desktop_dir, "Kelebek_Sinav_Dagitim_Sistemi.zip")
    with zipfile.ZipFile(desktop_zip, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(package_folder):
            for file in files:
                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, os.path.dirname(package_folder))
                zipf.write(abs_path, rel_path)

    # Masaüstüne tek başına çalışan .exe'yi de kısayol/taşınabilir olarak kopyala
    desktop_exe = os.path.join(desktop_dir, "KelebekSinavSistemi_Portable.exe")
    shutil.copy2(portable_exe, desktop_exe)

    print(f"OK: ZIP Arşivi Masaüstüne oluşturuldu -> {desktop_zip}")
    print(f"OK: Tek dosya EXE Masaüstüne kopyalandı -> {desktop_exe}")
    print("\nTAMAMLANDI!")
    return True

if __name__ == "__main__":
    package()
