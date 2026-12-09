"""
Kelebek Dağıtım ve Görsel Oturma Planı Düzenleme Ekranı
Canlı kural kontrolü ve interaktif tıkla-değiştir (Manuel Düzenleme)
"""
import customtkinter as ctk
from tkinter import messagebox
from typing import List, Callable, Optional, Dict, Any
from collections import defaultdict
from core.models import Room, Student, Seat
from core.distributor import KelebekDistributor

GRADE_COLORS = {
    9: ("#1565C0", "#E3F2FD"),   # Mavi
    10: ("#2E7D32", "#E8F5E9"),  # Yeşil
    11: ("#E65100", "#FFF3E0"),  # Turuncu
    12: ("#6A1B9A", "#F3E5F5")   # Mor
}

class DistributionView(ctk.CTkFrame):
    def __init__(
        self,
        master,
        get_students: Callable[[], List[Student]],
        get_rooms: Callable[[], List[Room]],
        on_update: Callable[[], None]
    ):
        super().__init__(master, fg_color="transparent")
        self.get_students = get_students
        self.get_rooms = get_rooms
        self.on_update = on_update

        self.selected_room: Optional[Room] = None
        self.selected_first_seat: Optional[Seat] = None
        self.conflicts: List[Dict[str, Any]] = []

        self._build_ui()

    def _build_ui(self):
        # 1. Üst Kontrol Çubuğu
        top_bar = ctk.CTkFrame(self, corner_radius=10)
        top_bar.pack(fill="x", padx=15, pady=(10, 8))

        title_lbl = ctk.CTkLabel(
            top_bar, 
            text="🔀 Kelebek Dağıtım & Canlı Oturma Planı", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_lbl.pack(side="left", padx=15, pady=10)

        # Butonlar
        btn_box = ctk.CTkFrame(top_bar, fg_color="transparent")
        btn_box.pack(side="right", padx=10, pady=8)

        self.run_btn = ctk.CTkButton(
            btn_box,
            text="🚀 Kelebek Dağıtımını Başlat",
            command=self.run_distribution,
            fg_color="#1E88E5",
            hover_color="#1565C0",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=34
        )
        self.run_btn.pack(side="left", padx=5)

        self.shuffle_btn = ctk.CTkButton(
            btn_box,
            text="🎲 Yeniden Karıştır",
            command=self.shuffle_distribution,
            fg_color="#43A047",
            hover_color="#2E7D32",
            height=34
        )
        self.shuffle_btn.pack(side="left", padx=5)

        # 2. Uyarı & Durum Şeridi (Çakışma Kontrolü)
        self.status_banner = ctk.CTkFrame(self, corner_radius=8, fg_color="#263238")
        self.status_banner.pack(fill="x", padx=15, pady=(0, 8))

        self.status_text = ctk.CTkLabel(
            self.status_banner,
            text="Henüz dağıtım yapılmadı. 'Kelebek Dağıtımını Başlat' butonuna tıklayın.",
            font=ctk.CTkFont(size=13),
            anchor="w"
        )
        self.status_text.pack(side="left", padx=15, pady=8)

        # 3. Salon Seçici & Manuel Düzenleme Bilgi Paneli
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(fill="x", padx=15, pady=(0, 8))

        ctk.CTkLabel(nav_frame, text="İncelenen Salon:", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=(5, 8))
        self.room_combo = ctk.CTkComboBox(
            nav_frame, 
            values=["Salon Seçiniz"], 
            command=self.on_room_selected,
            width=220
        )
        self.room_combo.pack(side="left", padx=(0, 15))

        # Manuel Değiştirme Bilgisi
        self.swap_info_lbl = ctk.CTkLabel(
            nav_frame,
            text="💡 Sol Tık: Seç / Yer Değiştir  |  Sağ Tık: Sırayı Arızalı/Boş (Kullanım Dışı) İşaretle",
            font=ctk.CTkFont(size=12, slant="italic"),
            text_color="#90CAF9"
        )
        self.swap_info_lbl.pack(side="left", padx=10)

        self.cancel_swap_btn = ctk.CTkButton(
            nav_frame,
            text="Seçimi İptal Et",
            command=self.cancel_swap,
            fg_color="#757575",
            hover_color="#616161",
            width=100,
            height=26
        )

        # 4. Salon Görsel Plan Alanı (Scrollable)
        self.plan_scroll = ctk.CTkScrollableFrame(self, corner_radius=10)
        self.plan_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def run_distribution(self):
        students = self.get_students()
        rooms = self.get_rooms()

        if not students:
            messagebox.showwarning("Uyarı", "Dağıtım yapmak için önce öğrenci listesi yüklemelisiniz!")
            return

        if not rooms:
            messagebox.showwarning("Uyarı", "Dağıtım yapmak için önce salon tanımlamalısınız!")
            return

        total_cap = sum(r.capacity for r in rooms)
        if total_cap < len(students):
            messagebox.showerror(
                "Kapasite Yetersiz", 
                f"Toplam {len(students)} öğrenci var fakat salonların toplam kapasitesi {total_cap}!\nLütfen daha fazla salon ekleyin."
            )
            return

        distributor = KelebekDistributor(students, rooms)
        success, logs, conflicts = distributor.distribute()

        self.conflicts = conflicts
        self.update_status_banner(success, conflicts)
        self.refresh_room_list()
        self.render_room_plan()
        self.on_update()

        if success and not conflicts:
            messagebox.showinfo("Başarılı", "Kelebek dağıtımı başarıyla tamamlandı!\nTüm çapraz ve yan yana oturma kuralları sağlandı.")
        elif success and conflicts:
            messagebox.showwarning("Dağıtım Tamamlandı (Uyarılarla)", f"Dağıtım tamamlandı ancak {len(conflicts)} adet olası kural uyarısı var. Oturma planından kontrol edebilir veya manuel takas yapabilirsiniz.")

    def shuffle_distribution(self):
        import random
        new_seed = random.randint(1, 999999)
        students = self.get_students()
        rooms = self.get_rooms()
        distributor = KelebekDistributor(students, rooms, seed=new_seed)
        success, logs, conflicts = distributor.distribute()
        self.conflicts = conflicts
        self.update_status_banner(success, conflicts)
        self.render_room_plan()
        self.on_update()

    def update_status_banner(self, success: bool, conflicts: List[Dict[str, Any]]):
        if not success:
            self.status_banner.configure(fg_color="#B71C1C")
            self.status_text.configure(text="❌ Dağıtım yapılamadı. Kapasiteyi veya öğrenci sayılarını kontrol edin.")
        elif not conflicts:
            self.status_banner.configure(fg_color="#1B5E20")
            self.status_text.configure(text="✅ MÜKEMMEL: Sıfır çakışma! Aynı şube ve aynı seviye yan yana gelmedi.")
        else:
            self.status_banner.configure(fg_color="#E65100")
            self.status_text.configure(text=f"⚠️ UYARI: {len(conflicts)} kural uyarısı tespit edildi (Aşağıdaki koltukları inceleyebilirsiniz).")

    def refresh_room_list(self):
        rooms = self.get_rooms()
        if not rooms:
            self.room_combo.configure(values=["Salon Yok"])
            self.room_combo.set("Salon Yok")
            self.selected_room = None
            return

        names = [r.name for r in rooms]
        self.room_combo.configure(values=names)
        if not self.selected_room or self.selected_room not in rooms:
            self.selected_room = rooms[0]
            self.room_combo.set(rooms[0].name)

    def on_room_selected(self, choice: str):
        rooms = self.get_rooms()
        for r in rooms:
            if r.name == choice:
                self.selected_room = r
                break
        self.render_room_plan()

    def cancel_swap(self):
        self.selected_first_seat = None
        self.cancel_swap_btn.pack_forget()
        self.swap_info_lbl.configure(text="💡 Manuel Değiştirme: Değiştirmek istediğiniz ilk koltuğa tıklayın.")
        self.render_room_plan()

    def on_seat_clicked(self, seat: Seat):
        if not self.selected_first_seat:
            # İlk koltuk seçildi
            self.selected_first_seat = seat
            stu_info = f"{seat.student.number} - {seat.student.name} ({seat.student.classroom})" if seat.student else "BOŞ"
            self.swap_info_lbl.configure(
                text=f"👉 1. Seçilen: Sıra {seat.desk_no} ({seat.position}) [{stu_info}] -> Şimdi yer değiştireceğiniz 2. koltuğa tıklayın!",
                text_color="#FFD54F"
            )
            self.cancel_swap_btn.pack(side="left", padx=10)
            self.render_room_plan()
        else:
            # İkinci koltuk seçildi -> Takas yap!
            first_seat = self.selected_first_seat
            second_seat = seat

            if first_seat.seat_id == second_seat.seat_id:
                self.cancel_swap()
                return

            # Takas et
            first_seat.student, second_seat.student = second_seat.student, first_seat.student

            # Çakışmaları yeniden hesapla
            rooms = self.get_rooms()
            distributor = KelebekDistributor(self.get_students(), rooms)
            self.conflicts = distributor.detect_conflicts()
            self.update_status_banner(True, self.conflicts)

            self.cancel_swap()
            self.on_update()

    def render_room_plan(self):
        """Seçili salonun görsel oturma planını çizer."""
        # Eski widget'ları temizle
        for widget in self.plan_scroll.winfo_children():
            widget.destroy()

        if not self.selected_room:
            ctk.CTkLabel(self.plan_scroll, text="Görüntülenecek salon seçilmedi.").pack(pady=40)
            return

        room = self.selected_room

        # Tahta / Kürsü Görseli
        board_box = ctk.CTkFrame(self.plan_scroll, height=36, corner_radius=6, fg_color="#37474F")
        board_box.pack(fill="x", padx=40, pady=(10, 20))
        ctk.CTkLabel(
            board_box, 
            text="⬛ [ YAZI TAHTASI / ÖĞRETMEN KÜRSÜSÜ ] ⬛", 
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#CFD8DC"
        ).pack(pady=6)

        # Sıraları Sütun Gruplarına Göre Düzenle
        # {column_group: {desk_index: [Seat, Seat]}}
        col_groups = defaultdict(lambda: defaultdict(list))
        for seat in room.seats:
            col_groups[seat.column_group][seat.desk_index].append(seat)

        # Ana Grid Konteyneri
        grid_container = ctk.CTkFrame(self.plan_scroll, fg_color="transparent")
        grid_container.pack(fill="both", expand=True, padx=20, pady=10)

        # Her sütun grubu (Pencere, Orta, Kapı)
        num_cols = room.column_groups
        for col_idx in range(1, num_cols + 1):
            grid_container.columnconfigure(col_idx - 1, weight=1)

            col_frame = ctk.CTkFrame(grid_container, corner_radius=8, fg_color="#1E1E1E")
            col_frame.grid(row=0, column=col_idx - 1, padx=10, pady=5, sticky="nsew")

            col_title = f"{col_idx}. Sıra Grubu"
            if col_idx == 1:
                col_title += " (Pencere)"
            elif col_idx == num_cols:
                col_title += " (Kapı)"
            ctk.CTkLabel(col_frame, text=col_title, font=ctk.CTkFont(size=12, weight="bold"), text_color="#9E9E9E").pack(pady=(8, 4))

            # Sıralar
            desks_dict = col_groups[col_idx]
            for row_idx in sorted(desks_dict.keys()):
                seats_in_desk = desks_dict[row_idx]
                desk_no = seats_in_desk[0].desk_no if seats_in_desk else row_idx

                desk_frame = ctk.CTkFrame(col_frame, corner_radius=6, fg_color="#2A2A2A")
                desk_frame.pack(fill="x", padx=8, pady=5)

                d_lbl = ctk.CTkLabel(desk_frame, text=f"Sıra {desk_no}", font=ctk.CTkFont(size=10, weight="bold"), text_color="#757575")
                d_lbl.pack(anchor="w", padx=8, pady=(4, 2))

                # Koltuklar yan yana
                seats_row = ctk.CTkFrame(desk_frame, fg_color="transparent")
                seats_row.pack(fill="x", padx=4, pady=(0, 6))

                for seat in seats_in_desk:
                    self._create_seat_card(seats_row, seat)

    def _create_seat_card(self, parent, seat: Seat):
        is_selected = (self.selected_first_seat and self.selected_first_seat.seat_id == seat.seat_id)
        
        # Koltuk rengi ve bilgileri
        stu = seat.student
        if is_selected:
            bg_color = "#FBC02D" # Parlak Sarı (Seçili)
            border_color = "#FFFFFF"
            border_width = 2
        elif seat.is_disabled:
            bg_color = "#3E2723" # Kahverengi / Kırmızı (Arızalı / Boş)
            border_color = "#B71C1C"
            border_width = 1
        elif stu:
            bg_color = "#333333"
            border_color = "#555555"
            border_width = 1
        else:
            bg_color = "#222222"
            border_color = "#444444"
            border_width = 1

        card = ctk.CTkFrame(
            parent,
            fg_color=bg_color,
            border_color=border_color,
            border_width=border_width,
            corner_radius=6,
            height=62
        )
        card.pack(side="left", fill="x", expand=True, padx=3)

        # İçerik
        content_frame = ctk.CTkFrame(card, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=6, pady=4)

        pos_text = seat.position
        pos_lbl = ctk.CTkLabel(content_frame, text=pos_text, font=ctk.CTkFont(size=9), text_color="#888888")
        pos_lbl.pack(anchor="w")

        if seat.is_disabled:
            dis_lbl = ctk.CTkLabel(
                content_frame,
                text="[ ARIZALI / BOŞ ]",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#EF5350"
            )
            dis_lbl.pack(expand=True)
        elif stu:
            grade_color = GRADE_COLORS.get(stu.grade, ("#1E88E5", "#FFFFFF"))[0]
            name_text = f"{stu.number} - {stu.name[:16]}"
            class_text = f"{stu.classroom} ({stu.grade}. Snf)"

            name_lbl = ctk.CTkLabel(
                content_frame, 
                text=name_text, 
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#FFFFFF" if not is_selected else "#000000",
                anchor="w"
            )
            name_lbl.pack(anchor="w")

            badge_lbl = ctk.CTkLabel(
                content_frame,
                text=class_text,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=grade_color if not is_selected else "#000000",
                anchor="w"
            )
            badge_lbl.pack(anchor="w")
        else:
            empty_lbl = ctk.CTkLabel(
                content_frame,
                text="[ BOŞ ]",
                font=ctk.CTkFont(size=10, slant="italic"),
                text_color="#666666" if not is_selected else "#000000"
            )
            empty_lbl.pack(expand=True)

        def toggle_disable(s):
            s.is_disabled = not s.is_disabled
            if s.is_disabled:
                s.student = None
            self.on_update()
            self.render_room_plan()

        def bind_click(w):
            w.bind("<Button-1>", lambda e, s=seat: self.on_seat_clicked(s))
            w.bind("<Button-3>", lambda e, s=seat: toggle_disable(s))
            for child in w.winfo_children():
                bind_click(child)

        bind_click(card)
