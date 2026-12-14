# Deploy no Render (avaliação acadêmica)

Hospedagem provisória e gratuita, decidida no [ADR 0020](adr/0020-hospedagem-provisoria-render.md). Vale só enquanto
o sistema tiver dados públicos e registros da equipe (ADR 0013).

O que já está no repositório: `render.yaml` (configuração do serviço), `infra/Dockerfile` (imagem com a API e as
telas) e `.github/workflows/etl-operacional.yml` (atualização dos dados de hora em hora).

Nenhum segredo vai para o repositório. Os valores abaixo saem do seu `.env` e são colados só nos painéis.

## 1. Render: criar o serviço (cerca de 10 minutos)

1. Entre em https://render.com com a conta do GitHub.
2. **New > Blueprint** e escolha o repositório `ClimaSense`. O Render lê o `render.yaml`.
3. Ele pede três valores. Copie do `.env`:
   - `DATABASE_URL`: a URL do papel da aplicação (`climasense_app`), não a do dono do banco;
   - `MONGO_URI`;
   - `DATABASE_URL_MIGRACOES`: a URL do dono, usada só pelo botão "Buscar dados mais recentes" para gravar os dados.
4. Clique em **Apply**. O primeiro build leva de 5 a 10 minutos.
5. O endereço fica em `https://climasense-xxxx.onrender.com`. Abra e confira a tela de entrada.

`SESSION_SECRET` é gerado pelo próprio Render. `AMBIENTE=producao` e `AQUECIMENTO_ATIVO=false` já vêm no blueprint.

## 2. MongoDB Atlas: liberar o acesso de rede

O Render gratuito e o GitHub Actions não têm IP fixo. No Atlas: **Network Access > Add IP Address > Allow access from
anywhere** (`0.0.0.0/0`). O acesso continua exigindo usuário e senha do banco.

## 3. GitHub: ligar a atualização dos dados

Em **Settings > Secrets and variables > Actions** do repositório:

- **Secrets:** `DATABASE_URL`, `DATABASE_URL_MIGRACOES`, `MONGO_URI`, `MONGO_DB_TERRITORIO` (do `.env`);
- **Variables:** `ETL_AGENDADO` = `true`.

Depois, em **Actions > ETL operacional > Run workflow**, rode uma vez à mão e confira que terminou em verde.

Desligue a tarefa agendada do Windows, para não gastar a cota do Neon em dobro.

## 4. Monitor para o serviço não dormir

O plano gratuito dorme após 15 minutos sem acesso, e o primeiro acesso seguinte leva cerca de 1 minuto.
Em https://uptimerobot.com (gratuito): **New monitor > HTTP(s)**, URL `https://climasense-xxxx.onrender.com/`,
intervalo de **10 minutos**. Use a raiz `/`, que não consulta o banco. Não use `/api/v1/health`, que consulta.

## 5. Neon: conferir a cota

No painel do Neon, em **Compute**, deixe o tamanho mínimo e máximo em **0,25 CU**. Em **Usage**, acompanhe as
CU-horas do mês: o plano gratuito tem 100.

## 6. Conta da professora

Crie com o papel `coordenacao` (vê tudo, declara estágio e busca dados novos, sem administrar contas):

```powershell
# equipe-professora.csv (fora do Git, em tmp/):  nome;email;papeis
cd backend
..\.venv\Scripts\python -m climasense.admin criar-equipe ..\tmp\equipe-professora.csv --senhas-em ..\tmp\senha-professora.txt
```

A senha temporária fica só em `tmp/senha-professora.txt`. No primeiro acesso, o sistema pede uma senha nova.
