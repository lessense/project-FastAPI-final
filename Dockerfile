FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Создаём базу данных в памяти при запуске
CMD ["sh", "-c", "python -c \"from src.infrastructure.sqlite.database import Base, engine; Base.metadata.create_all(bind=engine)\" && uvicorn main:app --host 0.0.0.0 --port 8000"]
