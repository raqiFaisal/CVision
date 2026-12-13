import re
from classifier import predict_lines
from engine import analyze,clean,contacts,parse_heading,labels,normal,skill_pattern,tool_match

DATE=re.compile(r"^(?:(?:19|20)\d{2}|[١٢][٠-٩]{3})(?:\s*[-–—/]\s*(?:\d{4}|present|current|الآن|حتى الآن))?$",re.I)
ADDRESS=re.compile(r"\b(?:شارع|حي|منطقة|محافظة|طريق|العنوان|address|street|avenue|road|location)\b",re.I)
PROJECT=re.compile(r"^(?:مشروع(?:ي|ات)?|المشروع|project|capstone project|graduation project)\b",re.I)
CERT=re.compile(r"\b(?:شهادة|شهاده|دورة|رخصة|مزاولة|ورشة|certified|certification|certificate|course|license|workshop)\b",re.I)
DEGREE=re.compile(r"^(?:بكالوريوس|جامعة|ماجستير|دكتوراه|بتقدير|bachelor|master|university|b\.sc)\b",re.I)
HUMAN=re.compile(
    r"\b(?:arabic|english|french|german|mandarin|chinese|spanish|turkish|italian|portuguese|japanese|korean|"
    r"persian|hindi|urdu|swahili|dutch|russian|polish|greek|hebrew|bengali|indonesian|pashto|somali|"
    r"و?(?:ال)?(?:عربي|انجليزي|انكليزي|فرنسي|الماني|تركي|اسباني|ايطالي|صيني|روسي|ياباني|كوري|هندي|فارسي|برتغالي|اردو|هولندي|عبري|صومالي)[ةه]?)\b",re.I)
LEVEL=re.compile(r"\b(?:native|fluently|fluent|working|proficiency|intermediate|advanced|basic|beginner|bilingual|[abc][12]|الام|بطلاقة|مبتدئ|متوسط|متقدم|اجادة|اتقان|ممتاز|جيد|مهنية)\b",re.I)

def classify(cv,en):
    lines=[s.strip() for s in cv.splitlines() if s.strip()]
    predictions=predict_lines(lines)
    identity=contacts(cv)
    protected=set(identity.get("الاسم المحتمل","").split(" / "))
    protected.update(identity.values())
    blocks={}
    unknown=[]
    decisions=[]
    section=None
    last=None
    for i,(line,(label,gap)) in enumerate(zip(lines,predictions)):
        if "@" in line or line in protected:
            continue
        phone=identity.get("الهاتف")
        if phone and phone in line:
            line=line.replace(phone,"").strip(" |،,-+")
            if not line or re.fullmatch(r"(?:phone|mobile|tel|هاتف|الهاتف|الجوال)[:：]?",line,re.I):
                continue
            if len(line.split())<=6:
                blocks.setdefault("العنوان",[]).append(line)
                continue
        heading,body=parse_heading(line)
        if heading:
            section=heading
            last=None
            if not body:
                continue
        if not section and i<5 and re.fullmatch(r"[A-Za-zء-ي ]{2,32}[،,] [A-Za-zء-ي ]{2,32}",body) and not tool_match.search(normal(body)):
            blocks.setdefault("العنوان",[]).append(body)
            continue
        if ADDRESS.search(body) and len(body.split())<=12 and not heading and (section=="التواصل" or i<6 or re.search(r"شارع|street|العنوان|address",body,re.I)):
            blocks.setdefault("العنوان",[]).append(body.strip(" +"))
            continue
        if section=="التواصل":
            section=None
        value=normal(body)
        if DATE.fullmatch(body):
            # A standalone date may extend an entry but cannot create a new one.
            key=last if last in ("الخبرة","التعليم","الشهادات","المشاريع","التدريب") else None
            if key is None and section in ("الخبرة","التعليم","الشهادات") and i+1<len(lines) and not parse_heading(lines[i+1])[0] and not DATE.fullmatch(lines[i+1]):
                key=section
        elif last=="اللغات" and re.fullmatch(r"proficiency|professional proficiency|بطلاقة|[ABC][12]",body,re.I):
            blocks[last][-1]+=" "+body
            continue
        elif HUMAN.search(value) and len(body.split())<=12 and (section=="اللغات" or LEVEL.search(value) or HUMAN.fullmatch(value)):
            key="اللغات"
        elif section=="اللغات":
            key="الأدوات" if tool_match.search(value) else None
        elif section=="الشهادات" and DEGREE.search(body):
            key="التعليم"
        elif section=="الشهادات" and re.search("سنة (?:ال)?[اأإ]متياز",body):
            key="التدريب"
        elif section:
            key=section
        elif i<6 and len(body.split())>=8 and not CERT.search(body) and not PROJECT.search(body) and not DEGREE.search(body) and gap<.35:
            key="الملخص"
        else:
            key=label if gap>=.12 else None
        if key=="المشاريع" and section!="المشاريع" and not PROJECT.search(body):
            key=None
        if key=="الشهادات" and section!="الشهادات" and not CERT.search(body):
            key=None
        if key=="اللغات" and not HUMAN.search(value):
            key=None
        if not key:
            unknown.append(line)
            last=None
            continue
        if key=="التواصل":
            continue
        last=key
        blocks.setdefault(key,[]).append(body)
        decisions.append(dict(text=line,prediction=labels[label] if en else label,
                              section=labels[key] if en else key,margin=round(gap,3)))
    for category in ("الخبرة","المشاريع","الشهادات"):
        entries=blocks.get(category,[])
        if entries and all(DATE.fullmatch(item) for item in entries):
            unknown.extend(blocks.pop(category))
            decisions=[d for d in decisions if d["section"]!=(labels[category] if en else category)]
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
