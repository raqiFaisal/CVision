import re
import unicodedata
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

groups = {
    "لغات البرمجة": "Python SQL Java JavaScript TypeScript R C++ C# PHP Kotlin Swift Go",
    "الأدوات": "PyTorch TensorFlow Transformers Pandas NumPy Docker AWS Azure Git Excel Tableau React Node.js Django FastAPI PostgreSQL Spark Kubernetes Figma Linux Power_BI Scikit-learn",
    "المهارات التقنية": "NLP Machine_Learning Deep_Learning Data_Analysis Computer_Vision HTML CSS Statistics Marketing Accounting Project_Management",
    "المهارات الشخصية": "Communication Teamwork Leadership Problem_Solving",
}
aliases = {
    "Python":"بايثون", "NLP":"natural language processing|معالجة اللغات الطبيعية|معالجة اللغة الطبيعية|تصنيف النصوص|text classification|tokenization|word embeddings",
    "Machine Learning":"تعلم الآلة|تعلم الالة|التعلم الآلي|ml",
    "Deep Learning":"التعلم العميق", "Data Analysis":"تحليل البيانات",
    "Computer Vision":"الرؤية الحاسوبية", "Communication":"التواصل",
    "Teamwork":"العمل الجماعي", "Leadership":"القيادة", "Problem Solving":"حل المشكلات",
    "Marketing":"التسويق", "Accounting":"المحاسبة", "Project Management":"إدارة المشاريع",
    "Statistics":"الإحصاء", "Excel":"إكسل|اكسل", "Scikit-learn":"sklearn",
}
sections = {
    "التعليم":"التعليم|المؤهلات العلمية|education|degree|بكالوريوس",
    "الخبرة":"الخبرات العملية|الخبرة|الخبرات|experience|employment",
    "المشاريع":"المشاريع|مشروع|projects?",
    "الشهادات":"الشهادات|الدورات|certifications?|courses",
    "اللغات":"اللغات|languages",
    "المهارات":"المهارات|skills",
}
labels = dict(zip([*groups,*sections,"الاسم المحتمل","البريد","الهاتف"],
    ["Programming languages","Tools","Technical skills","Soft skills","Education","Experience","Projects","Certifications","Languages","Skills","Possible name","Email","Phone"]))
aliases.update({"SQL":"اس كيو ال|إس كيو إل","Java":"جافا","JavaScript":"جافاسكريبت|جافا سكريبت",
                "Power BI":"باور بي آي","Python":"بايثون|بايتون","Data Analysis":"تحليل البيانات|data analytics",
                "Machine Learning":"تعلم الآلة|التعلم الآلي|تعلم الآلات|تعلم آلي|ml",
                "NLP":"معالجة اللغات|"+aliases["NLP"]})
sections["الخبرة"] += "|الخبرة العملية|خبرة|work history"
sections["التعليم"] += "|المؤهل العلمي|الدراسة|المؤهلات"
sections["المشاريع"] += "|المشروعات|مشاريع"
sections["المهارات"] += "|مهارات"

def clean(text):
    text = unicodedata.normalize("NFKC",text)
    return re.sub(r"[ـً-ٰٟ‎‏‪-‮]", "",text).strip()

def normal(text):
    return re.sub("[أإآ]","ا",clean(text).lower())

def skill_pattern(name):
    terms = [name] + aliases.get(name,"").split("|")
    pattern = "|".join(re.escape(normal(t)) for t in sorted(terms,key=len,reverse=True) if t)
    return r"(?<![\w+#])(?:و(?=[ء-يA-Za-z]))?(?:"+pattern+r")(?![\w+#])"

groups["الأدوات"] += " Flutter BERT Streamlit SQLite Cosmos_DB GitHub GitLab"
groups["لغات البرمجة"] += " Dart"
groups["المهارات التقنية"] += " NER UI/UX"
aliases.update({"HTML":"html5","CSS":"css3","Machine Learning":aliases["Machine Learning"]+"|تعلم اآللة"})
sections.update({"الملخص":"الملخص المهني|الملخص المهين|نبذة عني|نبذة مهنية|summary|profile|objective|about me",
                 "الأدوات":"التقنيات والأدوات|technologies & tools|tools",
                 "التطوع":"التطوع|العمل التطوعي|volunteering|volunteer experience"})
labels.update({"الملخص":"Summary","الأدوات":"Tools","التطوع":"Volunteering"})

