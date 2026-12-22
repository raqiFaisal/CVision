import subprocess
import unicodedata
from pathlib import Path
import pymupdf

import re

def restore_letters(chars):
    # Some RTL fonts map one glyph to multiple code points in visual order.
    # In MuPDF the continuation appears before the base with zero advance.
    result = []
    i = 0
    while i < len(chars):
        j = i
        while (j+1 < len(chars) and re.fullmatch("[ء-ي]",chars[j]["c"])
               and abs(chars[j]["bbox"][2]-chars[j]["bbox"][0]) < .001
               and re.fullmatch("[ء-ي]",chars[j+1]["c"])):
            j += 1
        result.extend(c["c"] for c in reversed(chars[i:j+1]))
        i = j+1
    return "".join(result)


def reading_order(rows, width):
    """Reorder only when separate columns are interleaved in the PDF stream."""
    if len(rows)<6:
        return rows
    best=None
    for split in range(25,76,2):
        x=width*split/100
        left=[r for r in rows if r[0][2]<x-3]
        right=[r for r in rows if r[0][0]>x+3]
        if min(len(left),len(right))<3:
            continue
        top=max(min(r[0][1] for r in group) for group in (left,right))
        bottom=min(max(r[0][1] for r in group) for group in (left,right))
        if bottom-top<25:
            continue
        crossing=[r for r in rows if r[0][0]<=x+3 and r[0][2]>=x-3]
        if any(top<=r[0][1]<=bottom for r in crossing):
            continue
        if best is None or len(crossing)<best[0]:
            best=(len(crossing),x,top,bottom)
    if best is None:
        return rows
    _,x,top,bottom=best
    start=next(i for i,r in enumerate(rows) if r[0][1]>=top-5)
    main=rows[start:]
    if any(r[0][0]<=x<=r[0][2] for r in main):
        return rows
    sides=[r[0][0]>x for r in main]
    if sum(a!=b for a,b in zip(sides,sides[1:]))<4:
        return rows
    return rows[:start]+sorted(main,key=lambda r: ((r[0][0]>x)!=sides[0],r[0][1]))

