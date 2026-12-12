FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ARG GIT_SHA=dev
ENV GIT_SHA=$GIT_SHA
CMD ["gunicorn","-w","2","--threads","8","-b","0.0.0.0:8080","app:app"]