# Additional heading variants are anchored to prevent "Skills gained ..." in prose
# from moving the remainder of a paragraph into another section.
variants = {
    "الخبرة":"employment history|career history|work experience|relevant experience|professional background|الخبرات المهنية|الخبرات الوظيفية|خبرات العمل|السجل الوظيفي|الخبرة المهنية|الخبرات السابقة",
    "التعليم":"academic background|academic qualifications|educational background|education and training|المؤهلات الأكاديمية|المؤهل الدراسي|التحصيل العلمي|الخلفية التعليمية",
    "المهارات":"key skills|core competencies|competencies|areas of expertise|skills and abilities|المهارات الأساسية|المهارات التقنية|المهارات الشخصية|المهارات المهنية|الكفاءات",
    "المشاريع":"projects portfolio|portfolio|project experience|selected projects|key projects|academic projects|personal projects|research projects|professional projects|أبرز المشاريع|مشاريع مختارة|المشاريع الأكاديمية|المشاريع الشخصية|معرض الأعمال|المشاريع البحثية|المشاريع الرئيسية|أهم المشاريع",
    "الملخص":"career objective|career summary|executive summary|personal statement|النبذة الشخصية|الهدف الوظيفي|نبذة مختصرة|نبذة|الملخص|الملف الشخصي",
    "الشهادات":"licenses and certifications|certificates|training courses|الشهادات المهنية|الدورات التدريبية|الشهادات والدورات",
    "اللغات":"language proficiency|spoken languages|languages spoken|اللغات الأجنبية|اللغات المتقنة",
}
for section, names in variants.items():
    sections[section] += "|" + names
for key, translation, names in [
    ("الجوائز","Awards","awards|honors|achievements|الإنجازات|الجوائز والتكريمات"),
    ("الأبحاث","Publications","publications|research|أبحاث|المنشورات|الأبحاث العلمية"),
    ("التدريب","Internships","internships?|training|التدريب العملي|التدريب التعاوني"),
    ("المراجع","References","references|المعرفون"),
    ("العضويات","Memberships","memberships|professional affiliations|العضويات المهنية"),
    ("الاهتمامات","Interests","interests|hobbies|الهوايات"),
]:
    sections[key] = key+"|"+names
    labels[key] = translation

professional = {
    "Bookkeeping":"مسك الدفاتر", "Auditing":"التدقيق|المراجعة المالية",
    "Financial Reporting":"التقارير المالية|إعداد التقارير المالية",
    "Budgeting":"إعداد الميزانيات|إعداد الموازنات", "Payroll":"الرواتب",
    "Patient Care":"رعاية المرضى", "Nursing":"التمريض", "First Aid":"الإسعافات الأولية",
    "Teaching":"التدريس", "Classroom Management":"إدارة الصف",
    "Curriculum Design":"تصميم المناهج", "Lesson Planning":"تخطيط الدروس",
    "Translation":"الترجمة", "Copywriting":"الكتابة الإعلانية",
    "Digital Marketing":"التسويق الرقمي","SEO":"تحسين محركات البحث",
    "Graphic Design":"التصميم الجرافيكي", "Customer Service":"خدمة العملاء",
    "Sales":"المبيعات", "Recruitment":"التوظيف", "Supply Chain":"سلسلة الإمداد",
    "Logistics":"الخدمات اللوجستية", "Inventory Management":"إدارة المخزون",
    "Quality Control":"ضبط الجودة", "Legal Research":"البحث القانوني",
    "AutoCAD":"أوتوكاد", "Revit":"ريفيت", "Photoshop":"فوتوشوب",
}
groups["المهارات المهنية"]=" ".join(k.replace(" ","_") for k in professional)
labels["المهارات المهنية"]="Professional skills"
aliases.update(professional)

sections["الملخص"] += "|نبذة عني|نبذة عنّي|عني|تعريف شخصي|نبذة شخصية|about|personal profile|career overview"
sections["الشهادات"] += ("|الدورات التدريبية والشهادات|الدورات التدربية والشهادات|الشهادات والدورات التدريبية"
                         "|الشهادات والتراخيص|التراخيص|courses and certificates|training and certifications"
                         "|certifications and training|certifications & licenses|licenses")
