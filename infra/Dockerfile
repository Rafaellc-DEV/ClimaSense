# Imagem de produção do ClimaSense (ADR 0013, ADR 0020): API FastAPI que também entrega o build do frontend.
# Construir a partir da raiz do repositório:  docker build -f infra/Dockerfile -t climasense .
# Configuração só por variáveis de ambiente (DATABASE_URL, MONGO_URI, SESSION_SECRET, AMBIENTE=producao…).
# Nenhum segredo entra na imagem: o .env fica de fora pelo .dockerignore.

# 1) Build do frontend
FROM node:22-alpine AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# 2) API
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    AMBIENTE=producao \
    FRONTEND_DIST=/app/frontend-dist \
    PYTHONPATH=/app/backend \
    PORT=8000
WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install -r backend/requirements.txt
# O pacote roda a partir do código-fonte (PYTHONPATH), não instalado: assim a raiz do repositório na imagem é /app,
# e a API acha os arquivos oficiais do território em /app/data/territorio (malha dos 94 bairros).
COPY backend/ backend/
COPY data/territorio/ data/territorio/
COPY --from=frontend /frontend/dist /app/frontend-dist

RUN useradd --create-home --uid 10001 climasense
USER climasense

EXPOSE 8000
# --proxy-headers: o IP do cliente vem do X-Forwarded-For do balanceador da hospedagem, que é o único caminho até o
# contêiner. Sem isso, todo mundo pareceria vir do mesmo IP e o limite de tentativas de login bloquearia a todos.
CMD ["sh", "-c", "uvicorn climasense.api.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips '*'"]
