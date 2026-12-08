# EXAM PORTAL

A full-stack examination portal starter built with React + Vite, FastAPI, and SQLite.

## Requirements
- Python 3.10+
- Node.js 20+
- npm

## Run on Windows (VS Code)

### 1. Backend
Open a terminal in the project folder:

```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

Backend: http://127.0.0.1:8000  
API documentation: http://127.0.0.1:8000/docs

If PowerShell blocks activation, run:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

### 2. Frontend
Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the URL shown by Vite (normally http://localhost:5173).

## Demo access
- Students do not need to log in.
- Sample free and paid exams are seeded automatically.
- Paid exam purchase currently uses a clearly labelled **DEMO PAYMENT** flow. It does not charge money.
- Admin login defaults are configured in `backend/.env.example`. Change them before any public deployment.
- Admin page: click **Admin** in the footer or open `/admin`.

## Important production notes
This is a runnable college-project foundation, not a certified proctoring or payment product.
- Configure Razorpay keys and implement live webhook verification before accepting real payments. The included demo payment does not process money.
- Browser tab/focus/fullscreen events are best-effort signals; websites cannot prevent all cheating or detect every app switch.
- Camera permission is requested only after the student chooses a camera-required exam. No video is recorded or uploaded.
- For production, use HTTPS, a persistent database, strong admin credentials, backups, rate limiting, CSRF/origin protections, and proper deployment configuration.
- SQLite is used locally. Do not deploy a SQLite file to an ephemeral serverless filesystem.

## Features included
- Responsive landing page and professional branding
- Free and paid exam catalogues
- Practice mode, daily challenge, question of the day
- Timed exam attempt with question palette, answer saving, review flags
- Best-effort tab/focus/fullscreen violation logging
- Optional camera permission preview (no recording)
- Backend scoring and result summary
- Anonymous attempt reference and result lookup
- Demo purchase entitlement for paid exam attempts
- Admin authentication, dashboard, exam and question management
- CSV question import endpoint
- Local bookmarks and browser-based daily streak
- Print-friendly result view

## Project structure
- `frontend/` React application
- `backend/` FastAPI application
