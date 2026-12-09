"""
Öğrenci ve Şube Yönetimi Ekranı
e-Okul Excel yükleme, arama ve istatistikler
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox, ttk
import tkinter as tk
from typing import List, Callable
from collections import Counter
from core.models import Student
from core.excel_handler import ExcelHandler

class StudentsView(ctk.CTkFrame):
    def __init__(self, master, get_students: Callable[[], List[Student]], set_students: Callable[[List[Student]], None], on_update: Callable[[], None]):
        super().__init__(master, fg_color="transparent")
        self.get_students = get_students
        self.set_students = set_students
        self.on_update = on_update

        self.filtered_students: List[Student] = []

        self._build_ui()
        self.refresh_table()

    def _build_ui(self):
        # Üst Panel: Başlık ve Butonlar
        top_frame = ctk.CTkFrame(self, corner_radius=10)
        top_frame.pack(fill="x", padx=15, pady=(10, 10))

        title_label = ctk.CTkLabel(
            top_frame, 
            text="👥 Öğrenci ve Şube Listesi", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(side="left", padx=15, pady=12)

        # Butonlar
        btn_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        btn_frame.pack(side="right", padx=10, pady=10)

        import_btn = ctk.CTkButton(
            btn_frame, 
            text="📥 e-Okul Excel Yükle", 
            command=self.import_excel,
            fg_color="#1F6AA5",
            hover_color="#144A75",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=34
        )
        import_btn.pack(side="left", padx=5)

        sample_btn = ctk.CTkButton(
            btn_frame, 
            text="📄 Örnek Şablon Oluştur", 
            command=self.create_sample_excel,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            font=ctk.CTkFont(size=13),
            height=34
        )
        sample_btn.pack(side="left", padx=5)

        clear_btn = ctk.CTkButton(
            btn_frame, 
            text="🗑️ Listeyi Temizle", 
            command=self.clear_students,
            fg_color="#C62828",
            hover_color="#8E0000",
            font=ctk.CTkFont(size=13),
            height=34
        )
        clear_btn.pack(side="left", padx=5)

        # İstatistik Kartları
        self.stats_frame = ctk.CTkFrame(self, corner_radius=10)
        self.stats_frame.pack(fill="x", padx=15, pady=(0, 10))
        self.stats_label = ctk.CTkLabel(
            self.stats_frame,
            text="Toplam Öğrenci: 0 | Şubeler: -",
            font=ctk.CTkFont(size=14, weight="normal"),
            anchor="w"
        )
        self.stats_label.pack(side="left", padx=15, pady=10)

        # Arama ve Filtreleme
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.pack(fill="x", padx=15, pady=(0, 8))

        self.search_entry = ctk.CTkEntry(
            filter_frame, 
            placeholder_text="🔍 İsim, numara veya sınıf ara (örn. 104, Ahmet, 10-A)...",
            height=32
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda event: self.filter_students())

        # Tablo
        table_container = ctk.CTkFrame(self, corner_radius=10)
        table_container.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        columns = ("no", "name", "classroom", "grade", "gender")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", height=15)
        
        self.tree.heading("no", text="Öğrenci No")
        self.tree.heading("name", text="Adı Soyadı")
        self.tree.heading("classroom", text="Sınıf / Şube")
        self.tree.heading("grade", text="Sınıf Seviyesi")
        self.tree.heading("gender", text="Cinsiyet")

        self.tree.column("no", width=120, anchor="center")
        self.tree.column("name", width=300, anchor="w")
        self.tree.column("classroom", width=140, anchor="center")
        self.tree.column("grade", width=120, anchor="center")
        self.tree.column("gender", width=100, anchor="center")

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=10)

        # Treeview Stil ayarları
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                        background="#2b2b2b", 
                        foreground="#ffffff", 
                        fieldbackground="#2b2b2b",
                        font=('Arial', 10),
                        rowheight=26)
        style.configure("Treeview.Heading", 
                        background="#1f538d", 
                        foreground="#ffffff", 
                        font=('Arial', 10, 'bold'))
        style.map("Treeview", background=[('selected', '#144870')])

    def import_excel(self):
        file_path = filedialog.askopenfilename(
            title="e-Okul Excel Dosyası Seç",
            filetypes=[("Excel Dosyaları", "*.xlsx *.xls")]
        )
        if not file_path:
            return

        try:
            students, logs = ExcelHandler.parse_excel(file_path)
            if not students:
                messagebox.showwarning("Uyarı", "\n".join(logs))
                return

            self.set_students(students)
            self.refresh_table()
            self.on_update()
            messagebox.showinfo("Başarılı", f"Toplam {len(students)} öğrenci başarıyla içe aktarıldı!")
        except Exception as e:
            messagebox.showerror("Hata", f"Excel okunurken bir hata oluştu:\n{str(e)}")

    def create_sample_excel(self):
        file_path = filedialog.asksaveasfilename(
            title="Örnek e-Okul Şablonunu Kaydet",
            defaultextension=".xlsx",
            filetypes=[("Excel Dosyası", "*.xlsx")],
            initialfile="eOkul_Ornek_Ogrenci_Listesi.xlsx"
        )
        if not file_path:
            return

        try:
            ExcelHandler.create_sample_excel(file_path)
            messagebox.showinfo("Başarılı", f"Örnek şablon oluşturuldu:\n{file_path}\n\nBu dosyayı düzenleyip 'e-Okul Excel Yükle' butonuyla sisteme aktarabilirsiniz.")
        except Exception as e:
            messagebox.showerror("Hata", f"Şablon oluşturulamadı:\n{str(e)}")

    def clear_students(self):
        if not self.get_students():
            return
        if messagebox.askyesno("Onay", "Tüm öğrenci listesini silmek istediğinize emin misiniz?"):
            self.set_students([])
            self.refresh_table()
            self.on_update()

    def filter_students(self):
        query = self.search_entry.get().strip().lower()
        all_stus = self.get_students()
        if not query:
            self.filtered_students = all_stus
        else:
            self.filtered_students = [
                s for s in all_stus 
                if query in s.name.lower() or query in s.number.lower() or query in s.classroom.lower()
            ]
        self._populate_tree()

    def refresh_table(self):
        all_stus = self.get_students()
        self.filtered_students = all_stus
        self._update_stats()
        self._populate_tree()

    def _update_stats(self):
        stus = self.get_students()
        total = len(stus)
        if total == 0:
            self.stats_label.configure(text="Sistemde henüz kayıtlı öğrenci yok. Excel dosyası yükleyebilir veya örnek şablonu kullanabilirsiniz.")
            return

        # Sınıflar ve sayılar
        class_counts = Counter(s.classroom for s in stus)
        grade_counts = Counter(s.grade for s in stus)

        grade_summary = ", ".join([f"{g}. Sınıf: {c}" for g, c in sorted(grade_counts.items())])
        self.stats_label.configure(text=f"📊 Toplam: {total} Öğrenci | {len(class_counts)} Şube | {grade_summary}")

    def _populate_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for s in self.filtered_students:
            self.tree.insert("", "end", values=(s.number, s.name, s.classroom, f"{s.grade}. Sınıf", s.gender or "-"))
