import json
from pathlib import Path

cells=[]
def add(kind,source):
    cell=dict(cell_type=kind,metadata={},source=source.splitlines(True))
    if kind=="code":
        cell.update(outputs=[],execution_count=None)
    cells.append(cell)

add("markdown","""# CVision · Gemini API
فعّل الإنترنت وأضف GEMINI_API_KEY من Add-ons → Secrets واسمح للدفتر بقراءته. لا تضع المفتاح في الكود.
تشغيل خلية التحليل يرسل النص أو ملف PDF كاملًا والوصف الوظيفي إلى Google Gemini. قد تُطبق رسوم. استخدم بيانات تجريبية عند نشر الدفتر.
Enable Internet and attach the Gemini key through Kaggle Secrets. Use only authorized documents. PDF support requires PyMuPDF.""")
add("code", """import os
from kaggle_secrets import UserSecretsClient
os.environ["GEMINI_API_KEY"]=UserSecretsClient().get_secret("GEMINI_API_KEY")
# os.environ["GEMINI_MODEL"]="gemini-3.5-flash"
""")
add("markdown","### 2 · Gemini and evidence validation")
add("code",Path("gemini.py").read_text(encoding="utf-8"))
add("markdown","### 3 · التحليل\nSet pdf_path to an authorized PDF or edit sample. For PDFs, run %pip install pymupdf in a separate cell if needed.")
sample=Path("app.py").read_text(encoding="utf-8").split('sample = ',1)[1].split('app = FastAPI')[0]
add("code","sample = "+sample+'''
pdf_path = ""
lang = "ar"
job = target
result = analyze(sample,job,lang,Path(pdf_path).read_bytes() if pdf_path else None)
for key in ("model","info","categories","projects","tentative_projects","coverage","requirements","review","unassigned"):
    print(key, result[key])''')
add("markdown","### 4 · Analytics\nCoverage is the fraction of extracted requirements linked to a line. It does not predict hiring.")
add("code",'''import matplotlib.pyplot as plt
counts=[len(result[key]) for key in ("matched","missing","pending")]
if sum(counts):
    plt.barh(["Evidence","Not located","Review"],counts,color=["#6944ee","#e89853"])
    plt.title("CVision • Requirement coverage")
    plt.show()
''')
Path("CVision-Gemini.ipynb").write_text(json.dumps(dict(cells=cells,metadata={"kernelspec":dict(name="python3",display_name="Python 3",language="python")},nbformat=4,nbformat_minor=4),ensure_ascii=False,indent=1),encoding="utf-8")
