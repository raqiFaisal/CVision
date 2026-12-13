import json
from pathlib import Path

cells=[]
def add(kind,source):
    cell=dict(cell_type=kind,metadata={},source=source.splitlines(True))
    if kind=="code":
        cell.update(outputs=[],execution_count=None)
    cells.append(cell)

def source(name):
    return Path(name).read_text(encoding="utf-8")

add("markdown","""# CVision · Supervised NLP
تدريب مصنّف أسطر ثنائي اللغة باستخدام TF-IDF وLinear SVM. البيانات تعليمية مصطنعة، 72 سطرًا للتدريب و24 للاختبار. لا تتطلب الخلايا مفتاحًا أو إنترنت.
### 1 · Inspect annotated data
Each row has a split, language, section and text. Replace with licensed, deidentified examples split by resume before using for real-world evaluation.""")
add("code","import pandas as pd\nDATA="+repr(source("sections.csv"))+"\nframe=pd.read_csv(__import__('io').StringIO(DATA))\nprint(frame.groupby(['split','language','label']).size())\nframe.head()")
add("markdown","### 2 · Train on training rows only\nCharacter n-grams of lengths 3–5 represent spelling patterns in both scripts. The vectorizer learns vocabulary and IDF only from training rows.")
code=source("classifier.py").split('if __name__')[0].replace('Path(__file__).with_name("sections.csv").read_text(encoding="utf-8")','DATA')
add("code",code+'\nrows=dataset()\nmodel=trained()\nprint(model.classes_)')
add("markdown","### 3 · Held-out evaluation\nRows are true labels, columns are predictions. These metrics measure raw line classification only. They exclude PDF extraction, abstentions, heading rules and job matching.")
add("code",'''reports,matrix=evaluate(rows,model)
for language,metrics in reports.items():
    print(language,metrics["accuracy"],metrics["macro avg"])
print(pd.DataFrame(reports["all"]).T)
print(pd.DataFrame(matrix,index=model.classes_,columns=model.classes_))
for row in rows:
    if row["split"]=="test":
        prediction=model.predict([row["text"]])[0]
        if prediction!=row["label"]:
            print(row["text"],row["label"],"→",prediction)''')
add("markdown","### 4 · Local text pipeline\nHeadings and margin thresholds supplement predictions. Contact parsing, skill aliases and recommendations are rule-based. Use the web app for PDF input.")
add("code",source("engine.py")+'\n'+source("local_nlp.py").split('def classify')[0].split('from classifier')[0]+'\ndef classify'+source("local_nlp.py").split("def classify",1)[1])
add("code",'''cv=sample
job=target
result=local_report(cv,job,"ar")
for key in ("info","projects","categories","requirements","similarity","review"):
    print(key,result[key])
pd.DataFrame(result["decisions"])''')
Path("CVision.ipynb").write_text(json.dumps(dict(cells=cells,metadata={"kernelspec":dict(name="python3",display_name="Python 3",language="python")},nbformat=4,nbformat_minor=4),ensure_ascii=False,indent=1),encoding="utf-8")
