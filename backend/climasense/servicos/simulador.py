"""Simulador de cenário (PRD §8, RF-23 a RF-25, RF-27, RF-28). EXPERIMENTAL (RN-11).

Reúne os insumos reais (histórico de ocorrências por bairro, malha de territórios, limiares dos estágios), aplica as
regras de `dominio.simulador` aos 94 bairros e 8 distritos e guarda cenários salvos. Os insumos estáticos
(malha e histórico) ficam em cache por `CACHE_ESTATICO_S` segundos; o cálculo em si leva milissegundos.
"""

from __future__ import annotations

import json
import threading
import time
import uuid
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import text
from sqlalchemy.orm import Session

from climasense.dominio import simulador as dom
from climasense.dominio.evento import RegistroInvalido
from climasense.infra import cache
from climasense.infra.modelos_sql import Usuario
from climasense.servicos import (
    arboviroses_cenario,
    cenarios,
    estagios,
    fluxo,
    prioridade_vulnerabilidade,
    vulnerabilidade,
)

ALVO = "cenario"
FONTE_OCORRENCIAS = prioridade_vulnerabilidade.FONTE
FONTE_APAC = "apac-chuva"
MAX_NOME = 120
CACHE_ESTATICO_S = 300.0
_cache: dict[str, tuple[float, dict]] = {}
_trava = threading.Lock()


def limpar_cache() -> None:
    with _trava:
        _cache.clear()


FUSO = ZoneInfo("America/Recife")


def anos_do_historico(db: Session) -> tuple[int | None, int | None]:
    """Primeiro e último ano com ocorrência na base (hora do Recife). `(None, None)` = base vazia ou não carregada."""
    linha = db.execute(
        text(
            "select extract(year from min(registrado_em at time zone 'America/Recife'))::integer, "
            "extract(year from max(registrado_em at time zone 'America/Recife'))::integer "
            "from silver.ocorrencias where fonte_id = :f and tipo in ('alagamento', 'deslizamento')"
        ),
        {"f": FONTE_OCORRENCIAS},
    ).first()
    return (linha[0], linha[1]) if linha else (None, None)


def _estatico(db: Session, desde_ano: int | None = None) -> dict:
    """Malha e histórico por bairro: mudam no máximo uma vez por dia (carga das ocorrências).

    `desde_ano` recorta o histórico: só contam as ocorrências a partir de 1º de janeiro desse ano (hora do Recife).
    Serve para tirar do cálculo o que mudou, como o alagamento que parou depois de uma obra. `None` = toda a base."""
    agora_s = time.monotonic()
    chave = f"estatico:{desde_ano or 'tudo'}"
    if CACHE_ESTATICO_S > 0:
        with _trava:
            guardado = _cache.get(chave)
        if guardado and agora_s - guardado[0] < CACHE_ESTATICO_S:
            return guardado[1]
    distritos, bairros = estagios._territorios(db)
    carregou = (
        db.execute(
            text("select 1 from app.etl_execucoes where fonte_id = :f and status = 'sucesso' limit 1"),
            {"f": FONTE_OCORRENCIAS},
        ).first()
        is not None
    )
    contagens: dict[tuple[str, str], int] = {}
    desde = None
    if carregou:
        inicio = datetime(desde_ano, 1, 1, tzinfo=FUSO) if desde_ano else None
        contagens = {
            (t, tipo): n
            for t, tipo, n in db.execute(
                text(
                    "select territorio_id, tipo, count(*)::integer from silver.ocorrencias "
                    "where fonte_id = :f and tipo in ('alagamento', 'deslizamento') "
                    "and (cast(:i as timestamptz) is null or registrado_em >= cast(:i as timestamptz)) "
                    "group by 1, 2"
                ),
                {"f": FONTE_OCORRENCIAS, "i": inicio},
            )
        }
        desde = prioridade_vulnerabilidade._desde(db)
        if desde_ano and (desde is None or desde_ano > desde):
            desde = desde_ano
    historico = {
        bid: dom.Historico(
            alagamento=contagens.get((bid, "alagamento"), 0) if carregou else None,
            deslizamento=contagens.get((bid, "deslizamento"), 0) if carregou else None,
            desde=desde,
        )
        for bid, _, _ in bairros
    }
    resultado = {
        "distritos": distritos,
        "bairros": bairros,
        "historico": historico,
        "carregou": carregou,
        "historico_desde": desde,
    }
    if CACHE_ESTATICO_S > 0:
        with _trava:
            _cache[chave] = (agora_s, resultado)
    return resultado


def historico_usado(db: Session, est: dict, desde_ano: int | None) -> dict:
    """Recorte do histórico aplicado ao cálculo, para a tela dizer de quando a quando contou."""
    primeiro, ultimo = anos_do_historico(db) if est.get("carregou") else (None, None)
    return {
        "desde_ano": desde_ano,
        "contado_desde": est.get("historico_desde"),
        "primeiro_ano": primeiro,
        "ultimo_ano": ultimo,
    }


