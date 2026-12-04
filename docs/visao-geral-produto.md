# ClimaSense: o que o produto faz

Análise do produto como ele está em 03/12/2026, feita a partir do [PRD](PRD.md) (v4), do código das telas em
`frontend/src/features/` e da consulta à API local. Serve de base para o pitch à cliente
([`pitch/pitch-climasense.html`](pitch/pitch-climasense.html)).

## Em uma frase

Um painel único que mostra quanto chove e como está a maré, onde a chuva vai pesar mais, quem está mais exposto, quais
distritos pedem mais atenção pelas arboviroses e o que a equipe já fez, antes, durante e depois do evento de chuva.

## Para quem

- **Usuárias:** a equipe do Vigidesastres, da Secretaria de Saúde do Recife. Elas consomem os dados e não operam os
  sistemas de origem.
- **Quem recebe o resultado:** a Secretaria de Saúde, pelo relatório executivo. Os territórios recebem a mensagem pronta
  para o WhatsApp.
- **Papéis no sistema:** analista, revisor, coordenação e administrador. Ninguém aprova o próprio conteúdo (RN-05).

## O problema

Levantado em duas entrevistas com a equipe (PRD, seção 2).

| Dor | O que acontece hoje |
| --- | --- |
| Informação espalhada | Chega por WhatsApp, telefone, e-mail e pessoalmente. A APAC só manda comunicados, e o COP faz a ponte. |
| Cenário demora | Montar o quadro do evento leva de 1 a 2 horas, às vezes mais, enquanto a situação muda. |
| Um estágio para a cidade toda | O COP declara um estágio geral, mas cada bairro é afetado de um jeito. |
| Saúde sem dado durante o evento | A equipe não vê o que acontece na saúde enquanto chove. |
| Sem mapa de quem precisa de ajuda | É difícil planejar o resgate de idosos, crianças e pessoas com deficiência. |
| Ações sem registro | O relatório executivo para a Secretaria é montado à mão. |
| Desconfiança de alerta automático | Alertas com localização errada obrigam a conferir na APAC e no Cemaden. |

## Como funciona

1. **Coleta:** conectores buscam os dados nas fontes públicas (APAC, Cemaden, Open-Meteo, InfoDengue, SINAN, Prefeitura do
   Recife e outras) e guardam a cópia original (camada bronze, MongoDB Atlas).
2. **Preparo:** o ETL limpa e padroniza os dados (silver) e calcula os indicadores por bairro e distrito (gold), no
   Postgres.
3. **Uso:** a API (FastAPI) entrega os indicadores às telas (React), sempre com a fonte e a hora da última atualização.
4. **Frescor:** cada fonte tem um limite de validade em `backend/climasense/etl/frescor.toml`. Passado o limite, o número
   continua na tela com o selo "Desatualizado" (RF-19, ADR 0019).

## Funcionalidades, tela a tela

### Mapa (tela principal)

RF-01 a RF-07, RF-37, RF-38.

- Os 94 bairros e 8 distritos sanitários coloridos por distrito, por estágio ou por prioridade.
- Estágio oficial informado pelo COP, registrado pela equipe com hora e observação.
- Números-chave no topo: decisões pendentes, próximo gatilho, maior chuva em 24 h e pessoas em bairros em alerta.
- **Territórios prioritários:** lista dos lugares que pedem atenção primeiro, com os motivos (por exemplo, histórico de
  alagamentos e deslizamentos).
- Camadas ligáveis: áreas de risco, ocorrências de alagamento e de deslizamento, idosos (60+), crianças (0 a 14) e
  equipamentos de saúde.
- Ficha do bairro: estágio, população vulnerável, equipamentos de saúde e ocorrências, lado a lado e cada um com sua
  fonte.
- Mensagem para o território, com texto pronto para o WhatsApp.

### Dashboards

Aprovado pelo dono em 26/11/2026 (P-61).

- Onde decidir primeiro, quanto falta para o próximo estágio e quem está exposto, por território e em 24 h ou 72 h.
- Avisos curtos que explicam a situação. Exemplos: "sem medição no Distrito 8 é falta de dado, não chuva zero" e "maré
  alta perto do pico de chuva faz o estágio sugerido subir".
