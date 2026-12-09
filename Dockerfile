FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 7860

CMD ["sh", "-c", "python -c \"from src.db import init_db, get_connection; init_db(); c=get_connection(); n=c.execute('SELECT COUNT(*) FROM books').fetchone()[0]; c.close(); import seed_data; seed_data.seed() if n==0 else None\" && gunicorn --bind 0.0.0.0:7860 \"src.app:create_app()\""]
