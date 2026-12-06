"""UNIMAP AI Assistant — ережеге негізделген көмекші (DEMO).

Бұл нақты нейрожелі емес: сұрақтағы кілт сөздерді танып, жауапты
мектептің SQLite базасындағы деректерден құрастырады.
"""
import re
from datetime import date, timedelta

from models import campus, school

INTENTS = [
    ("greet", ["сәлем", "салем", "привет", "hello", "hi", "қайырлы"]),
    ("help", ["көмек", "не істей", "мүмкіндік", "help", "помощь"]),
    ("room", ["кабинет", "қайда", "бөлме", "где", "where", "room"]),
    ("homework", ["үй тапсырма", "тапсырма", "дз", "домашн", "homework"]),
    ("schedule", ["кесте", "сабақ", "расписан", "schedule", "урок"]),
    ("grades", ["баға", "балл", "оценк", "grade", "үлгерім"]),
    ("attendance", ["қатыс", "посещ", "attendance", "келмед", "кешік"]),
    ("library", ["кітап", "книг", "book", "кітапхана"]),
    ("clubs", ["үйірме", "кружок", "club", "секция"]),
    ("events", ["іс-шара", "оқиға", "күнтізбе", "event", "мероприят", "мереке", "жиналыс"]),
]

SUGGESTIONS = ["Бүгінгі сабақ кестесі", "Үй тапсырмаларым", "Бағаларым қандай?",
               "204 кабинет қайда?", "Кітапханада «Абай жолы» бар ма?", "Жақын іс-шаралар"]


def detect_intent(text):
    t = text.lower()
    for name, keys in INTENTS:
        if any(k in t for k in keys):
            return name
    return None


def answer(text, student_id=1):
    text = (text or "").strip()
    if not text:
        return {"text": "Сұрағыңызды жазыңыз.", "suggestions": SUGGESTIONS}
    st = school.student(student_id) or school.student(1)
    intent = detect_intent(text)
    handler = HANDLERS.get(intent)
    if not handler:
        return {"text": "Кешіріңіз, бұл сұрақты әлі түсінбеймін. Мен кесте, баға, үй тапсырмасы, қатысу, "
                        "кабинет, кітапхана, үйірме және іс-шаралар туралы жауап бере аламын.",
                "suggestions": SUGGESTIONS}
    result = handler(text, st)
    result.setdefault("suggestions", SUGGESTIONS[:4])
    return result


def _greet(_t, st):
    return {"text": f"Сәлем, {st['full_name'].split()[0]}! Мен UNIMAP көмекшісімін (DEMO). Не білгіңіз келеді?"}


def _help(_t, _st):
    return {"text": "Мен мына сұрақтарға мектеп базасынан жауап беремін: сабақ кестесі, үй тапсырмалары, "
                    "бағалар, қатысу, кабинеттің орны, кітаптар, үйірмелер және жақын іс-шаралар."}


def _schedule(text, st):
    t = text.lower()
    day = date.today() + timedelta(days=1 if ("ертең" in t or "завтра" in t or "tomorrow" in t) else 0)
    wd = day.isoweekday()
    label = "Ертең" if day != date.today() else "Бүгін"
    prefix = ""
    if wd > 5:
        prefix = f"{label} демалыс күні. "
        wd, label = 1, "Келесі оқу күні"
    grid = school.schedule_for_class(st["class_id"])
    lines = [f"{l['lesson_no']}. {school.LESSON_TIMES[l['lesson_no']]} — {l['subject']} ({l['room']} каб.)"
             for l in grid[wd]]
    return {"text": f"{prefix}{label}, {school.WEEKDAYS[wd]} — {st['class_name']} сыныбының кестесі:", "list": lines,
            "link": {"href": "/schedule?class_id=%d" % st["class_id"], "label": "Толық кесте"}}


