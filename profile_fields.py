"""Separate web addresses from resume prose and present short skills once."""
import re
from urllib.parse import urlsplit

WEB=re.compile(r"""(?<![\w@./-])(?:https?://|www\.|(?:[a-z0-9-]+\.)+(?:com|org|net|io|me|dev|ai|app|co|edu|sa|uk|de|ly|design|tech|info|site|xyz|pro|online|cloud|fr|in|ae|eg|ye|us)(?=[./?#\s,،;؛:)]|$))[^\s<>"'،؛|•]*""",re.I)
PREFIX=re.compile(r"^(?:github|linkedin|portfolio|website|links?|روابط|الروابط|الموقع الشخصي|معرض الأعمال)\s*[:：-]?\s*$",re.I)

def separate(text):
    links={}
    def replace(m):
        raw=m[0].rstrip('.,;:!?)]}،؛')
        url=raw if '://' in raw else 'https://'+raw
        try:
            parsed=urlsplit(url)
            if not parsed.hostname or parsed.username is not None or '\\' in url:
                return ''
            key=(parsed.netloc.lower(),parsed.path.rstrip('/'),parsed.query,parsed.fragment)
        except ValueError:
            return ''
        if key not in links or url.startswith('https://'):
            links[key]=url
        return ' '
    rows=[]
    for row in text.splitlines():
        clean=WEB.sub(replace,row)
        if clean!=row:
            clean=clean.strip(' |•–-')
            if PREFIX.fullmatch(clean) or not clean:
                continue
        rows.append(clean)
    return '\n'.join(rows),list(links.values())

def organize(report,en):
    from engine import normal,skill_pattern,groups,labels
    report['links']=separate(report['extracted_text'])[1]
    info=report['info']
    for key,value in list(info.items()):
        cleaned=separate(value)[0].strip()
        if cleaned:
            info[key]=cleaned
        else:
            del info[key]
    raw=info.pop('Skills' if en else 'المهارات','')
    categories={}
    seen=set()
    names={normal(term.replace('_',' ')):group for group,terms in groups.items() for term in terms.split()}
    def add(group,value):
        key=normal(value)
        if key and key not in seen:
            seen.add(key)
            categories.setdefault(group,[]).append(value)
    extra='Additional skills' if en else 'مهارات إضافية'
    soft='Soft skills' if en else 'المهارات الشخصية'
    for group,values in report['categories'].items():
        for name in values:
            if WEB.search(name) or '@' in name:
                continue
            if group in ('Extracted skills','مهارات مستخرجة'):
                tag=names.get(normal(name))
                group_name=(labels[tag] if en else tag) if tag else extra
            else:
                group_name=group
            add(group_name,name.strip())
    known=[re.compile(skill_pattern(v)) for vs in categories.values() for v in vs]
    for part in re.split(r'[\n,،;؛|•]+',raw):
        part=re.sub(r'^.*?[:：]\s*','',part.strip(' -–·')).strip()
        if not part or len(part)>55 or len(part.split())>6 or '@' in part or re.search(r'[.!؟]$',part):
            continue
        if any(pattern.fullmatch(normal(part)) for pattern in known):
            continue
        if re.search(r'التفكير|التنظيم|اتخاذ القرارات|العمل الجماعي|التواصل|القيادة|thinking|management of time|time management|decision making|teamwork|leadership',part,re.I):
            add(soft,part)
        elif not any(pattern.search(normal(part)) for pattern in known):
            add(extra,part)
    # Prefer specific wording over a shorter alias in the same group.
    if soft in categories:
        values=categories[soft]
        categories[soft]=[v for v in values if not any(
            len(other)>len(v) and re.search(skill_pattern(v),normal(other))
            for other in values)]
    order=['لغات البرمجة','المهارات التقنية','المهارات المهنية','الأدوات','المهارات الشخصية']
    if en:
        order=[labels[k] for k in order]
    report['categories']={k:sorted(categories[k],key=str.casefold) for k in dict.fromkeys(order+list(categories)) if k in categories}
    return report
