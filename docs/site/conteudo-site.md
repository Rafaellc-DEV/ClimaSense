# Conteúdo para o Google Sites (entrega final)

Site: https://sites.google.com/cesar.school/grupo3-p5
Imagens: `docs/site/telas/` (1920 × 1080, no padrão visual do ClimaSense).

## Mudanças por página

| Página | O que muda |
|---|---|
| Menu | Nova página **Solução**, entre Estratégia e Processos (ou depois de Estratégia) |
| Início | Link do repositório no GitHub e da apresentação final (SR2) |
| Equipe | Papel e área técnica de cada pessoa |
| Estratégia | "Próximo passo" vira "Validação": a solução foi apresentada à Vigidesastres e aprovada |
| Processos | Slides da apresentação final (SR2) ao lado do Kickoff |

## Página nova: Solução

**Título:** A solução ClimaSense

**Abertura:**
O ClimaSense é o painel da Vigilância em Saúde do Recife (Vigidesastres) para antecipar o impacto das chuvas por bairro e acompanhar a resposta da equipe. Ele junta, em um só lugar, chuva medida e prevista, maré, histórico de alagamentos e deslizamentos, população vulnerável, unidades de saúde e agravos como dengue e leptospirose. O sistema sugere; a equipe decide.

**Como ler as telas:** cada imagem é uma tela real do sistema, com dados reais das fontes públicas, na ordem em que a equipe usa: entrar, acompanhar, responder, antecipar e conferir os dados.

Imagens, na ordem (uma por bloco, largura total):

1. `01-entrar.png`: Entrada da equipe
2. `02-mapa.png`: Mapa, o Recife em uma tela
3. `03-mapa-bairro.png`: Ficha do bairro
4. `04-mapa-camadas.png`: Camadas do mapa
5. `05-dashboards.png`: Dashboards
6. `06-situacao.png`: Situação do evento
7. `07-saude.png`: Saúde depois da chuva
8. `08-acoes.png`: Ações da equipe
9. `09-relatorio.png`: Relatório executivo automático
10. `10-simulador-hipotetico.png`: Simulador, cenário hipotético
11. `11-simulador-previsao.png`: Simulador, previsão por distrito
12. `12-simulador-historico.png`: Simulador, período do histórico
13. `13-chuva.png`: Chuva nos próximos 3 dias
14. `14-fontes.png`: Fontes de dados
15. `15-celular.png`: Também no celular

**Bloco "Como funciona por dentro"** (texto curto, depois das imagens):
Os dados vêm de fontes públicas (APAC, Cemaden, Open-Meteo, InfoDengue, SINAN, IBGE, CNES, Defesa Civil e Prefeitura do Recife). Um pipeline em Python coleta cada fonte na sua cadência, guarda o dado bruto no MongoDB Atlas e entrega o dado limpo e os indicadores no PostgreSQL (Neon). A API em FastAPI serve o painel em React. Cada número mostra a fonte e a hora da última atualização; sem dado, a tela diz "Dados insuficientes", nunca zero.

**Bloco "Princípios"** (lista):
- Somente dados reais, nada simulado no produto.
- Ausência de dado não é risco baixo.
- Risco aparece como classe (Observação, Atenção, Alerta, Crítico), nunca como percentual.
- O modelo de ML só aparece depois de validado; hoje a regra simples é melhor e é ela que o sistema usa.
- A equipe declara o estágio e registra as ações; o sistema só sugere.
- Só dados agregados, nada que identifique pessoas.

## Equipe: papéis

| Pessoa | Papel | Área técnica |
|---|---|---|
| Rafael Lyra Costa | Identidade visual e frontend | React, TypeScript, Leaflet, ECharts |
| Gabriel Abreu de Sousa Barbosa | Backend e ML | Python, FastAPI, ETL, scikit-learn |
| Mateus José Galvão de Melo Guimarães | Backend e ML | Python, FastAPI, ETL, scikit-learn |
| João Pedro Aguiar Morais | Requisitos, histórias e diagramas | PRD, histórias de usuário, diagramas |
| Caio Guimarães Rocha | Requisitos, histórias e diagramas | PRD, histórias de usuário, diagramas |

## Estratégia: novo fechamento

**Título:** Validação com a Vigidesastres
A solução foi apresentada à equipe da Vigidesastres (Secretaria de Saúde do Recife), que aprovou o painel, o simulador e o relatório executivo. Os pedidos da validação, como escolher o período do histórico no simulador e manter a saúde semanal sempre visível, já estão no sistema.
