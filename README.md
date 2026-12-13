# CVision · Bilingual resume NLP

[دليل ويندوز](WINDOWS.md) · [Training notebook](CVision.ipynb) · [Optional Gemini notebook](CVision-Gemini.ipynb)

## Local pipeline (default)
With Python 3.12 x64, run Install.bat then Run.bat. On Linux install requirements-windows.txt in a virtual environment and run python launch.py. Tesseract 5 is required for local scanned PDFs. Text PDFs use PyMuPDF. The local path makes no model API calls.

classifier.py trains a supervised LinearSVC on character TF-IDF features (3–5 grams inside word boundaries). Training happens once per process at first analysis. local_nlp.py uses headings for context, abstains on weak unheaded lines, and supplies the resulting sections to engine.py for the rest of the report. The analytics panel shows the top-two decision margin and the resolved section. Margins are not probabilities. Contact extraction and improvement tips use rules. Job matching uses skill aliases and separate TF-IDF cosine similarity. The skill vocabulary is limited, especially outside tech.

## Reproduce the experiment
Run python classifier.py or import CVision.ipynb into Kaggle. The notebook includes the labeled examples and runs without credentials. Edit sections.csv then restart the server and run python notebook.py to regenerate it. Run python -m unittest test_nlp test_gemini for the current pipelines. Additional historical baseline tests have separate dependencies in requirements.txt.

The 96 manually authored synthetic examples cover education, work, projects, skills, certificates and languages. The fixed split contains 72 training and 24 held-out lines (two per class per language). With scikit-learn 1.8.0 the raw classifier got 10/12 Arabic and 12/12 English examples correct, macro F1 0.915 overall. One work example was called a project and one certification was called education. These small, stylistically similar examples do not establish accuracy on unseen resumes. Evaluation excludes OCR, contextual rules, skill matching and recommendations. For deployment, collect consented deidentified documents and split by person and template before feature fitting. Keep an independent test set.

## Optional cloud analysis
Run-Gemini.bat prompts for a key unless GEMINI_API_KEY is set. Select the Gemini checkbox and confirm to send the full PDF or pasted text and job description to Google. API usage may incur charges. See [terms](https://ai.google.dev/gemini-api/terms). Keep keys out of source control. Use Kaggle Secrets with CVision-Gemini.ipynb. This separate mode bypasses the local classifier.
