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

    def test_dates_and_tools(self):
        text="""Education
BSc Computer Science
2020 – 2024
Languages
Arabic — Native
English — Professional working
proficiency
Figma
Google Colab
BERT"""
        report=local_report(text,lang="en")
        self.assertNotIn("Experience",report["info"])
        self.assertIn("2024",report["info"]["Education"])
        self.assertEqual(report["info"]["Languages"],"Arabic — Native\nEnglish — Professional working proficiency")
        self.assertIn("Figma",report["categories"]["Tools"])

    def test_identity_and_address(self):
        text="""Nora Example
نورا محمود
DENTAL DOCTOR
الشهادات
دورة متقدمة في الرعاية الصحية
التواصل
شارع الجامعة الرئيسي
الخبرة
عملت لدى مركز صحي
2020 – 2023"""
        report=local_report(text)
        self.assertFalse(report["projects"])
        self.assertEqual(report["info"]["الشهادات"],"دورة متقدمة في الرعاية الصحية")
        self.assertIn("شارع",report["info"]["العنوان"])
        self.assertIn("2020",report["info"]["الخبرة"])

    def test_no_standalone_year_or_project(self):
        with patch("local_nlp.predict_lines", return_value=[("المشاريع",.9),("الخبرة",.8)]):
            report=local_report("شارع الجامعة بجوار المكتبة\n2023 – 2024")
        self.assertFalse(report["projects"])
        self.assertNotIn("الخبرة",report["info"])
