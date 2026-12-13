import re
from classifier import predict_lines
from engine import analyze,clean,contacts,parse_heading,labels,normal,skill_pattern

def classify(cv,en):
    lines=[s.strip() for s in cv.splitlines() if s.strip()]
    predictions=predict_lines(lines)
    identity=contacts(cv)
    blocks={}
    unknown=[]
    decisions=[]
    section=None
    for line,(label,gap) in zip(lines,predictions):
        if "@" in line or re.fullmatch(r"[+0-9 ()-]{9,}",line):
            continue
        heading,body=parse_heading(line)
        if heading:
            section=heading
            if not body:
                continue
        if not heading and line in identity.values() and gap<.18:
            continue
        if section=="التواصل":
            section=None
        # Explicit headings provide context for short fragments and project descriptions.
        key=heading or (section if section and (gap<.35 or section=="المشاريع") else None)
        if not key and gap>=.12:
            key=label
        if not key:
            unknown.append(line)
            continue
        if key=="التواصل":
            continue
        blocks.setdefault(key,[]).append(body)
        decisions.append(dict(text=line,prediction=labels[label] if en else label,
                              section=labels[key] if en else key,margin=round(gap,3)))
    return blocks,unknown,decisions

def local_report(cv,job="",lang="ar",pdf=None):
    scans=0
    if pdf is not None:
        from pdf_reader import read_pdf
        cv,scans=read_pdf(pdf,lang)
    if len(cv)>50000 or len(job)>6000:
        raise ValueError("Document too long" if lang=="en" else "تجاوز النص الحد المسموح")
    blocks,unknown,decisions=classify(clean(cv),lang=="en")
    r=analyze(cv,job,lang,blocks)
    evidence={}
    for name in r["matched"]:
        evidence[name]=next((s for s in cv.splitlines() if re.search(skill_pattern(name),normal(s))),None)
    evidence.update(dict.fromkeys(r["missing"]))
    return dict(r,local=True,model="TF-IDF + Linear SVM",targeted=bool(job.strip()),
                pending={},requirements=evidence,unassigned=unknown,ocr_pages=scans,decisions=decisions)
