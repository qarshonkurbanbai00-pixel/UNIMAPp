"""DEMO деректер. Барлық есімдер мен сандар ойдан шығарылған (DEMO).

Қолмен қайта құру:  python -m database.seed --reset
"""
import random
import sys
from datetime import date, datetime, timedelta

CLASSES = ["9А", "10А", "10Б", "11А"]

SUBJECTS = [
    ("Математика", "#7c5cff", "bi-calculator"),
    ("Физика", "#22d3ee", "bi-lightning-charge"),
    ("Қазақ тілі", "#f472b6", "bi-translate"),
    ("Ағылшын тілі", "#34d399", "bi-globe2"),
    ("Информатика", "#60a5fa", "bi-cpu"),
    ("Химия", "#fbbf24", "bi-droplet"),
    ("Тарих", "#fb923c", "bi-hourglass-split"),
    ("Биология", "#a3e635", "bi-flower1"),
]

TEACHERS = [
    ("Сәуле Ахметова", "Математика", "201"),
    ("Ерлан Жұмабаев", "Физика", "202"),
    ("Гүлнар Сейітова", "Қазақ тілі", "205"),
    ("Айнұр Қасымова", "Ағылшын тілі", "206"),
    ("Нұрлан Омаров", "Информатика", "209"),
    ("Жанар Бекова", "Химия", "203"),
    ("Мұрат Тілеуов", "Тарих", "208"),
    ("Дина Әбілова", "Биология", "204"),
]

FIRST_NAMES = [
    "Айгерім", "Нұрсұлтан", "Әлихан", "Аружан", "Дамир", "Томирис", "Ерасыл", "Жансая",
    "Арман", "Мадина", "Санжар", "Аяулым", "Бекзат", "Дильназ", "Темірлан", "Інжу",
    "Алдияр", "Камила", "Ернұр", "Әсем", "Нұрислам", "Балнұр", "Ақжол", "Сабина",
    "Елдос", "Жібек", "Райымбек", "Ұлжан", "Мирас", "Аида", "Абылай", "Назерке",
]
LAST_NAMES = [
    "Серікова", "Әбенов", "Қайратұлы", "Нұрланқызы", "Ермеков", "Сапарова", "Болатов", "Төлегенова",
    "Мұхтаров", "Жақыпова", "Оспанов", "Ғабитова", "Сейдахметов", "Ахметова", "Ибраев", "Бақытжанқызы",
    "Құрманов", "Әлиева", "Тұрсынов", "Шәкенова", "Рахымов", "Есімова", "Жұмағалиев", "Қалиева",
    "Мамыров", "Дәулетова", "Сұлтанов", "Ізбасарова", "Нұрғалиев", "Темірова", "Байжанов", "Омарова",
]
PARENTS = ["Серік", "Бауыржан", "Қайрат", "Нұрлан", "Ержан", "Асқар", "Болат", "Төлеген"]
COLORS = ["#7c5cff", "#22d3ee", "#f472b6", "#34d399", "#60a5fa", "#fbbf24", "#fb923c", "#a78bfa"]

