"""
Static clinic schedule for 民權院區 (2025).
This data never changes at runtime — update this file when the clinic changes its schedule.
"""
from datetime import datetime, timedelta
from typing import Literal


def _gen_slots(start: str, count: int, interval_minutes: int) -> list[str]:
    """Generate time slot strings from a start time."""
    t = datetime.strptime(start, "%H:%M")
    slots = []
    for _ in range(count):
        slots.append(t.strftime("%H:%M"))
        t += timedelta(minutes=interval_minutes)
    return slots


# Exam type constants
EXAM_HEART_ECHO = "心超"
EXAM_HEART_ECHO_FOLLOW = "心超追蹤"
EXAM_ABDOMINAL_KIDNEY_BONE = "腹腎骨"
EXAM_ABDOMINAL_KIDNEY = "腹腎"
EXAM_KIDNEY_ECHO = "腎超"
EXAM_TORTICOLLIS = "斜頸"
EXAM_INTESTINE_ECHO = "腸子心超"

EXAM_TYPE_LABELS = {
    EXAM_HEART_ECHO: "心超（心臟超音波）",
    EXAM_HEART_ECHO_FOLLOW: "心超追蹤",
    EXAM_ABDOMINAL_KIDNEY_BONE: "腹腎骨（腹部/腎臟/骨骼）",
    EXAM_ABDOMINAL_KIDNEY: "腹腎（腹部/腎臟）",
    EXAM_KIDNEY_ECHO: "腎超（腎臟超音波）",
    EXAM_TORTICOLLIS: "斜頸",
    EXAM_INTESTINE_ECHO: "腸子心超",
}

# Color coding per exam type (Tailwind CSS classes)
EXAM_TYPE_COLORS = {
    EXAM_HEART_ECHO: "bg-red-100 text-red-800 border-red-300",
    EXAM_HEART_ECHO_FOLLOW: "bg-orange-100 text-orange-800 border-orange-300",
    EXAM_ABDOMINAL_KIDNEY_BONE: "bg-blue-100 text-blue-800 border-blue-300",
    EXAM_ABDOMINAL_KIDNEY: "bg-cyan-100 text-cyan-800 border-cyan-300",
    EXAM_KIDNEY_ECHO: "bg-purple-100 text-purple-800 border-purple-300",
    EXAM_TORTICOLLIS: "bg-green-100 text-green-800 border-green-300",
    EXAM_INTESTINE_ECHO: "bg-pink-100 text-pink-800 border-pink-300",
}


# week_restriction values:
#   None         = every week
#   "1st_3rd"    = only 1st and 3rd occurrence of this weekday in the month
#   "even_week"  = only even ISO calendar weeks (bi-weekly)

