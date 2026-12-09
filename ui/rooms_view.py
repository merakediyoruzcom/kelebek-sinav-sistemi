"""
Salon ve Sınav Ayarları Ekranı
Sınav bilgileri, salon kapasiteleri ve sıra yapılandırması
"""
import customtkinter as ctk
from tkinter import messagebox, ttk
from typing import List, Callable
from core.models import Room, ExamSession, Student

class RoomsView(ctk.CTkFrame):
    def __init__(
        self, 
        master, 
        get_rooms: Callable[[], List[Room]], 
        set_rooms: Callable[[List[Room]], None],
        get_session: Callable[[], ExamSession],
        set_session: Callable[[ExamSession], None],
        get_students: Callable[[], List[Student]],
        on_update: Callable[[], None]
    ):
        super().__init__(master, fg_color="transparent")
        self.get_rooms = get_rooms
        self.set_rooms = set_rooms
        self.get_session = get_session
        self.set_session = set_session
        self.get_students = get_students
        self.on_update = on_update

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        # 1. SINAV BİLGİLERİ PANELİ
        session_frame = ctk.CTkFrame(self, corner_radius=10)
        session_frame.pack(fill="x", padx=15, pady=(10, 10))

        s_title = ctk.CTkLabel(
            session_frame, 
            text="📝 Sınav Oturumu Bilgileri", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        s_title.pack(anchor="w", padx=15, pady=(10, 5))

        # Giriş alanları grid
        grid_frame = ctk.CTkFrame(session_frame, fg_color="transparent")
        grid_frame.pack(fill="x", padx=15, pady=(0, 10))
        grid_frame.columnconfigure((0, 1, 2, 3), weight=1)

        # Okul Adı
        ctk.CTkLabel(grid_frame, text="Okul Adı:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.school_entry = ctk.CTkEntry(grid_frame)
        self.school_entry.grid(row=1, column=0, sticky="ew", padx=5, pady=2)

        # Sınav Başlığı
        ctk.CTkLabel(grid_frame, text="Sınav Başlığı:").grid(row=0, column=1, sticky="w", padx=5, pady=2)
        self.title_entry = ctk.CTkEntry(grid_frame)
        self.title_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=2)

        # Tarih
        ctk.CTkLabel(grid_frame, text="Sınav Tarihi:").grid(row=0, column=2, sticky="w", padx=5, pady=2)
        self.date_entry = ctk.CTkEntry(grid_frame)
        self.date_entry.grid(row=1, column=2, sticky="ew", padx=5, pady=2)

        # Saat / Ders
        ctk.CTkLabel(grid_frame, text="Saat / Dersler:").grid(row=0, column=3, sticky="w", padx=5, pady=2)
        self.time_courses_entry = ctk.CTkEntry(grid_frame)
        self.time_courses_entry.grid(row=1, column=3, sticky="ew", padx=5, pady=2)

        # Sürüm No (Rehber Adım 7)
        ctk.CTkLabel(grid_frame, text="Plan Sürüm No (Versiyon):").grid(row=0, column=4, sticky="w", padx=5, pady=2)
        self.version_entry = ctk.CTkEntry(grid_frame, width=90)
        self.version_entry.grid(row=1, column=4, sticky="ew", padx=5, pady=2)

        # Kaydet Butonu
        save_session_btn = ctk.CTkButton(
            session_frame,
            text="💾 Sınav Bilgilerini Güncelle",
            command=self.save_session_info,
            height=30,
            fg_color="#1F6AA5"
        )
        save_session_btn.pack(anchor="e", padx=15, pady=(0, 10))

        # 2. SALON YÖNETİMİ PANELİ
        rooms_header_frame = ctk.CTkFrame(self, corner_radius=10)
        rooms_header_frame.pack(fill="x", padx=15, pady=(0, 10))

        r_title = ctk.CTkLabel(
            rooms_header_frame, 
            text="🏫 Sınav Salonları (Derslikler)", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        r_title.pack(side="left", padx=15, pady=10)

        # Kapasite Göstergesi
        self.capacity_label = ctk.CTkLabel(
            rooms_header_frame,
            text="Toplam Kapasite: 0 / 0 Öğrenci",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.capacity_label.pack(side="right", padx=15, pady=10)

        # Salon Aksiyon Butonları
        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.pack(fill="x", padx=15, pady=(0, 8))

        add_room_btn = ctk.CTkButton(
            action_frame, 
            text="➕ Yeni Salon Ekle", 
            command=self.open_add_room_dialog,
            fg_color="#2E7D32", 
            hover_color="#1B5E20",
            height=32
        )
        add_room_btn.pack(side="left", padx=5)

        auto_rooms_btn = ctk.CTkButton(
            action_frame, 
            text="⚡ Toplu Salon Oluştur (Hızlı)", 
            command=self.open_auto_rooms_dialog,
            fg_color="#F57C00", 
            hover_color="#E65100",
            height=32
        )
        auto_rooms_btn.pack(side="left", padx=5)

        delete_room_btn = ctk.CTkButton(
            action_frame, 
            text="🗑️ Seçili Salonu Sil", 
            command=self.delete_selected_room,
            fg_color="#C62828", 
            hover_color="#8E0000",
            height=32
        )
        delete_room_btn.pack(side="left", padx=5)

        clear_all_rooms_btn = ctk.CTkButton(
            action_frame, 
            text="Tüm Salonları Temizle", 
            command=self.clear_all_rooms,
            fg_color="#555555", 
            hover_color="#333333",
            height=32
        )
        clear_all_rooms_btn.pack(side="left", padx=5)

        # Salonlar Tablosu
        table_container = ctk.CTkFrame(self, corner_radius=10)
        table_container.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        columns = ("id", "name", "columns", "desks", "type", "capacity")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", height=10)
        
        self.tree.heading("id", text="Salon No")
        self.tree.heading("name", text="Salon Adı")
        self.tree.heading("columns", text="Sıra Grubu / Sütun")
        self.tree.heading("desks", text="Sıra / Derinlik")
        self.tree.heading("type", text="Sıra Düzeni")
        self.tree.heading("capacity", text="Kapasite")

        self.tree.column("id", width=90, anchor="center")
        self.tree.column("name", width=250, anchor="w")
        self.tree.column("columns", width=140, anchor="center")
        self.tree.column("desks", width=140, anchor="center")
        self.tree.column("type", width=140, anchor="center")
        self.tree.column("capacity", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=10)

    def save_session_info(self):
        sess = self.get_session()
        sess.school_name = self.school_entry.get().strip() or "Çatalca Anadolu Lisesi"
        sess.title = self.title_entry.get().strip() or "Ortak Sınavlar"
        sess.date = self.date_entry.get().strip() or "12.11.2026"
        sess.courses = self.time_courses_entry.get().strip() or "Ortak Dersler"
        sess.version = self.version_entry.get().strip() or "v1.0"
        self.set_session(sess)
        messagebox.showinfo("Başarılı", f"Sınav oturumu bilgileri kaydedildi (Sürüm: {sess.version}).")

    def refresh(self):
        sess = self.get_session()
        self.school_entry.delete(0, "end")
        self.school_entry.insert(0, sess.school_name)
        
        self.title_entry.delete(0, "end")
        self.title_entry.insert(0, sess.title)

        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, sess.date)

        self.time_courses_entry.delete(0, "end")
        self.time_courses_entry.insert(0, f"{sess.time} - {sess.courses}")

        self.version_entry.delete(0, "end")
        self.version_entry.insert(0, getattr(sess, "version", "v1.0"))

        self._populate_tree()
        self._update_capacity()

    def _update_capacity(self):
        rooms = self.get_rooms()
        students = self.get_students()
        total_cap = sum(r.capacity for r in rooms)
        stu_count = len(students)

        if total_cap >= stu_count and stu_count > 0:
            self.capacity_label.configure(
                text=f"✅ Toplam Kapasite: {total_cap} Koltuk (Öğrenci: {stu_count} - YETERLİ)",
                text_color="#4CAF50"
            )
        elif total_cap < stu_count:
            self.capacity_label.configure(
                text=f"⚠️ Toplam Kapasite: {total_cap} Koltuk (Öğrenci: {stu_count} - {stu_count - total_cap} KİŞİ EKSİK!)",
                text_color="#E53935"
            )
        else:
            self.capacity_label.configure(
                text=f"Toplam Kapasite: {total_cap} Koltuk",
                text_color="#FFFFFF"
            )

    def _populate_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for room in self.get_rooms():
            self.tree.insert("", "end", iid=room.id, values=(
                room.id,
                room.name,
                f"{room.column_groups} Grup",
                f"{room.desks_per_column} Sıra",
                room.desk_type,
                f"{room.capacity} Kişi"
            ))

    def open_add_room_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Yeni Salon Ekle")
        dialog.geometry("380x360")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Salon Adı:", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=20, pady=(15, 2))
        name_entry = ctk.CTkEntry(dialog, placeholder_text="Örn: Salon 1 (9-A)")
        name_entry.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkLabel(dialog, text="Sıra Grubu / Sütun Sayısı:").pack(anchor="w", padx=20, pady=(0, 2))
        cols_entry = ctk.CTkEntry(dialog)
        cols_entry.insert(0, "3")
        cols_entry.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkLabel(dialog, text="Her Gruptaki Sıra Sayısı (Derinlik):").pack(anchor="w", padx=20, pady=(0, 2))
        desks_entry = ctk.CTkEntry(dialog)
        desks_entry.insert(0, "5")
        desks_entry.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkLabel(dialog, text="Sıra Düzeni:").pack(anchor="w", padx=20, pady=(0, 2))
        type_combo = ctk.CTkComboBox(dialog, values=["2'li Sıra", "Tekli Sıra", "3'lü Sıra"])
        type_combo.set("2'li Sıra")
        type_combo.pack(fill="x", padx=20, pady=(0, 20))

        def on_add():
            name = name_entry.get().strip()
            if not name:
                messagebox.showwarning("Uyarı", "Lütfen salon adını girin.", parent=dialog)
                return

            try:
                cols = int(cols_entry.get().strip())
                desks = int(desks_entry.get().strip())
                desk_type = type_combo.get()
            except ValueError:
                messagebox.showerror("Hata", "Lütfen sayısal değerler girin.", parent=dialog)
                return

            rooms = self.get_rooms()
            new_id = f"Salon_{len(rooms) + 1}"
            room = Room(id=new_id, name=name, column_groups=cols, desks_per_column=desks, desk_type=desk_type)
            room.generate_seats()
            rooms.append(room)
            self.set_rooms(rooms)
            self.refresh()
            self.on_update()
            dialog.destroy()

        ctk.CTkButton(dialog, text="Ekle", command=on_add, fg_color="#2E7D32").pack(fill="x", padx=20, pady=(0, 10))

    def open_auto_rooms_dialog(self):
        """Öğrenci sayısına göre hızlıca otomatik salonlar üretir."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Toplu Salon Oluştur")
        dialog.geometry("380x280")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Kaç adet salon oluşturulsun?", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=20, pady=(15, 2))
        count_entry = ctk.CTkEntry(dialog)
        count_entry.insert(0, "6")
        count_entry.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkLabel(dialog, text="Salon Başına Kapasite:").pack(anchor="w", padx=20, pady=(0, 2))
        cap_combo = ctk.CTkComboBox(dialog, values=["30 Kişilik (3 sütun x 5 sıra x 2'li)", "24 Kişilik (3 sütun x 4 sıra x 2'li)", "36 Kişilik (3 sütun x 6 sıra x 2'li)"])
        cap_combo.set("30 Kişilik (3 sütun x 5 sıra x 2'li)")
        cap_combo.pack(fill="x", padx=20, pady=(0, 20))

        def on_create():
            try:
                count = int(count_entry.get().strip())
            except ValueError:
                messagebox.showerror("Hata", "Lütfen geçerli bir sayı girin.", parent=dialog)
                return

            sel = cap_combo.get()
            if "36" in sel:
                cols, desks = 3, 6
            elif "24" in sel:
                cols, desks = 3, 4
            else:
                cols, desks = 3, 5

            rooms = self.get_rooms()
            start_num = len(rooms) + 1
            for i in range(count):
                r_num = start_num + i
                r = Room(
                    id=f"Salon_{r_num}",
                    name=f"Salon {r_num}",
                    column_groups=cols,
                    desks_per_column=desks,
                    desk_type="2'li Sıra"
                )
                r.generate_seats()
                rooms.append(r)

            self.set_rooms(rooms)
            self.refresh()
            self.on_update()
            dialog.destroy()
            messagebox.showinfo("Başarılı", f"{count} adet salon başarıyla oluşturuldu!")

        ctk.CTkButton(dialog, text="Toplu Oluştur", command=on_create, fg_color="#F57C00").pack(fill="x", padx=20, pady=(0, 10))

    def delete_selected_room(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Bilgi", "Lütfen silmek istediğiniz salonu seçin.")
            return

        room_id = selected[0]
        rooms = [r for r in self.get_rooms() if r.id != room_id]
        self.set_rooms(rooms)
        self.refresh()
        self.on_update()

    def clear_all_rooms(self):
        if not self.get_rooms():
            return
        if messagebox.askyesno("Onay", "Tüm salonları silmek istediğinize emin misiniz?"):
            self.set_rooms([])
            self.refresh()
            self.on_update()
