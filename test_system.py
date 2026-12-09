"""
Kelebek Sınav Dağıtım Sistemi - Kapsamlı Test Betiği
Veri modelleri, Excel ayrıştırma, Kelebek algoritması ve PDF üreteci testi
"""
import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from core.models import Student, Room, ExamSession
from core.excel_handler import ExcelHandler
from core.distributor import KelebekDistributor
from core.pdf_generator import PDFGenerator

def run_tests():
    print("--- 1. Örnek Excel Dosyası Oluşturma Testi ---")
    excel_path = os.path.join(current_dir, "test_ornek_liste.xlsx")
    ExcelHandler.create_sample_excel(excel_path)
    assert os.path.exists(excel_path), "Excel dosyası oluşturulamadı!"
    print(f"OK: Excel dosyası oluşturuldu ({os.path.getsize(excel_path)} bayt)")

    print("\n--- 2. e-Okul Excel Ayrıştırma Testi ---")
    students, logs = ExcelHandler.parse_excel(excel_path)
    print(f"Ayrıştırılan öğrenci sayısı: {len(students)}")
    for l in logs:
        print("Log:", l)
    assert len(students) == 80, f"Beklenen 80 öğrenci, bulunan: {len(students)}"
    print("OK: Öğrenciler başarıyla ayrıştırıldı.")

    print("\n--- 3. Salon Tanımlama ve Kapasite Testi ---")
    rooms = []
    for i in range(1, 4): # 3 salon x 30 = 90 kişilik kapasite (80 öğrenci için yeterli)
        r = Room(
            id=f"Salon_{i}",
            name=f"Salon {i} (Derslik {i})",
            column_groups=3,
            desks_per_column=5,
            desk_type="2'li Sıra"
        )
        r.generate_seats()
        rooms.append(r)
    total_capacity = sum(r.capacity for r in rooms)
    print(f"Toplam Salon: {len(rooms)}, Toplam Kapasite: {total_capacity}")
    assert total_capacity == 90, f"Beklenen kapasite 90, bulunan: {total_capacity}"
    print("OK: Salonlar oluşturuldu.")

    print("\n--- 4. Kelebek Dağıtım Algoritması Testi ---")
    distributor = KelebekDistributor(students, rooms, seed=12345)
    success, d_logs, conflicts = distributor.distribute()
    for l in d_logs:
        print("Dağıtım Log:", l)
    assert success, "Dağıtım başarısız oldu!"
    print(f"Çakışma sayısı: {len(conflicts)}")
    if conflicts:
        for c in conflicts[:5]:
            print("  Çakışma:", c["desc"])
    print("OK: Kelebek dağıtımı başarılı.")

    print("\n--- 5. PDF Raporları Üretim Testi ---")
    session = ExamSession(
        title="2026-2027 1. Dönem 1. Ortak Sınavları",
        school_name="Çatalca Anadolu Lisesi",
        date="12.11.2026",
        time="09:40",
        courses="Türk Dili ve Edebiyatı"
    )

    p1 = os.path.join(current_dir, "test_kapi_plani.pdf")
    PDFGenerator.generate_room_door_plans(p1, rooms, session)
    assert os.path.exists(p1) and os.path.getsize(p1) > 1000, "Kapı planı PDF üretilemedi!"
    print(f"OK: Kapı Planı PDF oluşturuldu ({os.path.getsize(p1)} bayt)")

    p2 = os.path.join(current_dir, "test_yoklama_listesi.pdf")
    PDFGenerator.generate_attendance_sheets(p2, rooms, session)
    assert os.path.exists(p2) and os.path.getsize(p2) > 1000, "Yoklama listesi PDF üretilemedi!"
    print(f"OK: Yoklama Listesi PDF oluşturuldu ({os.path.getsize(p2)} bayt)")

    p3 = os.path.join(current_dir, "test_pano_ilani.pdf")
    PDFGenerator.generate_student_notice_board(p3, rooms, session)
    assert os.path.exists(p3) and os.path.getsize(p3) > 1000, "Pano ilanı PDF üretilemedi!"
    print(f"OK: Pano İlanı PDF oluşturuldu ({os.path.getsize(p3)} bayt)")

    p4 = os.path.join(current_dir, "test_giris_kartlari.pdf")
    PDFGenerator.generate_student_entry_cards(p4, rooms, session)
    assert os.path.exists(p4) and os.path.getsize(p4) > 1000, "Giriş kartları PDF üretilemedi!"
    print(f"OK: Giriş Kartları PDF oluşturuldu ({os.path.getsize(p4)} bayt)")

    p5 = os.path.join(current_dir, "test_dagitim_sonuclari.xlsx")
    ExcelHandler.export_distribution_to_excel(p5, rooms, session)
    assert os.path.exists(p5) and os.path.getsize(p5) > 1000, "Excel dağıtım çıktısı üretilemedi!"
    print(f"OK: Excel Dağıtım Sonuçları oluşturuldu ({os.path.getsize(p5)} bayt)")

    p6 = os.path.join(current_dir, "test_olay_tutanagi.pdf")
    PDFGenerator.generate_incident_report(p6, session)
    assert os.path.exists(p6) and os.path.getsize(p6) > 1000, "Olay tutanağı PDF üretilemedi!"
    print(f"OK: Olay Tutanağı PDF oluşturuldu ({os.path.getsize(p6)} bayt)")

    p7 = os.path.join(current_dir, "test_kontrol_listesi.pdf")
    PDFGenerator.generate_checklist(p7, session)
    assert os.path.exists(p7) and os.path.getsize(p7) > 1000, "Kontrol listesi PDF üretilemedi!"
    print(f"OK: Sınav Kontrol Listesi PDF oluşturuldu ({os.path.getsize(p7)} bayt)")

    print("\n==========================================")
    print("SUCCESS: TUM TESTLER BASARIYLA TAMAMLANDI!")
    print("==========================================")

if __name__ == "__main__":
    run_tests()
