# ADR 0020 — Hospedagem provisória e gratuita no Render para a avaliação acadêmica

- **Situação:** aceita
- **Data:** 14/12/2026
- **Requisitos:** RNF-02, RNF-05, RNF-07, RNF-12
- **Detalha:** ADR 0013 (nuvem gerenciada para dados públicos; continua valendo a decisão definitiva antes de dado não público)
- **Mantém:** ADR 0014 (a API usa o papel `climasense_app`), ADR 0019 (ETL agendado)

## Contexto

O projeto precisa de um endereço público para a professora avaliar a plataforma durante cerca de um mês, sem custo.
O ADR 0013 já previa API e frontend num único contêiner, sem PHP, com HTTPS, mas a API não entregava o build do
frontend. Os bancos continuam no Neon (Postgres, plano gratuito) e no MongoDB Atlas.

O plano gratuito do Neon tem cota mensal de computação (100 CU-horas, cerca de 400 horas com 0,25 CU). Três coisas
manteriam o banco ligado o mês inteiro e esgotariam a cota no meio da avaliação: a renovação do cache da API (uma
consulta a cada 45 s), o encerramento de comunicados (uma consulta por minuto, mesmo com comunicados desligados) e o
ETL agendado a cada 15 minutos.

## Decisão

1. **Render, plano gratuito, serviço web em contêiner** (`render.yaml`, `infra/Dockerfile`), região Ohio, perto do
   Neon (AWS `us-east-2`). Configuração só por variáveis de ambiente; segredos só no cofre do Render. A URL do dono
   (`DATABASE_URL_MIGRACOES`) também fica lá, porque o ETL disparado pela tela Fontes grava em silver e gold; as rotas
   da API seguem com o papel da aplicação.
2. **A API entrega as telas** quando `FRONTEND_DIST` está definida (`climasense/api/frontend.py`): telas e API no
   mesmo endereço, o cookie de sessão continua no mesmo site e não há CORS. Rotas sob `/api` nunca recebem o
   `index.html`, e nenhum arquivo fora da pasta do build é entregue.
3. **Cota do Neon protegida:**
   - `AQUECIMENTO_ATIVO=false` no Render: cada tela lê o banco quando é aberta;
   - o encerramento periódico de comunicados só roda com comunicados ou landing ligados;
   - a checagem de saúde do Render e o monitor externo usam `/`, que não consulta o banco;
   - ETL no GitHub Actions de hora em hora, em vez de a cada 15 minutos.
4. **O serviço gratuito dorme após 15 minutos sem acesso.** Um monitor externo gratuito acessa `/` a cada 10 minutos;
   um serviço ligado o mês inteiro usa cerca de 744 das 750 horas gratuitas.
5. **IP do cliente:** o contêiner só é alcançado pelo balanceador do Render, então o uvicorn lê o `X-Forwarded-For`
   (`--proxy-headers`). Sem isso, o limite de tentativas de login trataria todo mundo como o mesmo IP.

## Alternativas consideradas

- **Vercel (Hobby):** não dorme, mas roda a API como função sob demanda: as tarefas em segundo plano não rodam e o
  botão "Buscar dados mais recentes" pode ser cortado pelo limite de tempo por chamada.
- **Fly.io:** sem plano gratuito. **Cloud Run:** exige cartão para ativar a conta.

## Consequências

- Primeira abertura de cada tela um pouco mais lenta, sem o cache aquecido.
- Dados de chuva podem aparecer como desatualizados por até uma hora entre rodadas do ETL.
- O modelo de ML não vai no contêiner (artefato fora do Git); a tela mostra que ele não está disponível, como hoje.
- Vale só enquanto houver dados públicos e registros da equipe (ADR 0013, RNF-12). Antes de qualquer dado não público,
  a hospedagem definitiva precisa da aprovação do cliente (P-07).
