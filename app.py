from fastapi import Header
from fastapi import FastAPI, Form, UploadFile, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from profile_fields import separate, organize
from gemini import analyze, GeminiError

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
def report(x_cvision: str = Header(""), lang: str = Form("ar"), job: str = Form(""), cv: str = Form(""), file: UploadFile | None = None, force_ocr: bool = Form(False)):
    en=lang=="en"
    if x_cvision not in ("local","gemini"):
        raise HTTPException(403,"Confirm Gemini processing" if en else "أكّد إرسال البيانات إلى Gemini")
    try:
        pdf=file.file.read(5242881) if file else None
        if x_cvision=="local":
            from local_nlp import local_report
            scans=0
            if pdf is not None:
                from pdf_reader import read_pdf
                cv,scans=read_pdf(pdf,lang,force_ocr is True)
            result=local_report(separate(cv)[0],job,lang)
            from pdf_reader import fragmented_arabic
            result.update(extracted_text=cv,ocr_pages=scans,
                          fragmented=fragmented_arabic(cv))
            return organize(result,en)
        return organize(analyze(cv,job,lang,pdf),en)
    except ValueError as err:
        raise HTTPException(400,str(err))
    except GeminiError as err:
        messages={
            "missing":("لم يصل المفتاح إلى الخادم. شغّل Run-Gemini.bat وافتح التبويب الجديد.","Missing key. Launch Run-Gemini.bat and use the new tab."),
            "format":("صيغة المفتاح غير سليمة. انسخ المفتاح وحده من AI Studio.","Invalid format. Copy only the key from AI Studio."),
            401:("رفضت Google المفتاح. تحقّق منه في AI Studio ثم أعد تشغيل Run-Gemini.bat بمفتاح صالح.","Google rejected the key. Check AI Studio and restart with a valid key."),
            400:("تحقق من مفتاح Gemini والملف وإعدادات الطلب.","Check the Gemini key, document and request settings."),
            403:("تحقق من صلاحية المفتاح وإتاحة Gemini في بلدك.","Check Gemini permissions and region."),
            404:("النموذج غير متاح. غيّر GEMINI_MODEL ثم أعد التشغيل.","Change GEMINI_MODEL and restart."),
            429:("بلغت حد طلبات Gemini. راجع حصتك أو حاول لاحقًا.","Gemini quota reached. Check your limits or retry later.")}
        message=messages.get(err.status,("تعذر إكمال التحليل. تحقق من الإنترنت أو جرّب نصًا أقصر.","Gemini request incomplete. Check your connection or try shorter text."))
        raise HTTPException(429 if err.status==429 else 502,message[en]) from None