- Chuva por distrito, maré e chuva previstas, dengue nas últimas semanas e pessoas e unidades de saúde expostas.

### Situação do evento

RF-09, RF-10, RF-29 a RF-32, RF-35, RF-36, RF-40.

- Estágio oficial da cidade, chuva medida em 24 h, chuva prevista em 24 h e 72 h e maré máxima prevista. Cada número
  mostra fonte e hora.
- Previsão hora a hora.
- **Declarar situação:** o sistema sugere o estágio por gatilhos e a equipe declara, com justificativa. A sugestão nunca
  muda o estágio sozinha.
- Texto pronto para o grupo de WhatsApp. Nada é enviado automaticamente.
- Alertas oficiais (APAC, INMET, Cemaden, IDAP) com origem, hora e território, e a orientação de conferir na fonte.

### Saúde

RF-11, RF-12, RF-39.

- Dengue e chikungunya por semana no Recife (InfoDengue) e leptospirose por semana de sintomas (SINAN), com a semana
  mais recente de cada fonte.
- Semanas recentes marcadas como incompletas, porque o número notificado ainda vai subir.
- Quando a fonte atrasa, a última semana publicada continua na tela com o selo "Desatualizado" e a data a que se
  refere. Só o agravo sem nenhuma fonte, como a zika, vira "Dados insuficientes", e nunca "sem casos".

### Ações

RF-15 a RF-17, RF-41.

- Registro das ações na cidade, no distrito ou no bairro, com responsável, horário e situação.
- Exclusão auditada: a lista some, mas fica guardado quem excluiu, quando e o quê.
- Relatório executivo para a Secretaria de Saúde, montado sozinho com estágios, chuva, maré, saúde e as ações da
  equipe (em andamento, planejadas e concluídas no período). É editável e tem versão em texto para o WhatsApp.

### Simulador de cenário

RF-23 a RF-28, RF-33, RF-34.

- Dois modos: **Previsão por distrito**, com a chuva prevista de agora, e **Cenário hipotético**, em que a usuária
  preenche chuva, chuva acumulada, maré e horizonte.
- Classe de risco de alagamento e de deslizamento por bairro, com motivo e nível de confiança e o selo "Experimental".
- Período do histórico: a equipe escolhe a partir de que ano contam as ocorrências de alagamento e deslizamento,
  para tirar do cálculo o que mudou, como um alagamento que parou depois de uma obra.
- Arboviroses em destaque por distrito, como contexto e nunca como efeito previsto da chuva.
- Ordem de atenção dos distritos.
- Salvar o cenário para consultar depois e usar no relatório.

### Fontes

RF-19, RF-42.

- De onde vem cada dado, órgão, licença, tipo de dado, última carga bem-sucedida e prazo para ficar desatualizado.
- Botão "Buscar dados mais recentes" para a coordenação.

### Também no produto

- Login com sessão no servidor, troca de senha no primeiro acesso, papéis e registro de quem alterou o quê (RNF-01).
- Funciona no celular, com menu em gaveta (RF-21).
- Landing pública e comunicados à população: construídos, mas fora do escopo da cliente e desligados por chave.

## Regras que dão confiança

| Regra | Na tela |
| --- | --- |
| Somente dados reais (ADR 0008) | Nada simulado. Sem dado, a tela diz "Dados insuficientes" e a fonte que falta. |
| Ausência de dado não é risco baixo (RN-01) | "Falta o estágio informado pelo COP. Não é risco baixo." Zero medido é diferente de ausente (RN-02). |
| Prioridade não é probabilidade (RN-06) | Risco em classe (observação, atenção, alerta, crítico), nunca em percentual. |
| Experimental até validar (RN-11) | Toda estimativa leva o selo. O modelo de ML não superou a regra simples e não é publicado. |
| Decisão humana por último (RN-05) | O sistema sugere. A equipe declara o estágio, e outra pessoa aprova o relatório. |
| Fonte e hora em todo indicador (RF-19) | Cada número mostra de onde veio e quando. |
| Só dados agregados (RN-13, RNF-03) | Nada que identifique pessoa. Contagens pequenas são suprimidas. |
| Não substitui alerta oficial | O sistema nunca emite alerta em nome da APAC, da Defesa Civil ou do COP. |