def _homework(_t, st):
    items = [h for h in school.homework_list(class_id=st["class_id"], student_id=st["id"]) if not h["done"]]
    if not items:
        return {"text": "Орындалмаған үй тапсырмасы жоқ. Жарайсыз!"}
    lines = [f"{h['subject']}: {h['title']} — мерзімі {h['due_date']}" for h in items[:6]]
    return {"text": f"Орындалмаған тапсырмалар саны: {len(items)}", "list": lines,
            "link": {"href": "/homework", "label": "Үй тапсырмалары"}}


def _grades(_t, st):
    avgs = [a for a in school.subject_averages(student_id=st["id"]) if a["avg"]]
    total = school.student_average(st["id"])
    best = max(avgs, key=lambda a: a["avg"]) if avgs else None
    weak = min(avgs, key=lambda a: a["avg"]) if avgs else None
    lines = [f"{a['name']}: {a['avg']}" for a in avgs]
    text = f"Жалпы орташа балл: {total} / 10."
    if best and weak:
        text += f" Ең жоғары — {best['name']} ({best['avg']}), көңіл бөлу керек — {weak['name']} ({weak['avg']})."
    return {"text": text, "list": lines, "link": {"href": "/student", "label": "Оқушы кабинеті"}}


def _attendance(_t, st):
    r = school.attendance_rate(student_id=st["id"])
    return {"text": f"Соңғы кезеңдегі қатысу: {r['rate']}%. Келмеген күн: {r['absent']}, кешіккен: {r['late']}.",
            "link": {"href": "/attendance", "label": "Қатысу статистикасы"}}


def _room(text, _st):
    m = re.search(r"\b(\d{3})\b", text)
    room = campus.find_room(m.group(1)) if m else None
    if not room:
        for r in campus.rooms():
            if r["name"].lower() in text.lower():
                room = r
                break
    if not room:
        return {"text": "Қай кабинетті іздеп жүрсіз? Мысалы: «204 кабинет қайда?» немесе «кітапхана қайда?»"}
    side = "солтүстік (жоғарғы)" if room["y"] < 200 else "оңтүстік (төменгі)"
    return {"text": f"{room['code']} — {room['name']}: {room['floor']}-қабат, дәліздің {side} жағы. "
                    f"Кіреберістен жолды Smart Navigator көрсетеді.",
            "link": {"href": f"/navigator?to={room['code']}", "label": "Картадан маршрут көру"}}


def _library(text, _st):
    found = None
    for b in campus.books():
        if b["title"].lower() in text.lower():
            found = b
            break
    if found:
        state = f"қолжетімді ({found['available']} дана)" if found["available"] > 0 else "қазір бос дана жоқ"
        return {"text": f"«{found['title']}» ({found['author']}) — {state}.",
                "link": {"href": f"/library?q={found['title']}", "label": "Кітапханада ашу"}}
    books = campus.books()
    free = sum(1 for b in books if b["available"] > 0)
    return {"text": f"Каталогта {len(books)} кітап бар, оның {free}-і қазір алуға қолжетімді. "
                    "Нақты кітапты сұрасаңыз, атауын жазыңыз.",
            "link": {"href": "/library", "label": "Электронды кітапхана"}}


def _clubs(_t, _st):
    lines = [f"{c['name']} — {c['schedule']}, {c['room']} ({c['members']}/{c['capacity']})" for c in campus.clubs()]
    return {"text": "Мектеп үйірмелері:", "list": lines, "link": {"href": "/clubs", "label": "Үйірмеге жазылу"}}


def _events(_t, _st):
    ev = campus.upcoming_events(5)
    if not ev:
        return {"text": "Жақын арада іс-шара жоқ."}
    lines = [f"{e['date']} {e['time'] or ''} — {e['title']}" for e in ev]
    return {"text": "Жақын іс-шаралар:", "list": lines, "link": {"href": "/calendar", "label": "Күнтізбе"}}


HANDLERS = {
    "greet": _greet, "help": _help, "schedule": _schedule, "homework": _homework, "grades": _grades,
    "attendance": _attendance, "room": _room, "library": _library, "clubs": _clubs, "events": _events,
}
