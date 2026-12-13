# CVision

[دليل ويندوز بالعربية](WINDOWS.md)

The web app and CVision.ipynb use local [Qwen3-4B Q4_K_M](https://huggingface.co/Qwen/Qwen3-4B-GGUF) through a pinned [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13171) CPU runtime. The installer downloads these assets separately. The application does not submit CVs to hosted services. Local inference is serialized. Printed reports may include personal information.

## Linux x86-64
Use Python 3.12 and Tesseract 5. Install dependencies from requirements-windows.txt (also usable on Linux). Run `python setup_model.py` once, then `python launch.py` or `python -m uvicorn app:app --host 127.0.0.1 --port 3000`. Internet is required for initial downloads only. Use a recent Linux distribution compatible with the prebuilt Ubuntu binaries. Python 3.12 x64 on Windows is the supported installer target.

## Development
Run `python -m unittest test_local_model` for source reference validation and `python notebook.py` to rebuild the notebook. Additional tests in test_cv.py cover OCR and the original baseline and require requirements.txt. The historical engine.py, semantic.py and download_model.sh are reference experiments and do not run in the web app. Do not use their test counts as accuracy measurements for Qwen. Review model predictions separately for each domain and language.
