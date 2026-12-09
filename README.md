# 🦋 Kelebek Sınav Dağıtım Sistemi

MEB (Millî Eğitim Bakanlığı) liseleri ve ortaokulları için özel olarak geliştirilmiş, **e-Okul uyumlu**, **modern arayüzlü** ve **tam özellikli masaüstü Kelebek Sınav Dağıtım Programı**.

---

## 🌟 Öne Çıkan Özellikler

1. **📥 e-Okul Excel Listelerini Otomatik Tanıma**:
   - e-Okul'dan indirilen sınıf listelerini (9-A, 10-B vb.) tek tıkla içeri aktarır.
   - Kolon başlıklarını otomatik tespit eder.
   - Hazır test için tek tıkla **örnek Excel şablonu** üretir.

2. **🔀 Gelişmiş Kelebek Dağıtım Algoritması**:
   - **Yan Yana Kuralı**: Aynı sınıftan/şubeden veya aynı sınıf seviyesinden (örn: iki 9. sınıf) iki öğrenci asla yan yana oturmaz.
   - **Çapraz Kural**: 9-11 ve 10-12 seviyeleri veya dengeli seviye çaprazlamasıyla ön-arka ve yan yana kopya çekme riskini sıfırlar.
   - **Homojen Dağılım**: Sınıflar tüm sınav salonlarına eşit ve dengeli dağıtılır.

3. **🖱️ Canlı Görsel Oturma Planı ve Manuel Yer Değiştirme (Tıkla-Değiştir)**:
   - Sınıfın tahtasını ve sıralarını birebir yansıtan renkli görsel kroki.
   - İstediğiniz öğrenciye tıklayıp başka bir koltuğa tıklayarak **anında yer değiştirme**.
   - Canlı çakışma ve kural denetimi (sıfır hata bildirimi).

4. **📄 Resmi MEB Formatında PDF ve Excel Çıktıları**:
   - 🚪 **Salon Oturma Planı (Kapı Krokisi)**: Kapıya asılacak oturma krokisi, arızalı sıralar ve sıra listesi.
   - ✍️ **Gözetmen Yoklama ve İmza Tutanağı**: Öğrenci imza alanları, kitapçık türü ve sınav kapanış tutanağı.
   - 📋 **Genel Öğrenci Pano İlan Listesi**: KVKK uyumlu, panoya asılacak numara ve sınıf sıralı sınav yerleri.
   - 🎫 **Öğrenci Sınav Giriş Kartları**: Sayfa başına 8 adet kesilebilir öğrenci sınav giriş kartı.
   - ⚠️ **Sınav Olay Tutanağı**: Sınav sırasında yaşanabilecek olaylar için resmi tutanak şablonu.
   - ✅ **Sınav Kontrol Listesi**: Sınav öncesi ve sonrası gözetmen/idare kontrol listesi.
   - 📊 **Excel Raporu**: Hem genel dağılım hem de her salonun ayrı sekmelerde yer aldığı Excel tablosu.

5. **💾 Proje Kaydetme & Geri Yükleme**:
   - Dağıtımı `.kelebek` / `.json` olarak kaydedip daha sonra kaldığınız yerden devam edebilme.

---

## 🛠️ Kurulum

Python 3.10+ yüklü bir sistemde bağımlılıkları kurun:

```powershell
git clone https://github.com/merakediyoruzcom/kelebek-sinav-sistemi.git
cd kelebek-sinav-sistemi
pip install -r requirements.txt
```

---

## 🚀 Hızlı Başlangıç

### 1. Çift Tıklayarak Çalıştırma
Proje klasöründeki **`baslat.bat`** dosyasına çift tıklayarak uygulamayı hemen başlatabilirsiniz.

### 2. Komut Satırından Çalıştırma
```powershell
py main.py
```

### 3. Bağımsız Masaüstü `.EXE` ve Taşınabilir Paket Oluşturma
PyInstaller kuruluysa (`pip install pyinstaller`):
```powershell
# Klasör tabanlı .exe
py build_exe.py

# Tek dosya taşınabilir .exe ve ZIP dağıtım paketi
py package_dist.py
```
Oluşan program `dist\KelebekSinavSistemi\KelebekSinavSistemi.exe` konumunda yer alır.

### 4. Otomatik Testler
```powershell
py test_system.py
```

---

## 📁 Proje Dosya Yapısı

```
kelebek-sinav-sistemi/
├── core/
│   ├── models.py            # Öğrenci, Salon, Sıra, Koltuk ve Sınav Oturumu modelleri
│   ├── excel_handler.py     # e-Okul Excel okuyucu, şablon üretici ve Excel çıktı motoru
│   ├── distributor.py       # Kelebek kısıt optimizasyonu ve çapraz kural dağıtım motoru
│   └── pdf_generator.py     # ReportLab ile Türkçe karakter destekli resmi PDF üreteci
├── ui/
│   ├── app.py               # CustomTkinter modern ana pencere ve menü gezintisi
│   ├── students_view.py     # Öğrenci & Şube yönetimi, arama filtresi, istatistikler
│   ├── rooms_view.py        # Salon kapasiteleri, sıra tipleri ve sınav bilgileri ayarları
│   ├── distribution_view.py # Canlı kroki, dağıtım motoru, kural denetimi, tıkla-değiştir
│   └── reports_view.py      # PDF ve Excel çıktı alma merkezi
├── main.py                  # Uygulama giriş noktası
├── baslat.bat               # Çift tıklamalı Windows başlatıcı
├── requirements.txt         # Python bağımlılıkları
├── test_system.py           # Otomatik sistem ve raporlama testleri
├── build_exe.py             # Windows .exe derleme aracı
├── package_dist.py          # Tek dosya taşınabilir .exe ve ZIP paketleyici
└── README.md
```
