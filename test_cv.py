import unittest
import pymupdf
from engine import analyze
from pdf_reader import read_pdf

def fixture(ar, scan):
    doc = pymupdf.open()
    page = doc.new_page()
    lines = ("سارة أحمد<br>المهارات<br>تحليل البيانات<br>بايثون" if ar else
             "Sara Ahmed<br>Skills<br>Data Analysis<br>Python")
    page.insert_htmlbox(page.rect, '<div dir="'+('rtl' if ar else 'ltr')+'" style="font-size:26pt">'+lines+'</div>')
    if scan:
        image = page.get_pixmap(matrix=pymupdf.Matrix(2,2))
        doc = pymupdf.open()
        page = doc.new_page()
        page.insert_image(page.rect,pixmap=image)
    return doc.tobytes(deflate=True)

class TestCV(unittest.TestCase):
    def test_pdf(self):
        for ar in [False,True]:
            for scan in [False,True]:
                with self.subTest(ar=ar,scan=scan):
                    text,count=read_pdf(fixture(ar,scan))
                    if scan:
                        self.assertEqual(count,1)
                    result=analyze(text,"Python Data Analysis" if ar else "بايثون وتحليل البيانات","en")
                    self.assertEqual(result["coverage"],100,text)
    def test_mixed(self):
        self.assertEqual(analyze("محمد علي\nالمهارات: Python وتعلم الآلة","Machine Learning and بايثون")["coverage"],100)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            read_pdf(b"bad")

class TestSemantic(unittest.TestCase):
    def test_semantics(self):
        from semantic import semantic_similarity
        job = "Analyzing data and preparing reports using Python"
        related = "تحليل البيانات وإعداد التقارير باستخدام بايثون"
        other = "طهي الطعام في المطعم وإعداد الحلويات"
        self.assertIsNone(semantic_similarity(related,job,"absent-model"))
        score = semantic_similarity(related,job,"models")
        if score is None:
            self.skipTest("Run bash download_model.sh first")
        baseline = semantic_similarity(other,job,"models")
        self.assertGreater(score,baseline)
        self.assertGreater(semantic_similarity((other+" ")*40 + (related+" ")*20,job,"models"),baseline)

class DashboardTests(unittest.TestCase):
    def test_empty_heading_and_changed_requirement(self):
        cv = "Sara Ahmed\nEducation:\nSkills: Python\nProjects: built a report"
        first = analyze(cv,"Python and SQL","en")
        self.assertFalse(first["checks"]["Education"])
        self.assertTrue(first["checks"]["Skills"])
        self.assertIn("SQL"," ".join(first["tips"]))
        second = analyze(cv,"Python and Excel","en")
        self.assertIn("Excel"," ".join(second["tips"]))
        self.assertNotIn("SQL"," ".join(second["tips"]))

    def test_unknown_role(self):
        report = analyze("سارة خالد\nالخبرة: كتابة النصوص الإبداعية","كتابة القصص القصيرة")
        self.assertIsNone(report["coverage"])
        self.assertEqual(report["score"],report["similarity"])
        self.assertTrue(report["checks"]["الخبرة"])

class ReviewTests(unittest.TestCase):
    def test_standalone(self):
        result=analyze("سارة خالد\nالمشاريع\nتطبيق لعرض مبيعات المتجر\nالمهارات\nبايثون","")
        self.assertIsNone(result["score"])
        self.assertTrue(any(i["template"] for i in result["review"]))
        self.assertTrue(any(i["title"]=="إثبات الأثر" for i in result["review"]))

    def test_proof(self):
        result=analyze("Sara Ahmed\nProjects\nBuilt an app serving 80 users in 2025","", "en")
        self.assertNotIn("Evidence of impact",[i["title"] for i in result["review"]])

class ProjectExtractionTests(unittest.TestCase):
    def test_complete_projects(self):
        cv = ("سارة أحمد\nالمشاريع\nAtlas — نظام بحث\nمشروع التخرج\n"+"وصف تفصيلي "*60+
              "\nالتقنيات: Python, SQL\nBeacon — منصة بيانات\nمشروع بحثي وتقني\nتحليل البيانات\nالتقنيات: Dart,\nFlutter\nالتعليم\nجامعة")
        for lang in ("ar","en"):
            report=analyze(cv,"",lang)
            self.assertEqual(len(report["projects"]),2)
            self.assertIn("Beacon",report["info"]["Projects" if lang=="en" else "المشاريع"])
            self.assertEqual(report["projects"][1]["technologies"],"Dart, Flutter")
            self.assertIn("مشروع التخرج",report["projects"][0]["description"])

    def test_reversed_glyph(self):
        from pdf_reader import restore_letters
        chars=[dict(c=c,bbox=(0,0,w,1)) for c,w in zip("خربة",[5,0,6,4])]
        self.assertEqual(restore_letters(chars),"خبرة")
        chars[1]["bbox"]=(0,0,5,1)
        self.assertEqual(restore_letters(chars),"خربة")

