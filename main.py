"""
Kelebek Sınav Dağıtım Sistemi - Başlatıcı (Entry Point)
"""
import sys
import os

# Proje dizinini python yoluna ekle
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from ui.app import KelebekApp
from core.excel_handler import ExcelHandler

def main():
    # Eğer henüz örnek excel yoksa oluştur
    sample_file = os.path.join(current_dir, "eOkul_Ornek_Ogrenci_Listesi.xlsx")
    if not os.path.exists(sample_file):
        try:
            ExcelHandler.create_sample_excel(sample_file)
        except Exception:
            pass

    app = KelebekApp()

    # Kullanıcı ilk açtığında kolaylık olsun diye örnek öğrencileri otomatik yükle
    if os.path.exists(sample_file):
        try:
            sample_students, _ = ExcelHandler.parse_excel(sample_file)
            if sample_students:
                app.set_students(sample_students)
                app.view_students.refresh_table()
                app.view_rooms._update_capacity()
        except Exception:
            pass

    app.mainloop()

if __name__ == "__main__":
    main()
