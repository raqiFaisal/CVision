"""Allowlist packaging keeps uploaded resumes and development caches out of releases."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

root=Path(__file__).resolve().parent
release=root.parent/"CVision-Windows.zip"
files="""Install.bat Run.bat WINDOWS.md README.md launch.py setup_model.py app.py
pdf_reader.py local_model.py requirements-windows.txt index.html CVision.ipynb notebook.py
test_local_model.py assets/app.js assets/style.css assets/CVision-ar.pdf assets/CVision-en.pdf
assets/Tajawal-LICENSE.txt tessdata/LICENSE tessdata/NOTICE tessdata/ara.traineddata
tessdata/eng.traineddata""".split()
files.extend(str(p.relative_to(root)) for p in (root/'assets').glob('tajawal-*.woff2'))
with ZipFile(release,"w",compression=ZIP_DEFLATED) as archive:
    for name in files:
        archive.write(root/name,"CVision/"+name)
with ZipFile(release) as archive:
    assert archive.testzip() is None
    assert not any("MyCV" in item or "attachments" in item for item in archive.namelist())
print(release,release.stat().st_size)
