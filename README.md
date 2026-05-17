# 🐍 Free AI Conversion — High-Performance Python Backend

This is the robust Flask-based Python backend that performs all the heavy lifting: PDF compression, high-fidelity conversions (Word, Excel, EPUB), password protection/unlocking, image watermarking, and AI image upscaling (FSRCNN).

## 🚀 One-Click Deployment (Render / Railway)

1. Push this folder to a new **GitHub repository** (e.g., `free-ai-backend`)
2. Deploy to **Render** as a **Web Service**
3. Configure the following:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn -c gunicorn_config.py app:app` (or `python run.py`)
4. Add your Next.js Frontend URL to the `CORS` origins whitelist in `app.py` if needed.