BOOKS = [
    ("Абай жолы", "Мұхтар Әуезов", "Қазақ әдебиеті", 1956, 4, "#7c5cff", "Абай Құнанбайұлының өмірі туралы роман-эпопея."),
    ("Қара сөздер", "Абай Құнанбайұлы", "Қазақ әдебиеті", None, 6, "#22d3ee", "Ақынның философиялық ой-толғаулары."),
    ("Көшпенділер", "Ілияс Есенберлин", "Тарихи роман", 1976, 3, "#fb923c", "Қазақ хандығы тарихы туралы трилогия."),
    ("Менің атым Қожа", "Бердібек Соқпақбаев", "Балалар әдебиеті", 1957, 5, "#34d399", "Тентек Қожаның мектептегі шытырман оқиғалары."),
    ("Ақбілек", "Жүсіпбек Аймауытов", "Қазақ әдебиеті", 1927, 2, "#f472b6", "Қазақ әйелінің тағдыры туралы роман."),
    ("Бақытсыз Жамал", "Міржақып Дулатов", "Қазақ әдебиеті", 1910, 3, "#a78bfa", "Қазақ әдебиетіндегі алғашқы романдардың бірі."),
    ("Қан мен тер", "Әбдіжәміл Нұрпейісов", "Тарихи роман", 1970, 2, "#ef4444", "Арал өңірі туралы трилогия."),
    ("Кішкентай ханзада", "Антуан де Сент-Экзюпери", "Әлем әдебиеті", 1943, 5, "#fbbf24", "Достық пен жауапкершілік туралы ертегі."),
    ("Қызықты физика", "Яков Перельман", "Ғылым", 1913, 3, "#60a5fa", "Физика заңдарын күнделікті мысалдармен түсіндіреді."),
    ("Python бағдарламалау негіздері", "UNIMAP DEMO авторы", "IT және технология", 2024, 6, "#34d399", "DEMO: мектеп IT үйірмесіне арналған оқу құралы."),
    ("Алгебра есептер жинағы", "UNIMAP DEMO авторы", "Оқулықтар", 2023, 10, "#7c5cff", "DEMO: 9–11 сыныптарға арналған есептер."),
    ("Робототехника: алғашқы қадам", "UNIMAP DEMO авторы", "IT және технология", 2025, 4, "#22d3ee", "DEMO: Arduino негізінде жобалар."),
]

CLUBS = [
    ("Робототехника", "Arduino және LEGO негізінде роботтар құрастыру.", "Нұрлан Омаров", "Дс, Ср 15:00", "301", "bi-robot", 16),
    ("IT & Python", "Бағдарламалау, веб-әзірлеу, олимпиадалық есептер.", "Нұрлан Омаров", "Сс, Бс 15:30", "302", "bi-code-slash", 20),
    ("Дебат клубы", "Сыни ойлау және шешендік өнер.", "Мұрат Тілеуов", "Жм 15:00", "208", "bi-mic", 18),
    ("Шахмат", "Стратегия және логика.", "Ерлан Жұмабаев", "Ср 16:00", "307", "bi-trophy", 14),
    ("Домбыра ансамблі", "Ұлттық музыка және концерттер.", "Гүлнар Сейітова", "Дс, Бс 16:00", "304", "bi-music-note-beamed", 15),
    ("Футбол", "Мектеп құрамасы, жарыстарға дайындық.", "DEMO жаттықтырушы", "Сс, Жм 16:00", "Спорт зал", "bi-dribbble", 22),
    ("STEM зертханасы", "Тәжірибелер, ғылыми жобалар.", "Жанар Бекова", "Бс 15:00", "308", "bi-radioactive", 16),
    ("UNIMAP Media", "Мектеп жаңалықтары, фото, видео.", "Айнұр Қасымова", "Жм 14:30", "305", "bi-camera-video", 12),
]

ACHIEVEMENTS = [
    ("Математикадан облыстық олимпиада — II орын", "Олимпиада", "Облыстық", 30),
    ("Информатикадан республикалық олимпиада — қатысушы", "Олимпиада", "Республикалық", 50),
    ("Физикадан қалалық олимпиада — I орын", "Олимпиада", "Қалалық", 20),
    ("Ағылшын тілі эссе байқауы — жеңімпаз", "Шығармашылық", "Облыстық", 30),
    ("Робототехника чемпионаты — III орын", "Ғылым және техника", "Республикалық", 50),
    ("Мектеп футбол кубогы — чемпион", "Спорт", "Мектеп", 10),
    ("Шахмат турнирі — I орын", "Спорт", "Қалалық", 20),
    ("Ғылыми жобалар байқауы — I орын", "Ғылым және техника", "Облыстық", 30),
    ("Домбыра байқауы — лауреат", "Өнер", "Қалалық", 20),
    ("Халықаралық онлайн математика марафоны — сертификат", "Олимпиада", "Халықаралық", 80),
    ("Дебат турнирі — үздік спикер", "Шығармашылық", "Қалалық", 20),
    ("Волонтерлік акция — алғыс хат", "Әлеуметтік", "Мектеп", 10),
    ("Хакатон «Smart School» — финалист", "Ғылым және техника", "Облыстық", 30),
    ("Биология олимпиадасы — III орын", "Олимпиада", "Қалалық", 20),
]

