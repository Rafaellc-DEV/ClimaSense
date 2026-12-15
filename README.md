<p align="center">
  <img src="docs/site/inicio/banner-inicio.png" alt="ClimaSense: antecipar riscos, orientar decisões, cuidar do território">
</p>

<p align="center">
  <a href="https://sites.google.com/cesar.school/grupo3-p5"><img src="https://img.shields.io/badge/Google_Sites-0F4C75?style=for-the-badge&logo=google&logoColor=white" alt="Google Sites"></a>
  <a href="https://drive.google.com/drive/folders/1DKBOcJzxmYdgEpXayVWcWk3K1q0r6Yw4"><img src="https://img.shields.io/badge/Google_Drive-0B6F6C?style=for-the-badge&logo=googledrive&logoColor=white" alt="Google Drive"></a>
  <a href="https://miro.com/app/board/uXjVHtQ-ITo=/"><img src="https://img.shields.io/badge/Miro-0E2433?style=for-the-badge&logo=miro&logoColor=EDB105" alt="Miro"></a>
</p>

## 🚀 Teste a plataforma

<p align="center">
  <a href="https://climasense-20pz.onrender.com/entrar"><img src="https://img.shields.io/badge/Acessar_o_ClimaSense-0F4C75?style=for-the-badge&logo=render&logoColor=white" alt="Acessar o ClimaSense"></a>
</p>

| | |
| :--- | :--- |
| 🔗 **Link** | **https://climasense-20pz.onrender.com/entrar** |
| 📧 **E-mail** | `demo@climasense.dev` |
| 🔑 **Senha** | `climasense123` |

> [!IMPORTANT]
> ⏳ **O primeiro acesso pode levar até 1 minuto.** A hospedagem gratuita desliga o servidor depois de 15 minutos sem uso e o liga de novo na primeira visita. Se a tela ficar carregando, aguarde: depois disso, tudo fica rápido.

A conta de demonstração tem o papel de coordenação: vê todas as telas, declara o estágio, registra ações e busca dados novos na tela Fontes.

---

## 📦 Entrega

Tudo o que foi desenvolvido, em um só lugar:

| Material | Onde |
| :--- | :--- |
| 🌐 **Google Sites** (documentação e resultados do projeto) | https://sites.google.com/cesar.school/grupo3-p5 |
| 🚀 **Plataforma publicada** (deploy no Render) | https://climasense-20pz.onrender.com/entrar |
| 💻 **Repositório de código** (público) | https://github.com/Rafaellc-DEV/ClimaSense |
| 📁 **Google Drive** (entregas, slides e materiais de pesquisa) | [Pasta do Grupo 3](https://drive.google.com/drive/folders/1DKBOcJzxmYdgEpXayVWcWk3K1q0r6Yw4) |
| 📄 **Requisitos (PRD)** | [`docs/PRD.md`](docs/PRD.md) |
| 🏗️ **Arquitetura e decisões** | [`docs/arquitetura.md`](docs/arquitetura.md) e [`docs/adr/`](docs/adr/) |
| 🔌 **Fontes de dados e ETL** | [`docs/apis-e-etl.md`](docs/apis-e-etl.md), [`docs/operacao-etl.md`](docs/operacao-etl.md) e [`docs/dicionario-dados/`](docs/dicionario-dados/) |
| ☁️ **Deploy e operação** | [`docs/deploy-render.md`](docs/deploy-render.md) |
| ⚙️ **Instalação, configuração e uso local** | seção [🛠️ Para desenvolver](#️-para-desenvolver), no fim desta página |

**Como usar:** entre com a conta de demonstração acima. O menu à esquerda leva a cada tela: Mapa, Dashboards, Situação do evento, Saúde, Ações, Relatório, Simulador e Fontes. Os dados se atualizam sozinhos de hora em hora, a partir de fontes públicas.

---

## 💡 Olá, somos o ClimaSense!

> O ClimaSense é o painel da Vigilância em Saúde do Recife (Vigidesastres) para antecipar o impacto das chuvas por bairro e acompanhar a resposta da equipe. Ele junta, em um só lugar, chuva medida e prevista, maré, histórico de alagamentos e deslizamentos, população vulnerável, unidades de saúde e agravos como dengue e leptospirose. **O sistema sugere; a equipe decide.**

Projeto do Grupo 3 (AVD 2026.2, CESAR School) para um cliente real, a Secretaria de Saúde do Recife. O ClimaSense **não substitui** os alertas oficiais da Defesa Civil.

<p align="center">
  <img src="docs/site/inicio/destaques-inicio.png" alt="94 bairros, 8 distritos sanitários, 9 fontes públicas e 4 estágios do COP. Apresentado e aprovado pela Vigidesastres">
</p>

---

## 🧭 Acompanhar, antecipar e responder

<p align="center">
  <img src="docs/site/inicio/pilares-inicio.png" alt="Acompanhar: mapa, situação e saúde. Antecipar: simulador e previsão. Responder: ações e relatório">
</p>

<details>
  <summary>🧩 Princípios do sistema</summary>
  <br/>

| Princípio | Na prática |
| :--- | :--- |
| Somente dados reais | Nada simulado no produto; cada número mostra a fonte e a hora |
| Ausência de dado não é risco baixo | Sem dado, a tela diz “Dados insuficientes”, nunca zero |
| Prioridade não é probabilidade | Risco aparece como estágio (Observação, Atenção, Alerta, Crítico), nunca como percentual |
| Decisão humana por último | O sistema sugere; a equipe declara o estágio e registra as ações |
| Privacidade | Só dados agregados, nada que identifique pessoas |

  <br/>
</details>

---

## 🖥️ Telas do sistema

Da entrada da equipe até a última funcionalidade, com dados reais das fontes públicas. Clique em cada etapa para ver as telas.

<details>
  <summary>🔐 Acesso e acompanhamento: entrada, mapa, dashboards, situação e saúde</summary>
  <br/>

<img src="docs/site/telas/01-entrar.png" alt="Entrada da equipe" width="100%">

<img src="docs/site/telas/02-mapa.png" alt="Mapa: o Recife em uma tela" width="100%">

<img src="docs/site/telas/03-mapa-bairro.png" alt="Ficha do bairro" width="100%">

<img src="docs/site/telas/04-mapa-camadas.png" alt="Camadas do mapa" width="100%">

<img src="docs/site/telas/05-dashboards.png" alt="Dashboards" width="100%">

<img src="docs/site/telas/06-situacao.png" alt="Situação do evento" width="100%">

<img src="docs/site/telas/07-saude.png" alt="Saúde depois da chuva" width="100%">

  <br/>
</details>

<details>
  <summary>📝 Resposta: ações da equipe e relatório executivo</summary>
  <br/>

<img src="docs/site/telas/08-acoes.png" alt="Ações da equipe" width="100%">

<img src="docs/site/telas/09-relatorio.png" alt="Relatório executivo automático" width="100%">

  <br/>
</details>

<details>
  <summary>🌧️ Antecipação: simulador e chuva prevista</summary>
  <br/>

<img src="docs/site/telas/10-simulador-hipotetico.png" alt="Simulador: cenário hipotético" width="100%">

<img src="docs/site/telas/11-simulador-previsao.png" alt="Simulador: previsão por distrito" width="100%">

<img src="docs/site/telas/12-simulador-historico.png" alt="Simulador: período do histórico" width="100%">

<img src="docs/site/telas/13-chuva.png" alt="Chuva nos próximos 3 dias" width="100%">

  <br/>
</details>

<details>
  <summary>📡 Fontes de dados e versão para celular</summary>
  <br/>

<img src="docs/site/telas/14-fontes.png" alt="Fontes de dados" width="100%">

<img src="docs/site/telas/15-celular.png" alt="Também no celular" width="100%">

  <br/>
</details>

---

## 👥 Equipe

| Integrante | Função |
| :--- | :--- |
| **Rafael Lyra Costa** | Identidade visual e frontend |
| **Gabriel Abreu de Sousa Barbosa** | Backend e ML |
| **Mateus José Galvão de Melo Guimarães** | Backend e ML |
| **João Pedro Aguiar Morais** | Requisitos, histórias e diagramas |
| **Caio Guimarães Rocha** | Requisitos, histórias e diagramas |

---

## 🛠️ Para desenvolver

Guia técnico para rodar, testar e entender o projeto.

<details>
  <summary>🗂️ Como o projeto é organizado</summary>
  <br/>

O projeto segue **Spec-Driven Development**: especificação → design → tarefas → execução.

| Documento | Para quê |
|---|---|
| [`specs/requirements.md`](specs/requirements.md) | O que deve ser feito: jornadas, regras de negócio e critérios de aceite |
| [`specs/design.md`](specs/design.md) | Como será feito: arquitetura, dados, API, identidade visual e telas |
| [`specs/tasks.md`](specs/tasks.md) | Passos pequenos e verificáveis, com o estado de cada um |
| [`docs/arquitetura.md`](docs/arquitetura.md) | Visão da arquitetura do sistema e das camadas |
| [`docs/adr/`](docs/adr/) | Registros das decisões de arquitetura |
| [`docs/brand/guia-de-marca.md`](docs/brand/guia-de-marca.md) | Identidade visual: logo, cores, tipografia e a régua de maré |

```text
ClimaSense/
├── specs/            requisitos, design e tarefas
├── docs/             arquitetura, ADRs, marca, dicionário de dados, qualidade
├── data/territorio/  arquivos oficiais do Recife (cópia íntegra + MANIFEST.sha256)
├── backend/          API FastAPI + ETL + território (Python)
├── frontend/         landing pública + área da equipe (React + TypeScript)
└── scripts/          utilitários (ex.: gerar o traço cartográfico)
```

  <br/>
</details>

<details>
  <summary>📋 Pré-requisitos</summary>
  <br/>

- Python **3.12** ou mais novo
- Node.js **22**
- Acesso ao **MongoDB Atlas** (bronze e território) e a um **Postgres** (Neon na nuvem ou o `docker-compose.yml` local)

  <br/>
</details>

<details>
  <summary>⚙️ Primeira configuração</summary>
  <br/>

O ambiente virtual **`.venv`** fica dentro da pasta `ClimaSense` e é criado no seu computador (ele não vai para o Git). Um único script cria a `.venv`, instala todas as bibliotecas Python e do frontend e prepara o `.env`.

No terminal do VS Code, dentro da pasta ClimaSense (só uma vez):

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

Depois, preencha no `.env` as mesmas `MONGO_URI` e `DATABASE_URL` (Neon) usadas no ETL anterior. Com o banco migrado, `python -m climasense.admin criar-papel-app` cria o papel `climasense_app` e passa a URL do dono para `DATABASE_URL_MIGRACOES` (ADR 0014). No VS Code, escolha o interpretador `.venv\Scripts\python.exe` (Ctrl+Shift+P → *Python: Select Interpreter*).

As bibliotecas estão fixadas em [`backend/requirements.txt`](backend/requirements.txt) (aplicação e ETL) e [`backend/requirements-dev.txt`](backend/requirements-dev.txt) (testes e qualidade). O frontend usa o `frontend/package-lock.json`.

> O arquivo `.env` **nunca** vai para o Git. O `pre-commit` roda o gitleaks e bloqueia commits que contenham credenciais.

  <br/>
</details>

<details>
  <summary>🗄️ Banco de dados e primeiro acesso</summary>
  <br/>

No `.env`, além de `MONGO_URI` e `DATABASE_URL`, preencha `ADMIN_EMAIL` e `ADMIN_SENHA_INICIAL` (pelo menos 10 caracteres; uma frase curta funciona bem). Se o `SESSION_SECRET` estiver vazio, o `setup.ps1` gera um, ou gere com `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

```powershell
cd backend
..\.venv\Scripts\alembic upgrade head                    # cria os esquemas app, silver e gold
..\.venv\Scripts\python -m climasense.admin criar-admin   # cria o primeiro administrador
cd ..
```

> **Neon com o ETL antigo:** se já existir a tabela `public.silver_vacinados` criada pelo `Projeto-ETL_AVD`, a migração a preserva com o nome `silver_vacinados_legado_etl_avd` (nenhum dado é apagado). O nome antigo passa a ser uma view sobre `silver.vacinados`. Ambas ficam como legado do projeto antigo: a vacinação saiu do ClimaSense (o produto foca chuva, alagamento e deslizamento) e nada no sistema as lê.

No primeiro acesso, o ClimaSense pede a troca da senha. As demais contas da equipe são criadas pelo administrador; cada pessoa recebe uma senha temporária, que precisa trocar ao entrar.

  <br/>
</details>

<details>
  <summary>📥 Carregar os dados reais</summary>
  <br/>

Com o `.env` preenchido, dentro de `backend` (cada comando busca a fonte real pela internet):

```powershell
..\.venv\Scripts\python -m climasense.territorio carregar      # distritos, bairros e faixas hídricas → Atlas + app.territorios (103 linhas)
..\.venv\Scripts\python -m climasense.etl listar                # fontes e situação
..\.venv\Scripts\python -m climasense.etl atualizar                  # pipeline completo, em ordem, com resumo e verificação da gold
```

Ou fonte a fonte: `etl run open-meteo-historico`, `etl run open-meteo-previsao`, `etl run open-meteo-mare` e `etl verificar-gold` (também `python scripts/verificar_gold.py`). Mapa das APIs, fluxo bronze → silver → gold e agendamento: [`docs/apis-e-etl.md`](docs/apis-e-etl.md).

O catálogo de conectores implementados e planejados está em [`docs/apis-e-etl.md`](docs/apis-e-etl.md), com detalhes em
[`docs/dicionario-dados/`](docs/dicionario-dados/). Conector implementado não comprova carga bem-sucedida no banco.

  <br/>
</details>

<details>
  <summary>▶️ Rodar em desenvolvimento</summary>
  <br/>

```powershell
powershell -ExecutionPolicy Bypass -File .\dev.ps1
```

Para desligar, aperte **Ctrl+C** no terminal.

- Frontend: http://localhost:5173
- API: http://localhost:8000/api/v1 · documentação interativa em http://localhost:8000/api/docs
- Vitrine da identidade visual (só em desenvolvimento): http://localhost:5173/_vitrine

  <br/>
</details>

<details>
  <summary>🚀 Deploy</summary>
  <br/>

Hospedagem provisória e gratuita no Render, com a API entregando as telas no mesmo endereço ([ADR 0020](docs/adr/0020-hospedagem-provisoria-render.md)). Passo a passo, incluindo o ETL no GitHub Actions e a conta de avaliação: [`docs/deploy-render.md`](docs/deploy-render.md).

  <br/>
</details>

<details>
  <summary>✅ Testes</summary>
  <br/>

```powershell
.\.venv\Scripts\python.exe scripts/testar_backend_local.py -q -m "not atlas and not integracao"
.\.venv\Scripts\ruff.exe check backend
.\.venv\Scripts\ruff.exe format --check backend
cd frontend
npm test
npm run lint
npm run build
cd ..
```

O executor isolado remove URLs de bancos e não lê `.env`. Testes de integração
exigem um Postgres **descartável**: suas fixtures apagam e recriam esquemas.
Não aponte `DATABASE_URL_TESTE` para bancos compartilhados ou com dados a preservar.

  <br/>
</details>

<details>
  <summary>🤖 Estudo de ML: risco de alagamento</summary>
  <br/>

**Atualização meteorológica:** diagnóstico, correções do ETL, validação isolada e plano de implantação
em [`docs/operacao-etl.md`](docs/operacao-etl.md). Iniciar `dev.ps1` não atualiza as fontes.
O perfil `etl operacional` e os scripts de agendamento estão preparados; a atualização dos bancos
compartilhados e o registro da tarefa dependem de autorização e da verificação de capacidade.

**Integração territorial:** no Simulador, “Cenário hipotético” mantém as premissas manuais e “Previsão por distrito”
analisa as emissões armazenadas de cada distrito, sem copiar o máximo municipal para todos. O ML é um resultado
paralelo, somente quando publicável; sua ausência não interrompe as regras. O modelo escolhido é o
`0.2.0`, **não validado para uso operacional**. Operação, testes isolados, migração opcional de persistência e
limitações estão em [`docs/ml/integracao-territorial.md`](docs/ml/integracao-territorial.md).

Árvore de decisão com avaliação temporal retrospectiva por bairro-dia, a partir dos atendimentos da
Defesa Civil e da chuva e maré da Open-Meteo. Recall de 80,06% **não é acurácia**:
a precisão observada foi 3,38%, com 7.696 falsos positivos. A AUC-PR foi 0,045971,
abaixo da referência simples de chuva (0,049624). Os experimentos de distrito, SGB
e picos horários não trouxeram melhoria relevante; 2024 já não é holdout independente.
Métodos, números verificáveis, reprodução e limitações:
[`docs/ml/risco-alagamento.md`](docs/ml/risco-alagamento.md).

**Demonstração acadêmica automática:** no `.env` do backend, configure
`AMBIENTE=desenvolvimento` e `ML_PREVIA_EXPERIMENTAL_LOCAL=true`. Copie
`frontend/.env.example` para `frontend/.env.local`, ligue `VITE_ML_DEMO_ACADEMICA=true`
e reinicie o Vite. Ao abrir o Simulador como administrador, a camada ML mostra a
prévia local com o aviso **não validada para uso operacional**. A rota exige
ambiente + configuração + permissão; o bloqueio científico das rotas normais permanece.

```powershell
cd backend
..\.venv\Scripts\python -m climasense.ml alagamento-previa-local --sem-banco  # configuração fixa; só se faltar o artefato local
..\.venv\Scripts\python -m pytest tests/unit/ml        # testes (dados sintéticos, sem banco)
cd ..
```

O treinamento completo continua disponível em `python -m climasense.ml alagamento`;
escolha `--saida` e `--modelo` para não sobrescrever as evidências desta entrega.
A [revisão da consolidação](docs/ml/consolidacao-academica.md) registra patches,
arquivos locais preservados e validações executadas.

  <br/>
</details>

<details>
  <summary>📌 Situação atual</summary>
  <br/>

| Marco | Situação |
|---|---|
| M0 Fundação do repositório | Concluído |
| M1 Identidade visual e design system | Concluído |
| M2 Backend base e arquitetura | Concluído |
| M3 Autenticação e papéis | Concluído |
| M4 Território (Atlas, GeoJSON, mapa portátil) | Concluído |
| M5 ETL em POO e fontes reais (Open-Meteo) | Concluído |
| M6 em diante (séries, cenários, avaliações, telas da equipe) | Implementações presentes; análise territorial integrada ao Simulador. Aceite e limitações em [`docs/ml/integracao-territorial.md`](docs/ml/integracao-territorial.md); o plano histórico está em [`specs/tasks.md`](specs/tasks.md) |

  <br/>
</details>

<details>
  <summary>🧬 Origem do código</summary>
  <br/>

O ClimaSense une o que já existia nos projetos da disciplina, **sem alterar as pastas originais** e usando **somente dados reais**: o ETL (`Projeto-ETL_AVD`), a visualização territorial com MongoDB Atlas (`Desktop/AVD`, Aula 07) e os métodos estatísticos das Atividades 3 e 4. A tabela completa de origem está no [`design.md` §4.1](specs/design.md).

  <br/>
</details>