CLINIC_SCHEDULE: dict[str, list[dict]] = {
    "Tuesday": [
        {
            "session_id": "tue_lxy_heart",
            "doctor": "李昕晏",
            "exam_type": EXAM_INTESTINE_ECHO,
            "location": "民權4診 2F",
            "time_range": ("10:00", "13:00"),
            "slot_type": "fixed",
            "slots": _gen_slots("10:00", 10, 20),
            "notes": "腸子心超",
            "week_restriction": None,
        },
        {
            "session_id": "tue_xsz_abd",
            "doctor": "徐碩澤",
            "exam_type": EXAM_ABDOMINAL_KIDNEY_BONE,
            "location": "民權午一診",
            "time_range": ("13:30", "17:00"),
            "slot_type": "walk_in",
            "max_walk_in": 35,
            "slots": [],
            "notes": "腹、腎、骨為主（全額可）",
            "week_restriction": None,
        },
    ],
    "Wednesday": [
        {
            "session_id": "wed_xlm_tort",
            "doctor": "巡講盟",
            "exam_type": EXAM_TORTICOLLIS,
            "location": "民權午四診 2F",
            "time_range": ("12:30", "13:00"),
            "slot_type": "fixed",
            "slots": ["12:30", "12:40", "12:50", "13:00"],
            "notes": "斜頸",
            "week_restriction": None,
        },
        {
            "session_id": "wed_xwy_heart_follow",
            "doctor": "許瑋育",
            "exam_type": EXAM_HEART_ECHO_FOLLOW,
            "location": "民權午一診",
            "time_range": ("14:00", "17:00"),
            "slot_type": "fixed",
            # 30 slots from 14:00, image shows ~6min intervals
            "slots": _gen_slots("14:00", 30, 6),
            "notes": "只做心超追蹤",
            "week_restriction": None,
        },
        {
            "session_id": "wed_ctc_kidney",
            "doctor": "陳泰蒼",
            "exam_type": EXAM_KIDNEY_ECHO,
            "location": "小民晚1診",
            "time_range": ("18:00", "21:00"),
            "slot_type": "walk_in",
            "max_walk_in": 5,
            "slots": [],
            "notes": "每月第1、3週，限約5位",
            "week_restriction": "1st_3rd",
        },
    ],
    "Thursday": [
        {
            "session_id": "thu_xsz_abd",
            "doctor": "徐碩澤",
            "exam_type": EXAM_ABDOMINAL_KIDNEY_BONE,
            "location": "小民早二診",
            "time_range": ("09:00", "12:30"),
            "slot_type": "walk_in",
            "max_walk_in": 35,
            "slots": [],
            "notes": "腹、腎、骨；門診直接做上限35人",
            "week_restriction": None,
        },
        {
            "session_id": "thu_xwy_heart",
            "doctor": "許瑋育",
            "exam_type": EXAM_HEART_ECHO,
            "location": "小民早一診",
            "time_range": ("09:00", "11:00"),
            "slot_type": "fixed",
            # From image: slots 1-23, starting 9:00, every 5min
            "slots": _gen_slots("09:00", 23, 5),
            "notes": "心超",
            "week_restriction": None,
        },
        {
            "session_id": "thu_hsy_abd",
            "doctor": "黃師爺",
            "exam_type": EXAM_ABDOMINAL_KIDNEY,
            "location": "民權里七診 2F",
            "time_range": ("10:00", "12:30"),
            "slot_type": "fixed",
            # 40 slots from 10:00, ~150min / 40 ≈ every 3-4min; image shows every ~3min
            "slots": _gen_slots("10:00", 40, 3),
            "notes": "腹、腎追蹤為主",
            "week_restriction": None,
        },
    ],
    "Friday": [
        {
            "session_id": "fri_xsz_abd",
            "doctor": "徐碩澤",
            "exam_type": EXAM_ABDOMINAL_KIDNEY_BONE,
            "location": "小民午四診",
            "time_range": ("13:30", "15:00"),
            "slot_type": "walk_in",
            "max_walk_in": 35,
            "slots": [],
            "notes": "腹、腎、骨（全額可）",
            "week_restriction": None,
        },
        {
            "session_id": "fri_hzm_heart",
            "doctor": "何子明",
            "exam_type": EXAM_HEART_ECHO,
            "location": "小民週週午一診",
            "time_range": ("14:00", "15:00"),
            "slot_type": "fixed",
            # 10 slots from 14:00, every 6min
            "slots": _gen_slots("14:00", 10, 6),
            "notes": "心超",
            "week_restriction": None,
        },
        {
            "session_id": "fri_lxy_heart",
            "doctor": "李昕晏",
            "exam_type": EXAM_HEART_ECHO,
            "location": "小民午二診",
            "time_range": ("15:00", "16:30"),
            "slot_type": "walk_in",
            "max_walk_in": 35,
            "slots": ["15:00", "15:30", "16:00", "16:30"],
            "notes": "一般門診可做心超，上限35人",
            "week_restriction": None,
        },
    ],
    "Saturday": [
        {
            "session_id": "sat_lxy_heart",
            "doctor": "李昕晏",
            "exam_type": EXAM_HEART_ECHO,
            "location": "小民雙週午七診",
            "time_range": ("14:00", "16:30"),
            "slot_type": "fixed",
            "slots": _gen_slots("14:00", 6, 30),
            "notes": "學童心超特診（雙週），可看診+打針",
            "week_restriction": "even_week",
        },
    ],
}

# Days that have NO clinic
NO_CLINIC_DAYS = {"Sunday", "Monday"}