HOMEWORK = {
    "Математика": ["Квадрат теңдеулер: №145–150", "Функция графигін салу", "Тригонометрия: тест"],
    "Физика": ["Ньютон заңдары: §12 есептер", "Зертханалық жұмыс есебі"],
    "Қазақ тілі": ["Эссе: «Менің арманым»", "Сөз таптары: жаттығу 54"],
    "Ағылшын тілі": ["Essay: My future profession", "Vocabulary Unit 5"],
    "Информатика": ["Python: циклдар (5 есеп)", "HTML бет жасау"],
    "Химия": ["Тотығу-тотықсыздану реакциялары", "Периодтық кесте: тест"],
    "Тарих": ["Қазақ хандығының құрылуы: конспект", "Тарихи карта"],
    "Биология": ["Жасуша құрылысы: сызба", "Экожүйе туралы баяндама"],
}

LIVE_POSTS = [
    ("Робототехника командасы финалда!", "Біздің команда республикалық чемпионаттың финалына өтті. Қолдау көрсетейік!", "achievement", 1),
    ("Кітапханаға жаңа кітаптар келді", "Электронды каталогқа 30-дан астам жаңа кітап қосылды (DEMO).", "news", 0),
    ("Футбол: мектеп кубогының жартылай финалы", "10А және 11А сыныптары жартылай финалда кездеседі. Спорт зал, 16:00.", "sport", 0),
    ("Ғылыми жобалар көрмесі", "STEM зертханасының оқушылары жобаларын 3-қабаттағы коворкингте таныстырады.", "event", 0),
    ("Асхана мәзірі жаңартылды", "Апталық мәзір асхана тақтасында және ата-аналар чатында (DEMO).", "news", 0),
    ("Дебат клубына жаңа мүшелер қабылданады", "Жұма күні 15:00-де 208-кабинетке келіңіздер.", "club", 0),
]

NOTIFICATIONS = [
    ("all", "Ата-аналар жиналысы", "Жиналыс жұма күні 18:00-де акт залында өтеді.", "Әкімшілік"),
    ("students", "Тоқсандық бақылау кестесі", "ТЖБ кестесі «Күнтізбе» бөлімінде жарияланды.", "Оқу ісі меңгерушісі"),
    ("parents", "Төлем туралы ескерту (DEMO)", "Үйірмелерге жазылу мерзімі аптаның соңына дейін.", "Әкімшілік"),
    ("teachers", "Әдістемелік кеңес", "Сәрсенбі 15:30, мұғалімдер бөлмесі.", "Директор орынбасары"),
    ("students", "Кітапхана жұмыс уақыты", "Кітапхана 08:30–17:00 аралығында жұмыс істейді.", "Кітапханашы"),
    ("all", "UNIMAP платформасы іске қосылды", "Барлық бөлімдер DEMO режимде жұмыс істейді.", "UNIMAP"),
    ("students", "Робототехника үйірмесі", "Сабақ 301-кабинетке ауыстырылды.", "Нұрлан Омаров"),
    ("parents", "Үлгерім туралы есеп", "Тоқсандық есеп ата-ана кабинетінде қолжетімді.", "Сынып жетекшісі"),
]