sections["الخبرة"] += "|الخبرات الوظيفية|الخبرة الوظيفية|الخبرة السابقة|clinical experience|career experience"
sections["التعليم"] += "|المسار الأكاديمي|المؤهلات الدراسية|الدراسة الجامعية|qualifications|education history"
sections["التواصل"]="التواصل|التواصل معي|معلومات التواصل|بيانات الاتصال|معلومات الاتصال|contact|contact details|contact information"
labels.update({"العنوان":"Address","التواصل":"Contact","المسمى الوظيفي":"Job title"})
# Recognize headings split by letter spacing without changing names or prose.
def heading_id(text):
    return re.sub(r"[\s_ـ:：#|•.،/–—-]+","",normal(text))

heading_index = {heading_id(term):key for key,terms in sections.items()
                 for term in terms.split("|") if term.isalpha() or " " in term}

role_words = re.compile(
    r"\b(?:full[ -]?stack|front[ -]?end|back[ -]?end|ui/ux|ux/ui|مبرمج[ة]?|مستقل[ة]?|doctor|dentist|physician|surgeon|nurse|pharmacist|engineer|architect|developer|designer|"
    r"analyst|scientist|consultant|teacher|accountant|manager|officer|director|specialist|technician|"
    r"coordinator|assistant|lawyer|intern|student|graduate|supervisor|administrator|recruiter|"
    r"طبيب[ة]?|ممرض[ة]?|صيدلي[ة]?|مهندس[ة]?|محاسب[ة]?|محام[يية]*|مصمم[ة]?|مطور[ة]?|خريج[ة]?|"
    r"محلل[ة]?|أخصائي[ة]?|معلم[ة]?|مدير[ة]?|طالب[ة]?|مستشار[ة]?)\b",re.I)

health = {"Dentistry":"dental doctor|dentist|طب الأسنان|طب أسنان|طبيبة أسنان|طب وجراحة الفم والأسنان",
          "Clinical diagnosis":"التشخيص|diagnosis","Sterilization":"التعقيم|sterilisation",
          "Patient communication":"التواصل مع المرضى|التواصل مع مختلف فئات المرضى",
          "Dental fillings":"الحشوات التجميلية|الحشوات الوقائية",
          "Infection control":"مكافحة العدوى","Medical records":"السجلات الطبية"}
aliases.update(health)
groups["المهارات المهنية"]+=" "+" ".join(k.replace(" ","_") for k in health)

def parse_heading(line):
    if len(line)<90:
        key=heading_index.get(heading_id(line))
        if key:
            return key,""
    candidate = re.sub(r"^[\s#•▪*►]+","",line).strip(" —–-")
    for key, pattern in sections.items():
        m = re.fullmatch(r"(?:work |professional |technical )?(?:"+pattern+r")(?:\s*(?:[:：|]|\s[–—-])\s*(.*))?",candidate,re.I)
        if m:
            return key, m[1] or ""
    return None, line

def contacts(cv):
    info={}
    names=[]
    for raw in cv.splitlines()[:12]:
        line=raw.strip(" •|")
        explicit=re.match(r"^(?:full name|name|الاسم الكامل|الاسم)\s*[:：]\s*",line,re.I)
        if explicit:
            line=line[explicit.end():]
        if not line or re.fullmatch(r"cv|résumé|resume|curriculum vitae|السيرة الذاتية",line,re.I):
            continue
        key,_=parse_heading(line)
        if key=="التواصل":
            continue
        if key:
            break
        if len(line)>90 or "@" in line or re.search(r"https?://|www\.|\.com/",line):
            continue
        if not explicit and re.search(r"^(?:bachelor|master|diploma|university|certified|worked|developed|managed|built|بكالوريوس|ماجستير|جامعة|عملت|دورة|شهادة|مشروع|طورت)\b",line,re.I):
            continue
        if not explicit and (tool_match.search(normal(line)) or re.search(r"\b(?:native|fluent|بطلاقة|اللغة الأم)\b",line,re.I)) and not role_words.search(line):
            continue
        if role_words.search(line) and len(line.split())<=12:
            info.setdefault("المسمى الوظيفي",line)
            continue
        if not explicit and re.search("[ء-ي]",line) and re.search("[a-zA-Z]",line):
            continue
        if not explicit and (names and "المسمى الوظيفي" in info):
            continue
        if 2<=len(line.split())<=6 and all(c.isalpha() or c in " .'-’" for c in line):
            if explicit:
                names=[line]
            elif not names or (len(names)==1 and bool(re.search("[ء-ي]",names[0]))!=bool(re.search("[ء-ي]",line))):
                names.append(line)
    if names:
        info={"الاسم المحتمل":" / ".join(names),**info}
    email=re.search(r"[\w.+-]+@[\w.-]+\.\w+",cv)
    if email:
        info["البريد"]=email.group()
    for m in re.finditer(r"(?<!\w)\+?\d[\d ().-]{6,24}\d(?!\w)",cv):
        value=m.group()
        if re.fullmatch(r"(?:19|20)\d{2}\s*-\s*(?:19|20)\d{2}",value):
            continue
        if 8<=sum(c.isdigit() for c in value)<=15 and not re.fullmatch(r"\d{1,4}[-.]\d{1,2}[-.]\d{2,4}",value):
            info["الهاتف"]=value
            break
    return info

