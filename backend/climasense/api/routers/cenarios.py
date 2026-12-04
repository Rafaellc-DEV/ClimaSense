"""Simulador de cenário (PRD §8, RF-23 a RF-28) e estimativa de alagamento por distrito (T6.4).

Tudo aqui é EXPERIMENTAL (RN-11). A classe de risco é ordinal, nunca probabilidade nem percentual (RN-06).
A antiga `GET /cenarios` passou para `GET /cenarios/estimativa`, para dar a raiz à lista de cenários salvos.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from climasense.api.autorizacao import Contexto, exige, relogio
from climasense.api.envelope import FonteMeta, Meta, RecorteMeta, RespostaDados
from climasense.api.erros import ErroClimaSense
from climasense.api.routers.risco_alagamento import ItemRisco, RiscoAlagamento
from climasense.dominio import cenario
from climasense.dominio import simulador as dom_sim
from climasense.dominio.evento import RegistroInvalido
from climasense.dominio.papeis import Permissao
from climasense.dominio.recorte import granularidade
from climasense.infra.postgres import obter_sessao
from climasense.servicos import arboviroses_cenario, impacto_territorial
from climasense.servicos import cenarios as servico
from climasense.servicos import fontes as servico_fontes
from climasense.servicos import simulador as sim
from climasense.servicos.series import FONTE_CHUVA
from climasense.servicos.territorio import no_maximo_distrito

router = APIRouter(prefix="/cenarios", tags=["Cenários de alagamento"])
consultar = exige(Permissao.CONSULTAR)
editar = exige(Permissao.EDITAR)


class PontoChuva(BaseModel):
    t: datetime
    valor: float | None
    min: float | None
    max: float | None


class PontoMare(BaseModel):
    t: datetime
    valor: float | None


class Fator(BaseModel):
    nome: str
    descricao: str


class JanelaAtencao(BaseModel):
    inicio: datetime
    fim: datetime


class EstimativaSaida(BaseModel):
    experimental: Literal[True] = True
    metodo: str
    versao_metodo: str
    emitida_em: datetime
    horizonte_h: int
    prioridade: cenario.Prioridade
    qualidade: cenario.Qualidade
    janela_atencao: JanelaAtencao | None
    fatores: list[Fator]
    limitacoes: list[str]
    acumulado_previsto_mm: float | None
    mare_maxima_m: float | None
    mare_maxima_em: datetime | None
    limite_atencao_mm: float | None
    limite_alerta_mm: float | None


class Cenario(BaseModel):
    territorio_id: str
    territorio_nome: str
    horizonte_h: int
    previsao_emitida_em: datetime | None
    mare_emitida_em: datetime | None
    emissoes_na_faixa: int
    chuva: list[PontoChuva]
    mare: list[PontoMare]
    estimativa: EstimativaSaida
    registro_id: int


@router.get(
    "/estimativa",
    response_model=RespostaDados[Cenario],
    summary="Estimativa experimental por distrito: previsão, maré e prioridade (antiga GET /cenarios)",
)
def estimativa(
    territorio_id: str = "recife",
    horizonte_h: int = Query(default=72, description="24, 48 ou 72 horas"),
    _: Contexto = Depends(consultar),
    db: Session = Depends(obter_sessao),
    agora: datetime = Depends(relogio),
) -> RespostaDados[Cenario]:
    if horizonte_h not in cenario.HORIZONTES:
        raise ErroClimaSense(422, "Escolha um horizonte de 24, 48 ou 72 horas.")
    t = no_maximo_distrito(db, territorio_id)
    r = servico.emitir(db, t.usado, horizonte_h, agora)
    est: cenario.Estimativa = r["estimativa"]
    estimativa = EstimativaSaida(
        metodo=cenario.METODO,
        versao_metodo=cenario.VERSAO,
        emitida_em=agora,
        horizonte_h=horizonte_h,
        prioridade=est.prioridade,
        qualidade=est.qualidade,
        janela_atencao=JanelaAtencao(inicio=est.janela_atencao.inicio, fim=est.janela_atencao.fim)
        if est.janela_atencao
        else None,
        fatores=[Fator(nome=n, descricao=d) for n, d in est.fatores],
        limitacoes=est.limitacoes,
        acumulado_previsto_mm=est.acumulado_previsto_mm,
        mare_maxima_m=est.mare_maxima_m,
        mare_maxima_em=est.mare_maxima_em,
        limite_atencao_mm=est.p95_mm,
        limite_alerta_mm=est.p99_mm,
    )
    dados = Cenario(
        territorio_id=t.usado,
        territorio_nome=t.nome,
        horizonte_h=horizonte_h,
        previsao_emitida_em=r["previsao_emitida_em"],
        mare_emitida_em=r["mare_emitida_em"],
        emissoes_na_faixa=r["emissoes_na_faixa"],
        chuva=[PontoChuva(**p) for p in r["chuva"]],
        mare=[PontoMare(**p) for p in r["mare"]],
        estimativa=estimativa,
        registro_id=r["registro_id"],
    )
    avisos = ["Experimental: não validado para uso operacional."] + t.avisos
    if r["emissoes_na_faixa"] < 2:
        avisos.append(
            "Só há uma emissão da previsão: a faixa de incerteza aparece depois da próxima atualização."
        )
    return RespostaDados(
        dados=dados,
        meta=Meta(
            fontes=[
                servico_fontes.meta(db, f, agora)
                for f in (servico.FONTE_PREVISAO, servico.FONTE_MARE, FONTE_CHUVA)
            ],
            recorte=RecorteMeta(territorio_id=t.usado, granularidade=granularidade(t.usado)),
            avisos=avisos,
            dados_insuficientes=est.prioridade == "dados_insuficientes",
        ),
    )


# ------------------------------------------------------------------ simulador (PRD §8)
Classe = Literal["sem_dados", "observacao", "atencao", "alerta", "critico"]


def erro_de_negocio(funcao):
    try:
        return funcao()
    except RegistroInvalido as e:
        raise ErroClimaSense(e.status, e.mensagem) from None


class PremissasAtuais(BaseModel):
    """Valores sugeridos a partir das fontes reais; `null` = a fonte falta (Dados insuficientes)."""

    chuva_prevista_mm: float | None = Field(
        description="Maior chuva prevista em 24 h entre os distritos (Open-Meteo)"
    )
    duracao_h: float | None
    chuva_acumulada_mm: float | None = Field(
        description="Chuva medida nas últimas 72 h (APAC), maior entre os distritos"
    )
    mare_m: float | None = Field(description="Maré máxima prevista no horizonte (Open-Meteo)")
    horizonte_h: int
    historico_primeiro_ano: int | None = Field(
        default=None,
        description="Primeiro ano com ocorrência na base da Defesa Civil; null = base não carregada",
    )
    historico_ultimo_ano: int | None = Field(
        default=None, description="Último ano com ocorrência na base da Defesa Civil"
    )


ANO_MINIMO_HISTORICO = 1990


class PedidoSimulacao(BaseModel):
    chuva_prevista_mm: float = Field(ge=0, le=600, description="Volume previsto, em mm, durante a duração")
    duracao_h: float = Field(gt=0, le=72, description="Duração da chuva prevista, em horas (até 72)")
    chuva_acumulada_mm: float | None = Field(
        ge=0, le=800, description="Chuva dos 3 dias anteriores, em mm; null = desconhecida (RN-01)"
    )
    mare_m: float | None = Field(
        ge=-3, le=5, description="Nível previsto da maré junto do pico, em m; null = desconhecido"
    )
    horizonte_h: int = Field(ge=1, le=72, description="Próximas horas do cenário")
    historico_desde_ano: int | None = Field(
        default=None,
        ge=ANO_MINIMO_HISTORICO,
        le=2100,
        description="Só contam as ocorrências de alagamento e deslizamento a partir de 1º de janeiro deste ano "
        "(ex.: depois de uma obra que acabou com o alagamento); null = toda a base",
    )

    def premissas(self) -> dom_sim.Premissas:
        if self.duracao_h > self.horizonte_h:
            raise RegistroInvalido(422, "A duração da chuva não pode passar do horizonte do cenário.")
        return dom_sim.Premissas(**self.model_dump(exclude={"historico_desde_ano"}))


class ImpactoPessoas(BaseModel):
    idosos_60_mais: int | None = Field(description="Pessoas residentes; null = sem dado ou suprimido (RN-13)")
    criancas_0_14: int | None
    equipamentos_saude: int | None
    deficiencia: None = Field(
        description="Sem dado público por bairro (Censo 2022 só por área de ponderação)"
    )
    total_pessoas: int | None
    criterio: str


ClasseArbovirose = Literal["baixa", "media", "alta"]


class PontoSemanal(BaseModel):
    ano: int
    semana: int
    inicio: date
    casos: int | None = Field(description="null = suprimido (1 a 4 casos, RN-13)")
    suprimido: bool
    incompleta: bool = Field(description="true = semana ainda sujeita a atraso de notificação")
    nivel_alerta: int | None = Field(description="Nível 1 a 4 do InfoDengue (município); null = sem dado")


class AgravoDistrito(BaseModel):
    agravo: Literal["dengue", "chikungunya", "zika"]
    nome: str
    semana_recente: PontoSemanal | None = Field(
        description="Semana epidemiológica mais recente com dado (município: a fonte semanal não abre por distrito)"
    )
    serie_semanal: list[PontoSemanal] = Field(
        description="Últimas 8 semanas, em ordem cronológica (município)"
    )
    ano_distrito: int | None = Field(description="Último ano publicado por distrito; null = sem a fonte")
    casos_ano_distrito: int | None = Field(
        description="Confirmados no ano, soma dos bairros do distrito; null = sem dado ou suprimido (RN-13)"
    )
    casos_ano_suprimido: bool
    classe_impacto: ClasseArbovirose | None = Field(
        description="Terços do total anual entre os distritos: ordem de atenção, nunca probabilidade (RN-06). "
        "null = sem dado (Dados insuficientes, RN-01)"
    )
    dados_insuficientes: bool
    motivo: str | None = Field(description="Quando faltar dado: 'Dados insuficientes: falta a fonte ...'")
    fonte_semanal: str
    fonte_anual: str


class ArbovirosesDistrito(BaseModel):
    agravos: list[AgravoDistrito]
    classe_impacto: ClasseArbovirose | None = Field(description="Maior classe entre os agravos com dado")
    agravos_em_destaque: list[str] = Field(description="Agravos com classe alta neste distrito")


class FonteArboviroses(BaseModel):
    id: str
    nome: str
    atualizado_em: datetime | None
    status: str


class ResumoArboviroses(BaseModel):
    experimental: Literal[True] = True
    contexto: Literal[True] = True
    aviso: str = Field(description="Deixa claro que arboviroses são contexto, não previsão causal da chuva")
    granularidade_semanal: Literal["municipio"]
    granularidade_anual: Literal["distrito"]
    fontes: list[FonteArboviroses] = Field(description="Fonte e hora da última atualização (RF-19)")


class OrdemDistrito(BaseModel):
    distrito_id: str
    nome: str
    estagio_sugerido: Classe
    classe_arboviroses: ClasseArbovirose | None
    agravos_em_destaque: list[str]


class ItemSimulacao(BaseModel):
    territorio_id: str
    nome: str
    nivel: Literal["bairro", "distrito"]
    distrito_id: str
    classe_alagamento: Classe
    classe_deslizamento: Classe
    estagio_sugerido: Classe = Field(description="Apoio à decisão; não é o estágio oficial nem o declarado")
    confianca: Literal["alta", "media", "baixa", "insuficiente"]
    motivos: list[str] = Field(description="De 1 a 3 frases curtas")
    impacto_pessoas: ImpactoPessoas | None = Field(
        description="null sem a fonte de população vulnerável ou sem estágio de atenção ou mais"
    )
    arboviroses: ArbovirosesDistrito | None = Field(
        default=None, description="Só nos itens de distrito; contexto, não previsão (RN-11)"
    )
    avaliacao: dict | None = Field(
        default=None, description="Insumos, fonte, validade e contexto territorial da previsão atual"
    )
    ml_alagamento: ItemRisco | None = Field(
        default=None, description="Resultado paralelo, somente com modelo publicável"
    )


class PessoasEmAlerta(BaseModel):
    bairros_em_alerta: int
    idosos_60_mais: int | None
    criancas_0_14: int | None
    parcial: bool = Field(
        description="true = algum bairro em alerta ficou sem número (sem dado ou suprimido)"
    )
    criterio: str


class HistoricoUsado(BaseModel):
    desde_ano: int | None = Field(description="Recorte pedido; null = toda a base")
    contado_desde: int | None = Field(description="Ano a partir do qual as ocorrências contaram de fato")
    primeiro_ano: int | None = Field(description="Primeiro ano com ocorrência na base")
    ultimo_ano: int | None = Field(description="Último ano com ocorrência na base")


class ResumoSimulacao(BaseModel):
    historico: HistoricoUsado | None = Field(
        default=None, description="Período do histórico de ocorrências que entrou no cálculo"
    )
    por_classe: dict[str, dict[str, int]] = Field(
        description="Contagem de bairros por classe: alagamento, deslizamento e estagio_sugerido"
    )
    impacto_pessoas_aviso: str | None
    arboviroses: ResumoArboviroses | None = None
    ordem_de_atencao_distritos: list[OrdemDistrito] = Field(
        default_factory=list,
        description="Distritos do mais ao menos afetado pela chuva simulada; no empate, pela classe de arboviroses",
    )
    pessoas_vulneraveis_em_alerta: PessoasEmAlerta | None = Field(
        default=None,
        description="Idosos e crianças residentes em bairros em alerta ou acima; contagem, não probabilidade",
    )


class Simulacao(BaseModel):
    itens: list[ItemSimulacao]
    resumo: ResumoSimulacao
    experimental: Literal[True] = True
    calculado_em: datetime
    tempo_calculo_ms: int


class ImpactoPrevisto(Simulacao):
    contexto: Literal["previsao_atual"]
    ml_alagamento: RiscoAlagamento


@router.get(
    "/impacto-previsto",
    response_model=RespostaDados[ImpactoPrevisto],
    summary="Analisar a previsão atual de cada distrito, com regras e ML quando publicável",
)
def impacto_previsto(
    horizonte_h: int = Query(default=24, ge=1, le=72),
    historico_desde_ano: int | None = Query(
        default=None,
        ge=ANO_MINIMO_HISTORICO,
        le=2100,
        description="Recorte do histórico; vazio = toda a base",
    ),
    _: Contexto = Depends(consultar),
    db: Session = Depends(obter_sessao),
    agora: datetime = Depends(relogio),
) -> RespostaDados[ImpactoPrevisto]:
    dados = impacto_territorial.analisar(db, agora, horizonte_h, historico_desde_ano)
    fs = (
        servico.FONTE_PREVISAO,
        servico.FONTE_MARE,
        sim.FONTE_APAC,
        sim.FONTE_OCORRENCIAS,
        impacto_territorial.FONTE_SGB,
        "ibge-censo-2022-bairro",
        "cnes-equipamentos",
        arboviroses_cenario.FONTE_SEMANAL,
        arboviroses_cenario.FONTE_ANUAL,
    )
    return RespostaDados(
        dados=ImpactoPrevisto(**dados),
        meta=Meta(
            fontes=[servico_fontes.meta(db, f, agora) for f in fs],
            recorte=RecorteMeta(territorio_id="recife", granularidade="bairro"),
            dados_insuficientes=all(i["estagio_sugerido"] == "sem_dados" for i in dados["itens"]),
            avisos=impacto_territorial.LIMITACOES,
        ),
    )


def _fontes_simulacao(db: Session, agora: datetime) -> list[FonteMeta]:
    return [
        servico_fontes.meta(db, f, agora)
        for f in (sim.FONTE_OCORRENCIAS, arboviroses_cenario.FONTE_SEMANAL, arboviroses_cenario.FONTE_ANUAL)
    ]


FONTE_POR_PREMISSA = {
    "chuva_prevista_mm": servico.FONTE_PREVISAO,
    "duracao_h": servico.FONTE_PREVISAO,
    "chuva_acumulada_mm": sim.FONTE_APAC,
    "mare_m": servico.FONTE_MARE,
}

AVISOS_SIMULACAO = [
    "Experimental: regras sobre os limiares dos estágios, ainda sem validação temporal. "
    "A classe é uma ordem de atenção, não uma probabilidade.",
    arboviroses_cenario.AVISO,
]


@router.get(
    "/premissas-atuais",
    response_model=RespostaDados[PremissasAtuais],
    summary="Premissas sugeridas pelas fontes reais (previsão, maré e chuva medida)",
)
def premissas_atuais(
    _: Contexto = Depends(consultar), db: Session = Depends(obter_sessao), agora: datetime = Depends(relogio)
) -> RespostaDados[PremissasAtuais]:
    dados = sim.premissas_atuais(db, agora)
    faltam = [k for k, v in dados.items() if v is None and not k.startswith("historico_")]
    return RespostaDados(
        dados=PremissasAtuais(**dados),
        meta=Meta(
            fontes=[
                servico_fontes.meta(db, f, agora)
                for f in (servico.FONTE_PREVISAO, servico.FONTE_MARE, sim.FONTE_APAC)
            ],
            recorte=RecorteMeta(territorio_id="recife", granularidade="municipio"),
            fonte_por_premissa=FONTE_POR_PREMISSA,
            avisos=[f"Dados insuficientes para: {', '.join(faltam)}. Preencha à mão."] if faltam else [],
            dados_insuficientes=bool(faltam),
        ),
    )


@router.post(
    "/simular",
    response_model=RespostaDados[Simulacao],
    summary="Simular um cenário por regras: classe de alagamento e deslizamento por bairro e distrito",
)
def simular(
    pedido: PedidoSimulacao,
    _: Contexto = Depends(consultar),
    db: Session = Depends(obter_sessao),
    agora: datetime = Depends(relogio),
) -> RespostaDados[Simulacao]:
    p = erro_de_negocio(pedido.premissas)
    dados = sim.simular(db, p, agora, pedido.historico_desde_ano)
    return RespostaDados(
        dados=Simulacao(**dados),
        meta=Meta(
            fontes=_fontes_simulacao(db, agora),
            recorte=RecorteMeta(territorio_id="recife", granularidade="bairro"),
            avisos=AVISOS_SIMULACAO,
            fonte_por_premissa=FONTE_POR_PREMISSA,
        ),
    )


class PedidoSalvar(BaseModel):
    nome: str = Field(min_length=1, max_length=120, description="Nome curto; não escreva dado de pessoas")
    premissas: PedidoSimulacao
    resultado: dict | None = Field(
        default=None, description="Ignorado: o servidor recalcula e guarda o próprio resultado"
    )


class ResumoSalvo(BaseModel):
    por_classe: dict[str, dict[str, int]] | None


class CenarioListado(BaseModel):
    id: uuid.UUID
    nome: str
    autor_nome: str
    criado_em: datetime
    resumo: ResumoSalvo


class ResultadoSalvo(Simulacao):
    fontes: list[dict] = Field(
        default_factory=list, description="Fontes e horas de atualização no momento de salvar"
    )


class CenarioSalvo(CenarioListado):
    premissas: PedidoSimulacao
    resultado: ResultadoSalvo


def _salvo(db: Session, r: dict, agora: datetime) -> RespostaDados[CenarioSalvo]:
    fontes = [FonteMeta(**f) for f in r["resultado"].get("fontes", [])] or _fontes_simulacao(db, agora)
    return RespostaDados(
        dados=CenarioSalvo(**r),
        meta=Meta(
            fontes=fontes,
            recorte=RecorteMeta(territorio_id="recife", granularidade="bairro"),
            avisos=[
                f"Resultado calculado em {r['resultado']['calculado_em']} com os dados daquele momento.",
                *AVISOS_SIMULACAO,
            ],
            fonte_por_premissa=FONTE_POR_PREMISSA,
        ),
    )


@router.post(
    "",
    response_model=RespostaDados[CenarioSalvo],
    status_code=201,
    summary="Salvar o cenário (analista ou acima; auditado; o servidor recalcula o resultado)",
)
def salvar(
    pedido: PedidoSalvar,
    ctx: Contexto = Depends(editar),
    db: Session = Depends(obter_sessao),
    agora: datetime = Depends(relogio),
) -> RespostaDados[CenarioSalvo]:
    p = erro_de_negocio(pedido.premissas.premissas)
    fontes = [f.model_dump(mode="json") for f in _fontes_simulacao(db, agora)]
    r = erro_de_negocio(
        lambda: sim.salvar(
            db, pedido.nome, p, pedido.premissas.model_dump(), fontes, ctx.usuario, ctx.ip, agora
        )
    )
    return _salvo(db, r, agora)


@router.get(
    "", response_model=RespostaDados[list[CenarioListado]], summary="Cenários salvos, mais recente primeiro"
)
def listar(
    _: Contexto = Depends(consultar), db: Session = Depends(obter_sessao), agora: datetime = Depends(relogio)
) -> RespostaDados[list[CenarioListado]]:
    return RespostaDados(
        dados=sim.listar(db),
        meta=Meta(
            fontes=_fontes_simulacao(db, agora),
            recorte=RecorteMeta(territorio_id="recife", granularidade="bairro"),
            avisos=AVISOS_SIMULACAO,
        ),
    )


@router.get("/{cenario_id}", response_model=RespostaDados[CenarioSalvo], summary="Abrir um cenário salvo")
def abrir(
    cenario_id: uuid.UUID,
    _: Contexto = Depends(consultar),
    db: Session = Depends(obter_sessao),
    agora: datetime = Depends(relogio),
) -> RespostaDados[CenarioSalvo]:
    return _salvo(db, erro_de_negocio(lambda: sim.obter(db, cenario_id)), agora)