# Мектеп картасы: әр қабатта жоғарғы және төменгі қатар (x, w), баспалдақ ортада
TOP = [(20, 180), (210, 190), (420, 160), (600, 190), (800, 180)]
BOTTOM = [(20, 180), (210, 190), (420, 160), (600, 190), (800, 180)]
ROOMS = {
    1: (
        [("101", "Кітапхана", "library"), ("102", "Медпункт", "service"), ("S1", "Баспалдақ", "stairs"),
         ("103", "Директор", "office"), ("104", "Мұғалімдер бөлмесі", "office")],
        [("A1", "Асхана", "service"), ("SPORT", "Спорт зал", "sport"), ("ENTRY", "Кіреберіс", "entrance"),
         ("105", "Акт залы", "hall"), ("106", "Гардероб", "service")],
    ),
    2: (
        [("201", "Математика", "class"), ("202", "Физика", "class"), ("S2", "Баспалдақ", "stairs"),
         ("203", "Химия", "class"), ("204", "Биология", "class")],
        [("205", "Қазақ тілі", "class"), ("206", "Ағылшын тілі", "class"), ("H2", "Демалыс аймағы", "hall"),
         ("208", "Тарих", "class"), ("209", "Информатика", "class")],
    ),
    3: (
        [("301", "Робототехника", "lab"), ("302", "IT-зертхана", "lab"), ("S3", "Баспалдақ", "stairs"),
         ("303", "Өнер", "class"), ("304", "Музыка", "class")],
        [("305", "Медиа-студия", "lab"), ("306", "География", "class"), ("307", "Коворкинг", "hall"),
         ("308", "STEM зертханасы", "lab"), ("309", "Психолог", "office")],
    ),
}

SETTINGS = {
    "school_name": "№19 мектеп-гимназиясы",
    "hero_title": "UNIMAP — цифрлық мектеп әлемі",
    "hero_subtitle": "Сабақ, баға, қатысу, үйірме және мектеп картасы — бір платформада.",
    "announcement": "DEMO режим: платформадағы барлық есімдер мен сандар ойдан шығарылған.",
    "contact_phone": "+7 (700) 000-00-19 (DEMO)",
    "contact_email": "info@school19.demo",
}


def parent_name(surname, first):
    """DEMO ата-ана есімі: «Қайратұлы» → «Қайрат», «Сапарова» → «Асқар Сапаров»."""
    for suffix in ("ұлы", "қызы"):
        if surname.endswith(suffix):
            return surname[: -len(suffix)] + " (әкесі)"
    if surname.endswith(("ова", "ева")):
        surname = surname[:-1]
    return f"{first} {surname}"


def school_days(end, count):
    days, d = [], end
    while len(days) < count:
        if d.weekday() < 5:
            days.append(d)
        d -= timedelta(days=1)
    return list(reversed(days))


