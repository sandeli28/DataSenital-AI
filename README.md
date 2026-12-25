# DataSentinel AI

Evidence-driven data transfer validation, integrity monitoring and incident investigation.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ./backend
copy .env.example .env
uvicorn app.main:app --app-dir backend --reload --port 8000
streamlit run frontend/app.py
```

For Docker:

```bash
docker compose up --build
```

Open:
- Streamlit: http://localhost:8501
- API: http://localhost:8000
- API docs: http://localhost:8000/docs

The local demo defaults to SQLite and mock authentication. Set `GROQ_API_KEY` to enable live investigation; deterministic validation remains available without it.

## Demo login

- Email: `admin@datasentinel.local`
- Password: `admin`

## Tests

```bash
pytest backend/tests -q
```