def extract_sections(cv):
    blocks={}
    current=None
    for raw in cv.splitlines():
        line=raw.strip(" _")
        if "@" in line or re.fullmatch(r"[+0-9 ()-]{9,}",line) and not re.fullmatch(r"\d{4}\s*-\s*\d{4}",line):
            continue
        if not line:
            continue
        key,content=parse_heading(line)
        if current=="المشاريع" and re.match(r"^(?:project|مشروع)\s*[:：]",line,re.I):
            key,content=None,line
        if key=="التواصل":
            current=None
            continue
        if not key and re.match(r"^(?:إتقان|اجادة|إجادة) اللغة |^(?:fluent|proficient) in ",line,re.I):
            blocks.setdefault("اللغات",[]).append(line)
            continue
        if not key and current is None:
            if len(line.split())>=8 and len(line)>45 and not re.search(r"[|@]",line):
                current="الملخص"
            elif re.match(r"^(?:جامعة |university of |bachelor of |master of )",line,re.I):
                current="التعليم"
        if key:
            current=key
            blocks.setdefault(key,[])
        if current and re.search(r"\w",content):
            blocks.setdefault(current,[]).append(content.strip())
    # Proficiency lines can be separated from their heading by another PDF column.
    proficiency=re.compile(r"^[^\d:|]{2,32}\s*[-—–:]\s*(?:native|fluent|intermediate|advanced|professional working|basic|[abc][12]\b|اللغة الأم|إجادة|ممتاز|متوسط|بطلاقة)",re.I)
    for key,lines in list(blocks.items()):
        if key=="اللغات":
            continue
        for line in lines[:]:
            if proficiency.match(line):
                blocks.setdefault("اللغات",[]).append(line)
                lines.remove(line)
    return blocks


sections["الأدوات"] += ("|الأدوات|الادوات|أدوات العمل|البرامج والأدوات|البرامج المستخدمة|الأدوات والتقنيات"
                       "|software tools|software|tools and technologies|tools & technologies|technologies and tools")

# Display labels only. Keep the matching vocabulary and weights unchanged.
tool_names = {
    "VS Code":"vscode|visual studio code", "Google Colab":"colab",
    "Power BI":"powerbi|باور بي آي", "Excel":"إكسل|اكسل", "Scikit-learn":"sklearn",
    "AutoCAD":"أوتوكاد", "Revit":"ريفيت", "Photoshop":"فوتوشوب",
    "Illustrator":"اليستريتور", "Jira":"جيرا", "Figma":"فيجما",
    "Canva":"كانفا", "PowerPoint":"باوربوينت", "Microsoft Office":"ms office",
    "QuickBooks":"quickbooks online", "SAP":"ساب", "Odoo":"أودو",
    "SPSS":"", "MATLAB":"", "Salesforce":"", "Notion":"", "Trello":"",
    "Moodle":"", "Google Classroom":"", "Google Sheets":"", "InDesign":"",
    "Postman":"", "MySQL":"", "MongoDB":"", "Oracle":"", "Firebase":"",
    "WordPress":"", "Blender":"", "SolidWorks":"", "Slack":"", "Zoom":"",
    "GitHub":"", "GitLab":"", "React":"react.js|reactjs", "Node.js":"nodejs",
}
for item in groups["الأدوات"].split():
    tool_names.setdefault(item.replace("_"," "),"")

tool_lookup = {normal(term):name for name, variants in tool_names.items()
               for term in [name,*variants.split("|")] if term}
tool_match = re.compile(r"(?<!\w)و?("+"|".join(re.escape(k) for k in sorted(tool_lookup,key=len,reverse=True))+r")(?!\w)")

