"""
Demo seed data — 3 babies with appointments across different stages.
Run: cd backend && python seed_demo.py
Safe to re-run (skips if demo data already exists).
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import date
from dateutil.relativedelta import relativedelta
import uuid

from app.database import engine, SessionLocal, Base
from app.models import NPUser, Baby, Appointment

Base.metadata.create_all(bind=engine)
db = SessionLocal()

np_user = db.query(NPUser).filter(NPUser.username == "np_admin").first()
if not np_user:
    print("NP user not found — run seed.py first.")
    db.close()
    sys.exit(1)

existing = db.query(Baby).filter(Baby.name.in_(["陳小明", "林小花", "王小寶"])).count()
if existing:
    print(f"Demo babies already exist ({existing} found). Skipping.")
    db.close()
    sys.exit(0)


def make_baby(name, gender, birth_date, parent_name, parent_email, parent_phone, notes=""):
    full_moon = birth_date + relativedelta(months=1)
    return Baby(
        name=name,
        gender=gender,
        birth_date=birth_date,
        full_moon_date=full_moon,
        parent_name=parent_name,
        parent_email=parent_email,
        parent_phone=parent_phone,
        view_token=str(uuid.uuid4()),
        notes=notes,
        created_by=np_user.id,
    )


def make_appt(baby, appt_date, day_of_week, week_number,
              session_id, doctor, exam_type, time_slot, slot_type, notes=""):
    return Appointment(
        baby=baby,
        appointment_date=appt_date,
        day_of_week=day_of_week,
        week_number=week_number,
        session_id=session_id,
        doctor=doctor,
        exam_type=exam_type,
        time_slot=time_slot,
        slot_type=slot_type,
        notes=notes,
        created_by=np_user.id,
    )


# ── Baby 1：陳小明 ────────────────────────────────────────────────────
# 出生 2026-02-20，滿月 2026-03-20，目前進行中（約第 1-2 週）
baby1 = make_baby(
    name="陳小明",
    gender="male",
    birth_date=date(2026, 2, 20),
    parent_name="陳大明",
    parent_email="demo1@example.com",
    parent_phone="0912-345-678",
    notes="早產 36 週，需追蹤心臟",
)
db.add(baby1)
db.flush()

db.add_all([
    # Week 1 - Thu 2026-03-26
    make_appt(baby1, date(2026, 3, 26), "Thursday", 1,
              "thu_xwy_heart", "許瑋育", "心超", "09:00", "fixed"),
    # Week 2 - Tue 2026-03-31
    make_appt(baby1, date(2026, 3, 31), "Tuesday", 2,
              "tue_lxy_heart", "李昕晏", "腸子心超", "10:00", "fixed"),
    # Week 3 - Thu 2026-04-09
    make_appt(baby1, date(2026, 4, 9), "Thursday", 3,
              "thu_hsy_abd", "黃師爺", "腹腎", "10:00", "fixed"),
])

# ── Baby 2：林小花 ────────────────────────────────────────────────────
# 出生 2026-01-15，滿月 2026-02-15，目前第 6 週進行中
baby2 = make_baby(
    name="林小花",
    gender="female",
    birth_date=date(2026, 1, 15),
    parent_name="林大明",
    parent_email="demo2@example.com",
    parent_phone="0923-456-789",
)
db.add(baby2)
db.flush()

db.add_all([
    # Week 1 - Thu 2026-02-19（已完成）
    make_appt(baby2, date(2026, 2, 19), "Thursday", 1,
              "thu_xwy_heart", "許瑋育", "心超", "09:05", "fixed"),
    # Week 2 - Tue 2026-02-24（已完成）
    make_appt(baby2, date(2026, 2, 24), "Tuesday", 2,
              "tue_xsz_abd", "徐碩澤", "腹腎骨", "walk-in", "walk_in"),
    # Week 4 - Wed 2026-03-11（已完成）
    make_appt(baby2, date(2026, 3, 11), "Wednesday", 4,
              "wed_xwy_heart_follow", "許瑋育", "心超追蹤", "14:00", "fixed"),
    # Week 6 - Thu 2026-03-26（今天）
    make_appt(baby2, date(2026, 3, 26), "Thursday", 6,
              "thu_hsy_abd", "黃師爺", "腹腎", "10:06", "fixed"),
    # Week 7 - Fri 2026-04-03（待排）
    make_appt(baby2, date(2026, 4, 3), "Friday", 7,
              "fri_hzm_heart", "何子明", "心超", "14:12", "fixed"),
])

# ── Baby 3：王小寶 ────────────────────────────────────────────────────
# 出生 2025-12-10，滿月 2026-01-10，已完成所有追蹤
baby3 = make_baby(
    name="王小寶",
    gender="male",
    birth_date=date(2025, 12, 10),
    parent_name="王小美",
    parent_email="demo3@example.com",
    parent_phone="0934-567-890",
    notes="斜頸追蹤完畢，無需再回診",
)
db.add(baby3)
db.flush()

db.add_all([
    # Week 1 - Thu 2026-01-15
    make_appt(baby3, date(2026, 1, 15), "Thursday", 1,
              "thu_xwy_heart", "許瑋育", "心超", "09:00", "fixed"),
    # Week 2 - Tue 2026-01-20
    make_appt(baby3, date(2026, 1, 20), "Tuesday", 2,
              "tue_xsz_abd", "徐碩澤", "腹腎骨", "walk-in", "walk_in"),
    # Week 3 - Wed 2026-01-28（斜頸）
    make_appt(baby3, date(2026, 1, 28), "Wednesday", 3,
              "wed_xlm_tort", "巡講盟", "斜頸", "12:30", "fixed"),
    # Week 4 - Thu 2026-02-05
    make_appt(baby3, date(2026, 2, 5), "Thursday", 4,
              "thu_hsy_abd", "黃師爺", "腹腎", "10:00", "fixed"),
    # Week 6 - Wed 2026-02-18（心超追蹤）
    make_appt(baby3, date(2026, 2, 18), "Wednesday", 6,
              "wed_xwy_heart_follow", "許瑋育", "心超追蹤", "14:06", "fixed"),
    # Week 8 - Fri 2026-03-06
    make_appt(baby3, date(2026, 3, 6), "Friday", 8,
              "fri_hzm_heart", "何子明", "心超", "14:00", "fixed"),
])

db.commit()
db.close()
print("Demo data created: 陳小明, 林小花, 王小寶 (3 babies, 14 appointments)")
