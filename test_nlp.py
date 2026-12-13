import unittest
from unittest.mock import patch
from pathlib import Path
from classifier import dataset,fit,predict_lines
from local_nlp import local_report

class LocalTests(unittest.TestCase):
    def test_split(self):
        rows=dataset()
        train={r["text"] for r in rows if r["split"]=="train"}
        test={r["text"] for r in rows if r["split"]=="test"}
        self.assertFalse(train & test)
        model=fit(rows+[dict(split="test",label="leak",text="secret")])
        self.assertNotIn("leak",model.classes_)

    def test_unheaded(self):
        with patch("gemini.generate",side_effect=AssertionError):
            result=local_report("Bachelor of Science in Biology\nعملت لدى شركة حلول كمطور تطبيقات\nPython SQL Excel Git","Python developer")
        self.assertIn("التعليم",result["info"])
        self.assertIn("الخبرة",result["info"])
        self.assertIn("Python",result["matched"])

    def test_blank(self):
        self.assertEqual(predict_lines([]),[])
        with self.assertRaises(ValueError):
            local_report("")

    def test_pdf(self):
        for lang in ["ar","en"]:
            data=Path(__file__).with_name("assets").joinpath("CVision-"+lang+".pdf").read_bytes()
            result=local_report("",lang=lang,pdf=data)
            self.assertTrue(result["decisions"])
            self.assertTrue(result["local"])