def compact_tools(cv, blocks, categories):
    # Prefer items from an explicit section. Descriptive prose stays in extracted_text.
    lines = blocks.get("الأدوات",[])
    tools = {}
    for text in [*lines,cv]:
        for m in tool_match.finditer(normal(text)):
            name = tool_lookup[m[1]]
            tools[name.casefold()] = name
    known = {name.casefold() for values in categories.values() for name in values}
    for line in lines:
        parts = re.split(r"[,،;؛|•]",line)
        if len(parts)<2:
            continue
        for part in parts:
            name=part.strip()
            if (re.fullmatch(r"[A-Za-z][A-Za-z0-9.+#-]{1,26}",name)
                    and name.casefold() not in known and not tool_match.search(normal(name))):
                tools.setdefault(name.casefold(),name)
    for group in list(categories):
        values = [v for v in categories[group] if v.casefold() not in tools]
        if values:
            categories[group] = values
        else:
            del categories[group]
    if tools:
        categories["الأدوات"] = list(tools.values())


def skills(text):
    text = normal(text)
    found = {}
    for group, items in groups.items():
        for item in items.split():
            name = item.replace("_", " ")
            if re.search(skill_pattern(name),text):
                found.setdefault(group, []).append(name)
    return found

def aligned(text):
    text = normal(text)
    for name in aliases:
        text = re.sub(skill_pattern(name),name.lower(),text)
    return text

def project_entries(lines):
    """Keep wrapped descriptions and technology lists with the preceding title."""
    tech = re.compile(r"^(?:technologies|tech stack|tools used|التقنيات|الأدوات المستخدمة)\s*[:：]",re.I)
    heading = re.compile(r"^(?:مشروع\s+(?:التخرج|بحثي|تقني|جامعي)|graduation project|research .{0,20}project|capstone project)",re.I)
    numbered = re.compile(r"^(?:[([]?\d{1,2}[.)\]،:-]|(?:مشروع|project)\s*#?\d+)\s*",re.I)
    bullet = re.compile(r"^[-*•▪●]\s+")
    bullet_list = len(lines)>1 and all(bullet.match(s) for s in lines)
    entries = []
    for i,line in enumerate(lines):
        following = lines[i+1] if i+1<len(lines) else ""
        previous = lines[i-1] if i else ""
        start = (not entries or (not tech.match(line) and not heading.match(line) and
                 (numbered.match(line) or bullet_list or
                  (bullet.match(line) and re.search(r"[:：]|\s-\s",line)) or
                  heading.match(following) or
                  (tech.match(previous) and not previous.endswith((",", "،"))) or
                  re.match(r"^(?:project|مشروع)\s*(?:\d+|[:：])",line,re.I) or
                  re.match(r"^.{2,65}\s[—–]\s[^\d]",line))))
        if start:
            entries.append({"title":bullet.sub("",line),"description":"","technologies":""})
        else:
            entry = entries[-1]
            field = "technologies" if tech.match(line) or (entry["technologies"] and previous.endswith((",", "،"))) else "description"
            entry[field] = (entry[field]+" "+tech.sub("",line).strip()).strip()
    return entries


