FROM python:3.12-slim AS builder
WORKDIR /build
COPY model/requirements.txt model/requirements.txt
COPY api/requirements.txt api/requirements.txt
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r api/requirements.txt

FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/saisharan29/azure-iris-capstone"
LABEL org.opencontainers.image.description="ECE Paris event-driven Iris inference API"
LABEL org.opencontainers.image.licenses="MIT"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels && useradd --uid 10001 --create-home appuser
COPY api api
COPY model/model-1.0.0.joblib model/model-1.0.0.joblib
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
