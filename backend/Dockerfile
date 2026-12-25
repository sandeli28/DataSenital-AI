FROM python:3.11-slim
WORKDIR /app
COPY backend/pyproject.toml ./pyproject.toml
RUN pip install --no-cache-dir -e .
COPY backend ./backend
COPY simulator ./simulator
RUN cd /app/backend && pip install --no-cache-dir -e .
ENV PYTHONPATH=/app:/app/backend
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--app-dir", "/app/backend", "--host", "0.0.0.0", "--port", "8000"]