def order_arabic(chars):
    """Use physical glyph positions only within an Arabic run on one horizontal line."""
    out=[]
    i=0
    while i<len(chars):
        if not re.fullmatch("[ء-ي]",chars[i]["c"]):
            out.append(chars[i])
            i+=1
            continue
        j=i+1
        while j<len(chars) and re.fullmatch("[ء-ي ]",chars[j]["c"]):
            j+=1
        while j>i and chars[j-1]["c"]==" ":
            j-=1
        run=chars[i:j]
        widths=[c["bbox"][2]-c["bbox"][0] for c in run if c["c"]!=" "]
        if len(widths)>=3 and min(widths)>.001:
            # Keep ligatures and overlaid marks in their original groups.
            run=sorted(run,key=lambda c:-(c["bbox"][0]+c["bbox"][2]))
            typical=sorted(widths)[len(widths)//2]
            for k,c in enumerate(run):
                if c['c']==' ' and c.get('synthetic') and 0<k<len(run)-1:
                    gap=run[k-1]['bbox'][0]-run[k+1]['bbox'][2]
                    if gap<.25*typical:
                        continue
                out.append(c)
        else:
            out.extend(run)
        i=j
    return out

def page_layout(page):
    raw = page.get_text("rawdict",flags=pymupdf.TEXTFLAGS_RAWDICT & ~pymupdf.TEXT_PRESERVE_IMAGES)
    output = []
    for block in raw["blocks"]:
        for line in block.get("lines",[]):
            chars = [c for span in line["spans"] for c in span["chars"]]
            if abs(line["dir"][1])<0.01:
                chars=order_arabic(chars)
            text = restore_letters(chars)
            if re.fullmatch(r"\d{4}\s*[–-]\s*\d{4}",text) or re.match(r"^\d{4}\s*[–-]\s*\d{4}.*[ء-ي]",text):
                years=re.match(r"^(\d{4})\s*([–-])\s*(\d{4})",text)
                if years[1]>years[3] and chars[0]["origin"][0]>chars[-1]["origin"][0]:
                    text=years[3]+years[2]+years[1]+text[years.end():]
            if re.search("[ء-ي]",text):
                # Mixed lines can contain runs stored left-to-right on the page.
                if re.match(r"^\s*[—–]",text) and re.search("[ء-ي][A-Za-z]",text):
                    title,name = re.split(r"(?<=[ء-ي])(?=[A-Za-z])",text,maxsplit=1)
                    text = name+" — "+title.strip(" —–")
                elif re.search(r"\s+:([ء-ي ]+)$",text) and re.match("[A-Za-z]",text):
                    value,label = text.rsplit(":",1)
                    text = label.strip()+": "+value.strip()
                elif re.match(r"^\s+[ء-ي]",text) and len(re.findall("[ء-ي][A-Za-z]",text))>1:
                    runs = re.findall(r"[A-Za-z]+(?: [A-Za-z]+)*|[^A-Za-z]+",text)
                    text = " ".join(r.strip() for r in reversed(runs))
                text = re.sub(r"([ء-ي])([A-Za-z])",r"\1 \2",text)
                text = re.sub(r"^\)([A-Za-z/]+)\( (.+)$",r"\2 (\1)",text)
                if text.startswith("."):
                    text=text[1:]+"."
            if text.strip():
                output.append((line["bbox"],text.strip()))
    return unicodedata.normalize("NFKC","\n".join(text for _,text in reading_order(output,page.rect.width)))

import numpy as np
from PIL import Image
from scipy.ndimage import label,find_objects
import io
import os

def scan_rows(a):
    mask=a<145
    labels,_=label(mask)
    for j,(y,x) in enumerate(find_objects(labels)):
        w=x.stop-x.start
        h=y.stop-y.start
        if h>145 or w>850 or (w<8 and h>75) or (h>45 and abs(w-h)<5 and (labels[y,x]==j+1).mean()>.42) or w*h<5:
            region=mask[y,x]
            region[labels[y,x]==j+1]=False
    a=np.where(mask,a,255).astype('uint8')
    y=np.where(mask.sum(1)>4)[0]
    runs=np.split(y,np.where(np.diff(y)>4)[0]+1)
    runs=[part for r in runs for part in (np.split(r,[np.argmax(np.diff(r))+1]) if len(r)>140 else [r])]
    for r in runs:
        if len(r)<10:
            continue
        row=a[r[0]:r[-1]+1]
        xs=np.where((row<150).sum(0)>0)[0]
        if len(xs)<20:
            continue
        # Isolated round sidebar icons often become stray letters.
        gaps=np.where(np.diff(xs)>55)[0]
        if len(gaps) and xs[gaps[0]]-xs[0]<65:
            xs=xs[gaps[0]+1:]
        if len(xs)<15:
            continue
        row=row[:,xs[0]:xs[-1]+1]
        yield r[0],Image.fromarray(np.pad(row,18,constant_values=255))

def recognize_rows(images,lang,psm=7):
    """A multi-frame TIFF lets Tesseract score each row in a single process."""
    from csv import DictReader
    buf=io.BytesIO()
    images[0].save(buf,format="TIFF",save_all=True,append_images=images[1:])
    output=subprocess.run(["tesseract","stdin","stdout","--tessdata-dir",str(Path(__file__).parent/"tessdata"),
                           "--psm",str(psm),"-l",lang,"-c","tessedit_create_tsv=1"],input=buf.getvalue(),capture_output=True,check=True,
                          env=dict(os.environ,OMP_THREAD_LIMIT="1"),timeout=30)
    result=[[] for _ in images]
    for line in DictReader(output.stdout.decode().splitlines(),delimiter="\t",quoting=3):
        if line["level"]=="5":
            result[int(line["page_num"])-1].append((line["text"],float(line["conf"])))
    return [(" ".join(s for s,c in words),int(sum(c for s,c in words)/max(1,len(words)))) for words in result]

def scan_columns(rgb):
    """Find sidebar boundaries or broad vertical gutters before text recognition."""
    height,width,_=rgb.shape
    dark=(rgb[::8,:,1]<110).mean(axis=0)>.58
    changes=np.flatnonzero(dark[1:]!=dark[:-1])+1
    cuts=[x for x in changes if width*.2<x<width*.8
          and abs(dark[x-30:x].mean()-dark[x:x+30].mean())>.85]
    if cuts:
        x=min(cuts,key=lambda col:abs(col-width*.5))
        # Trim vertical rules in the gutter of the light column.
        left,right=rgb[:,:x],rgb[:,x:]
        if dark[x-1]:
            left,right=right,left
        density=(left.min(2)<150).mean(0)
        rules=np.flatnonzero(density>.72)
        if dark[x-1] and any(rules<width*.09):
            left=left[:,max(rules[rules<width*.09])+5:]
        elif not dark[x-1] and any(rules>left.shape[1]-width*.09):
            left=left[:,:min(rules[rules>left.shape[1]-width*.09])-5]
        return [left.min(2),255-right.max(2)]
    gray=rgb.min(2)
    if dark.mean()>.75:
        gray=255-rgb.max(2)
    density=(gray[height//6:height*9//10]<145).mean(0)
    blank=np.flatnonzero(density<.002)
    gaps=[g for g in np.split(blank,np.where(np.diff(blank)>1)[0]+1)
          if len(g)>width*.035 and .25*width<g.mean()<.75*width]
    if gaps:
        x=int(max(gaps,key=len).mean())
        if min((density[:x]>.02).mean(),(density[x:]>.02).mean())>.18:
            return [gray[:,:x],gray[:,x:]]
    return [gray]


def detailed_scan(page):
    scale=min(4,3600/max(page.rect.width,page.rect.height))
    pix=page.get_pixmap(matrix=pymupdf.Matrix(scale,scale),colorspace=pymupdf.csRGB)
    rgb=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,3)
    columns=scan_columns(rgb)
    images=[]
    for column in columns:
        rows=list(scan_rows(column))
        images.extend(im for _,im in rows)
    if not 6<=len(images)<=110:
        return ""
    arabic=recognize_rows(images,"ara",13)
    english=recognize_rows(images,"eng",7)
    lines=[]
    for (ar,ac),(en,ec) in zip(arabic,english):
        en=re.sub(r"\s*([@.])\s*",r"\1",en)
        email=re.search(r"[\w.+-]+@[\w.-]+\.\w+",en)
        if email:
            lines.append(email.group())
            continue
        numeric=bool(re.fullmatch(r"[+()\d .-]{7,}",en))
        if max(ac,ec)<30 and not numeric:
            continue
        selected=en if numeric or ec>ac else ar
        selected=re.sub(r"[‎‏‪-‮]","",selected).strip(" _'©®•")
        if sum(c.isalnum() for c in selected)>=3:
            lines.append(selected)
    return "\n".join(lines)


def fragmented_arabic(text):
    """Flag clusters of detached letters; tolerate common short words and conjunctions."""
    words=re.findall(r"[ء-ي]+",unicodedata.normalize("NFKC",text))
    single=sum(len(w)==1 and w not in ("و","أ","د","م","ب","هـ") for w in words)
    clusters=any(len(re.findall(r"(?<![ء-ي])[ء-ي](?![ء-ي])",row))>=3 for row in text.splitlines())
    return "�" in text or clusters or (single>=3 and single*12>=len(words))

def better_reading(original,candidate):
    """Conservatively retain the native text if OCR drops content or changes contacts."""
    if not candidate or fragmented_arabic(candidate):
        return False
    for pattern in (r"[ء-ي]",r"[A-Za-z]",r"\d"):
        if len(re.findall(pattern,candidate))<.85*len(re.findall(pattern,original)):
            return False
    if len(candidate)>len(original)*1.6:
        return False
    contacts=re.findall(r"[\w.+-]+@[\w.-]+|(?:https?://|www\.)\S+|[a-z0-9.-]+\.[a-z]{2,}/\S+",original,re.I)
    if any(link not in candidate for link in contacts):
        return False
    digits=re.sub(r"\D","",candidate)
    return all(re.sub(r"\D","",p) in digits for p in re.findall(r"\d[\d ()-]{6,}\d",original))

def scan_text(page,high_resolution):
    scale = min(3 if high_resolution else 2, 3000/max(page.rect.width,page.rect.height))
    pix = page.get_pixmap(matrix=pymupdf.Matrix(scale,scale),colorspace=pymupdf.csGRAY)
    output = subprocess.run(
        ["tesseract","stdin","stdout","--tessdata-dir",str(Path(__file__).parent/"tessdata"),
         "--psm","11","-l","ara+eng"],input=pix.tobytes("png"),capture_output=True,check=True,timeout=25,
         env=dict(os.environ,OMP_THREAD_LIMIT="1"))
    baseline = re.sub(r"[\u200e\u200f\u202a-\u202e]", "", output.stdout.decode()).strip()
    return unicodedata.normalize("NFKC",baseline)

def read_pdf(data, lang="ar", force_ocr=False):
    en = lang == "en"
    if len(data)>5242880 or not data.startswith(b"%PDF"):
        raise ValueError("Choose a PDF up to 5 MB." if en else "اختر ملف PDF حتى 5 ميغابايت.")
    pages = []
    scans = 0
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            if doc.needs_pass or len(doc)>20:
                raise ValueError()
            for page in doc:
                text = "" if force_ocr else page_layout(page)
                broken = any(c in text for c in ("�","Ǆ","ǁ","ƾ"))
                if broken or sum(c.isalpha() for c in text)<12 or (
                    len(text.strip())<100 and any(
                        pymupdf.Rect(img["bbox"]).get_area() > .5*page.rect.get_area()
                        for img in page.get_image_info())):
                    baseline=scan_text(page,force_ocr)
                    if force_ocr and baseline:
                        pages.append(unicodedata.normalize("NFKC",baseline))
                        scans+=1
                        continue
                    try:
                        detailed = detailed_scan(page)
                    except (subprocess.TimeoutExpired,subprocess.CalledProcessError):
                        if not baseline:
                            raise
                        detailed = ""
                    text = detailed if len(detailed)>max(18,len(baseline)*.58) else baseline or text
                    scans += 1
                elif fragmented_arabic(text):
                    try:
                        candidate=scan_text(page,True)
                    except (OSError,subprocess.SubprocessError):
                        candidate=""
                    if better_reading(text,candidate):
                        text=candidate
                        scans+=1
                pages.append(text)
    except (OSError,subprocess.SubprocessError):
        raise ValueError("OCR unavailable. Install Tesseract 5 or paste the text." if en else "تعذرت قراءة الصور. تحقق من تثبيت Tesseract 5 أو الصق النص يدويًا.")
    except Exception:
        raise ValueError("Use an unlocked PDF up to 20 pages." if en else "اختر ملفًا سليمًا غير محمي حتى 20 صفحة.")
    return "\n".join(pages), scans
