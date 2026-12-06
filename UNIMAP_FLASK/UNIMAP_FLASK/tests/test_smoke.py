"""UNIMAP автотесттері: барлық беттер, API және формалар.

Іске қосу:  python -m unittest discover -s tests -v
Тест уақытша базада жүреді, негізгі instance/unimap.db өзгермейді.
"""
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_PATH"] = os.path.join(_tmp, "test.db")
os.environ["STUDIO_PASSWORD"] = "test-pass"

from app import create_app  # noqa: E402
from config import Config  # noqa: E402

PAGES = [
    "/", "/student", "/teacher", "/parent", "/schedule", "/grades", "/attendance", "/homework",
    "/navigator", "/library", "/assistant", "/live", "/clubs", "/achievements", "/calendar",
    "/notifications", "/analytics", "/studio/login", "/health",
]
APIS = ["/api/stats/dashboard", "/api/stats/analytics", "/api/stats/attendance", "/api/stats/student/1",
        "/api/events", "/api/live", "/api/rooms", "/api/students"]


class Cfg(Config):
    DATABASE = os.environ["DATABASE_PATH"]
    STUDIO_PASSWORD = "test-pass"


class SmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app(Cfg)
        cls.app.testing = True

    def setUp(self):
        self.c = self.app.test_client()
        html = self.c.get("/").get_data(as_text=True)
        self.token = re.search(r'name="csrf_token" value="([0-9a-f]+)"', html).group(1)

    def post(self, url, data=None, **kw):
        data = dict(data or {}, csrf_token=self.token)
        return self.c.post(url, data=data, **kw)

    def test_pages(self):
        for url in PAGES:
            with self.subTest(url=url):
                self.assertEqual(self.c.get(url).status_code, 200)

    def test_static_assets(self):
        html = self.c.get("/").get_data(as_text=True)
        for path in set(re.findall(r'(?:src|href)="(/static/[^"]+)"', html)):
            with self.subTest(path=path):
                r = self.c.get(path)
                self.assertEqual(r.status_code, 200)
                r.close()

    def test_api(self):
        for url in APIS:
            with self.subTest(url=url):
                r = self.c.get(url)
                self.assertEqual(r.status_code, 200)
                self.assertIsNotNone(r.get_json())

    def test_csrf_required(self):
        self.assertEqual(self.c.post("/grades", data={"student_id": 1}).status_code, 400)

    def test_add_grade(self):
        r = self.post("/grades", {"student_id": 1, "subject_id": 1, "value": 10, "kind": "БЖБ"}, follow_redirects=True)
        self.assertIn("Баға сақталды", r.get_data(as_text=True))

    def test_attendance_save(self):
        r = self.post("/attendance", {"day": "2026-01-15", "status_1": "absent", "status_2": "late"}, follow_redirects=True)
        self.assertIn("қатысу сақталды", r.get_data(as_text=True))

    def test_homework_flow(self):
        r = self.post("/homework", {"class_id": 1, "subject_id": 2, "title": "Тест тапсырма", "due_date": "2030-01-01"},
                      follow_redirects=True)
        self.assertIn("Тест тапсырма", r.get_data(as_text=True))
        r = self.post("/homework/1/toggle", follow_redirects=True)
        self.assertEqual(r.status_code, 200)

    def test_library_borrow_and_return(self):
        r = self.post("/library/1/borrow", follow_redirects=True)
        self.assertIn("Кітап сізге жазылды", r.get_data(as_text=True))
        r = self.post("/library/return/1", follow_redirects=True)
        self.assertIn("қайтарылды", r.get_data(as_text=True))

    def test_club_toggle(self):
        r = self.post("/clubs/1/toggle", follow_redirects=True)
        self.assertEqual(r.status_code, 200)

    def test_calendar_and_notifications(self):
        r = self.post("/calendar", {"title": "Тест оқиға", "date": "2030-05-05", "category": "exam"}, follow_redirects=True)
        self.assertIn("күнтізбеге қосылды", r.get_data(as_text=True))
        events = self.c.get("/api/events?start=2030-05-01&end=2030-05-31").get_json()
        self.assertTrue(any(e["title"] == "Тест оқиға" for e in events))
        r = self.post("/notifications", {"audience": "all", "title": "Тест хабар", "body": "Мәтін"}, follow_redirects=True)
        self.assertIn("Тест хабар", r.get_data(as_text=True))

    def test_parent_message(self):
        r = self.post("/parent", {"title": "Сұрақ", "body": "Сәлеметсіз бе"}, follow_redirects=True)
        self.assertIn("мұғалімдерге жіберілді", r.get_data(as_text=True))

    def test_assistant(self):
        r = self.c.post("/api/assistant", json={"message": "204 кабинет қайда?"}, headers={"X-CSRF-Token": self.token})
        self.assertIn("Биология", r.get_json()["text"])

    def test_studio(self):
        self.assertEqual(self.c.get("/studio/").status_code, 302)
        r = self.post("/studio/login", {"password": "wrong"}, follow_redirects=True)
        self.assertIn("Құпиясөз қате", r.get_data(as_text=True))
        self.post("/studio/login", {"password": "test-pass"})
        self.assertEqual(self.c.get("/studio/").status_code, 200)
        self.post("/studio/posts", {"title": "Live тест", "body": "Жаңа жазба", "category": "news"})
        posts = self.c.get("/api/live").get_json()["posts"]
        self.assertTrue(any(p["title"] == "Live тест" for p in posts))
        self.post("/studio/settings", {"school_name": "Тест мектебі", "hero_title": "Тақырып", "hero_subtitle": "",
                                       "announcement": "", "contact_phone": "", "contact_email": ""})
        self.assertIn("Тест мектебі", self.c.get("/").get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