def seed(conn):
    rnd = random.Random(19)
    today = date.today()
    now = datetime.now()
    cur = conn.cursor()

    for k, v in SETTINGS.items():
        cur.execute("INSERT OR REPLACE INTO settings(key, value) VALUES (?, ?)", (k, v))

    class_ids = {}
    for name in CLASSES:
        cur.execute("INSERT INTO classes(name) VALUES (?)", (name,))
        class_ids[name] = cur.lastrowid

    subject_ids = {}
    for name, color, icon in SUBJECTS:
        cur.execute("INSERT INTO subjects(name, color, icon) VALUES (?, ?, ?)", (name, color, icon))
        subject_ids[name] = cur.lastrowid

    teacher_ids = {}
    for full_name, subj, room in TEACHERS:
        cur.execute("INSERT INTO teachers(full_name, subject_id, room) VALUES (?, ?, ?)",
                    (full_name, subject_ids[subj], room))
        teacher_ids[subj] = (cur.lastrowid, room)

    # Оқушылар: әр сыныпта 8 оқушы
    students = []
    i = 0
    for cname in CLASSES:
        for _ in range(8):
            full = f"{FIRST_NAMES[i]} {LAST_NAMES[i]}"
            parent = parent_name(LAST_NAMES[i], PARENTS[i % len(PARENTS)])
            cur.execute("INSERT INTO students(full_name, class_id, parent_name, avatar_color) VALUES (?, ?, ?, ?)",
                        (full, class_ids[cname], parent, COLORS[i % len(COLORS)]))
            students.append((cur.lastrowid, class_ids[cname], 6.0 + rnd.random() * 3.2))
            i += 1

    # Бағалар
    days45 = school_days(today, 30)
    for sid, _cid, ability in students:
        for subj_name, subj_id in subject_ids.items():
            for _ in range(rnd.randint(5, 8)):
                v = round(rnd.gauss(ability, 1.3))
                v = max(2, min(10, v))
                kind = rnd.choices(["ФО", "БЖБ", "ТЖБ"], weights=[7, 2, 1])[0]
                d = rnd.choice(days45)
                cur.execute("INSERT INTO grades(student_id, subject_id, value, kind, date) VALUES (?, ?, ?, ?, ?)",
                            (sid, subj_id, v, kind, d.isoformat()))

    # Қатысу: соңғы 30 оқу күні (бүгінді қоспағанда)
    for d in school_days(today - timedelta(days=1), 30):
        for sid, _cid, ability in students:
            p_abs = 0.07 if ability < 7 else 0.03
            r = rnd.random()
            status = "absent" if r < p_abs else ("late" if r < p_abs + 0.05 else "present")
            cur.execute("INSERT INTO attendance(student_id, date, status) VALUES (?, ?, ?)",
                        (sid, d.isoformat(), status))

    # Сабақ кестесі: 5 күн × 6 сабақ
    subj_names = list(subject_ids.keys())
    for cname, cid in class_ids.items():
        for wd in range(1, 6):
            day_subjects = rnd.sample(subj_names, 6)
            for n, sname in enumerate(day_subjects, start=1):
                tid, room = teacher_ids[sname]
                cur.execute("INSERT INTO schedule(class_id, weekday, lesson_no, subject_id, teacher_id, room) "
                            "VALUES (?, ?, ?, ?, ?, ?)", (cid, wd, n, subject_ids[sname], tid, room))

    # Үй тапсырмалары
    for cname, cid in class_ids.items():
        for sname in rnd.sample(subj_names, 6):
            title = rnd.choice(HOMEWORK[sname])
            due = today + timedelta(days=rnd.randint(-3, 7))
            cur.execute("INSERT INTO homework(class_id, subject_id, title, description, due_date, created_at) "
                        "VALUES (?, ?, ?, ?, ?, ?)",
                        (cid, subject_ids[sname], title, "DEMO тапсырма сипаттамасы. Мұғалім нұсқауын орындаңыз.",
                         due.isoformat(), (due - timedelta(days=5)).isoformat()))
            hw_id = cur.lastrowid
            for sid, s_cid, _ab in students:
                if s_cid == cid and rnd.random() < (0.85 if due < today else 0.35):
                    cur.execute("INSERT INTO homework_done(homework_id, student_id, done_at) VALUES (?, ?, ?)",
                                (hw_id, sid, now.isoformat(timespec="minutes")))

    for b in BOOKS:
        cur.execute("INSERT INTO books(title, author, category, year, copies, cover_color, description) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)", b)
    for _ in range(9):
        bid = rnd.randint(1, len(BOOKS))
        sid = rnd.choice(students)[0]
        cur.execute("INSERT INTO borrows(book_id, student_id, borrowed_at) VALUES (?, ?, ?)",
                    (bid, sid, (today - timedelta(days=rnd.randint(1, 14))).isoformat()))

    for c in CLUBS:
        cur.execute("INSERT INTO clubs(name, description, leader, schedule, room, icon, capacity) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)", c)
        club_id = cur.lastrowid
        for sid, _c, _a in rnd.sample(students, rnd.randint(5, 11)):
            cur.execute("INSERT INTO club_members(club_id, student_id, joined_at) VALUES (?, ?, ?)",
                        (club_id, sid, (today - timedelta(days=rnd.randint(5, 90))).isoformat()))

    for title, cat, level, pts in ACHIEVEMENTS:
        sid = rnd.choice(students)[0]
        cur.execute("INSERT INTO achievements(student_id, title, category, level, date, points) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (sid, title, cat, level, (today - timedelta(days=rnd.randint(3, 200))).isoformat(), pts))
    # Бірінші DEMO оқушыға (Айгерім) кепілді жетістік
    cur.execute("INSERT INTO achievements(student_id, title, category, level, date, points) VALUES (?, ?, ?, ?, ?, ?)",
                (1, "Информатикадан облыстық олимпиада — I орын", "Олимпиада", "Облыстық",
                 (today - timedelta(days=20)).isoformat(), 30))

    # Күнтізбе оқиғалары: ағымдағы және келесі ай
    rel_events = [
        (-6, "10:00", "exam", "Математикадан БЖБ", "9А, 10А сыныптары"),
        (-2, "15:00", "club", "Робототехника көрмесі", "3-қабат, коворкинг"),
        (0, "09:00", "school", "Апталық жиын", "Акт залы"),
        (2, "18:00", "meeting", "Ата-аналар жиналысы", "Акт залы"),
        (4, "11:00", "exam", "Физикадан ТЖБ", "202-кабинет"),
        (6, "16:00", "sport", "Футбол кубогы — жартылай финал", "Спорт зал"),
        (9, "15:00", "club", "Дебат турнирі", "208-кабинет"),
        (12, "10:00", "school", "Ғылыми жобалар көрмесі", "Коворкинг"),
        (15, "12:00", "exam", "Ағылшын тілі: Speaking test", "206-кабинет"),
        (20, "14:00", "holiday", "Тоқсан қорытындысы", "Сынып сағаттары"),
    ]
    for off, tm, cat, title, desc in rel_events:
        d = today + timedelta(days=off)
        cur.execute("INSERT INTO events(title, date, time, category, description) VALUES (?, ?, ?, ?, ?)",
                    (title, d.isoformat(), tm, cat, desc + " (DEMO)"))
    for y in (today.year, today.year + 1):
        for m, dd, title in [(12, 16, "Тәуелсіздік күні"), (1, 1, "Жаңа жыл"), (3, 22, "Наурыз мейрамы"),
                             (9, 1, "Білім күні")]:
            cur.execute("INSERT INTO events(title, date, time, category, description) VALUES (?, ?, ?, ?, ?)",
                        (title, date(y, m, dd).isoformat(), None, "holiday", "Мемлекеттік мереке / мектеп мерекесі"))

    for n, (aud, title, body, sender) in enumerate(NOTIFICATIONS):
        cur.execute("INSERT INTO notifications(audience, title, body, sender, created_at, is_read) VALUES (?, ?, ?, ?, ?, ?)",
                    (aud, title, body, sender, (now - timedelta(hours=n * 7 + 1)).isoformat(timespec="minutes"),
                     1 if n > 4 else 0))

    for n, (title, body, cat, pinned) in enumerate(LIVE_POSTS):
        cur.execute("INSERT INTO live_posts(title, body, category, created_at, pinned) VALUES (?, ?, ?, ?, ?)",
                    (title, body, cat, (now - timedelta(hours=n * 5 + 1)).isoformat(timespec="minutes"), pinned))

    for floor, (top, bottom) in ROOMS.items():
        for (x, w), (code, name, kind) in zip(TOP, top):
            cur.execute("INSERT INTO rooms(code, name, floor, x, y, w, h, kind) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (code, name, floor, x, 30, w, 150, kind))
        for (x, w), (code, name, kind) in zip(BOTTOM, bottom):
            cur.execute("INSERT INTO rooms(code, name, floor, x, y, w, h, kind) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (code, name, floor, x, 260, w, 150, kind))
    cur.close()


if __name__ == "__main__":
    import os

    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from config import Config
    from database.db import init_db

    reset = "--reset" in sys.argv
    created = init_db(Config.DATABASE, reset=reset)
    print("Деректер базасы құрылды:" if created else "Деректер базасы бар:", Config.DATABASE)
