# CVision | محلّل السيرة الذاتية بالعربية والإنجليزية

**CVision** تطبيق ويب محلي يساعدك على مراجعة سيرتك الذاتية ومقارنتها بوصف وظيفي. ارفع ملف PDF أو الصق النص، ثم راجع المعلومات المستخرجة والمهارات وأدلة المطابقة واقتراحات التحسين. يمكنك ترك الوصف الوظيفي فارغًا لمراجعة السيرة وحدها.

**يعمل الموقع دون مفتاح API** بعد تثبيت المتطلبات. يجمع المشروع بين مصنّف نصوص يتدرّب على الجهاز وقواعد لاستخراج المعلومات وتنظيمها. ويضم دفتر Kaggle لإعادة التدريب وقياس النتائج.

[تحميل المشروع ZIP](https://github.com/raqiFaisal/CVision/archive/refs/heads/main.zip) · [دليل Windows](WINDOWS.md) · [دفتر التدريب](CVision.ipynb) · [بيانات التصنيف](sections.csv) · [English quick start](#english-quick-start)

![واجهة CVision العربية مع رفع ملف أو لصق النص وإضافة وصف وظيفي اختياري](assets/docs/home.png)

## ابدأ على Windows

1. ثبّت [Python 3.12 بنسخة Windows x64](https://www.python.org/downloads/release/python-31210/) مع **Python Launcher**. للتحقق، شغّل `py -3.12 --version` في PowerShell.
2. نزّل المشروع من الرابط أعلاه وفك الضغط بالكامل. افتح المجلد الذي يحتوي على `Install.bat` و`Run.bat`.
3. شغّل **`Install.bat`** مع اتصال بالإنترنت. ينشئ بيئة Python معزولة داخل `.venv` ويثبّت [الإصدارات المحددة](requirements-windows.txt). أعد تشغيله عند تحديث المتطلبات.
4. شغّل **`Run.bat`**. يختار التطبيق منفذًا محليًا متاحًا ويفتح المتصفح تلقائيًا. إذا لم يفتح، انسخ العنوان الذي يبدأ بـ `http://127.0.0.1` من النافذة إلى المتصفح.
5. اترك النافذة مفتوحة أثناء الاستخدام. لإيقاف الخادم اضغط `Ctrl+C` في النافذة.

**للملفات المصوّرة فقط** ثبّت [Tesseract OCR 5](https://tesseract-ocr.github.io/tessdoc/Installation.html) وأضف مجلد البرنامج إلى `PATH`، ثم افتح نافذة جديدة وتحقق بالأمر `tesseract --version`. بيانات العربية والإنجليزية مرفقة في [tessdata](tessdata). يمكنك استخدام ملفات PDF النصية أو لصق النص دون تثبيت Tesseract.

## تجربة سريعة وقراءة التقرير

جرّب [ملفًا عربيًا](assets/CVision-ar.pdf) أو [ملفًا إنجليزيًا](assets/CVision-en.pdf) من مجلد `assets`، أو اختر **لصق النص** واستخدم المثال الآتي.

| الحقل | النص التجريبي |
| --- | --- |
| السيرة الذاتية | المهارات: Python, SQL |
| الوصف الوظيفي | Python, SQL, Excel |

اضغط **تحليل السيرة الذاتية**. في هذا المثال يتعرّف النظام على ثلاث مهارات مطلوبة ويجد اثنتين في السيرة. تظهر **تغطية 67%** بعد التقريب، وتظهر Excel ضمن المهارات التي لم يجدها في النص.

| تبويب التقرير | ما يمكنك مراجعته |
| --- | --- |
| تحليل السيرة | بيانات التواصل والروابط، التعليم والخبرة والمشاريع واللغات، والمهارات مرتبة حسب الفئة. يمكنك فتح النص المستخرج وتصحيحه وإعادة التحليل. |
| مطابقة الوظيفة | المهارات المشتركة، وما لم يُعثر عليه، والأسطر الداعمة للمطابقات عند توفرها. |
| توصيات ذكية | ملاحظات مبنية على قواعد، مرتبة حسب الأولوية، مع أمثلة صياغة عند توفرها. |
| المؤشرات | عدد الكلمات، وفحوص وجود الأقسام، والتشابه النصي وتغطية المهارات عند إضافة وصف وظيفي. |

**تغطية المهارات** تساوي عدد المهارات المشتركة مقسومًا على عدد المهارات التي تعرّف عليها القاموس في الإعلان، مضروبًا في 100. إذا لم يتعرّف على متطلبات قابلة للعد، تبقى النسبة غير متاحة. **التشابه النصي** يقيس تقارب مفردات النصين باستخدام TF-IDF وجيب التمام. قد تختلف النتيجتان بسبب المرادفات أو اختلاف اللغة أو محدودية القاموس. لا تمثّل أيّ منهما احتمال القبول في الوظيفة.

## كيف يعمل التحليل المحلي؟

```mermaid
flowchart TD
    A[PDF] --> B[PyMuPDF]
    B -->|Scanned page| C[Tesseract OCR]
    B -->|Text layer| D[Text normalization]
    C --> D
    E[Pasted text] --> D
    D --> F[Character TF-IDF + Linear SVM]
    F --> G[Section headings and validation]
    G --> H[Resume profile]
    H --> I[Rule-based review]
    H --> J[Skill matching and cosine similarity]
    K[Optional job description] --> J
    I --> L[Web report]
    J --> L
```

- **قراءة المستند** يحاول [pdf_reader.py](pdf_reader.py) استعادة ترتيب الأعمدة والأسطر واتجاه النص العربي. يستخدم OCR عند غياب طبقة نص صالحة أو ظهور مؤشرات على تلفها.
- **التصنيف المتعلّم** يدرّب [classifier.py](classifier.py) مصنّف `LinearSVC` عند أول تحليل في عملية الخادم ويعيد استخدامه من الذاكرة. يحوّل `TfidfVectorizer` الكلمات إلى مقاطع من 3 إلى 5 أحرف باستخدام `char_wb`. يتعلّم المفردات وأوزانها من بيانات التدريب فقط.
- **تجميع الأقسام** يدمج [local_nlp.py](local_nlp.py) تنبؤات المصنّف مع عناوين الأقسام وسياق الأسطر. مثلًا، يمكن إلحاق نطاق زمني بالمؤهل السابق. وقد يُترك سطر غير واضح دون تصنيف. الفارق بين درجتي أفضل فئتين في SVM ليس احتمالًا إحصائيًا.
- **الاستخراج والمراجعة** يستخدم [engine.py](engine.py) قواعد وقاموس مهارات ومرادفات، ويحسب التشابه بمحوّل TF-IDF منفصل عن مصنّف الأسطر. يفصل [profile_fields.py](profile_fields.py) الروابط ويرتّب المهارات ويقلّل التكرار.

## بيانات التدريب ونتائج التقييم

يتضمن [sections.csv](sections.csv) **96 سطرًا تعليميًا مصطنعًا** كُتبت وصُنّفت يدويًا. يحتوي كل سجل على `split` و`language` و`label` و`text`. الفئات الست هي التعليم والخبرة والمشاريع والمهارات والشهادات واللغات. لكل فئة في كل لغة ستة أسطر للتدريب وسطران للاختبار.

نتائج تشغيل [classifier.py](classifier.py) باستخدام scikit-learn 1.8.0 على التقسيم الثابت، مع حساب المتوسط غير الموزون للفئات في المقاييس الثلاثة الأخيرة.

| اللغة | التدريب | الصحيح / الاختبار | Accuracy | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| العربية | 36 | 10 / 12 | 83.33% | 88.89% | 83.33% | 82.22% |
| الإنجليزية | 36 | 12 / 12 | 100% | 100% | 100% | 100% |
| الإجمالي | 72 | 22 / 24 | 91.67% | 93.33% | 91.67% | 91.53% |

**حدود القياس** أخطأ المصنّف في سطر خبرة صنّفه مشروعًا وسطر شهادة صنّفه تعليمًا. يقيس هذا الاختبار تصنيف الأسطر قبل قواعد السياق. لا يشمل قراءة PDF أو استخراج الأسماء أو التوصيات أو مطابقة الوظائف. حجم العينة صغير وصياغاتها متقاربة، لذلك لا يمكن تعميم النسب على سير حقيقية.

### إعادة التجربة على Kaggle

1. نزّل [CVision.ipynb](CVision.ipynb) وارفعه إلى Kaggle عبر **Import Notebook**.
2. شغّل الخلايا بالترتيب لفحص البيانات والتدريب وعرض مقاييس كل فئة ومصفوفة الالتباس والأسطر التي أخطأ فيها المصنّف.
3. عدّل `cv` و`job` في الخلية الأخيرة لتجربة نص آخر. يتضمن الدفتر بياناته ويستخدم pandas وscikit-learn. لا يحتاج إلى مفتاح خدمة خارجية.

لتوسيع البيانات، أضف أسطرًا مصرّحًا باستخدامها ومنزوعة الهوية. افصل السير حسب الشخص والقالب قبل تقسيم الأسطر لتجنب تسرّب أمثلة متشابهة بين التدريب والاختبار. أعد تشغيل الخادم بعد تعديل البيانات، وشغّل `python notebook.py` لتحديث النسخة المضمّنة في الدفتر.

## إعداد بيئة التطوير

نفّذ الأوامر التالية من الطرفية على Linux باستخدام Python 3.12. يستخدم التطبيق ملف المتطلبات نفسه على النظامين. على Windows يمكن تنفيذ أوامر Python اللاحقة عبر `.venv\Scripts\python.exe` من مجلد المشروع بعد التثبيت.

```bash
git clone https://github.com/raqiFaisal/CVision.git
cd CVision
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-windows.txt
python launch.py
```

### واجهة FastAPI

لتشغيل الخادم على منفذ ثابت لأغراض التطوير استخدم الأمر التالي من مجلد المشروع.

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 3189
```

افتح [الموقع المحلي](http://127.0.0.1:3189/) أو [توثيق API التفاعلي](http://127.0.0.1:3189/docs). يستقبل `POST /analyze` بيانات نموذج مع الترويسة `X-CVision: local`. أرسل `cv` للنص أو `file` لملف PDF. الحقل `job` اختياري، و`lang` يحدد لغة التقرير بقيمة `ar` أو `en`.

```bash
curl -fsS http://127.0.0.1:3189/analyze -H 'X-CVision: local' -F 'lang=ar' -F 'cv=المهارات: Python, SQL' -F 'job=Python, SQL, Excel'
```

من حقول استجابة JSON للمثال السابق

```json
{
  "coverage": 67,
  "matched": ["Python", "SQL"],
  "missing": ["Excel"]
}
```

لرفع ملف بدّل وسيط `cv` بالوسيط `-F 'file=@assets/CVision-ar.pdf'`. قد تتضمن الاستجابة النص الكامل وبيانات شخصية، فانتبه قبل مشاركة المخرجات أو حفظها في سجل.

### الاختبارات وبناء الحزمة

| الأمر | الغرض |
| --- | --- |
| `python classifier.py` | قياس أداء المصنّف وطباعة مصفوفة الالتباس |
| `python -m unittest test_nlp test_profile test_gemini` | اختبار التصنيف والتنظيم ومسار Gemini بمحاكاة الاتصال الخارجي |
| `python notebook.py` | إعادة توليد دفتر التحليل المحلي |
| `python gemini_notebook.py` | إعادة توليد دفتر Gemini المنفصل |
| `python package_windows.py` | إنشاء `CVision-Windows.zip` في المجلد الأب من قائمة ملفات محددة |

تحتوي [مجموعة الاختبارات الأقدم](test_cv.py) على تجارب إضافية، منها اختبارات OCR ونموذج دلالي سابق. قد تتطلب [اعتماديات إضافية](requirements.txt) وأوزانًا محلية. لا يتطلب تشغيل الموقع الاعتيادي تشغيل `setup_model.py` أو `download_model.sh`.

## تنظيم المشروع

| الملفات | المسؤولية |
| --- | --- |
| [index.html](index.html) · [app.js](assets/app.js) · [style.css](assets/style.css) | واجهة ثنائية اللغة، رفع الملفات، عرض التوصيات والمؤشرات |
| [launch.py](launch.py) · [app.py](app.py) | فتح المتصفح، تشغيل Uvicorn، استقبال طلبات FastAPI |
| [Install.bat](Install.bat) · [Run.bat](Run.bat) | إعداد بيئة Windows وبدء التطبيق |
| [pdf_reader.py](pdf_reader.py) · [tessdata](tessdata) | استخراج النصوص ومعالجة الصور |
| [classifier.py](classifier.py) · [sections.csv](sections.csv) · [local_nlp.py](local_nlp.py) | بيانات التدريب والتصنيف وتطبيق قواعد السياق |
| [engine.py](engine.py) · [profile_fields.py](profile_fields.py) | مطابقة المهارات واستخراج الحقول وتنظيمها |
| [notebook.py](notebook.py) · [package_windows.py](package_windows.py) | توليد دفتر التدريب وحزمة التوزيع |

## الخصوصية والاستخدام السحابي

تستخدم واجهة الموقع مسار التحليل المحلي. عند تشغيلها على جهازك، يُرسل الملف إلى خادم Python على الجهاز نفسه. عند تشغيلها على حاسوب سحابي، تتم المعالجة هناك. أبقِ الخادم على `127.0.0.1`، فهو مصمم للاستخدام الشخصي ولا يوفر نظام حسابات أو مصادقة للمستخدمين.

يتوفر [دفتر Gemini الاختياري](CVision-Gemini.ipynb) ومسار برمجي منفصل في [gemini.py](gemini.py). يتطلب الدفتر تفعيل الإنترنت وإضافة `GEMINI_API_KEY` إلى **Kaggle Secrets** ومنح الدفتر حق قراءته. يُرسل هذا المسار النص أو ملف PDF كاملًا والوصف الوظيفي إلى Google. استخدم بيانات مصرحًا بها وراجع [شروط الخدمة](https://ai.google.dev/gemini-api/terms) و[التسعير](https://ai.google.dev/gemini-api/docs/pricing). لا ترفع مفاتيح أو سيرًا شخصية أو مخرجات حساسة إلى المستودع.

## حل المشكلات

| المشكلة | ما يمكنك فعله |
| --- | --- |
| لم يتعرّف Windows على `py` | ثبّت Python Launcher وتحقق من `py -3.12 --version` ثم أعد تشغيل المثبّت. |
| تعذرت قراءة PDF | استخدم ملفًا غير محمي لا يتجاوز 5 ميغابايت و20 صفحة. للصور، تحقق من Tesseract أو الصق النص. |
| ترتيب الأعمدة أو الحروف العربية غير صحيح | افتح «مراجعة النص المستخرج وتعديله» في تبويب التحليل، وصحّح ترتيب الأسطر والعناوين ثم أعد التحليل. |
| لا تظهر نسبة المطابقة | أضف وصفًا وظيفيًا يتضمن مهارات محددة. قد لا يغطي القاموس بعض التخصصات والمرادفات. |
| رفض التطبيق النص | استخدم سيرة من 20 إلى 50 ألف حرف، واترك الوصف فارغًا أو أدخل من 10 إلى 6000 حرف. |
| لم تظهر آخر تعديلات الواجهة | أوقف الخادم القديم وشغّل النسخة الجديدة، ثم حدّث الصفحة باستخدام `Ctrl+F5`. |

## المساهمة وحقوق الموارد

للتبليغ عن خطأ، افتح [Issue](https://github.com/raqiFaisal/CVision/issues) مع خطوات التكرار، ولغة السيرة، ونوع الملف، ومثال مصطنع يوضح النتيجة المتوقعة والفعلية. عند تعديل الاستخراج، أضف اختبارًا يحمي الحالة الجديدة من التراجع.

راجع [ترخيص خط Tajawal](assets/Tajawal-LICENSE.txt) و[ترخيص بيانات Tesseract](tessdata/LICENSE) و[إشعاراتها](tessdata/NOTICE). لا يتضمن المستودع حاليًا ترخيصًا عامًا مستقلًا لكود المشروع.

## English quick start

CVision is a bilingual Arabic and English resume analyzer. On Windows, install Python 3.12 x64 with the Python Launcher, extract the repository, run **Install.bat** once and then **Run.bat**. Keep the console open. Scanned PDFs require Tesseract 5 on your PATH. The web interface uses local processing without an API key.

Try the [English sample](assets/CVision-en.pdf), optionally paste a job description, and review the extracted text before relying on the report. The [training notebook](CVision.ipynb) reproduces the six-class TF-IDF and Linear SVM experiment. Its 22 correct predictions out of 24 synthetic test lines measure section classification only. The separate [Gemini notebook](CVision-Gemini.ipynb) sends submitted data to Google and requires an API key.