def analyze(cv, job, lang="ar", blocks=None):
    en = lang == "en"
    source = cv.strip()
    cv, job = clean(cv), clean(job)
    if len(cv)<20 or (job and len(job)<10):
        raise ValueError("Use 20+ resume characters. Optional job descriptions need 10+." if en else "أدخل سيرة من 20 حرفًا واترك الوصف فارغًا أو أدخل 10 أحرف على الأقل.")
    info = contacts(cv)
    if blocks is None:
        blocks = extract_sections(cv)
    filled = {key for key,lines in blocks.items() if lines}
    info.update({key:(" " if key=="الملخص" else "\n").join(lines)
                 for key,lines in blocks.items() if lines})
    entries=project_entries(blocks.get("المشاريع",[]))
    categories = skills(cv)
    have = set(sum(categories.values(), []))
    required = set(sum(skills(job).values(), []))
    missing = sorted(required-have)
    vectorizer = TfidfVectorizer(stop_words="english")
    try:
        vectors = vectorizer.fit_transform([aligned(cv),aligned(job)])
    except ValueError:
        raise ValueError("No words to compare." if en else "تعذر تحديد كلمات للمقارنة.")
    similarity = round(100*cosine_similarity(vectors[0],vectors[1])[0,0])
    coverage = round(100*len(required & have)/len(required)) if required else None
    review = audit(cv,blocks,info,have,missing,en)
    uncertain = not filled.intersection({"الخبرة","المشاريع","التعليم","المهارات","التدريب","الشهادات","التطوع"})
    if uncertain:
        review = [dict(priority="high",title="Check extraction" if en else "تحقق من قراءة السيرة",
                       evidence="No main section could be verified." if en else "تعذّر تمييز الأقسام الرئيسية بثقة.",
                       action="Check the text and add section headings before using the report." if en else "افتح النص المستخرج وراجع عناوين الأقسام ثم أعد التحليل قبل الاعتماد على التقرير.",
                       template="")]
    info.pop("الأدوات",None)
    compact_tools(cv,blocks,categories)
    tips = [item["action"] for item in review if item["priority"]!="strength"]
    if en:
        info = {labels[k]:v for k,v in info.items()}
        categories = {labels[k]:v for k,v in categories.items()}
    def label(key):
        return labels[key] if en else key
    checks = {label(k):label(k) in info for k in ("البريد","الهاتف")}
    checks.update({label(k):k in filled for k in ("التعليم","الخبرة","المهارات","المشاريع")})
    terms = vectorizer.get_feature_names_out()
    keywords = [terms[i] for i in vectors[1].toarray()[0].argsort()[::-1] if vectors[1,i] and not vectors[0,i]][:8]
    return dict(uncertain=uncertain,extracted_text=source,projects=entries,review=review,checks=checks, words=len(cv.split()), score=round(.7*coverage+.3*similarity) if required else (similarity if job else None),
                similarity=similarity if job else None, coverage=coverage, matched=sorted(required & have),
                missing=missing, keywords=keywords, categories=categories, info=info,
                tips=tips or ["قدّم أكثر إنجازاتك ارتباطًا بالوظيفة في أول السيرة."])

sample = """سارة خالد
sara@example.com
التعليم: بكالوريوس علوم الحاسب
الخبرة: تطوير نماذج تصنيف النصوص باستخدام Python و PyTorch
المهارات: Machine Learning, SQL, Git
المشاريع: تحليل مشاعر العملاء"""
target = "NLP Engineer — Python, NLP, Transformers, PyTorch, Machine Learning"

