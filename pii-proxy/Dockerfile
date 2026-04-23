# Multi-stage build for lightweight image
FROM python:3.9-slim as base

FROM base as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user -r requirements.txt
RUN python -m spacy download en_core_web_lg

FROM base
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH
WORKDIR /app
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]