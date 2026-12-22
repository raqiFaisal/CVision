const icons={
spark:'M10 3Q11 12 19 13Q11 14 10 22Q9 14 1 13Q9 12 10 3ZM19 1V8M15.5 4.5H22.5',
job:'M3 7H21V21H3ZM8 7V3H16V7M3 12Q12 16 21 12M12 12V16',
file:'M5 2H14L20 8V22H5ZM14 2V8H20M9 12H16M9 17H15',
text:'M4 6V3H20V6M12 3V21M8 21H16',
upload:'M12 16V3M6 9L12 3L18 9M3 15V21H21V15',
lock:'M5 10H19V21H5ZM8 10V7A4 4 0 0 1 16 7V10M12 14V17',
arrow:'M20 12H4M11 5L4 12L11 19'}
document.querySelectorAll('i').forEach(i=>i.innerHTML='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+icons[i.dataset.icon]+'"/></svg>')
for(let i=0;i<45;i++){
 waves.innerHTML+='<path d="M-10 '+(65+i*5)+' C240 '+(420-i*6)+' 320 60 720 200 S1200 '+(350-i*8)+' 1450 '+(75+i*5)+'" stroke="#8961ff" stroke-opacity=".24" stroke-width=".9" fill="none"/>'
}
function mode(text){
 examples.hidden=drop.hidden=text
 cv.hidden=!text
 upload.classList.toggle('chosen',!text)
 paste.classList.toggle('chosen',text)
 results.hidden=true
 error.textContent=''
}
upload.onclick=()=>mode(false)
paste.onclick=()=>mode(true)
const scanButton=document.getElementById("scanPdf")
scanButton.onclick=()=>{
 scanButton.setAttribute("aria-pressed",String(scanButton.getAttribute("aria-pressed")!=="true"))
 describeFile()
 results.hidden=true
}
function describeFile(){
 const file=pdf.files[0]
 scanButton.hidden=removePdf.hidden=!file
 const scanning=scanButton.getAttribute("aria-pressed")==="true"
 scanButton.textContent=scanning?(english?"✓ Read as image":"✓ قراءة الملف كصورة"):(english?"Read as image":"قراءة الملف كصورة")
 drop.classList.toggle('loaded',!!file)
 if(file)filename.textContent=file.name
 else if(!filename.querySelector('span'))filename.textContent=tr('اختر ملف PDF')
 fileHint.textContent=file
  ? scanning?(english?'OCR requires Tesseract 5. Check names and numbers.':'تحتاج قراءة الصور إلى Tesseract 5. راجع الأسماء والأرقام.') : Math.ceil(file.size/1024)+' KB · '+(english?'Click the file to replace it':'اضغط على الملف لاستبداله')
  : ''
}
pdf.onchange=()=>{
 scanButton.setAttribute("aria-pressed","false")
 mode(false)
 const file=pdf.files[0]
 if(file && (!/\.pdf$/i.test(file.name)||file.size>5242880)){
  pdf.value=''
  error.textContent=english?'Choose a PDF up to 5 MB.':'اختر ملف PDF حتى 5 ميغابايت.'
 }
 describeFile()
}
removePdf.onclick=()=>{pdf.value='';pdf.onchange()}
job.oninput=()=>count.textContent=job.value.length+' / 6000'
editor.oninput=()=>results.hidden=true
editor.onsubmit=async event=>{
 event.preventDefault()
 if(editor.inert)return
 results.hidden=true
 error.textContent=''
 const body=new FormData()
 body.append('lang',english?'en':'ar')
 body.append('job',job.value)
 if(!cv.hidden)body.append('cv',cv.value)
 else if(pdf.files.length){
  body.append('file',pdf.files[0])
  body.append('force_ocr',scanButton.getAttribute('aria-pressed'))
 }
 else return error.textContent=tr('اختر ملفًا أو الصق نص سيرتك أولًا.')
 if(job.value.trim() && job.value.trim().length<10)return error.textContent=tr('أدخل وصفًا للوظيفة من 10 أحرف على الأقل.')
 language.disabled=submitBtn.disabled=true
 editor.inert=true
 const began=Date.now()
 const busy=document.createElement('aside')
 busy.className='busy'
 busy.setAttribute('role','status')
 editor.after(busy)
 const update=()=>{
  const seconds=Math.floor((Date.now()-began)/1000)
  busy.textContent=(english?'Analyzing…':'جارٍ التحليل…')+' · '+Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0')
 }
 update()
 const timer=setInterval(update,1000)
 try{
  const response=await fetch('/analyze',{method:'POST',headers:{'X-CVision':'local'},body})
  const data=await response.json()
  if(!response.ok)throw Error(data.detail)
  error.textContent=''
  lastReport=data
  dashboard(data)
  results.hidden=false
  results.focus({preventScroll:true})
  results.scrollIntoView({behavior:'smooth'})
 }catch(e){error.textContent=e.message}
 finally{clearInterval(timer);busy.remove();editor.inert=false;language.disabled=submitBtn.disabled=false}
}

const translations={
 "إزالة الملف":"Remove file",
  "محلل السيرة": "Resume analyzer",
  "كيف يعمل؟": "How it works",
  "تحليل ذكي للسيرة الذاتية": "Smart resume analysis",
  "اكتشف مدى": "See how well",
  "توافق سيرتك": "your resume matches",
  "مع الوظيفة": "the job",
  "قارن سيرتك الذاتية بوصف الوظيفة واحصل على تقرير مفصّل وتوصيات لتحسين فرصك.": "Compare your resume with a job description for a detailed report and tailored tips.",
  "السيرة الذاتية": "Resume",
  "رفع ملف": "Upload PDF",
  "لصق النص": "Paste text",
  "اسحب ملف سيرتك هنا أو": "Drop your resume here or",
  "تصفّح الملفات": "browse files",
  "PDF نصي أو مصوّر · بحد أقصى 5 ميغابايت": "Text or scanned PDF · Up to 5 MB",
  "الوصف الوظيفي": "Job description",
  "الصق وصف الوظيفة التي ترغب في التقديم عليها.": "Paste the description of the job you want.",
  "تحليل السيرة الذاتية": "Analyze resume",
  "كيف يعمل CVision؟": "How does CVision work?",
  "فهمت": "Got it",
  "اختر ملف PDF": "Choose a PDF",
  "اختر ملفًا أو الصق نص سيرتك أولًا.": "Upload or paste a resume first.",
  "أدخل وصفًا للوظيفة من 10 أحرف على الأقل.": "Enter at least 10 characters for the job description.",
  "تقرير التوافق التقديري": "Estimated match",
  "التشابه النصي": "Text similarity",
  "تغطية المهارات": "Skill coverage",
  "غير متاحة": "Unavailable",
  "مهارات مطابقة": "Matching skills",
  "مهارات لم نجدها": "Skills not found",
  "كلمات من الإعلان لم ترد في السيرة": "Other job keywords not found",
  "توصيات": "Recommendations"
}
let english=false,lastReport=null
const tr=text=>english?(translations[text]||text):text
const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT)
const entries=[]
while(walker.nextNode()){
 const node=walker.currentNode
 if(translations[node.data.trim()])entries.push([node,node.data])
}
const help=[...helpBox.querySelectorAll('p')]
const original=help.map(el=>el.textContent)
const placeholders=[cv.placeholder,job.placeholder]
function setLanguage(en){
 english=en
 document.documentElement.lang=en?'en':'ar'
 document.documentElement.dir=en?'ltr':'rtl'
 document.title=en?'CVision | Resume analyzer':'CVision | محلل السيرة الذاتية'
 language.textContent=en?'العربية':'English'
 for(const [node,text] of entries)node.data=text.replace(text.trim(),tr(text.trim()))
 help[0].textContent=en?'Upload a text or scanned PDF (20 pages maximum), or paste your resume. Add the job description and analyze. Both fields accept English and Arabic.':original[0]
 help[1].textContent=en?'Add a job description to compare recognized skills. Check the extracted text for reading or classification errors.':original[1]
 cv.placeholder=en?'Paste your resume here…':placeholders[0]
 job.placeholder=en?'Paste your job description here…\n\nInclude the role, skills, responsibilities and experience.':placeholders[1]
 cv.setAttribute('aria-label',en?'Resume text':'نص السيرة')
 job.setAttribute('aria-label',tr('الوصف الوظيفي'))
 if(!pdf.files.length && !filename.querySelector('span'))filename.textContent=tr('اختر ملف PDF')
 describeFile()
 document.querySelector('.jobHint').textContent=en?'Optional · Leave blank for a standalone resume review.':'اختياري · اتركه فارغًا لمراجعة السيرة دون وظيفة محددة.'
 const again=!results.hidden
 error.textContent=''
 results.hidden=true
 if(again && lastReport){dashboard(lastReport);results.hidden=false}
}
language.onclick=()=>{setLanguage(!english);localStorage.setItem('language',document.documentElement.lang)}
setLanguage(localStorage.getItem('language')==='en')

