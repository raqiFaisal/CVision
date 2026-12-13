"""Supervised bilingual section classifier. Holdout rows never enter fit()."""
import csv
import io
from functools import lru_cache
from pathlib import Path
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import classification_report,confusion_matrix

def dataset():
    return list(csv.DictReader(io.StringIO(Path(__file__).with_name("sections.csv").read_text(encoding="utf-8"))))

def fit(rows):
    train=[row for row in rows if row["split"]=="train"]
    model=make_pipeline(TfidfVectorizer(analyzer="char_wb",ngram_range=(3,5),sublinear_tf=True),
                        LinearSVC(class_weight="balanced",random_state=42))
    return model.fit([r["text"] for r in train],[r["label"] for r in train])

@lru_cache(maxsize=1)
def trained():
    return fit(dataset())

def evaluate(rows,model):
    results={}
    for lang in ("ar","en","all"):
        test=[r for r in rows if r["split"]=="test" and lang in ("all",r["language"])]
        y=[r["label"] for r in test]
        pred=model.predict([r["text"] for r in test])
        results[lang]=classification_report(y,pred,output_dict=True,zero_division=0)
    return results,confusion_matrix(y,pred,labels=model.classes_)

def predict_lines(lines):
    model=trained()
    if not lines:
        return []
    scores=model.decision_function(lines)
    answers=[]
    for row in scores:
        order=row.argsort()
        # Difference between top two SVM decision scores, not a probability.
        gap=float(row[order[-1]]-row[order[-2]])
        answers.append((str(model.classes_[order[-1]]),gap))
    return answers

if __name__=="__main__":
    rows=dataset()
    model=fit(rows)
    reports,matrix=evaluate(rows,model)
    for lang,report in reports.items():
        print(lang,report["macro avg"],"accuracy",report["accuracy"])
    print(model.classes_,matrix)
