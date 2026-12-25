FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --timeout 120 uv==0.10.2 && uv pip install --system --no-cache -r requirements.txt
COPY . .
ENV HOME=/tmp
USER 10001
EXPOSE 8000 8501
LABEL org.opencontainers.image.source="https://github.com/YumemoeNova/machine-learning-web-app" \
      org.opencontainers.image.description="MNIST handwriting and UFO report classification with Streamlit and FastAPI"
HEALTHCHECK --interval=10s --timeout=5s --start-period=40s --retries=3 \
  CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health',timeout=2); u.urlopen('http://127.0.0.1:8501/_stcore/health',timeout=2)"]
CMD ["python", "-B", "run.py", "--container"]
