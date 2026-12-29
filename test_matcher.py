import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from matcher import compare, detect, contains, extract


class Checks(unittest.TestCase):
    def test_terms(self):
        self.assertFalse(contains("MySQL", "SQL"))
        self.assertTrue(contains("PowerBI", "Power BI"))
        self.assertEqual(detect("No recognised terms"), [])
        self.assertEqual(compare("Skills: Python", ["Python"])[3]["Skills"], "Python")

    def test_sample(self):
        resume, job = [extract(p.name, p.read_bytes()) for p in
                       map(Path, ["samples/resume.txt", "samples/job.txt"])]
        found, gaps, tips, _ = compare(resume, detect(job))
        self.assertEqual(len(found), 4)
        self.assertEqual(gaps, ["DAX", "data cleaning"])
        self.assertIn("Python", tips["Projects"])

    def test_screen(self):
        app = AppTest.from_file("app.py").run()
        app.checkbox[0].check().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "67%")
        app.text_area[0].set_value("SQL, SQL, Excel").run()
        self.assertEqual(app.metric[0].value, "100%")
        app.checkbox[0].uncheck().run()
        app.text_area[0].set_value("Skills: Python")
        app.text_area[1].set_value("SQL and Python").run()
        self.assertEqual(app.metric[0].value, "50%")
