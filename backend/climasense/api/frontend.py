"""Entrega o build do frontend pela própria API (ADR 0013, ADR 0020).

Telas e API no mesmo endereço: o cookie de sessão (SameSite=Lax) continua no mesmo site e não há CORS a configurar.
Rotas da aplicação (`/app/mapa`, `/entrar`…) recebem o `index.html`, e o React Router decide a tela. Nada sob `/api`
passa por aqui: rota de API inexistente continua respondendo 404 da API.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

# Os arquivos de `assets/` levam o hash do conteúdo no nome (Vite): podem ficar em cache por um ano.
# O `index.html` muda a cada deploy e precisa ser conferido sempre.
CACHE_ASSETS = "public, max-age=31536000, immutable"
CACHE_INDEX = "no-cache"


def servir_frontend(app: FastAPI, dist: Path) -> None:
    raiz = dist.resolve()
    index = raiz / "index.html"
    if not index.is_file():
        raise RuntimeError(f"FRONTEND_DIST não tem index.html: {raiz}")

    @app.get("/{caminho:path}", include_in_schema=False)
    def frontend(caminho: str) -> FileResponse:
        if caminho == "api" or caminho.startswith("api/"):
            raise HTTPException(status_code=404, detail="Rota não encontrada.")
        alvo = (raiz / caminho).resolve()
        if caminho and alvo.is_file() and alvo.is_relative_to(raiz):
            cache = CACHE_ASSETS if caminho.startswith("assets/") else CACHE_INDEX
            return FileResponse(alvo, headers={"Cache-Control": cache})
        return FileResponse(index, headers={"Cache-Control": CACHE_INDEX})
