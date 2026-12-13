import logging
from pdf_reader import read_pdf
from fastapi import FastAPI, Form, UploadFile, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from local_model import analyze_local

sample = """سارة خالد
sara@example.com
التعليم: بكالوريوس علوم الحاسب
الخبرة: تطوير نماذج تصنيف النصوص باستخدام Python و PyTorch
المهارات: Machine Learning, SQL, Git
المشاريع: تحليل مشاعر العملاء"""
target = "NLP Engineer — Python, NLP, Transformers, PyTorch, Machine Learning"



app = FastAPI()
app.mount("/assets", StaticFiles(directory="assets"))

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/example")
def example():
    return dict(cv=sample, job=target)

@app.get("/notebook")
def notebook():
    return FileResponse("CVision.ipynb", filename="CVision.ipynb")

@app.post("/analyze")
def report(lang: str = Form("ar"), job: str = Form(""), cv: str = Form(""), file: UploadFile | None = None):
    try:
        scans = 0
        if file:
            cv, scans = read_pdf(file.file.read(5242881),lang)
        if len(cv)>50000 or len(job)>6000:
            raise HTTPException(400,"Limit the resume to 50,000 characters and the job to 6,000." if lang=="en" else "الحد الأقصى للسيرة 50 ألف حرف وللوصف الوظيفي 6000 حرف.")
        return dict(analyze_local(cv,job,lang),ocr_pages=scans)
    except ValueError as err:
        raise HTTPException(400,str(err))
    except (RuntimeError, OSError, KeyError, TypeError) as exc:
        logging.warning("Local inference unavailable: %s",type(exc).__name__)
        raise HTTPException(503,"Local model unavailable or output incomplete. Check installation and try a shorter document." if lang=="en" else "تعذّر تشغيل النموذج المحلي أو إكمال الإجابة. تحقّق من التثبيت وجرّب تقسيم الملف.")
