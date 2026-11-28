FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
RUN chmod 0644 app.py
ENV PYTHONDONTWRITEBYTECODE=1
USER 65532:65532
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--worker-tmp-dir", "/tmp", "app:app"]