class DiverseResumes(unittest.TestCase):
    def test_fields(self):
        cases=[
          ("إدارة الصف والتدريس","Teaching and Classroom Management"),
          ("مسك الدفاتر والتدقيق","Bookkeeping and Auditing"),
          ("رعاية المرضى والإسعافات الأولية","Patient Care and First Aid"),
          ("التصميم الجرافيكي وفوتوشوب","Graphic Design and Photoshop"),
          ("إدارة المخزون والخدمات اللوجستية","Inventory Management and Logistics"),
          ("خدمة العملاء والمبيعات","Customer Service and Sales"),
        ]
        for phrase,job in cases:
            with self.subTest(job=job):
                result=analyze("السيرة الذاتية\nنور سالم\nالمهارات الأساسية: "+phrase+"\nالخبرات المهنية\n2019 - 2022",job)
                self.assertEqual(result["coverage"],100)
                self.assertEqual(result["info"]["الاسم المحتمل"],"نور سالم")
                self.assertNotIn("الهاتف",result["info"])
                self.assertEqual(result["projects"],[])

    def test_numbering_and_sections(self):
        result=analyze("CV\nAlex Morgan\nSelected Projects\n1. One\n2. Two\n3. Three\nAwards\nLocal prize\nLanguages\nFrench — Fluent\nGerman — Basic","", "en")
        self.assertEqual(len(result["projects"]),3)
        self.assertEqual(result["info"]["Awards"],"Local prize")
        self.assertIn("French",result["info"]["Languages"])
        self.assertNotIn("Awards",result["info"]["Projects"])

    def test_bullets(self):
        result=analyze("ندى حسن\nأبرز المشاريع\n• متجر إلكتروني\n• حملة إعلانية\n• لوحة إرشادية\nالتدريب التعاوني\nتدريب صيفي","")
        self.assertEqual(len(result["projects"]),3)
        self.assertIn("التدريب",result["info"])

    def test_columns_and_pages(self):
        doc=pymupdf.open()
        page=doc.new_page()
        for i,(a,b) in enumerate(zip(["Work Experience","Teacher","Prepared lessons","2018 - 2020"],["Languages","Italian","German","Spanish"])):
            page.insert_text((45,60+i*22),a)
            page.insert_text((320,60+i*22),b)
        doc.new_page().insert_text((45,60),"Academic Background\nUniversity of Example\nBachelor of Arts")
        text,_=read_pdf(doc.tobytes())
        info=analyze(text,"","en")["info"]
        self.assertIn("Teacher",info["Experience"])
        self.assertNotIn("Teacher",info["Languages"])
        self.assertIn("University",info["Education"])

    def test_unknown_layout(self):
        cv="Some unstructured profile with a specialist qualification"
        result=analyze(cv,"")
        self.assertEqual(result["extracted_text"],cv)
        self.assertFalse(result["projects"])

class CompactToolsTests(unittest.TestCase):
    def test_arabic_prose(self):
        cv = "نور أحمد\nالأدوات\nExcel، إكسل، Power BI\nتحليل البيانات والتواصل وإعداد التقارير"
        result=analyze(cv,"")
        self.assertNotIn("الأدوات",result["info"])
        self.assertEqual(result["categories"]["الأدوات"],["Excel","Power BI"])
        self.assertEqual(result["extracted_text"],cv)

    def test_software_and_aliases(self):
        cv="Test Candidate\nSoftware Tools: AutoCAD, Revit, Figma, ZBrush, FIGMA\nWorking with clients"
        result=analyze(cv,"","en")
        self.assertNotIn("Tools",result["info"])
        self.assertEqual(result["categories"]["Tools"],["AutoCAD","Revit","Figma","ZBrush"])

    def test_no_names(self):
        result=analyze("سارة أحمد\nالأدوات والتقنيات\nإعداد التقارير وإدارة الاجتماعات","")
        self.assertNotIn("الأدوات",result["categories"])
        self.assertNotIn("الأدوات",result["info"])