def vulneraveis_por_territorio(db: Session) -> dict[str, dom.Vulneraveis] | None:
    """Idosos e crianças (IBGE) e equipamentos de saúde (CNES) por bairro e distrito. `None` = sem fonte."""
    return vulnerabilidade.vulneraveis_por_territorio(db)


# ------------------------------------------------------------------ simulação
def simular(db: Session, p: dom.Premissas, agora: datetime, desde_ano: int | None = None) -> dict:
    inicio = time.perf_counter()
    par = estagios.parametros_atuais(db)["parametros"]
    est = _estatico(db, desde_ano) if desde_ano else _estatico(db)
    vul = vulneraveis_por_territorio(db)
    por_bairro: dict[str, dom.Resultado] = {}
    por_distrito: dict[str, list[tuple[str, dom.Resultado]]] = {}
    itens_bairro = []
    for bid, nome, ds in est["bairros"]:
        r = dom.classificar_bairro(p, par, est["historico"][bid])
        por_bairro[bid] = r
        por_distrito.setdefault(ds, []).append((nome, r))
        itens_bairro.append((bid, nome, ds, r))
    arbo = arboviroses_cenario.montar(db, est["distritos"], agora)
    itens = []
    distritos_res: dict[str, dom.Resultado] = {}
    for ds, nome in est["distritos"].items():
        r = dom.agregar_distrito(por_distrito.get(ds, []))
        distritos_res[ds] = r
        item = _item(ds, nome, "distrito", ds, r, vul)
        item["arboviroses"] = arbo["por_distrito"][ds]
        itens.append(item)
    itens += [_item(b, n, "bairro", ds, r, vul) for b, n, ds, r in itens_bairro]
    resumo = {
        "por_classe": dom.resumo_por_classe(list(por_bairro.values())),
        "arboviroses": arbo["resumo"],
        "ordem_de_atencao_distritos": _ordem_distritos(est["distritos"], distritos_res, arbo["por_distrito"]),
        "impacto_pessoas_aviso": dom.MOTIVO_IMPACTO_PENDENTE if vul is None else None,
        "pessoas_vulneraveis_em_alerta": dom.pessoas_em_alerta(
            {b: r.estagio_sugerido for b, r in por_bairro.items()}, vul
        ),
        "historico": historico_usado(db, est, desde_ano),
    }
    return {
        "itens": itens,
        "resumo": resumo,
        "experimental": True,
        "calculado_em": agora,
        "tempo_calculo_ms": round((time.perf_counter() - inicio) * 1000),
    }


_ESTAGIO_RANK = {"sem_dados": 0, "observacao": 1, "atencao": 2, "alerta": 3, "critico": 4}
_CLASSE_RANK = {"alta": 3, "media": 2, "baixa": 1, None: 0}


def _ordem_distritos(nomes: dict[str, str], res: dict, arbo: dict) -> list[dict]:
    """Distritos do mais para o menos afetado pela chuva simulada (estágio sugerido) e, no empate, pela classe
    de arboviroses (contexto). Ordem de atenção, não probabilidade; empate total cai em ordem alfabética."""

    def chave(d: str):
        return (-_ESTAGIO_RANK[res[d].estagio_sugerido], -_CLASSE_RANK[arbo[d]["classe_impacto"]], nomes[d])

    return [
        {
            "distrito_id": d,
            "nome": nomes[d],
            "estagio_sugerido": res[d].estagio_sugerido,
            "classe_arboviroses": arbo[d]["classe_impacto"],
            "agravos_em_destaque": arbo[d]["agravos_em_destaque"],
        }
        for d in sorted(res, key=chave)
    ]


def _item(tid: str, nome: str, nivel: str, ds: str, r: dom.Resultado, vul) -> dict:
    return {
        "territorio_id": tid,
        "nome": nome,
        "nivel": nivel,
        "distrito_id": ds,
        "classe_alagamento": r.classe_alagamento,
        "classe_deslizamento": r.classe_deslizamento,
        "estagio_sugerido": r.estagio_sugerido,
        "confianca": r.confianca,
        "motivos": r.motivos,
        "impacto_pessoas": dom.impacto_pessoas(r.estagio_sugerido, vul.get(tid)) if vul else None,
    }


# ------------------------------------------------------------------ premissas sugeridas pelas fontes
def _chuva_apac_72h(db: Session, agora: datetime) -> float | None:
    """Maior acumulado de 3 dias (hoje e os 2 anteriores, dia local) entre os distritos, pelos pluviômetros da APAC.
    Só vale com os 3 dias medidos em algum distrito; senão `None` (não é zero, RN-02)."""
    hoje = agora.astimezone(ZoneInfo("America/Recife")).date()
    return cache.obter("apac_72h", hoje, cache.VIVO_S, lambda: _ler_chuva_apac_72h(db, hoje))


