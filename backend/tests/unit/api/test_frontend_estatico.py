"""A API entrega o build do frontend no mesmo endereço (ADR 0020)."""

import pytest
from fastapi.testclient import TestClient

from climasense.api.main import criar_app
from climasense.api.routers import saude
from tests.conftest import configuracao_teste


@pytest.fixture
def dist(tmp_path):
    pasta = tmp_path / "dist"
    (pasta / "assets").mkdir(parents=True)
    (pasta / "index.html").write_text("<!doctype html><title>ClimaSense</title>", encoding="utf-8")
    (pasta / "assets" / "app-123.js").write_text("console.log(1)", encoding="utf-8")
    (pasta / "favicon.svg").write_text("<svg/>", encoding="utf-8")
    (tmp_path / "segredo.txt").write_text("não pode sair", encoding="utf-8")
    return pasta


@pytest.fixture
def cliente(dist):
    app = criar_app(configuracao_teste(frontend_dist=dist))
    app.dependency_overrides[saude.verificadores] = lambda: {"postgres": lambda: True, "mongo": lambda: True}
    return TestClient(app, raise_server_exceptions=False)


def test_raiz_e_rotas_da_aplicacao_recebem_o_index(cliente):
    for caminho in ("/", "/entrar", "/app/mapa", "/app/simulador?x=1"):
        r = cliente.get(caminho)
        assert r.status_code == 200, caminho
        assert "ClimaSense" in r.text
        assert r.headers["cache-control"] == "no-cache"
        assert "content-security-policy" in r.headers


def test_arquivos_do_build_saem_com_cache_longo(cliente):
    r = cliente.get("/assets/app-123.js")
    assert r.status_code == 200
    assert r.text == "console.log(1)"
    assert "immutable" in r.headers["cache-control"]
    assert cliente.get("/favicon.svg").headers["cache-control"] == "no-cache"


def test_api_continua_respondendo_e_rota_inexistente_da_api_e_404(cliente):
    assert cliente.get("/api/v1/health").status_code == 200
    r = cliente.get("/api/v1/nao-existe")
    assert r.status_code == 404
    assert "ClimaSense" not in r.text
    assert cliente.get("/api").status_code == 404


def test_nao_sai_da_pasta_do_build(cliente):
    for caminho in ("/../segredo.txt", "/%2e%2e/segredo.txt", "/assets/../../segredo.txt"):
        r = cliente.get(caminho)
        assert "não pode sair" not in r.text, caminho


def test_sem_frontend_dist_nao_ha_rota_de_telas():
    app = criar_app(configuracao_teste())
    r = TestClient(app, raise_server_exceptions=False).get("/app/mapa")
    assert r.status_code == 404


def test_frontend_dist_sem_index_falha_ao_subir(tmp_path):
    with pytest.raises(RuntimeError, match="index.html"):
        criar_app(configuracao_teste(frontend_dist=tmp_path))