class ExtractionQuality(unittest.TestCase):
    def test_title_is_not_name(self):
        result=analyze("SENIOR ACCOUNTANT\nWORK EXPERIENCE\nBookkeeping at a retailer","", "en")
        self.assertNotIn("Possible name",result["info"])
        self.assertEqual(result["info"]["Job title"],"SENIOR ACCOUNTANT")

    def test_sections_and_occupation(self):
        cv="""Lina Adel
لينا عادل
REGISTERED NURSE
الخبرات الوظيفية
العمل لدى مركز صحي
العمل لدى مستشفى
الدورات التدريبية والشهادات
دورة التمريض
المهارات
رعاية المرضى
التو اصل
+123 456 7890
example@example.org
التعليم
جامعة المدينة
2020-2024"""
        result=analyze(cv,"")
        info=result["info"]
        self.assertEqual(info["الاسم المحتمل"],"Lina Adel / لينا عادل")
        self.assertEqual(info["المسمى الوظيفي"],"REGISTERED NURSE")
        self.assertEqual(info["الخبرة"].splitlines(),["العمل لدى مركز صحي","العمل لدى مستشفى"])
        self.assertEqual(info["الشهادات"],"دورة التمريض")
        self.assertIn("جامعة",info["التعليم"])
        self.assertNotIn("@",info["المهارات"])
        self.assertFalse(any("المنتج" in card["action"] for card in result["review"]))

    def test_uncertain(self):
        result=analyze("Unstructured unrecognized content in a document","")
        self.assertTrue(result["uncertain"])
        self.assertEqual(len(result["review"]),1)

    def test_real_raster_columns(self):
        doc=pymupdf.open()
        page=doc.new_page()
        page.draw_rect((0,0,200,842),color=None,fill=(.16,.16,.16))
        for idx,line in enumerate(["Education","City University","2018-2022","Languages","English","Spanish"]):
            page.insert_text((20,130+idx*44),line,fontsize=13,color=(1,1,1))
        for idx,line in enumerate(["Alice Brown","SALES MANAGER","Experience","Managed a sales team","Skills","Customer Service"]):
            page.insert_text((236,70+idx*44),line,fontsize=14)
        raster=pymupdf.open()
        target=raster.new_page()
        target.insert_image(target.rect,pixmap=page.get_pixmap(matrix=pymupdf.Matrix(3,3)))
        text,count=read_pdf(raster.tobytes(deflate=True))
        self.assertEqual(count,1)
        info=analyze(text,"","en")["info"]
        self.assertIn("University",info.get("Education",""),text)
        self.assertIn("Managed",info.get("Experience",""),text)
        self.assertNotIn("University",info["Experience"])

class ArabicReadingTests(unittest.TestCase):
    def test_position_order(self):
        from pdf_reader import order_arabic,restore_letters
        def glyph(letter,x,synthetic=False):
            return dict(c=letter,bbox=(x,0,x+5,10),synthetic=synthetic)
        glyphs=[glyph(c,x) for c,x in zip("مطرو",[20,15,5,10])]
        self.assertEqual(restore_letters(order_arabic(glyphs)),"مطور")
        glyphs.insert(2,glyph(" ",12,True))
        self.assertEqual(restore_letters(order_arabic(glyphs)),"مطور")
        text="محمد علي"
        self.assertEqual(restore_letters(order_arabic([glyph(c,i*5) for i,c in enumerate(text[::-1])])),text)

    def test_mixed_title_not_name(self):
        from engine import contacts
        for job in ("مط رو Full-Stack","Full Stack مطور","مصمم UI/UX","م برمج Backend"):
            fields=contacts(job+"\nالملخص\nأعمل في مجال التصميم")
            self.assertNotIn("الاسم المحتمل",fields)
            self.assertEqual(fields["المسمى الوظيفي"],job)

    def test_forced_image(self):
        from unittest.mock import patch
        with patch("pdf_reader.page_layout",side_effect=AssertionError):
            text,count=read_pdf(fixture(True,False),force_ocr=True)
        self.assertEqual(count,1)
        self.assertIn("المهارات",text)

    def test_fragment_fallback(self):
        from unittest.mock import patch
        broken="م ه ن د س ب ر م ج ي ا ت\nالمهارات التقنية\nPython SQL"
        fixed="مهندس برمجيات\nالمهارات التقنية\nPython SQL"
        with patch("pdf_reader.page_layout",return_value=broken), patch("pdf_reader.scan_text",return_value=fixed) as scan:
            self.assertEqual(read_pdf(fixture(True,False)),(fixed,1))
            scan.side_effect=FileNotFoundError()
            self.assertEqual(read_pdf(fixture(True,False)),(broken,0))

    def test_keep_contacts(self):
        from pdf_reader import better_reading,fragmented_arabic
        self.assertFalse(fragmented_arabic("عملت في مجال التطوير و التصميم ضمن فريق"))
        self.assertFalse(better_reading("م ه ن د س\nuser@example.org","مهندس\nuser@example.com"))
