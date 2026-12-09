"""
Kelebek Sınav Dağıtım Sistemi - Ana Pencere ve Gezinme Arayüzü
"""
import os
import json
import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import List

from core.models import Student, Room, ExamSession
from ui.students_view import StudentsView
from ui.rooms_view import RoomsView
from ui.distribution_view import DistributionView
from ui.reports_view import ReportsView

class KelebekApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Uygulama Teması ve Başlığı
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        self.title("Kelebek Sınav Dağıtım Sistemi - MEB Uyumlu Masaüstü Uygulaması")
        self.geometry("1180x760")
        self.minsize(980, 640)

        # Veri Durumu (State)
        self.students: List[Student] = []
        self.rooms: List[Room] = []
        self.exam_session: ExamSession = ExamSession()

        # Varsayılan başlangıç verisi (Hemen test edebilmek için hazır örnek salonlar)
        self._init_default_data()

        # UI Bileşenleri
        self._build_layout()

        # Varsayılan ekranı aç
        self.select_tab("distribution")

    def _init_default_data(self):
        """Kullanıcının hemen denemesi için varsayılan 4 salon oluşturur."""
        for i in range(1, 5):
            r = Room(
                id=f"Salon_{i}",
                name=f"Salon {i}",
                column_groups=3,
                desks_per_column=5,
                desk_type="2'li Sıra"
            )
            r.generate_seats()
            self.rooms.append(r)

    def _build_layout(self):
        # Grid Yapısı: Sol Sidebar (200px), Sağ İçerik
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. SOL MENÜ (SIDEBAR)
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)

        # Logo / Başlık
        logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="🦋 KELEBEK\nSınav Sistemi", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        logo_label.grid(row=0, column=0, padx=20, pady=(20, 20))

        # Menü Butonları
        self.btn_students = ctk.CTkButton(
            self.sidebar_frame,
            text="👥  Öğrenci & Şube",
            command=lambda: self.select_tab("students"),
            height=40,
            anchor="w",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_students.grid(row=1, column=0, padx=15, pady=5, sticky="ew")

        self.btn_rooms = ctk.CTkButton(
            self.sidebar_frame,
            text="🏫  Salon & Sınav",
            command=lambda: self.select_tab("rooms"),
            height=40,
            anchor="w",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_rooms.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

        self.btn_dist = ctk.CTkButton(
            self.sidebar_frame,
            text="🔀  Kelebek Dağıtım",
            command=lambda: self.select_tab("distribution"),
            height=40,
            anchor="w",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_dist.grid(row=3, column=0, padx=15, pady=5, sticky="ew")

        self.btn_reports = ctk.CTkButton(
            self.sidebar_frame,
            text="📄  Resmi Raporlar",
            command=lambda: self.select_tab("reports"),
            height=40,
            anchor="w",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_reports.grid(row=4, column=0, padx=15, pady=5, sticky="ew")

        # Proje Kaydet / Yükle Butonları
        proj_box = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        proj_box.grid(row=5, column=0, padx=15, pady=15, sticky="ew")

        save_proj_btn = ctk.CTkButton(
            proj_box,
            text="💾 Projeyi Kaydet",
            command=self.save_project_file,
            fg_color="#37474F",
            hover_color="#263238",
            height=30
        )
        save_proj_btn.pack(fill="x", pady=3)

        load_proj_btn = ctk.CTkButton(
            proj_box,
            text="📂 Projeyi Yükle",
            command=self.load_project_file,
            fg_color="#37474F",
            hover_color="#263238",
            height=30
        )
        load_proj_btn.pack(fill="x", pady=3)

        # Tema Değiştirici (Alt kısım)
        theme_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        theme_frame.grid(row=7, column=0, padx=15, pady=15, sticky="s")

        self.theme_switch = ctk.CTkSwitch(
            theme_frame, 
            text="Karanlık Tema", 
            command=self.toggle_theme,
            onvalue="Dark",
            offvalue="Light"
        )
        self.theme_switch.select()
        self.theme_switch.pack()

        # 2. SAĞ İÇERİK ALANI
        self.content_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

        # Görünümleri (Views) Oluştur
        self.view_students = StudentsView(
            self.content_frame,
            get_students=lambda: self.students,
            set_students=self.set_students,
            on_update=self.on_data_updated
        )

        self.view_rooms = RoomsView(
            self.content_frame,
            get_rooms=lambda: self.rooms,
            set_rooms=self.set_rooms,
            get_session=lambda: self.exam_session,
            set_session=self.set_session,
            get_students=lambda: self.students,
            on_update=self.on_data_updated
        )

        self.view_distribution = DistributionView(
            self.content_frame,
            get_students=lambda: self.students,
            get_rooms=lambda: self.rooms,
            on_update=self.on_data_updated
        )

        self.view_reports = ReportsView(
            self.content_frame,
            get_students=lambda: self.students,
            get_rooms=lambda: self.rooms,
            get_session=lambda: self.exam_session
        )

    def select_tab(self, tab_name: str):
        # Tüm buton renklerini sıfırla
        default_color = ["#3a3a3a", "#2b2b2b"]
        selected_color = "#1F6AA5"

        self.btn_students.configure(fg_color=default_color if tab_name != "students" else selected_color)
        self.btn_rooms.configure(fg_color=default_color if tab_name != "rooms" else selected_color)
        self.btn_dist.configure(fg_color=default_color if tab_name != "distribution" else selected_color)
        self.btn_reports.configure(fg_color=default_color if tab_name != "reports" else selected_color)

        # Görünümü değiştir
        for view in [self.view_students, self.view_rooms, self.view_distribution, self.view_reports]:
            view.grid_forget()

        if tab_name == "students":
            self.view_students.grid(row=0, column=0, sticky="nsew")
            self.view_students.refresh_table()
        elif tab_name == "rooms":
            self.view_rooms.grid(row=0, column=0, sticky="nsew")
            self.view_rooms.refresh()
        elif tab_name == "distribution":
            self.view_distribution.grid(row=0, column=0, sticky="nsew")
            self.view_distribution.refresh_room_list()
            self.view_distribution.render_room_plan()
        elif tab_name == "reports":
            self.view_reports.grid(row=0, column=0, sticky="nsew")

    def set_students(self, students: List[Student]):
        self.students = students

    def set_rooms(self, rooms: List[Room]):
        self.rooms = rooms

    def set_session(self, session: ExamSession):
        self.exam_session = session

    def on_data_updated(self):
        """Veri değiştiğinde ilgili görünümleri senkronize eder."""
        self.view_rooms._update_capacity()
        self.view_distribution.refresh_room_list()

    def toggle_theme(self):
        mode = self.theme_switch.get()
        ctk.set_appearance_mode(mode)

    def save_project_file(self):
        """Tüm sınav durumunu JSON dosyası olarak kaydeder."""
        file_path = filedialog.asksaveasfilename(
            title="Sınav Projesini Kaydet",
            defaultextension=".kelebek",
            filetypes=[("Kelebek Proje Dosyası", "*.kelebek"), ("JSON Dosyası", "*.json")],
            initialfile="Ortak_Sinav_Dagitim.kelebek"
        )
        if not file_path:
            return

        try:
            data = {
                "session": self.exam_session.to_dict(),
                "students": [s.to_dict() for s in self.students],
                "rooms": [r.to_dict() for r in self.rooms]
            }
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Başarılı", f"Proje başarıyla kaydedildi:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Hata", f"Proje kaydedilemedi:\n{str(e)}")

    def load_project_file(self):
        """Kayıtlı projeyi geri yükler."""
        file_path = filedialog.askopenfilename(
            title="Sınav Projesi Aç",
            filetypes=[("Kelebek Proje Dosyası", "*.kelebek"), ("JSON Dosyası", "*.json")]
        )
        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.exam_session = ExamSession.from_dict(data.get("session", {}))
            self.students = [Student.from_dict(s) for s in data.get("students", [])]
            self.rooms = [Room.from_dict(r) for r in data.get("rooms", [])]

            self.view_students.refresh_table()
            self.view_rooms.refresh()
            self.view_distribution.refresh_room_list()
            self.view_distribution.render_room_plan()

            messagebox.showinfo("Başarılı", f"Proje başarıyla yüklendi! ({len(self.students)} öğrenci, {len(self.rooms)} salon)")
        except Exception as e:
            messagebox.showerror("Hata", f"Proje dosyası açılamadı:\n{str(e)}")
