FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir "fastapi[standard]" httpx

COPY main.py .

EXPOSE 8000

CMD ["fastapi", "run", "main.py", "--port", "8000", "--host", "0.0.0.0"]