import json
from pathlib import Path

cells=[]
def add(kind,source):
    cell=dict(cell_type=kind,metadata={},source=source.splitlines(True))
    if kind=="code":
        cell.update(outputs=[],execution_count=None)
    cells.append(cell)

add("markdown","""# CVision · Local NLP
### 1 · الإعداد
يتطلب Linux x64 وPython 3.11 أو أحدث. في Kaggle فعّل الإنترنت للتنزيل الأول فقط، أو أرفق مجلدات runtime وmodels المعدّة مسبقًا. استخدم بيانات تجريبية في الدفاتر المنشورة.
Install PyMuPDF, scipy, numpy, Pillow and Tesseract if missing. For scans set data_dir to the two traineddata files. Execution may take minutes on CPU.""")
setup=Path("setup_model.py").read_text().replace("Path(__file__).resolve().parent","Path.cwd()").split('if __name__')[0]
add("code",setup+'\nif not (Path("runtime/llama-server").exists() and valid(Path("models/qwen.gguf"), MODEL_SHA)):\n    install()')
add("markdown","### 2 · PDF & OCR\nReading the source is separate from model inference. راجع النص إذا كانت الصورة غير واضحة.")
add("code",'data_dir = "tessdata"\n'+Path("pdf_reader.py").read_text().replace('str(Path(__file__).parent/"tessdata")','data_dir'))
add("markdown","### 3 · Qwen3\nThe model returns line references, skills, evidence and suggestions. Only local inference is used.")
add("code",Path("local_model.py").read_text().replace("Path(__file__).resolve().parent if \"__file__\" in globals() else Path.cwd()","Path.cwd()"))
add("markdown","### 4 · التحليل\nSet pdf_path to a private file or edit sample. Leave job blank for a standalone review.")
sample=Path("app.py").read_text().split('sample = ',1)[1].split('app = FastAPI')[0]
add("code","sample = "+sample+'''
pdf_path = ""
lang = "ar"
job = target
cv = read_pdf(Path(pdf_path).read_bytes(),lang)[0] if pdf_path else sample
result = analyze_local(cv,job,lang)
for key in ("model","info","categories","projects","tentative_projects","coverage","requirements","review","unassigned"):
    print(key, result[key])''')
add("markdown","### 5 · Analytics\nCoverage is the fraction of extracted requirements linked to a line. It does not predict hiring.")
add("code",'''import matplotlib.pyplot as plt
counts=[len(result[key]) for key in ("matched","missing")]
if sum(counts):
    plt.barh(["Evidence","Not located"],counts,color=["#6944ee","#e89853"])
    plt.title("CVision • Requirement coverage")
    plt.show()
stop()''')
Path("CVision.ipynb").write_text(json.dumps(dict(cells=cells,metadata={"kernelspec":dict(name="python3",display_name="Python 3",language="python")},nbformat=4,nbformat_minor=4),ensure_ascii=False,indent=1),encoding="utf-8")
