# CVision · Gemini API

[تشغيل ويندوز بالعربية](WINDOWS.md) · [Kaggle notebook](CVision.ipynb)

Analyze Arabic and English resumes, compare job requirements with cited lines, review suggestions and print a report. A Google Gemini API key and internet access are required. No model download.

**Privacy**  Google receives the full PDF or pasted text, extracted text and optional job description. Only submit authorized data. Check [terms](https://ai.google.dev/gemini-api/terms) and [pricing](https://ai.google.dev/gemini-api/docs/pricing). Model results can be wrong. Match coverage measures exact evidence among extracted requirements.

- Windows x64 with Python 3.12 launcher — run Install.bat, then Run.bat. Paste your [key](https://aistudio.google.com/apikey) at the hidden prompt. Keep the console open.
- Linux — in a Python 3.12 virtual environment run `python -m pip install -r requirements-windows.txt` and `python launch.py`. Keep the server on loopback.
- Optional environment variables are GEMINI_API_KEY and GEMINI_MODEL (default gemini-3.5-flash). Never commit credentials.
- Kaggle — enable Internet, attach GEMINI_API_KEY via Secrets and run CVision.ipynb. For PDF install PyMuPDF if needed. Clear private outputs before sharing.
- Development — `python -m unittest test_gemini` tests the integration with mocked API responses. Rebuild the notebook with `python notebook.py` and the archive with `python package_windows.py`. Historical baseline scripts and requirements.txt are for legacy experiments only.