## Como a ClimaSense resolve cada dor

| Dor | Resposta | Onde |
| --- | --- | --- |
| Informação espalhada | Chuva, maré, rios, alertas, saúde e ações num lugar só, com fonte e hora | Mapa, Dashboards, Situação |
| Cenário demora de 1 a 2 h | O quadro já está montado quando a equipe abre o painel. O simulador responde em segundos. | Dashboards, Simulador |
| Um estágio para a cidade toda | Estágio sugerido por bairro e distrito, ao lado do estágio oficial do COP | Mapa, Situação |
| Saúde sem dado | Arboviroses e leptospirose por semana, com a data de corte de cada fonte | Saúde, Simulador |
| Sem mapa de vulneráveis | Idosos, crianças e equipamentos de saúde por bairro, cruzados com as áreas de risco | Mapa |
| Relatório manual | Ações registradas viram o relatório executivo | Ações |
| Desconfiança de alerta | Todo alerta com origem, hora, território exato e link para conferir | Situação |
| Comunicação | Mensagem pronta para o WhatsApp a cada mudança de estágio | Situação, Mapa |

## Situação dos dados em 03/12/2026

Consulta a `GET /api/v1/fontes` às 19h40:

| Situação | Fontes |
| --- | --- |
| Atualizadas | 10 |
| Desatualizada | 1 (chuva medida nos pluviômetros, limite de 1 h) |
| Com falha na última carga | 13 |
| Planejadas | 4 (ANA HidroWebService, INMET A301, PCDs do Cemaden, tábua de maré da Marinha) |

São 28 fontes catalogadas, 24 delas com conector.

Pontos de atenção antes de demonstrar:

- **Nenhuma atualização automática está rodando.** A tarefa do Windows foi removida em 28/11 (ADR 0019, revisão), e o
  workflow do GitHub está desligado por falta de secrets. Subir o `dev.ps1` não coleta dados. Por isso as fontes de
  tempo real vencem em 1 h.
- **As 13 fontes com falha** incluem rios, reservatórios, áreas de risco, Censo 2022, CNES, SAMU e suscetibilidade a
  deslizamento. "Com falha" quer dizer que a última tentativa falhou. Pode haver carga antiga no banco.
- **A Saúde está com o selo "Desatualizado"**: no banco, o InfoDengue vai até a SE 46 (21/11) e o SINAN até a SE 42
  (24/10). Desde 04/12 a tela mostra esses números com o selo, e o botão de atualizar sempre busca as duas fontes.

## Limites que a cliente precisa conhecer

- **Saúde não é tempo real.** As fontes abertas são semanais e só do município (InfoDengue, SINAN) ou anuais por bairro.
  Acompanhar a saúde durante o evento depende de extratos da Vigilância/SESAU (P-38 a P-40).
- **Não há estação pública de nível de rio dentro do Recife.** A referência do Capibaribe fica a montante, em São
  Lourenço da Mata (RF-35).
- **O modelo de ML é experimental.** O estudo não superou a regra simples de limiar de chuva, então o simulador usa
  regras (PRD, seção 8.4).
- **Pessoas com deficiência por bairro** não existem em fonte pública (P-41).

## O que depende da cliente

- Gatilhos e limiares de cada estágio, e quem pode oficializar o estágio por bairro.
- Acesso a dados de saúde mais atuais (atendimentos, DDA, SINAN por bairro).
- Onde hospedar a plataforma, dado o histórico de falhas nos sistemas da prefeitura (RNF-02, RNF-12).
- Licenças de uso: camadas da Prefeitura, API da APAC, Atlas Digital, Open-Meteo para uso não comercial (P-32 a P-34,
  P-46, P-51).
- Modelo do relatório executivo e quem registra e aprova os eventos (P-43, P-44).