function dashboard(d){
 const t=(ar,en)=>english?en:ar
 const pct=n=>n==null?'—':n+t('٪','%')
 const make=(parent,tag,cls='',text='')=>{
  const el=document.createElement(tag)
  el.className=cls
  el.textContent=text
  parent.append(el)
  return el
 }
 results.replaceChildren()
 const targeted=d.targeted
 const tiles=make(results,'nav','tiles')
 tiles.setAttribute('aria-label',t('أقسام التقرير','Report sections'))
 const titles=english?['CV analysis','Job match','AI suggestions','Analytics']:['تحليل السيرة','مطابقة الوظيفة','توصيات ذكية','المؤشرات']
 const paths=[
 'M13 2H5V11M13 2V8H20L13 2M20 8V22H11M10 16A4 4 0 1 1 2 16A4 4 0 1 1 10 16M9 19L12 22',
 'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12M18 12A6 6 0 1 1 6 12A6 6 0 1 1 18 12M14 12A2 2 0 1 1 10 12A2 2 0 1 1 14 12',
 'M12 6Q9 0 6 5Q2 6 4 10Q0 14 5 17Q6 23 12 20V6M4 10L7 11M5 17L8 15M12 9H16L19 5M12 13H21M12 17H16L19 21',
 'M3 14L9 8L13 12L22 3M17 3H22V8M5 21V17M10 21V13M15 21V15M20 21V11']
 const captions=english?['Extracted details and skills','Compare job requirements','Improve your resume','Metrics and ATS checks']:['استخراج وتحليل السيرة الذاتية','مطابقة الوظائف والمهارات','توصيات ذكية للتحسين','تقارير ونتائج تفصيلية']
 const panels=titles.map((title,i)=>{
  const btn=make(tiles,'button','tile')
  const icon=make(btn,'i')
  icon.innerHTML='<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="'+paths[i]+'"/></svg>'
  make(btn,'b','',title)
  btn.title=captions[i]
  const panel=make(results,'article','panel')
  panel.id='part'+i
  btn.setAttribute('aria-controls',panel.id)
  btn.onclick=()=>panels.forEach((p,j)=>{
   p.hidden=i!==j
   tiles.children[j].setAttribute('aria-pressed',String(i===j))
  })
  make(panel,'h3','',captions[i])
  return panel
 })
 const [profile,match,advice,charts]=panels
 const line=(p,k,v)=>{
  const item=make(p,'section','datum')
  make(item,'b','',k)
  make(item,'bdi','',String(v))
 }
 const chips=(p,k,values,cls='')=>{
  make(p,'h4','',k)
  const box=make(p,'aside','chips '+cls)
  if(!values.length)box.textContent='—'
  values.forEach(v=>make(box,'bdi','',v))
  if(cls==='toolList' && values.length>6){
   const toggle=make(box,'button','moreTools')
   toggle.type='button'
   function expand(open){
    box.classList.toggle('compact',!open)
    toggle.setAttribute('aria-expanded',String(open))
    toggle.textContent=open?t('عرض أقل','Show less'):t('عرض المزيد','Show more')+' ('+(values.length-6)+')'
   }
   toggle.onclick=()=>expand(box.classList.contains('compact'))
   expand(false)
  }
 }
 const note=(p,text)=>make(p,'small','explain',text)
 const inspect=make(profile,'details','review extracted')
 make(inspect,'summary','',t('مراجعة النص المستخرج وتعديله','Check and edit extracted text'))
 note(inspect,t('صحّح الترتيب أو أضف عناوين للأقسام ثم أعد التحليل. يبقى الملف الأصلي كما هو.','Correct reading order or add section headings, then analyze again. The original file stays unchanged.'))
 const draft=make(inspect,'textarea')
 draft.value=d.extracted_text
 draft.dir='auto'
 draft.maxLength=50000
 draft.setAttribute('aria-label',t('النص المستخرج','Extracted text'))
 const rerun=make(inspect,'button','primary',t('تحليل النص المعدّل','Analyze edited text'))
 rerun.onclick=()=>{
  cv.value=draft.value
  mode(true)
  editor.requestSubmit()
 }
 if(d.fragmented || d.ocr_pages || d.uncertain){
  const warning=make(results,'aside','readWarning')
  const message=d.fragmented
   ? t('توجد حروف متقطعة محتملة. راجع النص أو جرّب قراءة الملف كصورة باستخدام Tesseract 5.','Possible broken letters. Review the text or try Read as image with Tesseract 5.')
   : d.uncertain
   ? t('تعذّر تحديد الأقسام بثقة. راجع ترتيب النص قبل اعتماد النتائج.','Section detection was uncertain. Check reading order before relying on the results.')
   : t('استُخرج النص من الملف. تأكّد من الأسماء والأرقام وحدود الأقسام.','Text extracted from PDF. Verify names, numbers and section boundaries.')
  make(warning,'bdi','',message)
  const check=make(warning,'button','',t('مراجعة النص','Review text'))
  check.onclick=()=>{
   tiles.children[0].click()
   inspect.open=true
   draft.focus()
  }
  results.insertBefore(warning,tiles)
 }
 let linkRow
 if(d.links?.length){
  const row=linkRow=make(profile,'section','datum linkRow')
  make(row,'b','',t('الروابط','Links'))
  const list=make(row,'div','profileLinks')
  for(const url of d.links){
   if(!/^https?:\/\//i.test(url))continue
   const a=make(list,'a','',url.replace(/^https?:\/\//i,''))
   a.href=url
   a.target='_blank'
   a.rel='noopener noreferrer'
   a.dir='ltr'
  }
 }
 for(const [k,v] of Object.entries(d.info)){
  if(!['Projects','المشاريع'].includes(k)||!d.projects?.length){
   line(profile,k,v)
   if(linkRow && ['الهاتف','Phone','البريد','Email'].includes(k))profile.append(linkRow)
   continue
  }
  make(profile,'h4','level',k+' · '+d.projects.length)
  for(const project of d.projects){
   const card=make(profile,'section','projectCard')
   make(card,'bdi','',project.title)
   if(project.description)make(card,'aside','',project.description).dir='auto'
   if(project.technologies)chips(card,t('التقنيات','Technologies'),project.technologies.split(/[,،] */))
  }
 }
 if(d.tentative_projects?.length){
  make(profile,'h4','level',t('أسطر تحتاج مراجعة','Lines to review'))
  note(profile,t('صنّفها النموذج كمشاريع دون إشارة صريحة إلى مشروع في النص القريب. لم تُحتسب في العدد.','The model suggested projects without a nearby project label. These are excluded from the count.'))
  for(const text of d.tentative_projects)make(profile,'bdi','datum',text)
 }
 if(Object.keys(d.categories).length){
  const skills=make(profile,'section','skillGroups')
  make(skills,'h4','level',t('المهارات والأدوات','Skills and tools'))
  for(const [k,v] of Object.entries(d.categories)){
   const group=make(skills,'section','skillGroup')
   chips(group,k,v,['Tools','الأدوات'].includes(k)?'toolList':'')
  }
 }
 const meter=(p,k,n)=>{
  line(p,k,pct(n))
  if(n!=null){
   const bar=make(p,'progress')
   bar.max=100
   bar.value=n
   bar.setAttribute('aria-label',k)
  }
 }
 const total=Object.keys(d.requirements).length
 if(targeted){
 meter(match,tr('تغطية المهارات')+' ('+d.matched.length+'/'+total+')',d.coverage)
 if(!total)note(match,t('لم نتعرّف على مهارات محددة في الإعلان.','No known skills detected in the job description.'))
 chips(match,tr('مهارات مطابقة'),d.matched,'positive')
 chips(match,tr('مهارات لم نجدها'),d.missing,'missing')
 for(const [phrase,evidence] of Object.entries(d.requirements)){
  if(evidence)line(match,phrase,evidence)
 }
 if(Object.keys(d.pending).length){
  make(match,'h4','',t('روابط محتملة تحتاج مراجعة · غير محسوبة','Possible connections · excluded from matches'))
  for(const [phrase,evidence] of Object.entries(d.pending))line(match,phrase,evidence)
 }
 note(match,d.local?t('النسبة مبنية على قاموس المهارات ومرادفاتها.','Coverage uses a skill dictionary and aliases.'):t('النسبة لذكر المتطلبات حرفيًا ضمن ما حدّده النموذج. الترجمات والاستنتاجات تحتاج مراجعة، وذكر الأداة لا يثبت إتقانها.','Coverage counts literal mentions among model-selected requirements. Review paraphrases and translations. Mentions do not prove proficiency.'))
 }else note(match,t('أضف وصف الوظيفة وأعد التحليل لمقارنة المهارات.','Add a job description and analyze again to compare skills.'))
 note(advice,t('راجع الدليل قبل اعتماد التعديل.','Review the evidence before editing.'))
 if(!d.review.length)note(advice,t('لم يرجع النموذج توصيات موثّقة.','No supported recommendations returned.'))
 const levels={high:t('ابدأ هنا','Start here'),medium:t('تحسينات إضافية','Refinements'),strength:t('نقاط قوة','Strengths')}
 for(const [key,label] of Object.entries(levels)){
  const items=d.review.filter(r=>r.priority===key)
  if(!items.length)continue
  make(advice,'h4','level',label+' · '+items.length)
  for(const item of items){
   const box=make(advice,'details','review '+key)
   box.open=key==='high'||(!advice.querySelector('details[open]') && key==='medium')
   make(box,'summary','',item.title)
   make(box,'small','evidence',item.evidence).dir='auto'
   make(box,'aside','action',item.action)
   if(item.template){
    make(box,'b','',t('صياغة مقترحة','Draft wording'))
    make(box,'blockquote','',item.template)
   }
  }
 }
 if(targeted){
 meter(charts,t('تغطية المتطلبات','Requirement coverage'),d.coverage)
 line(charts,t('متطلبات مرتبطة بدليل','Requirements with evidence'),d.matched.length+' / '+total)
 }
 if(d.local){
  if(targeted)meter(charts,t('التشابه النصي','Text similarity'),d.similarity)
 }
 line(charts,t('عدد الكلمات','Word count'),d.words)
 make(charts,'h4','',t('فحوص قابلية القراءة · ATS','ATS readability checks'))
 for(const [key,ok] of Object.entries(d.checks))line(charts,key,ok?t('✓ تم الرصد','✓ Detected'):t('لم نرصد محتوى','No content detected'))
 note(charts,t('فحوص نصية تقريبية. قد تختلف قراءة أنظمة التوظيف، وبعض الأقسام اختيارية.','Approximate text checks. Hiring systems vary and some sections are optional.'))
 tiles.children[targeted||d.fragmented||d.ocr_pages||d.uncertain?0:2].click()
}
