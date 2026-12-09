"""
e-Okul Excel İçe Aktarma ve Şablon Üretim Modülü
"""
import re
from typing import List, Tuple, Dict, Any
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from core.models import Student

class ExcelHandler:
    @staticmethod
    def parse_excel(file_path: str) -> Tuple[List[Student], List[str]]:
        """
        e-Okul Excel dosyasını otomatik olarak ayrıştırır.
        Tüm çalışma sayfalarını (sayfa adı sınıf olabilir) ve sütun başlıklarını tarar.
        Dönüş: (Öğrenci Listesi, Uyarılar/Loglar)
        """
        students: List[Student] = []
        logs: List[str] = []

        wb = openpyxl.load_workbook(file_path, data_only=True)
        
        for sheet_name in wb.sheetnames:
            sheet = wb[sheet_name]
            if sheet.max_row < 2:
                continue

            # Sayfa adından sınıf çıkarmayı dene (örn: "9-A", "9/A", "10A", "11-B")
            sheet_grade, sheet_class = ExcelHandler._extract_class_info(sheet_name)

            # Başlık satırını bul (İlk 15 satırı tara)
            header_row_idx = None
            col_map = {} # 'number': col_idx, 'name': col_idx, 'classroom': col_idx, 'gender': col_idx

            for r in range(1, min(sheet.max_row + 1, 15)):
                row_vals = [str(sheet.cell(r, c).value or "").strip() for c in range(1, sheet.max_column + 1)]
                lower_vals = [v.lower() for v in row_vals]

                num_col = None
                name_col = None
                surname_col = None
                class_col = None
                gender_col = None

                for idx, text in enumerate(lower_vals, start=1):
                    # No
                    if any(k in text for k in ["okul no", "öğrenci no", "ogr no", "no"]) and num_col is None:
                        num_col = idx
                    # Ad / Soyad
                    elif "adı soyadı" in text or "ad soyad" in text:
                        name_col = idx
                    elif text in ["adı", "ad"] and name_col is None:
                        name_col = idx
                    elif text in ["soyadı", "soyad"]:
                        surname_col = idx
                    # Sınıf / Şube
                    elif any(k in text for k in ["sınıf/şube", "sınıfı", "şube", "sınıf"]):
                        class_col = idx
                    # Cinsiyet
                    elif "cinsiyet" in text:
                        gender_col = idx

                if num_col and (name_col or surname_col):
                    header_row_idx = r
                    col_map = {
                        "number": num_col,
                        "name": name_col,
                        "surname": surname_col,
                        "classroom": class_col,
                        "gender": gender_col
                    }
                    break

            if not header_row_idx:
                # Başlık bulunamadıysa en azından sheet_name sınıf ise düz liste olarak tahmin etmeyi dene
                continue

            # Verileri oku
            for r in range(header_row_idx + 1, sheet.max_row + 1):
                raw_num = sheet.cell(r, col_map["number"]).value
                if raw_num is None:
                    continue
                num_str = str(raw_num).strip()
                if not num_str or not any(ch.isdigit() for ch in num_str):
                    continue

                # İsim
                name_val = ""
                if col_map.get("name"):
                    name_val = str(sheet.cell(r, col_map["name"]).value or "").strip()
                if col_map.get("surname"):
                    sname = str(sheet.cell(r, col_map["surname"]).value or "").strip()
                    if sname:
                        name_val = f"{name_val} {sname}".strip()

                if not name_val:
                    continue

                # Sınıf
                class_val = ""
                if col_map.get("classroom"):
                    class_val = str(sheet.cell(r, col_map["classroom"]).value or "").strip()
                
                # Eğer hücrede sınıf yoksa sheet_name'den gelen sınıfı kullan
                if not class_val and sheet_class:
                    class_val = sheet_class

                if not class_val:
                    # Başka bir yerden sınıf bilgisi çekilemediyse varsayılan ata
                    class_val = "9-A"

                # Sınıf formatını normalize et (örn: 9/A -> 9-A)
                class_val = class_val.replace("/", "-").upper().strip()
                grade, norm_class = ExcelHandler._extract_class_info(class_val)
                if not norm_class:
                    norm_class = class_val
                if grade == 0:
                    grade = 9

                # Cinsiyet
                gender_val = ""
                if col_map.get("gender"):
                    raw_gen = str(sheet.cell(r, col_map["gender"]).value or "").strip().upper()
                    if raw_gen.startswith("K"):
                        gender_val = "K"
                    elif raw_gen.startswith("E"):
                        gender_val = "E"

                student = Student(
                    number=num_str,
                    name=name_val,
                    grade=grade,
                    classroom=norm_class,
                    gender=gender_val
                )
                students.append(student)

        if not students:
            logs.append("Uyarı: Belirtilen Excel dosyasından öğrenci verisi okunamadı. Başlıkları ve içeriği kontrol edin.")
        else:
            classes_count = len(set(s.classroom for s in students))
            logs.append(f"Başarılı: Toplam {len(students)} öğrenci ({classes_count} farklı şube) sisteme aktarıldı.")

        return students, logs

    @staticmethod
    def _extract_class_info(text: str) -> Tuple[int, str]:
        """Metinden sınıf seviyesi ve şube adını çıkarır (örn: '9-A', '10/B' -> (9, '9-A'))."""
        text = text.upper().replace("/", "-").strip()
        m = re.search(r'(\b[9]|10|11|12)\s*[-/]?\s*([A-Za-z])', text)
        if m:
            grade = int(m.group(1))
            branch = m.group(2)
            return grade, f"{grade}-{branch}"
        return 0, ""

    @staticmethod
    def create_sample_excel(file_path: str):
        """
        Kullanıcının hemen test edebilmesi veya doldurabilmesi için
        e-Okul standartlarında hazır örnek Excel şablonu oluşturur.
        9, 10, 11 ve 12. sınıflardan gerçekçi örnek öğrenciler içerir.
        """
        wb = openpyxl.Workbook()
        # Varsayılan sayfayı kaldır
        default_sheet = wb.active

        classes_data = [
            ("9-A", 9, [
                ("101", "Ahmet Yılmaz", "E"), ("102", "Zeynep Kaya", "K"), ("103", "Mehmet Demir", "E"),
                ("104", "Elif Şahin", "K"), ("105", "Can Çelik", "E"), ("106", "Ayşe Yıldız", "K"),
                ("107", "Burak Öztürk", "E"), ("108", "Fatma Aydın", "K"), ("109", "Emre Arslan", "E"),
                ("110", "Selin Doğan", "K"), ("111", "Mert Kılıç", "E"), ("112", "Büşra Çetin", "K"),
                ("113", "Onur Koç", "E"), ("114", "Gamze Kurt", "K"), ("115", "Oğuzhan Özdemir", "E"),
                ("116", "Melike Avcı", "K"), ("117", "Furkan Polat", "E"), ("118", "Ceren Aksoy", "K"),
                ("119", "Tolga Güneş", "E"), ("120", "İrem Korkmaz", "K")
            ]),
            ("10-A", 10, [
                ("201", "Deniz Karaca", "E"), ("202", "Sude Bulut", "K"), ("203", "Barış Taş", "E"),
                ("204", "Gizem Keskin", "K"), ("205", "Alperen Yavuz", "E"), ("206", "İpek Şen", "K"),
                ("207", "Kerem Duman", "E"), ("208", "Ece Aktaş", "K"), ("209", "Yusuf Güler", "E"),
                ("210", "Duru Erdoğan", "K"), ("211", "Serhat Çakır", "E"), ("212", "Beyza Kaplan", "K"),
                ("213", "Kaan Çiftçi", "E"), ("214", "Eylül Tekin", "K"), ("215", "Batuhan Sarı", "E"),
                ("216", "Tuana Uçar", "K"), ("217", "Görkem Yıldırım", "E"), ("218", "Damla Kara", "K"),
                ("219", "Yiğit Dinç", "E"), ("220", "Nazlı Aslan", "K")
            ]),
            ("11-A", 11, [
                ("301", "Murat Bozkurt", "E"), ("302", "Aslıhan Yalçın", "K"), ("303", "Sinan Akçay", "E"),
                ("304", "Rüya Erdem", "K"), ("305", "Berkay Toprak", "E"), ("306", "Defne Akın", "K"),
                ("307", "Cem Ergin", "E"), ("308", "Hülya Durmaz", "K"), ("309", "Tuna Başar", "E"),
                ("310", "Zehra Bilgin", "K"), ("311", "Umut Turan", "E"), ("312", "Aleyna Tunç", "K"),
                ("313", "Okan Güven", "E"), ("314", "Duygu Güler", "K"), ("315", "Eren Vural", "E"),
                ("316", "Pınar Bayrak", "K"), ("317", "Samet Önal", "E"), ("318", "Bahar Şimşek", "K"),
                ("319", "Cihan Coşkun", "E"), ("320", "Semanur Yaman", "K")
            ]),
            ("12-A", 12, [
                ("401", "Volkan Gündüz", "E"), ("402", "Esra Çakmak", "K"), ("403", "Tuğrul Sever", "E"),
                ("404", "Sevgi Altun", "K"), ("405", "Harun Gün", "E"), ("406", "Gülce Eren", "K"),
                ("407", "Tayfun Çetin", "E"), ("408", "Bilgehan Soylu", "K"), ("409", "Gökhan Tan", "E"),
                ("410", "Merve Kural", "K"), ("411", "Doğukan Sönmez", "E"), ("412", "Şeyma Ersöz", "K"),
                ("413", "Erdem Dağ", "E"), ("414", "Rabia Taşçı", "K"), ("415", "Kadir Can", "E"),
                ("416", "Hazal Sancar", "K"), ("417", "Tamer Yurt", "E"), ("418", "Tuğba Özkan", "K"),
                ("419", "Hakan Meriç", "E"), ("420", "Kardelen Baş", "K")
            ])
        ]

        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        border = Border(
            left=Side(style='thin', color='D9D9D9'),
            right=Side(style='thin', color='D9D9D9'),
            top=Side(style='thin', color='D9D9D9'),
            bottom=Side(style='thin', color='D9D9D9')
        )

        for c_idx, (c_name, c_grade, students_list) in enumerate(classes_data):
            ws = wb.create_sheet(title=c_name)
            headers = ["Okul No", "Adı Soyadı", "Sınıf/Şube", "Cinsiyeti"]
            ws.append(headers)

            for col in range(1, 5):
                cell = ws.cell(1, col)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center", vertical="center")

            for s_no, s_name, s_gen in students_list:
                ws.append([s_no, s_name, c_name, s_gen])

            # Kenarlık ve hizalama
            for row in ws.iter_rows(min_row=2, max_row=len(students_list)+1, min_col=1, max_col=4):
                for c in row:
                    c.border = border
                    c.alignment = Alignment(vertical="center")

            # Kolon genişlikleri
            ws.column_dimensions['A'].width = 14
            ws.column_dimensions['B'].width = 28
            ws.column_dimensions['C'].width = 16
            ws.column_dimensions['D'].width = 14

        if default_sheet in wb.worksheets:
            wb.remove(default_sheet)

        wb.save(file_path)

    @staticmethod
    def export_distribution_to_excel(file_path: str, rooms: list, exam_session: Any):
        """Kelebek dağıtım sonuçlarını Excel olarak kaydeder."""
        wb = openpyxl.Workbook()
        ws_all = wb.active
        ws_all.title = "Tüm Öğrenci Dağılımı"

        # Başlık
        ws_all.merge_cells("A1:G1")
        title_cell = ws_all["A1"]
        title_cell.value = f"{exam_session.school_name} - {exam_session.title}"
        title_cell.font = Font(name="Calibri", size=14, bold=True, color="1F4E79")
        title_cell.alignment = Alignment(horizontal="center", vertical="center")

        ws_all.merge_cells("A2:G2")
        info_cell = ws_all["A2"]
        info_cell.value = f"Tarih: {exam_session.date} | Saat: {exam_session.time} | Ders: {exam_session.courses}"
        info_cell.font = Font(name="Calibri", size=10, italic=True)
        info_cell.alignment = Alignment(horizontal="center", vertical="center")

        headers = ["Sıra No", "Öğrenci No", "Adı Soyadı", "Kendi Sınıfı", "Sınav Salonu", "Sıra No", "Koltuk"]
        ws_all.append([])
        ws_all.append(headers)

        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="203764", end_color="203764", fill_type="solid")
        for col in range(1, 8):
            cell = ws_all.cell(4, col)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")

        border = Border(
            left=Side(style='thin', color='D9D9D9'),
            right=Side(style='thin', color='D9D9D9'),
            top=Side(style='thin', color='D9D9D9'),
            bottom=Side(style='thin', color='D9D9D9')
        )

        row_idx = 5
        seq = 1

        # Tüm öğrencileri topla ve sınıf/numara sırasına göre diz
        all_assigned = []
        for room in rooms:
            for seat in room.seats:
                if seat.student:
                    all_assigned.append({
                        "room_name": room.name,
                        "desk_no": seat.desk_no,
                        "position": seat.position,
                        "student": seat.student
                    })

        all_assigned.sort(key=lambda x: (x["student"].grade, x["student"].classroom, int(x["student"].number) if x["student"].number.isdigit() else 0))

        for item in all_assigned:
            stu = item["student"]
            ws_all.append([
                seq,
                stu.number,
                stu.name,
                stu.classroom,
                item["room_name"],
                item["desk_no"],
                item["position"]
            ])
            for col in range(1, 8):
                c = ws_all.cell(row_idx, col)
                c.border = border
                if col in [1, 2, 4, 6, 7]:
                    c.alignment = Alignment(horizontal="center")
            row_idx += 1
            seq += 1

        ws_all.column_dimensions['A'].width = 10
        ws_all.column_dimensions['B'].width = 14
        ws_all.column_dimensions['C'].width = 28
        ws_all.column_dimensions['D'].width = 16
        ws_all.column_dimensions['E'].width = 24
        ws_all.column_dimensions['F'].width = 12
        ws_all.column_dimensions['G'].width = 12

        # Salon bazında ayrı sayfalar
        for room in rooms:
            ws_room = wb.create_sheet(title=room.name[:30])
            ws_room.append([f"{room.name} - Yoklama ve Yerleşim Listesi"])
            ws_room.append([f"Kapasite: {room.capacity} | Oturan: {sum(1 for s in room.seats if s.student)}"])
            ws_room.append([])
            ws_room.append(["Sıra No", "Koltuk", "Öğr. No", "Adı Soyadı", "Sınıfı", "İmza"])
            for col in range(1, 7):
                c = ws_room.cell(4, col)
                c.font = header_font
                c.fill = header_fill
                c.alignment = Alignment(horizontal="center")

            r_idx = 5
            for seat in room.seats:
                if seat.student:
                    ws_room.append([
                        seat.desk_no,
                        seat.position,
                        seat.student.number,
                        seat.student.name,
                        seat.student.classroom,
                        "" # İmza alanı
                    ])
                else:
                    ws_room.append([seat.desk_no, seat.position, "-", "BOŞ", "-", ""])

                for col in range(1, 7):
                    ws_room.cell(r_idx, col).border = border
                r_idx += 1

            ws_room.column_dimensions['A'].width = 10
            ws_room.column_dimensions['B'].width = 12
            ws_room.column_dimensions['C'].width = 14
            ws_room.column_dimensions['D'].width = 26
            ws_room.column_dimensions['E'].width = 14
            ws_room.column_dimensions['F'].width = 18

        wb.save(file_path)
