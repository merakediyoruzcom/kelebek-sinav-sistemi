"""
Kelebek (Butterfly) Sınav Dağıtım Motoru
Akıllı kısıt optimizasyonu ve çapraz kural algoritması
MEB 2026 Kelebek Sınav Uygulama Rehberi standartlarına tam uyumlu
"""
import random
from collections import defaultdict
from typing import List, Dict, Tuple, Optional, Any
from core.models import Student, Room, Seat

class KelebekDistributor:
    def __init__(self, students: List[Student], rooms: List[Room], seed: Optional[int] = None):
        self.students = list(students)
        self.rooms = list(rooms)
        self.random = random.Random(seed if seed is not None else 42)
        self.logs: List[str] = []
        self.conflicts: List[Dict[str, Any]] = []

    def distribute(self) -> Tuple[bool, List[str], List[Dict[str, Any]]]:
        """
        Kelebek yerleşim algoritmasını çalıştırır.
        """
        self.logs = []
        self.conflicts = []

        # 1. Gerçek Kullanılabilir Kapasite Kontrolü (Rehber Madde 2.2 ve 3)
        usable_capacity = sum(r.capacity for r in self.rooms)
        total_students = len(self.students)

        if total_students == 0:
            self.logs.append("Hata: Dağıtılacak öğrenci bulunmuyor!")
            return False, self.logs, self.conflicts

        if usable_capacity < total_students:
            self.logs.append(f"Kapasite Yetersiz: Toplam {total_students} öğrenci var fakat kullanılabilir sıra kapasitesi {usable_capacity}!")
            return False, self.logs, self.conflicts

        # Kilitli (Özel eğitim tedbirli) öğrencileri belirle ve onları havuzdan çıkar
        already_placed_ids = set()
        for room in self.rooms:
            for seat in room.seats:
                if seat.is_locked and seat.student:
                    already_placed_ids.add(seat.student.id)
                elif not seat.is_locked:
                    seat.student = None

        students_to_place = [s for s in self.students if s.id not in already_placed_ids]

        # 2. Öğrencileri seviyelerine ve sınıflarına göre grupla
        grade_class_map = defaultdict(lambda: defaultdict(list))
        for stu in students_to_place:
            grade_class_map[stu.grade][stu.classroom].append(stu)

        # Her sınıf listesini kendi içinde karıştır
        for grade in grade_class_map:
            for c_name in grade_class_map[grade]:
                self.random.shuffle(grade_class_map[grade][c_name])

        grades = sorted(list(grade_class_map.keys()))
        self.logs.append(f"Sınava Girecek Seviyeler: {', '.join(f'{g}. Sınıf' for g in grades)}")

        # Çapraz eşleştirme grupları oluştur:
        pool_A_grades = []
        pool_B_grades = []

        if set(grades) == {9, 10, 11, 12}:
            pool_A_grades = [9, 12]
            pool_B_grades = [11, 10]
        elif len(grades) >= 2:
            for i, g in enumerate(grades):
                if i % 2 == 0:
                    pool_A_grades.append(g)
                else:
                    pool_B_grades.append(g)
        else:
            pool_A_grades = grades
            pool_B_grades = grades

        # Öğrenci havuzları (Sıralı seçim için kuyruklar)
        class_queues = {}
        for g in grades:
            class_queues[g] = {c: list(stus) for c, stus in grade_class_map[g].items()}

        def get_next_student(grade_candidates: List[int], forbidden_class: Optional[str] = None) -> Optional[Student]:
            """Belirtilen seviyeler arasından ve yasaklı olmayan sınıftan en dengeli öğrenciyi seçer."""
            valid_options = []
            for g in grade_candidates:
                if g not in class_queues:
                    continue
                for c_name, stus in class_queues[g].items():
                    if stus:
                        is_forbidden = (forbidden_class is not None and c_name == forbidden_class)
                        valid_options.append((is_forbidden, len(stus), g, c_name))

            if not valid_options:
                return None

            valid_options.sort(key=lambda x: (x[0], -x[1]))
            chosen_forbidden, _, chosen_g, chosen_c = valid_options[0]

            return class_queues[chosen_g][chosen_c].pop(0)

        # 3. Salonlara ve sıralara göre yerleşim
        assigned_count = len(already_placed_ids)

        for room in self.rooms:
            desks = defaultdict(dict)
            for seat in room.seats:
                desks[seat.desk_no][seat.position] = seat

            sorted_desk_nos = sorted(desks.keys())

            for d_no in sorted_desk_nos:
                desk_seats = desks[d_no]

                if "Sol" in desk_seats and "Sağ" in desk_seats:
                    seat_l = desk_seats["Sol"]
                    seat_r = desk_seats["Sağ"]

                    # Hedef seviyeler
                    if d_no % 2 == 1:
                        target_left_grades = pool_A_grades
                        target_right_grades = pool_B_grades
                    else:
                        target_left_grades = pool_B_grades
                        target_right_grades = pool_A_grades

                    # Sol koltuk atama
                    if not seat_l.is_disabled and not seat_l.is_locked:
                        stu_left = get_next_student(target_left_grades) or get_next_student(pool_A_grades + pool_B_grades)
                        if stu_left:
                            seat_l.student = stu_left
                            assigned_count += 1

                    # Sağ koltuk atama
                    if not seat_r.is_disabled and not seat_r.is_locked:
                        forbidden_c = seat_l.student.classroom if (seat_l.student and not seat_l.is_disabled) else None
                        stu_right = get_next_student(target_right_grades, forbidden_class=forbidden_c) or get_next_student(pool_A_grades + pool_B_grades, forbidden_class=forbidden_c)
                        if stu_right:
                            seat_r.student = stu_right
                            assigned_count += 1

                elif "Tekli" in desk_seats:
                    seat_t = desk_seats["Tekli"]
                    if not seat_t.is_disabled and not seat_t.is_locked:
                        target_grades = pool_A_grades if d_no % 2 == 1 else pool_B_grades
                        stu = get_next_student(target_grades) or get_next_student(pool_A_grades + pool_B_grades)
                        if stu:
                            seat_t.student = stu
                            assigned_count += 1

                elif "Orta" in desk_seats:
                    seat_l = desk_seats["Sol"]
                    seat_m = desk_seats["Orta"]
                    seat_r = desk_seats["Sağ"]

                    if not seat_l.is_disabled and not seat_l.is_locked:
                        stu_l = get_next_student(pool_A_grades) or get_next_student(pool_A_grades + pool_B_grades)
                        if stu_l:
                            seat_l.student = stu_l
                            assigned_count += 1

                    forb_l = seat_l.student.classroom if (seat_l.student and not seat_l.is_disabled) else None
                    if not seat_m.is_disabled and not seat_m.is_locked:
                        stu_m = get_next_student(pool_B_grades, forbidden_class=forb_l) or get_next_student(pool_A_grades + pool_B_grades, forbidden_class=forb_l)
                        if stu_m:
                            seat_m.student = stu_m
                            assigned_count += 1

                    forb_m = seat_m.student.classroom if (seat_m.student and not seat_m.is_disabled) else None
                    if not seat_r.is_disabled and not seat_r.is_locked:
                        stu_r = get_next_student(pool_A_grades, forbidden_class=forb_m) or get_next_student(pool_A_grades + pool_B_grades, forbidden_class=forb_m)
                        if stu_r:
                            seat_r.student = stu_r
                            assigned_count += 1

        # 4. Kural İhlali / Çakışma Kontrolü
        self.detect_conflicts()

        self.logs.append(f"Dağıtım Tamamlandı: {assigned_count} / {total_students} öğrenci salonlara yerleştirildi.")
        if self.conflicts:
            self.logs.append(f"Dikkat: {len(self.conflicts)} adet olası kural uyarısı tespit edildi.")
        else:
            self.logs.append("Mükemmel: Hiçbir yan yana çakışma bulunmuyor, tüm kurallar sağlandı.")

        return True, self.logs, self.conflicts

    def detect_conflicts(self) -> List[Dict[str, Any]]:
        """
        Tüm salonlardaki oturma düzenini tarar ve kural ihlallerini belirler.
        """
        self.conflicts = []

        for room in self.rooms:
            desks = defaultdict(dict)
            for seat in room.seats:
                if not seat.is_disabled:
                    desks[seat.desk_no][seat.position] = seat

            # 1. Yan yana kontrolü
            for d_no, positions in desks.items():
                occupied = [seat for seat in positions.values() if seat.student]
                if len(occupied) >= 2:
                    for i in range(len(occupied)):
                        for j in range(i + 1, len(occupied)):
                            s1 = occupied[i].student
                            s2 = occupied[j].student
                            if s1.classroom == s2.classroom:
                                self.conflicts.append({
                                    "room_id": room.id,
                                    "room_name": room.name,
                                    "desk_no": d_no,
                                    "type": "AYNI ŞUBE YAN YANA",
                                    "severity": "Yüksek",
                                    "desc": f"{room.name} Sıra {d_no}: {s1.name} ({s1.classroom}) ve {s2.name} ({s2.classroom}) aynı sırada!",
                                    "seat_ids": [occupied[i].seat_id, occupied[j].seat_id]
                                })
                            elif s1.grade == s2.grade:
                                self.conflicts.append({
                                    "room_id": room.id,
                                    "room_name": room.name,
                                    "desk_no": d_no,
                                    "type": "AYNI SEVİYE YAN YANA",
                                    "severity": "Orta",
                                    "desc": f"{room.name} Sıra {d_no}: {s1.name} ({s1.classroom}) ve {s2.name} ({s2.classroom}) aynı seviye ({s1.grade}. sınıf)!",
                                    "seat_ids": [occupied[i].seat_id, occupied[j].seat_id]
                                })

        return self.conflicts

    @staticmethod
    def swap_seats(room1: Room, seat_id1: str, room2: Room, seat_id2: str) -> bool:
        """İki koltuk arasındaki öğrencileri birbiriyle takas eder (Manuel düzenleme)."""
        seat1 = next((s for s in room1.seats if s.seat_id == seat_id1), None)
        seat2 = next((s for s in room2.seats if s.seat_id == seat_id2), None)

        if not seat1 or not seat2:
            return False

        if seat1.is_disabled or seat2.is_disabled:
            return False

        # Takas
        seat1.student, seat2.student = seat2.student, seat1.student
        return True
