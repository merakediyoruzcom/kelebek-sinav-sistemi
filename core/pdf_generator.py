"""
Kelebek Sınav Dağıtım Sistemi - PDF Rapor Üreteci
MEB 2026 Kelebek Sınav Uygulama Rehberi Standartlarında:
1. Salon Oturma Planı (Kapı Krokisi) (Sürüm No'lu)
2. Salon Yoklama ve İmza Tutanağı (Gözetmen İmzalı)
3. Genel Öğrenci Pano İlan Listesi (KVKK Uyumlu)
4. Öğrenci Sınav Giriş Kartları
5. Sınav Değişiklik ve Olay Tutanağı Formu (Rehber Madde 6 & 10)
6. Sınav Günü Kontrol Listesi Formu (Rehber Bölüm 8)
"""
import os
from typing import List
from collections import defaultdict
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm

from core.models import Room, ExamSession, Student

class PDFGenerator:
    _fonts_registered = False

    @classmethod
    def _register_fonts(cls):
        if cls._fonts_registered:
            return
        
        font_regular = "C:/Windows/Fonts/arial.ttf"
        font_bold = "C:/Windows/Fonts/arialbd.ttf"
        
        if os.path.exists(font_regular):
            pdfmetrics.registerFont(TTFont("TurkishFont", font_regular))
        if os.path.exists(font_bold):
            pdfmetrics.registerFont(TTFont("TurkishFont-Bold", font_bold))
            
        cls._fonts_registered = True

    @classmethod
    def generate_room_door_plans(cls, output_path: str, rooms: List[Room], session: ExamSession):
        """
        1. SALON OTURMA PLANI (KAPI ÇIKTISI)
        Rehber Adım 7 & 9: Sürüm numaralı ve krokili resmi kapı planı.
        """
        cls._register_fonts()
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            leftMargin=1.5 * cm,
            rightMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm
        )

        normal_font = "TurkishFont"
        bold_font = "TurkishFont-Bold"
        story = []

        for r_idx, room in enumerate(rooms):
            if r_idx > 0:
                story.append(PageBreak())

            # Başlık Tablosu (Sürüm No'lu)
            header_data = [
                [f"T.C. MİLLÎ EĞİTİM BAKANLIĞI"],
                [f"{session.school_name.upper()}"],
                [f"{session.title.upper()}"],
                [f"SALON OTURMA PLANI (KAPI KROKİSİ) - {room.name.upper()}"]
            ]
            t_header = Table(header_data, colWidths=[18 * cm])
            t_header.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), bold_font),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, 1), 12),
                ('FONTSIZE', (0, 2), (-1, 2), 10),
                ('FONTSIZE', (0, 3), (-1, 3), 11),
                ('TEXTCOLOR', (0, 3), (-1, 3), colors.HexColor("#1F4E79")),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
            ]))
            story.append(t_header)
            story.append(Spacer(1, 0.3 * cm))

            # Bilgi Şeridi (Sürüm No ve Kapasite ile)
            active_stu_count = sum(1 for s in room.seats if s.student)
            info_data = [
                [
                    f"Tarih: {session.date}",
                    f"Saat: {session.time}",
                    f"Ders: {session.courses[:25]}",
                    f"Kapasite: {room.capacity} ({active_stu_count} Dolu) | Sürüm: {session.version}"
                ]
            ]
            t_info = Table(info_data, colWidths=[4.2 * cm, 4.2 * cm, 4.8 * cm, 4.8 * cm])
            t_info.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), normal_font),
                ('FONTSIZE', (0, 0), (-1, -1), 8.5),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F2F4F7")),
                ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
                ('PADDING', (0, 0), (-1, -1), 4),
            ]))
            story.append(t_info)
            story.append(Spacer(1, 0.3 * cm))

            # Tahta / Kürsü Temsili
            board_table = Table([["[ YAZI TAHTASI / ÖĞRETMEN KÜRSÜSÜ ]"]], colWidths=[18 * cm])
            board_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), bold_font),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor("#555555")),
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#EAECEE")),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#999999")),
                ('PADDING', (0, 0), (-1, -1), 3),
            ]))
            story.append(board_table)
            story.append(Spacer(1, 0.4 * cm))

            # Sıralar Tablosu
            desks = defaultdict(dict)
            for seat in room.seats:
                desks[seat.desk_no][seat.position] = seat

            table_rows = [["Sıra", "Sol Koltuk (Öğrenci)", "Sağ Koltuk (Öğrenci)"]]
            for d_no in sorted(desks.keys()):
                d_seats = desks[d_no]
                left_seat = d_seats.get("Sol", None)
                right_seat = d_seats.get("Sağ", None)
                single_seat = d_seats.get("Tekli", None)

                def get_seat_text(st):
                    if not st:
                        return "-"
                    if st.is_disabled:
                        return "[ ARIZALI / BOŞ SIRA ]"
                    if st.student:
                        prefix = "★ " if st.is_locked else ""
                        return f"{prefix}{st.student.number} - {st.student.name} ({st.student.classroom})"
                    return "[ BOŞ ]"

                if single_seat:
                    s_txt = get_seat_text(single_seat)
                    table_rows.append([f"Sıra {d_no}", s_txt, "-"])
                else:
                    l_txt = get_seat_text(left_seat)
                    r_txt = get_seat_text(right_seat)
                    table_rows.append([f"Sıra {d_no}", l_txt, r_txt])

            col_widths = [2.5 * cm, 7.75 * cm, 7.75 * cm]
            t_plan = Table(table_rows, colWidths=col_widths, repeatRows=1)
            t_plan.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, 0), bold_font),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#203764")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                ('FONTNAME', (0, 1), (-1, -1), normal_font),
                ('FONTSIZE', (0, 1), (-1, -1), 8.5),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (1, 1), (-1, -1), 'LEFT'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D0D3D4")),
                ('PADDING', (0, 0), (-1, -1), 3.5),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9F9F9")]),
            ]))
            story.append(t_plan)
            story.append(Spacer(1, 0.4 * cm))

            # Alt Not (Rehber Adım 8 & 9)
            footer_data = [[
                f"* Öğrenciler belirtilen sıra ve koltukta sınava girmek zorundadır. Yer değişikliği yetkili izni olmadan yapılamaz.\n"
                f"* Plan Sürümü: {session.version} | {session.note}"
            ]]
            t_footer = Table(footer_data, colWidths=[18 * cm])
            t_footer.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), normal_font),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor("#666666")),
            ]))
            story.append(t_footer)

        doc.build(story)

    @classmethod
    def generate_attendance_sheets(cls, output_path: str, rooms: List[Room], session: ExamSession):
        """
        2. SALON YOKLAMA VE İMZA TUTANAĞI
        Gözetmen öğretmenin sınav esnasında kullanacağı imza tutanağı.
        """
        cls._register_fonts()
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            leftMargin=1.5 * cm,
            rightMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm
        )

        bold_font = "TurkishFont-Bold"
        normal_font = "TurkishFont"
        story = []

        for r_idx, room in enumerate(rooms):
            if r_idx > 0:
                story.append(PageBreak())

            header_data = [
                [f"T.C. MİLLÎ EĞİTİM BAKANLIĞI"],
                [f"{session.school_name.upper()}"],
                [f"{session.title.upper()}"],
                [f"SALON SINAV YOKLAMA VE İMZA TUTANAĞI - {room.name.upper()}"]
            ]
            t_header = Table(header_data, colWidths=[18 * cm])
            t_header.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), bold_font),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, 1), 11),
                ('FONTSIZE', (0, 2), (-1, 2), 10),
                ('FONTSIZE', (0, 3), (-1, 3), 11),
                ('TEXTCOLOR', (0, 3), (-1, 3), colors.HexColor("#1F4E79")),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
            ]))
            story.append(t_header)
            story.append(Spacer(1, 0.3 * cm))

            active_stus = sum(1 for s in room.seats if s.student)
            info_data = [
                [
                    f"Tarih: {session.date}",
                    f"Saat: {session.time}",
                    f"Ders: {session.courses[:25]}",
                    f"Kayıtlı: {active_stus} | Sürüm: {session.version}"
                ]
            ]
            t_info = Table(info_data, colWidths=[4.2 * cm, 4.2 * cm, 4.8 * cm, 4.8 * cm])
            t_info.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), normal_font),
                ('FONTSIZE', (0, 0), (-1, -1), 8.5),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F2F4F7")),
                ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
                ('PADDING', (0, 0), (-1, -1), 3),
            ]))
            story.append(t_info)
            story.append(Spacer(1, 0.4 * cm))

            table_rows = [["Sıra", "Koltuk", "Öğrenci No", "Adı Soyadı", "Sınıfı", "Kitapçık", "Öğrenci İmzası"]]
            
            for seat in room.seats:
                if seat.is_disabled:
                    table_rows.append([str(seat.desk_no), seat.position, "-", "[ ARIZALI SIRA ]", "-", "-", "-"])
                elif seat.student:
                    table_rows.append([
                        str(seat.desk_no),
                        seat.position,
                        seat.student.number,
                        seat.student.name,
                        seat.student.classroom,
                        "",
                        ""
                    ])
                else:
                    table_rows.append([
                        str(seat.desk_no),
                        seat.position,
                        "-",
                        "BOŞ KOLTUK",
                        "-",
                        "-",
                        "-"
                    ])

            col_widths = [1.5 * cm, 1.8 * cm, 2.5 * cm, 5.5 * cm, 2.2 * cm, 2.0 * cm, 2.5 * cm]
            t_att = Table(table_rows, colWidths=col_widths, repeatRows=1)
            t_att.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, 0), bold_font),
                ('FONTSIZE', (0, 0), (-1, 0), 8.5),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#203764")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                ('FONTNAME', (0, 1), (-1, -1), normal_font),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('ALIGN', (0, 1), (2, -1), 'CENTER'),
                ('ALIGN', (3, 1), (3, -1), 'LEFT'),
                ('ALIGN', (4, 1), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
                ('PADDING', (0, 0), (-1, -1), 2.8),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#FAFAFA")]),
            ]))
            story.append(t_att)
            story.append(Spacer(1, 0.5 * cm))

            # Tutanak Alanı (Rehber Madde 6 & 11)
            tutanak_data = [
                [
                    "Gözetmen Öğretmen Bilgileri:\n\n"
                    "1. Gözetmen Adı Soyadı: ______________________ İmza: _______\n"
                    "2. Gözetmen Adı Soyadı: ______________________ İmza: _______",
                    "Sınav İstatistik ve Kapanış Tutanağı:\n"
                    f"Salona Kayıtlı Öğrenci: {active_stus}\n"
                    "Sınava Giren Öğrenci: ______\n"
                    "Sınava Girmeyen Öğrenci: ______\n"
                    "Kullanılmayan/Boş Evrak Sayısı: ______"
                ]
            ]
            t_tut = Table(tutanak_data, colWidths=[9 * cm, 9 * cm])
            t_tut.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), normal_font),
                ('FONTSIZE', (0, 0), (-1, -1), 8.5),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#999999")),
                ('PADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(KeepTogether(t_tut))

        doc.build(story)

    @classmethod
    def generate_student_notice_board(cls, output_path: str, rooms: List[Room], session: ExamSession):
        """
        3. GENEL ÖĞRENCİ PANO İLAN LİSTESİ (PANO ÇIKTISI)
        Rehber Madde 2.1: KVKK uyumlu, gereksiz kişisel veriden arındırılmış asgari bilgi.
        """
        cls._register_fonts()
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            leftMargin=1.5 * cm,
            rightMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm
        )

        bold_font = "TurkishFont-Bold"
        normal_font = "TurkishFont"
        story = []

        all_assigned = []
        for room in rooms:
            for seat in room.seats:
                if seat.student:
                    all_assigned.append({
                        "student": seat.student,
                        "room_name": room.name,
                        "desk_no": seat.desk_no,
                        "position": seat.position
                    })

        all_assigned.sort(key=lambda x: (
            x["student"].grade,
            x["student"].classroom,
            int(x["student"].number) if x["student"].number.isdigit() else 0
        ))

        header_data = [
            [f"T.C. MİLLÎ EĞİTİM BAKANLIĞI"],
            [f"{session.school_name.upper()}"],
            [f"{session.title.upper()}"],
            [f"GENEL ÖĞRENCİ SINAV SALONU VE SIRA YERLEŞİM LİSTESİ (PANO İLANI)"]
        ]
        t_header = Table(header_data, colWidths=[18 * cm])
        t_header.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), bold_font),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, 1), 11),
            ('FONTSIZE', (0, 2), (-1, 2), 10),
            ('FONTSIZE', (0, 3), (-1, 3), 11),
            ('TEXTCOLOR', (0, 3), (-1, 3), colors.HexColor("#1F4E79")),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        story.append(t_header)
        story.append(Spacer(1, 0.4 * cm))

        info_data = [[
            f"Tarih: {session.date} | Saat: {session.time} | Dersler: {session.courses[:25]} | Toplam Öğrenci: {len(all_assigned)} | Sürüm: {session.version}"
        ]]
        t_info = Table(info_data, colWidths=[18 * cm])
        t_info.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), normal_font),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F2F4F7")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
            ('PADDING', (0, 0), (-1, -1), 3),
        ]))
        story.append(t_info)
        story.append(Spacer(1, 0.4 * cm))

        table_rows = [["No", "Öğrenci No", "Adı Soyadı", "Sınıfı", "Sınav Salonu", "Sıra No", "Koltuk"]]
        for idx, item in enumerate(all_assigned, start=1):
            stu = item["student"]
            table_rows.append([
                str(idx),
                stu.number,
                stu.name,
                stu.classroom,
                item["room_name"],
                f"Sıra {item['desk_no']}",
                item["position"]
            ])

        col_widths = [1.2 * cm, 2.2 * cm, 5.2 * cm, 2.0 * cm, 4.4 * cm, 1.8 * cm, 1.2 * cm]
        t_list = Table(table_rows, colWidths=col_widths, repeatRows=1)
        t_list.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), bold_font),
            ('FONTSIZE', (0, 0), (-1, 0), 8.5),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#203764")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            
            ('FONTNAME', (0, 1), (-1, -1), normal_font),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ALIGN', (0, 1), (1, -1), 'CENTER'),
            ('ALIGN', (2, 1), (2, -1), 'LEFT'),
            ('ALIGN', (3, 1), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#D0D3D4")),
            ('PADDING', (0, 0), (-1, -1), 2.5),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9F9F9")]),
        ]))
        story.append(t_list)

        doc.build(story)

    @classmethod
    def generate_student_entry_cards(cls, output_path: str, rooms: List[Room], session: ExamSession):
        """
        4. ÖĞRENCİ SINAV GİRİŞ KARTLARI
        """
        cls._register_fonts()
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            leftMargin=1.0 * cm,
            rightMargin=1.0 * cm,
            topMargin=1.0 * cm,
            bottomMargin=1.0 * cm
        )

        bold_font = "TurkishFont-Bold"
        normal_font = "TurkishFont"
        story = []

        all_assigned = []
        for room in rooms:
            for seat in room.seats:
                if seat.student:
                    all_assigned.append({
                        "student": seat.student,
                        "room_name": room.name,
                        "desk_no": seat.desk_no,
                        "position": seat.position
                    })

        all_assigned.sort(key=lambda x: (
            x["student"].grade,
            x["student"].classroom,
            int(x["student"].number) if x["student"].number.isdigit() else 0
        ))

        card_cells = []
        for item in all_assigned:
            stu = item["student"]
            c_data = [
                [f"{session.school_name} - Sınav Giriş Kartı"],
                [f"Öğrenci: {stu.number} - {stu.name}"],
                [f"Sınıfı: {stu.classroom} | Tarih: {session.date}"],
                [f"Salon: {item['room_name']}"],
                [f"Sıra: {item['desk_no']} ({item['position']}) | Sürüm: {session.version}"]
            ]
            t_card = Table(c_data, colWidths=[9.0 * cm])
            t_card.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, 0), bold_font),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#203764")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                ('FONTNAME', (0, 1), (-1, -1), normal_font),
                ('FONTSIZE', (0, 1), (-1, -1), 7.5),
                ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#333333")),
                ('PADDING', (0, 0), (-1, -1), 2),
            ]))
            card_cells.append(t_card)

        page_grid = []
        for i in range(0, len(card_cells), 2):
            left_c = card_cells[i]
            right_c = card_cells[i+1] if (i+1 < len(card_cells)) else ""
            page_grid.append([left_c, right_c])

        if page_grid:
            grid_table = Table(page_grid, colWidths=[9.5 * cm, 9.5 * cm])
            grid_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ]))
            story.append(grid_table)

        doc.build(story)

    @classmethod
    def generate_incident_report(cls, output_path: str, session: ExamSession):
        """
        5. SINAV DEĞİŞİKLİK VE OLAY TUTANAĞI (MEB Rehber Madde 6 & 10)
        Sınav esnasında yapılan son dakika yer değişiklikleri, mazeretler ve olaylar için resmi tutanak formu.
        """
        cls._register_fonts()
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            leftMargin=1.5 * cm,
            rightMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm
        )

        bold_font = "TurkishFont-Bold"
        normal_font = "TurkishFont"
        story = []

        header_data = [
            [f"T.C. MİLLÎ EĞİTİM BAKANLIĞI"],
            [f"{session.school_name.upper()}"],
            [f"{session.title.upper()}"],
            ["SINAV YER DEĞİŞİKLİĞİ VE OLAY TUTANAĞI"]
        ]
        t_header = Table(header_data, colWidths=[18 * cm])
        t_header.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), bold_font),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, 1), 12),
            ('FONTSIZE', (0, 2), (-1, 2), 10),
            ('FONTSIZE', (0, 3), (-1, 3), 11),
            ('TEXTCOLOR', (0, 3), (-1, 3), colors.HexColor("#C62828")),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        story.append(t_header)
        story.append(Spacer(1, 0.4 * cm))

        info_data = [[
            f"Tarih: {session.date} | Saat: {session.time} | Ders: {session.courses[:25]} | Plan Sürümü: {session.version}"
        ]]
        t_info = Table(info_data, colWidths=[18 * cm])
        t_info.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), normal_font),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F2F4F7")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
            ('PADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(t_info)
        story.append(Spacer(1, 0.5 * cm))

        # Açıklama
        desc_text = (
            "Kelebek Sınav Sistemi Uygulama Rehberi (Madde 10) gereğince; sınav esnasında yapılan her türlü yer değişikliği, "
            "arıza, mazeret veya özel durum bu tutanağa işlenmeli ve yetkili sınav sorumlusu tarafından onaylanmalıdır."
        )
        t_desc = Table([[desc_text]], colWidths=[18 * cm])
        t_desc.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), normal_font),
            ('FONTSIZE', (0, 0), (-1, -1), 8.5),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor("#444444")),
        ]))
        story.append(t_desc)
        story.append(Spacer(1, 0.4 * cm))

        # Tutanak Tablosu (Boş doldurulabilir satırlar)
        headers = ["S.No", "Öğrenci No", "Adı Soyadı", "Sınıfı", "Eski Yeri", "Yeni Yeri", "Değişiklik Nedeni", "Onay"]
        rows = [headers]
        for i in range(1, 11):
            rows.append([str(i), "", "", "", "", "", "", ""])

        col_w = [1.0 * cm, 2.2 * cm, 3.8 * cm, 1.8 * cm, 2.2 * cm, 2.2 * cm, 3.3 * cm, 1.5 * cm]
        t_table = Table(rows, colWidths=col_w)
        t_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), bold_font),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#203764")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#999999")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#FAFAFA")]),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 7),
            ('TOPPADDING', (0, 1), (-1, -1), 7),
        ]))
        story.append(t_table)
        story.append(Spacer(1, 0.8 * cm))

        # İmza Alanları
        signatures = [
            [
                "Salon Gözetmen Öğretmeni:\n\nAdı Soyadı: ______________________\nİmza: ____________",
                "Sınav Komisyon Başkanı / Okul Müdürü:\n\nAdı Soyadı: ______________________\nİmza: ____________"
            ]
        ]
        t_sig = Table(signatures, colWidths=[9 * cm, 9 * cm])
        t_sig.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), normal_font),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#888888")),
            ('PADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(t_sig)

        doc.build(story)

    @classmethod
    def generate_checklist(cls, output_path: str, session: ExamSession):
        """
        6. SINAV GÜNÜ KONTROL LİSTESİ VE GÖZETMEN REHBERİ (MEB Rehber Bölüm 8 & 9)
        """
        cls._register_fonts()
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            leftMargin=1.5 * cm,
            rightMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm
        )

        bold_font = "TurkishFont-Bold"
        normal_font = "TurkishFont"
        story = []

        header_data = [
            [f"T.C. MİLLÎ EĞİTİM BAKANLIĞI"],
            [f"{session.school_name.upper()}"],
            [f"{session.title.upper()}"],
            ["SINAV GÜNÜ KONTROL LİSTESİ & GÖZETMEN YÖNERGESİ"]
        ]
        t_header = Table(header_data, colWidths=[18 * cm])
        t_header.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), bold_font),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, 1), 12),
            ('FONTSIZE', (0, 2), (-1, 2), 10),
            ('FONTSIZE', (0, 3), (-1, 3), 11),
            ('TEXTCOLOR', (0, 3), (-1, 3), colors.HexColor("#2E7D32")),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        story.append(t_header)
        story.append(Spacer(1, 0.4 * cm))

        items = [
            ("[  ] 1. Salon ve Sıra Hazırlığı", "Salonlar ve sıralar onaylı son oturma krokisine göre dizildi, sıra numaraları görünür kılındı."),
            ("[  ] 2. Sürüm Kontrolü", f"Kapı listesi, salon oturma planı ve yoklama listesi aynı onaylı sürümü ({session.version}) taşıyor."),
            ("[  ] 3. Evrak Teslimi", "Gözetmen öğretmenler görevli oldukları salonun yoklama listesini ve sınav evraklarını imza karşılığı teslim aldı."),
            ("[  ] 4. Kimlik & Sıra Eşleşmesi", "Öğrencilerin salona girişinde ad/numara eşleşmesi yapıldı; herkes kendine tahsis edilen sırada oturuyor."),
            ("[  ] 5. Özel Düzenleme & Tedbir", "Özel eğitim / RAM tedbirli öğrencilerin yeri ve ihtiyaç duyulan araç-gereçler hazırlandı (Rehber Madde 7)."),
            ("[  ] 6. İhlal ve Değişiklik Yönetimi", "Gözetmenler tek başına plansız yer değişikliği yapmıyor; zorunlu hallerde Sınav Olay Tutanağı tutuluyor."),
            ("[  ] 7. Boş Sıra Yönetimi", "Devamsızlık nedeniyle oluşan boşluklar için sınav esnasında diğer öğrencilerin yeri kaydırılmıyor."),
            ("[  ] 8. Sınav Bitimi & Uzlaştırma", "Yoklama listesi eksiksiz imzalatıldı; sınava giren, girmeyen ve boş evrak sayıları tutanakla uzlaştırıldı.")
        ]

        t_rows = [["Kontrol Maddesi", "Açıklama"]]
        for title, desc in items:
            t_rows.append([title, desc])

        t_check = Table(t_rows, colWidths=[6.5 * cm, 11.5 * cm])
        t_check.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), bold_font),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#203764")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            
            ('FONTNAME', (0, 1), (0, -1), bold_font),
            ('FONTNAME', (1, 1), (1, -1), normal_font),
            ('FONTSIZE', (0, 1), (-1, -1), 8.5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
            ('PADDING', (0, 0), (-1, -1), 5),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9F9F9")]),
        ]))
        story.append(t_check)

        doc.build(story)
