"""
Kelebek Sınav Dağıtım Sistemi - Veri Modelleri
MEB 2026 Kelebek Sınav Uygulama Rehberi standartlarına tam uyumlu
"""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

@dataclass
class Student:
    number: str                # Öğrenci No
    name: str                  # Ad Soyad
    grade: int                 # Seviye (9, 10, 11, 12)
    classroom: str             # Şube (9-A, 10-B vs.)
    gender: str = ""           # Cinsiyet (K / E)
    special_needs: str = ""    # Özel Eğitim / RAM Sınav Tedbiri (Rehber Madde 7)
    id: str = ""

    def __post_init__(self):
        if not self.id:
            self.id = f"{self.classroom}_{self.number}"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "number": self.number,
            "name": self.name,
            "grade": self.grade,
            "classroom": self.classroom,
            "gender": self.gender,
            "special_needs": self.special_needs
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Student":
        return cls(
            number=str(data.get("number", "")),
            name=str(data.get("name", "")),
            grade=int(data.get("grade", 9)),
            classroom=str(data.get("classroom", "")),
            gender=str(data.get("gender", "")),
            special_needs=str(data.get("special_needs", "")),
            id=str(data.get("id", ""))
        )


@dataclass
class Seat:
    seat_id: str               # Benzersiz koltuk kimliği: örn "Salon_1_C1_R1_Sol"
    room_id: str               # Ait olduğu salon
    column_group: int          # Sıra Dizisi / Sütun (1: Sol/Cam, 2: Orta, 3: Kapı)
    desk_index: int            # Dizideki sıra sırası (1, 2, 3...)
    desk_no: int               # Salondaki genel sıra numarası (1, 2, 3...)
    position: str              # "Sol", "Sağ", "Tekli", "Orta"
    student: Optional[Student] = None
    is_disabled: bool = False  # Arızalı / Kullanım Dışı / Boş bırakılacak sıra (Rehber Madde 2.2 & 3)
    is_locked: bool = False    # Özel tedbirli öğrenci için kilitli sıra (Rehber Madde 7)
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "seat_id": self.seat_id,
            "room_id": self.room_id,
            "column_group": self.column_group,
            "desk_index": self.desk_index,
            "desk_no": self.desk_no,
            "position": self.position,
            "student": self.student.to_dict() if self.student else None,
            "is_disabled": self.is_disabled,
            "is_locked": self.is_locked,
            "notes": self.notes
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Seat":
        stu_data = data.get("student")
        return cls(
            seat_id=data["seat_id"],
            room_id=data["room_id"],
            column_group=data.get("column_group", 1),
            desk_index=data.get("desk_index", 1),
            desk_no=data.get("desk_no", 1),
            position=data.get("position", "Sol"),
            student=Student.from_dict(stu_data) if stu_data else None,
            is_disabled=bool(data.get("is_disabled", False)),
            is_locked=bool(data.get("is_locked", False)),
            notes=str(data.get("notes", ""))
        )


@dataclass
class Room:
    id: str
    name: str                           # Salon Adı: "Salon 1 (9-A)", "Salon 2 (Fizik Lab)"
    column_groups: int = 3              # Sütun grubu sayısı (örn. 3 grup: Pencere, Orta, Kapı)
    desks_per_column: int = 5           # Her gruptaki sıra sayısı (örn. 5 sıra)
    desk_type: str = "2'li Sıra"        # "2'li Sıra", "Tekli Sıra", "3'lü Sıra"
    seats: List[Seat] = field(default_factory=list)

    def generate_seats(self):
        """Salon yapılandırmasına göre koltukları otomatik oluşturur."""
        self.seats = []
        positions = ["Sol", "Sağ"]
        if self.desk_type == "Tekli Sıra":
            positions = ["Tekli"]
        elif self.desk_type == "3'lü Sıra":
            positions = ["Sol", "Orta", "Sağ"]

        global_desk_counter = 1
        for col in range(1, self.column_groups + 1):
            for row in range(1, self.desks_per_column + 1):
                desk_num = global_desk_counter
                global_desk_counter += 1
                for pos in positions:
                    seat_id = f"{self.id}_C{col}_R{row}_{pos}"
                    self.seats.append(Seat(
                        seat_id=seat_id,
                        room_id=self.id,
                        column_group=col,
                        desk_index=row,
                        desk_no=desk_num,
                        position=pos,
                        student=None,
                        is_disabled=False,
                        is_locked=False
                    ))

    @property
    def capacity(self) -> int:
        """Kullanılabilir gerçek oturma kapasitesi (arızalı/boş sıralar hariç)."""
        return sum(1 for s in self.seats if not s.is_disabled)

    @property
    def total_seats_count(self) -> int:
        return len(self.seats)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "column_groups": self.column_groups,
            "desks_per_column": self.desks_per_column,
            "desk_type": self.desk_type,
            "seats": [s.to_dict() for s in self.seats]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Room":
        room = cls(
            id=data["id"],
            name=data["name"],
            column_groups=data.get("column_groups", 3),
            desks_per_column=data.get("desks_per_column", 5),
            desk_type=data.get("desk_type", "2'li Sıra"),
            seats=[Seat.from_dict(s) for s in data.get("seats", [])]
        )
        return room


@dataclass
class ExamSession:
    title: str = "2026-2027 Eğitim Öğretim Yılı 1. Dönem 1. Ortak Sınavları"
    school_name: str = "Çatalca Anadolu Lisesi"
    date: str = "12.11.2026"
    time: str = "09:40 (3. Ders)"
    courses: str = "Türk Dili ve Edebiyatı / Matematik"
    note: str = "Sınav süresi 40 dakikadır. Başarılar dileriz."
    version: str = "v1.0"               # Rehber Adım 7: Çıktılara sürüm numarası verme
    session_code: str = "OTURUM-1"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "school_name": self.school_name,
            "date": self.date,
            "time": self.time,
            "courses": self.courses,
            "note": self.note,
            "version": self.version,
            "session_code": self.session_code
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExamSession":
        return cls(
            title=data.get("title", ""),
            school_name=data.get("school_name", ""),
            date=data.get("date", ""),
            time=data.get("time", ""),
            courses=data.get("courses", ""),
            note=data.get("note", ""),
            version=data.get("version", "v1.0"),
            session_code=data.get("session_code", "OTURUM-1")
        )