def _ler_chuva_apac_72h(db: Session, hoje) -> float | None:
    try:
        with db.begin_nested():
            linhas = db.execute(
                text(
                    "select territorio_id, sum(max_mm), count(max_mm) from gold.chuva_apac_diaria "
                    "where nivel = 'distrito' and dia between :a and :b group by territorio_id"
                ),
                {"a": hoje - timedelta(days=2), "b": hoje},
            ).all()
    except Exception:  # noqa: BLE001 — tabela ainda não migrada
        return None
    completos = [float(s) for _, s, n in linhas if n == 3 and s is not None]
    return round(max(completos), 1) if completos else None


def premissas_atuais(db: Session, agora: datetime) -> dict:
    """Valores sugeridos a partir das fontes reais; `None` quando a fonte falta. Inclui os anos que o histórico de
    ocorrências cobre, para a tela oferecer o recorte."""
    par = estagios.parametros_atuais(db)["parametros"]
    inicio = agora.replace(minute=0, second=0, microsecond=0)
    ds = list(estagios._territorios(db)[0])
    primeiro_ano, ultimo_ano = anos_do_historico(db)
    insumos = estagios.insumos_distritos(db, ds, agora, par)
    prev = [i.chuva_prev_24h_mm for i, _ in insumos.values() if i.chuva_prev_24h_mm is not None]
    horizonte = 24
    _, mare = cenarios.mare_prevista(db, inicio)
    ate = inicio + timedelta(hours=horizonte)
    niveis = [v for t, v in mare if v is not None and t < ate]
    return {
        "chuva_prevista_mm": round(max(prev), 1) if prev else None,
        "duracao_h": 24 if prev else None,
        "chuva_acumulada_mm": _chuva_apac_72h(db, agora),
        "mare_m": round(max(niveis), 2) if niveis else None,
        "horizonte_h": horizonte,
        "historico_primeiro_ano": primeiro_ano,
        "historico_ultimo_ano": ultimo_ano,
    }


# ------------------------------------------------------------------ cenários salvos (RF-27)
def _limpar_nome(nome: str) -> str:
    nome = " ".join((nome or "").split())
    if not nome:
        raise RegistroInvalido(422, "Dê um nome ao cenário.")
    if len(nome) > MAX_NOME:
        raise RegistroInvalido(422, f"O nome passou de {MAX_NOME} caracteres.")
    return nome


def _json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, default=lambda o: o.isoformat())


def salvar(
    db: Session,
    nome: str,
    p: dom.Premissas,
    premissas: dict,
    fontes: list[dict],
    autor: Usuario,
    ip: str | None,
    agora: datetime,
) -> dict:
    """O servidor recalcula o resultado: o que fica guardado é o que o ClimaSense calculou, não o que veio do cliente."""
    nome = _limpar_nome(nome)
    resultado = simular(db, p, agora, premissas.get("historico_desde_ano"))
    resultado["fontes"] = fontes
    try:
        cid = db.execute(
            text(
                "insert into app.cenarios (nome, premissas, resultado, autor_id, criado_em) "
                "values (:n, cast(:p as jsonb), cast(:r as jsonb), :a, :e) returning id"
            ),
            {"n": nome, "p": _json(premissas), "r": _json(resultado), "a": autor.id, "e": agora},
        ).scalar_one()
        fluxo.auditar(db, "cenario_salvo", autor, ALVO, cid, ip, nome=nome)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return obter(db, cid)


def _resumo(resultado: dict) -> dict:
    r = resultado.get("resumo") or {}
    return {"por_classe": r.get("por_classe")}


_SQL = (
    "select c.id, c.nome, c.premissas, c.resultado, c.criado_em, u.nome as autor_nome "
    "from app.cenarios c join app.usuarios u on u.id = c.autor_id "
)


def listar(db: Session, limite: int = 200) -> list[dict]:
    return [
        {
            "id": r["id"],
            "nome": r["nome"],
            "autor_nome": r["autor_nome"],
            "criado_em": r["criado_em"],
            "resumo": _resumo(r["resultado"]),
        }
        for r in db.execute(text(_SQL + "order by c.criado_em desc limit :n"), {"n": limite}).mappings()
    ]


def obter(db: Session, cenario_id: uuid.UUID) -> dict:
    r = db.execute(text(_SQL + "where c.id = :i"), {"i": cenario_id}).mappings().first()
    if not r:
        raise RegistroInvalido(404, "Cenário não encontrado.")
    return {
        "id": r["id"],
        "nome": r["nome"],
        "autor_nome": r["autor_nome"],
        "criado_em": r["criado_em"],
        "premissas": r["premissas"],
        "resultado": r["resultado"],
        "resumo": _resumo(r["resultado"]),
    }
