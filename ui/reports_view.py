"""
Raporlar ve PDF / Excel Çıktı Merkezi
MEB 2026 Kelebek Sınav Sistemi Uygulama Rehberi Standartlarında:
Kapı Krokileri, Yoklama Listeleri, Pano İlanı, Giriş Kartları, Olay Tutanağı ve Kontrol Listesi
"""
import os
import subprocess
import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import List, Callable
from core.models import Room, ExamSession, Student
from core.pdf_generator import PDFGenerator
from core.excel_handler import ExcelHandler

class ReportsView(ctk.CTkFrame):
    def __init__(
        self,
        master,
        get_students: Callable[[], List[Student]],
        get_rooms: Callable[[], List[Room]],
        get_session: Callable[[], ExamSession]
    ):
        super().__init__(master, fg_color="transparent")
        self.get_students = get_students
        self.get_rooms = get_rooms
        self.get_session = get_session

        self.last_output_dir = os.path.join(os.path.expanduser("~"), "Desktop")

        self._build_ui()

    def _build_ui(self):
        # Başlık Paneli
        header_frame = ctk.CTkFrame(self, corner_radius=10)
        header_frame.pack(fill="x", padx=15, pady=(10, 10))

        title_lbl = ctk.CTkLabel(
            header_frame,
            text="📄 MEB Uyumlu Resmi Raporlar ve PDF / Excel Çıktı Merkezi",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_lbl.pack(side="left", padx=15, pady=12)

        open_folder_btn = ctk.CTkButton(
            header_frame,
            text="📁 Son Çıktı Klasörünü Aç",
            command=self.open_last_folder,
            fg_color="#37474F",
            hover_color="#263238",
            height=32
        )
        open_folder_btn.pack(side="right", padx=15, pady=10)

        # Rapor Kartları Konteyneri (Scrollable)
        cards_scroll = ctk.CTkScrollableFrame(self, corner_radius=10)
        cards_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        cards_grid = ctk.CTkFrame(cards_scroll, fg_color="transparent")
        cards_grid.pack(fill="both", expand=True, padx=5, pady=5)
        cards_grid.columnconfigure((0, 1), weight=1)

        # Kart 1: Salon Oturma Planı (Kapı Çıktısı)
        self._create_report_card(
            parent=cards_grid,
            row=0, col=0,
            icon="🚪",
            title="Salon Oturma Planı (Kapı Krokisi)",
            desc="Sınav salonunun kapısına asılmak üzere sıraların krokisini, arızalı sıraları ve öğrenci yerlerini gösteren Sürüm No'lu PDF.",
            btn_text="PDF Oluştur (Kapı Krokisi)",
            btn_color="#1E88E5",
            command=self.export_door_plans
        )

        # Kart 2: Gözetmen Yoklama Listesi
        self._create_report_card(
            parent=cards_grid,
            row=0, col=1,
            icon="✍️",
            title="Salon Yoklama ve İmza Tutanağı",
            desc="Sınav gözetmeni öğretmenler için resmi imza sirküsü, kitapçık türü ve sınav kapanış/evrak uzlaştırma tutanağı.",
            btn_text="PDF Oluştur (Yoklama Listesi)",
            btn_color="#43A047",
            command=self.export_attendance_sheets
        )

        # Kart 3: Genel Öğrenci Pano İlanı
        self._create_report_card(
            parent=cards_grid,
            row=1, col=0,
            icon="📋",
            title="Genel Öğrenci Pano İlan Listesi",
            desc="KVKK uyumlu (asgari bilgi içeren); tüm öğrencilerin alfabetik ve sınıf sıralı sınav salonu/sıra arama listesi.",
            btn_text="PDF Oluştur (Pano İlanı)",
            btn_color="#FB8C00",
            command=self.export_notice_board
        )

        # Kart 4: Öğrenci Sınav Giriş Kartları
        self._create_report_card(
            parent=cards_grid,
            row=1, col=1,
            icon="🎫",
            title="Öğrenci Sınav Giriş Kartları",
            desc="Her sayfada 8 adet kesilebilir sınav giriş kartı. Sınavdan önce öğrencilere dağıtmak için uygundur.",
            btn_text="PDF Oluştur (Giriş Kartları)",
            btn_color="#8E24AA",
            command=self.export_entry_cards
        )

        # Kart 5: Sınav Değişiklik ve Olay Tutanağı (Rehber Madde 6 & 10)
        self._create_report_card(
            parent=cards_grid,
            row=2, col=0,
            icon="📝",
            title="Sınav Değişiklik ve Olay Tutanağı",
            desc="MEB Rehberi Madde 10 gereği sınav anındaki son dakika yer değişiklikleri, mazeretler ve arızalar için resmi onay tutanağı.",
            btn_text="PDF Oluştur (Olay Tutanağı)",
            btn_color="#C62828",
            command=self.export_incident_report
        )

        # Kart 6: Sınav Günü Kontrol Listesi & Yönerge (Rehber Bölüm 8)
        self._create_report_card(
            parent=cards_grid,
            row=2, col=1,
            icon="✅",
            title="Sınav Günü Kontrol Listesi & Yönerge",
            desc="MEB Rehberi Bölüm 8 kontrol maddeleri: Salon hazırlığı, sürüm kontrolü, RAM tedbirleri ve evrak teslim kontrol formu.",
            btn_text="PDF Oluştur (Kontrol Listesi)",
            btn_color="#00838F",
            command=self.export_checklist
        )

        # Kart 7: Excel Olarak Tüm Dağılım
        self._create_report_card(
            parent=cards_grid,
            row=3, col=0,
            icon="📊",
            title="Tüm Dağılımı Excel Olarak Kaydet",
            desc="Genel öğrenci yerleşimi ve her salonun ayrı sekmelerde yer aldığı detaylı, renkli ve formüllü Excel tablosu.",
            btn_text="Excel Olarak İndir (.xlsx)",
            btn_color="#00897B",
            command=self.export_excel
        )

        # Kart 8: Hepsini Tek Tıkla Masaüstüne Kaydet
        self._create_report_card(
            parent=cards_grid,
            row=3, col=1,
            icon="📦",
            title="Tek Tıkla Tüm Raporları Paketle",
            desc="Yukarıdaki tüm PDF belgelerini ve Excel dosyasını seçilen bir klasöre otomatik olarak tek seferde kaydeder.",
            btn_text="Tümünü Klasöre Kaydet",
            btn_color="#D81B60",
            command=self.export_all_bundle
        )

    def _create_report_card(self, parent, row, col, icon, title, desc, btn_text, btn_color, command):
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(10, 4))

        ctk.CTkLabel(top, text=icon, font=ctk.CTkFont(size=22)).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(top, text=title, font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")

        desc_lbl = ctk.CTkLabel(
            card,
            text=desc,
            font=ctk.CTkFont(size=11),
            text_color="#B0BEC5",
            wraplength=380,
            justify="left"
        )
        desc_lbl.pack(anchor="w", padx=12, pady=(0, 10))

        btn = ctk.CTkButton(
            card,
            text=btn_text,
            command=command,
            fg_color=btn_color,
            hover_color="#1A237E",
            height=32,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        btn.pack(side="bottom", fill="x", padx=12, pady=10)

    def _check_ready(self) -> bool:
        rooms = self.get_rooms()
        any_assigned = any(any(s.student for s in r.seats) for r in rooms)
        if not any_assigned:
            messagebox.showwarning("Uyarı", "Rapor oluşturabilmek için önce 'Kelebek Dağıtım' sekmesinden sınav dağıtımını yapmalısınız!")
            return False
        return True

    def export_door_plans(self):
        if not self._check_ready():
            return

        file_path = filedialog.asksaveasfilename(
            title="Salon Oturma Planı PDF Kaydet",
            defaultextension=".pdf",
            filetypes=[("PDF Dosyası", "*.pdf")],
            initialfile="1_Salon_Oturma_Planlari_Kapi_Krokisi.pdf"
        )
        if not file_path:
            return

        try:
            PDFGenerator.generate_room_door_plans(file_path, self.get_rooms(), self.get_session())
            self.last_output_dir = os.path.dirname(file_path)
            messagebox.showinfo("Başarılı", f"Salon oturma planları oluşturuldu:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"PDF üretilirken hata oluştu:\n{str(e)}")

    def export_attendance_sheets(self):
        if not self._check_ready():
            return

        file_path = filedialog.asksaveasfilename(
            title="Salon Yoklama Listesi PDF Kaydet",
            defaultextension=".pdf",
            filetypes=[("PDF Dosyası", "*.pdf")],
            initialfile="2_Salon_Yoklama_ve_Imza_Tutanaklari.pdf"
        )
        if not file_path:
            return

        try:
            PDFGenerator.generate_attendance_sheets(file_path, self.get_rooms(), self.get_session())
            self.last_output_dir = os.path.dirname(file_path)
            messagebox.showinfo("Başarılı", f"Salon yoklama listeleri oluşturuldu:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"PDF üretilirken hata oluştu:\n{str(e)}")

    def export_notice_board(self):
        if not self._check_ready():
            return

        file_path = filedialog.asksaveasfilename(
            title="Genel Öğrenci Pano İlanı PDF Kaydet",
            defaultextension=".pdf",
            filetypes=[("PDF Dosyası", "*.pdf")],
            initialfile="3_Genel_Ogrenci_Pano_Ilani.pdf"
        )
        if not file_path:
            return

        try:
            PDFGenerator.generate_student_notice_board(file_path, self.get_rooms(), self.get_session())
            self.last_output_dir = os.path.dirname(file_path)
            messagebox.showinfo("Başarılı", f"Genel pano ilanı oluşturuldu:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"PDF üretilirken hata oluştu:\n{str(e)}")

    def export_entry_cards(self):
        if not self._check_ready():
            return

        file_path = filedialog.asksaveasfilename(
            title="Öğrenci Sınav Giriş Kartları PDF Kaydet",
            defaultextension=".pdf",
            filetypes=[("PDF Dosyası", "*.pdf")],
            initialfile="4_Ogrenci_Sinav_Giris_Kartlari.pdf"
        )
        if not file_path:
            return

        try:
            PDFGenerator.generate_student_entry_cards(file_path, self.get_rooms(), self.get_session())
            self.last_output_dir = os.path.dirname(file_path)
            messagebox.showinfo("Başarılı", f"Öğrenci sınav giriş kartları oluşturuldu:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"PDF üretilirken hata oluştu:\n{str(e)}")

    def export_incident_report(self):
        file_path = filedialog.asksaveasfilename(
            title="Sınav Değişiklik ve Olay Tutanağı PDF Kaydet",
            defaultextension=".pdf",
            filetypes=[("PDF Dosyası", "*.pdf")],
            initialfile="5_Sinav_Yer_Degisikligi_ve_Olay_Tutanagi.pdf"
        )
        if not file_path:
            return

        try:
            PDFGenerator.generate_incident_report(file_path, self.get_session())
            self.last_output_dir = os.path.dirname(file_path)
            messagebox.showinfo("Başarılı", f"Sınav olay tutanağı formu oluşturuldu:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"PDF üretilirken hata oluştu:\n{str(e)}")

    def export_checklist(self):
        file_path = filedialog.asksaveasfilename(
            title="Sınav Günü Kontrol Listesi PDF Kaydet",
            defaultextension=".pdf",
            filetypes=[("PDF Dosyası", "*.pdf")],
            initialfile="6_Sinav_Gunu_Kontrol_Listesi_ve_Yonergesi.pdf"
        )
        if not file_path:
            return

        try:
            PDFGenerator.generate_checklist(file_path, self.get_session())
            self.last_output_dir = os.path.dirname(file_path)
            messagebox.showinfo("Başarılı", f"Sınav kontrol listesi ve yönergesi oluşturuldu:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"PDF üretilirken hata oluştu:\n{str(e)}")

    def export_excel(self):
        if not self._check_ready():
            return

        file_path = filedialog.asksaveasfilename(
            title="Kelebek Dağılımını Excel Olarak Kaydet",
            defaultextension=".xlsx",
            filetypes=[("Excel Dosyası", "*.xlsx")],
            initialfile="Kelebek_Sinav_Dagitim_Sonuclari.xlsx"
        )
        if not file_path:
            return

        try:
            ExcelHandler.export_distribution_to_excel(file_path, self.get_rooms(), self.get_session())
            self.last_output_dir = os.path.dirname(file_path)
            messagebox.showinfo("Başarılı", f"Excel dosyası oluşturuldu:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"Excel kaydedilirken hata oluştu:\n{str(e)}")

    def export_all_bundle(self):
        if not self._check_ready():
            return

        folder = filedialog.askdirectory(title="Tüm Raporların Kaydedileceği Klasörü Seçin")
        if not folder:
            return

        try:
            rooms = self.get_rooms()
            sess = self.get_session()

            p1 = os.path.join(folder, "1_Salon_Oturma_Planlari_Kapi_Krokisi.pdf")
            p2 = os.path.join(folder, "2_Salon_Yoklama_ve_Imza_Tutanaklari.pdf")
            p3 = os.path.join(folder, "3_Genel_Ogrenci_Pano_Ilani.pdf")
            p4 = os.path.join(folder, "4_Ogrenci_Sinav_Giris_Kartlari.pdf")
            p5 = os.path.join(folder, "5_Sinav_Yer_Degisikligi_ve_Olay_Tutanagi.pdf")
            p6 = os.path.join(folder, "6_Sinav_Gunu_Kontrol_Listesi_ve_Yonergesi.pdf")
            p7 = os.path.join(folder, "7_Kelebek_Sinav_Dagitim_Sonuclari.xlsx")

            PDFGenerator.generate_room_door_plans(p1, rooms, sess)
            PDFGenerator.generate_attendance_sheets(p2, rooms, sess)
            PDFGenerator.generate_student_notice_board(p3, rooms, sess)
            PDFGenerator.generate_student_entry_cards(p4, rooms, sess)
            PDFGenerator.generate_incident_report(p5, sess)
            PDFGenerator.generate_checklist(p6, sess)
            ExcelHandler.export_distribution_to_excel(p7, rooms, sess)

            self.last_output_dir = folder
            messagebox.showinfo("Başarılı", f"Tüm PDF ve Excel raporları başarıyla oluşturuldu!\n\nKonum:\n{folder}")
        except Exception as e:
            messagebox.showerror("Hata", f"Toplu rapor oluşturulurken hata oluştu:\n{str(e)}")

    def open_last_folder(self):
        if os.path.exists(self.last_output_dir):
            os.startfile(self.last_output_dir)
        else:
            messagebox.showinfo("Bilgi", "Henüz bir çıktı kaydedilmedi.")
