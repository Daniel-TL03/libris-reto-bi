FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend backend
COPY frontend frontend
COPY database database
CMD ["sh", "-c", "python backend/init_db.py && waitress-serve --listen=0.0.0.0:8050 --call backend.serve:create_app"]