def audit(cv, blocks, info, have, missing, en):
    """Evidence-based editing prompts. Missing evidence is not proof of absence."""
    def tr(ar, english):
        return english if en else ar

    cards = []
    def add(level, title, evidence, action, template=""):
        cards.append(dict(priority=level, title=title, evidence=evidence,
                          action=action, template=template))

    def body(section):
        return " ".join(blocks.get(section, []))

    summary = body("الملخص")
    work = body("الخبرة")
    projects = body("المشاريع")
    education = body("التعليم")
    proof = " ".join([work,projects,body("التطوع"),body("التدريب")])
    links = re.search(r"github\.com|gitlab\.com|behance\.net|portfolio|kaggle\.com",cv,re.I)
    if "البريد" not in info:
        add("high",tr("سهولة التواصل","Contact details"),
            tr("لم تُقرأ صيغة بريد إلكتروني كاملة.","No complete email address was detected."),
            tr("ضع بريدًا مهنيًا قابلًا للنسخ قرب الاسم، وراجع النص المستخرج.","Put a selectable professional email beside your name and verify its extraction."))
    else:
        add("strength",tr("بيانات التواصل","Contact details"),
            tr("أمكن استخراج البريد الإلكتروني.","Your email was readable."),
            tr("اختبر روابط التواصل من نسخة PDF النهائية.","Test the contact links in your final PDF."))
    title = next(iter(cv.splitlines()[1:2]),"")
    if title.count("|")>=2:
        add("medium",tr("تركيز العنوان","Headline focus"),title[:150],
            tr("اختر مسمى واحدًا لكل طلب، ثم تخصصًا وأداة تخدمه. انقل بقية الاهتمامات إلى المهارات.",
               "Lead with one target role, then a specialty and relevant tool. Move other interests to Skills."))
    if not summary:
        add("medium",tr("الملخص المهني","Professional summary"),
            tr("لم نرصد ملخصًا تحت عنوان واضح.","No summary under a recognized heading."),
            tr("إذا لم يتضح تخصصك من العنوان، أضف سطرين يربطان تخصصك بدليل عملي.","If your focus is unclear, add two lines that connect it to real work."),
            tr("[التخصص] مع خبرة تطبيقية في [المجال]. أنجزت [مساهمة] باستخدام [أداة].",
               "[Role] with hands-on experience in [area]. Delivered [contribution] using [tool]."))
    elif len(summary.split())>55 or re.search(r"seeks? to|motivated|passionate|تسعى|أسعى|شغوف",summary,re.I):
        add("medium",tr("اختصار الملخص","Sharpen your summary"),summary[:150]+"…",
            tr("استبدل هدفًا عامًا بمشروع محدد. اذكر تخصصًا واحدًا ودورك في المشروع ونتيجة قابلة للتحقق.",
               "Replace broad aspirations with one specialty, a named project, your role and a verifiable result."),
            tr("متخصص في [المجال]. طوّرت [جزءًا محددًا] في [المشروع] باستخدام [الأداة] بهدف [الغرض].",
               "[Specialty] graduate. Built [component] for [project] using [tool] to [purpose]."))
    if missing:
        gap=", ".join(missing[:6])
        add("high",tr("متطلبات الوظيفة","Job requirements"),gap,
            tr("لم نرصد "+gap+" في السيرة. إن استخدمتها، أضف مثالًا في الخبرة أو المشاريع. وإلا اجعلها خطة تعلّم.",
               "No evidence found for "+gap+". Show where you used these if true. Otherwise treat them as learning goals."))
    if not work and not body("التدريب") and projects:
        add("medium",tr("الخبرة التطبيقية","Practical experience"),
            tr("لم نرصد قسم خبرة وظيفية مستقلًا.","No separate employment section detected."),
            tr("ضع أقوى مشروع أو تدريب بعد الملخص وحدد مسؤوليتك ومدته. لا تعرض مشروعًا جامعيًا كوظيفة.",
               "Lead with your strongest project or internship and state scope and dates. Label academic work accurately."))
    if not proof.strip():
        add("high",tr("الدليل العملي","Work samples"),tr("لم نرصد تفاصيل مشاريع أو خبرات.","No projects or work details detected."),
            tr("أضف مثالًا من تدريب أو تطوع أو مشروع دراسي مع اسم الجهة ودورك والمخرج.","Add a course, internship or volunteer example with context, role and deliverable."))
    for key,content in [("المشاريع",projects),("الخبرة",work)]:
        if not content:
            continue
        area=labels[key] if en else key
        if not re.search(r"(?i)\b(built|implemented|developed|designed|led|deployed|created|improved|طورت|صممت|نفذت|قدت|بنيت|أنشأت)\b",content) or (len(content.split())>65 and not re.search(r"(?m)^\s*[•●▪-]",'\n'.join(blocks[key]))):
            if key=="الخبرة":
                add("high",area+tr(" · وصف المسؤوليات"," · Responsibilities"),content[:150],
                    tr("أضف لكل جهة المسمى والمدة ومسؤولية محددة. وضّح ما نفّذته بنفسك وما شاركت فيه تحت إشراف.",
                       "Give the role, dates and one specific responsibility per employer. Distinguish independent work from supervised tasks."),
                    tr("تولّيت [مهمة] ضمن [الفريق أو الجهة] خلال [الفترة] مع الالتزام بـ[معيار العمل].",
                       "Handled [task] with [team] during [period], following [standard]."))
            else:
                add("high",area+tr(" · توضيح المساهمة"," · Show ownership"),content[:155]+"…",
                tr("افصل وصف المنتج عن مساهمتك. اكتب نقطتين لكل دور أو مشروع، الأولى لما نفذته بنفسك والثانية لاختباره أو أثره.",
                   "Separate product features from your work. Write two bullets per entry, one for your contribution and one for testing or impact."),
                tr("نفّذت [المكوّن] باستخدام [التقنية] لحل [المشكلة]. تحققت من [النتيجة] عبر [اختبار].",
                   "Implemented [component] using [tool] to address [problem]. Verified [outcome] through [test]."))
        if not re.search(r"\b(?:19|20)\d{2}\b",content):
            add("medium",area+tr(" · التواريخ"," · Dates"),tr("لم نرصد سنة في هذا القسم.","No year detected here."),
                tr("وضّح فترة كل مشاركة بالشهر والسنة أو اكتب «حتى الآن» للعمل المستمر.","Use month and year for each entry, with Present for ongoing work."))
    if proof.strip() and not have.intersection(health) and not re.search(r"\d+(?:[.,]\d+)?\s*(?:[%٪]|users|records|hours|minutes|requests|samples|مستخدم|سجل|ساعة|دقيقة|إعلان|عينة)|(?:f1|accuracy|دقة)\s*[:=]?\s*\d",proof,re.I):
        ai = bool(have & {"BERT","Machine Learning","NLP","Deep Learning","NER"})
        add("high",tr("إثبات الأثر","Evidence of impact"),
            tr("لم نرصد مقياسًا واضحًا للنتائج في الخبرة أو المشاريع.","No clear outcome metric detected in work or projects."),
            tr("اذكر عدد العينات وكيف فُصلت بيانات الاختبار وقيمة F1 إن قستها فعلًا. عند غياب القياس، صف اختبارًا موثقًا وحدوده." if ai else "اذكر حجم العمل أو الوقت الموفر من سجل حقيقي. إن لم يتوفر رقم فصف ما تغيّر وكيف تحققت منه.",
               "Report sample size, test split and F1 only if measured. Otherwise describe a documented test and its limitations." if ai else "Use verified scope or time saved. Without numbers, describe the change and how you verified it."))
    demonstrated=set(sum(skills(proof).values(),[]))
    unsupported=sorted(have-demonstrated)
    if unsupported and proof.strip():
        add("medium",tr("ربط المهارات بالتطبيق","Connect skills to work"),", ".join(unsupported[:6]),
            tr("هذه أمثلة لم نجدها في وصف المشاريع أو الخبرة. اختر الأكثر صلة واشرح أين طبقته، واحذف ما لا تستطيع شرحه.",
               "These appear outside work and projects. Show how you applied the most relevant ones and remove claims you cannot explain."))
    if projects:
        add("strength" if links else "medium",tr("نماذج الأعمال","Portfolio"),
            tr("رصدنا رابط أعمال ومشاريع." if links else "لم نرصد رابط أعمال معروفًا.","Portfolio and projects detected." if links else "No recognized portfolio link detected."),
            tr("أضف رابط عرض أو مستودع بجوار كل مشروع متاح للنشر، مع شرح التشغيل وصورة للنتيجة.",
               "Link each public project directly to a demo or repository with setup instructions and a result screenshot."))
    if not education or not re.search(r"(?:19|20)\d{2}",education):
        add("medium",tr("التعليم","Education"),education[:110] or tr("لم نرصد قسم التعليم.","No education section detected."),
            tr("اجمع المؤهل والتخصص والجامعة وسنة التخرج أو التاريخ المتوقع في سطر واضح.",
               "Include degree, field, institution and graduation year or expected date together."))
    if re.search(r"الربمجيات|مرشوع|المهين|االصطناعي|�|\b(?:github|linkedin)\.com/[^\n]*\n\w+-",cv,re.I):
        add("medium",tr("ترتيب النص عند الاستخراج","PDF reading order"),
            tr("ظهر تشوّه في بعض الكلمات أو انقسام رابط عند استخراج النص.","Some words or links appear broken in extracted text."),
            tr("انسخ النص إلى محرر بسيط وراجع الترتيب والروابط. جرّب نسخة بعمود واحد وخط يدعم العربية إن تكرر الخلل.",
               "Paste the PDF text into a plain editor and check reading order and links. Try a single column and an embedded font if needed."))
    if education and projects:
        add("strength",tr("التعليم والمشاريع","Education and projects"),tr("ظهر محتوى في القسمين.","Both sections contain details."),
            tr("قدّم المشروع الأقرب للوظيفة واحتفظ ببيانات التعليم مختصرة.","Put the most relevant project first and keep education concise."))
    if have & {"Dentistry","Patient Care","Nursing","Clinical diagnosis","Dental fillings","Medical records"}:
        add("medium",tr("الخبرة المهنية والخصوصية","Clinical experience and privacy"),
            tr("وردت مهارات في الرعاية الصحية.","Healthcare skills were detected."),
            tr("اربط كل جهة بفترة العمل ونطاق المسؤولية ومستوى الإشراف. اذكر ترخيصك إن وجد دون بيانات المرضى.",
               "List dates, scope and supervision for each placement. Include applicable licensing without patient details."))
    return sorted(cards,key=lambda item: ["high","medium","strength"].index(item["priority"]))
