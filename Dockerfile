FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN pip install feedparser beautifulsoup4

CMD ["python", "monitor.py"]