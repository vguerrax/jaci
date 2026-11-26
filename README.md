# 🌙 Jaci

**Sistema de Criação e Gerenciamento de Listas de Compras**

Jaci é uma aplicação web colaborativa para planejamento e execução de compras periódicas. Permite que usuários organizados em grupos criem templates recorrentes de listas de compras, executem-nas em tempo real com múltiplos participantes, registrem valores e quantidades, e acompanhem seus gastos por meio de uma agenda integrada.

O nome é uma homenagem à deusa da lua na mitologia Tupi-Guarani — Jaci, a "Mãe dos Frutos" — que protege as plantas, os ciclos e a fertilidade da terra.

---

## ✨ Funcionalidades

- 🔐 **Autenticação centralizada** — cadastro, login e sessões via Tupã
- 👥 **Grupos** — compartilhe listas com família ou colegas
- 📋 **Templates** — crie modelos de compras com recorrência
- 🔄 **Recorrência** — diária, semanal, quinzenal, mensal ou anual
- 🛒 **Execução em tempo real** — múltiplos usuários na mesma compra
- 💰 **Controle de orçamento** — alertas visuais ao atingir limites
- 📅 **Agenda** — calendário mensal e lista cronológica
- 🔔 **Notificações** — saiba quando alguém inicia ou finaliza uma compra
- 🏠 **Home operacional** — continue a compra ativa, acompanhe indicadores e veja alertas
- ☁️ **Indicador de sincronização** — estado de conexão visível em todas as telas
- 📱 **Responsivo** — funciona no celular durante as compras
- 🌐 **WebSocket + HTMX** — atualizações em tempo real sem recarregar

---

## 🚀 Tecnologias

| Camada | Tecnologia |
|--------|------------|
| Backend | Python 3.12 + FastAPI |
| Banco de dados | SQLite em desenvolvimento e PostgreSQL em produção |
| Frontend | Jinja2 + HTMX + Alpine.js |
| Tempo real | WebSocket nativo do FastAPI |
| Estilo | Bootstrap 5 + tema personalizado |
| E-mail | Resend (SMTP) |
| Autenticação | Tupã + JWT em cookies httpOnly |

---

## 📦 Requisitos

- Python 3.12+
- pip
- Conta no [Resend](https://resend.com) (para envio de e-mails)

### Opcional (Docker)

- Docker
- Docker Compose

---

## ⚙️ Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/jaci.git
cd jaci
```

### Configure o ambiente
```bash
cp .env.example .env
```

Edite o arquivo .env com suas configurações:

```env
APP_URL=http://localhost:8000
DATABASE_URL=sqlite:///./data-dev/jaci.db
JWT_SECRET_KEY=uma-chave-secreta-muito-longa-e-aleatoria
TUPA_URL=http://localhost:8001
TUPA_PRODUCT_ID=uuid-do-produto-jaci
TUPA_SERVICE_TOKEN=token-entre-servicos
SMTP_HOST=smtp.resend.com
SMTP_PORT=587
SMTP_USER=resend
SMTP_PASSWORD=re_sua_api_key
SMTP_FROM=onboarding@resend.dev
SMTP_TLS=true
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```
### 4. Execute
```bash
python run.py
```
Acesse: http://localhost:8000

O `run.py` aplica as migrações e aceita porta, restart automático e arquivo de
ambiente:

```bash
python run.py --port 8000 --restart --env-file .env
python run.py --port 8000 --no-restart --env-file .env.production
```

## 🐳 Docker e publicação

Em produção, configure `DATABASE_URL` com uma conexão PostgreSQL gerenciada:

```env
DATABASE_URL=postgresql+psycopg://usuario:senha@host:5432/jaci
DATABASE_SSL_MODE=require
BACKUP_ENABLED=true
BACKUP_DIR=/var/backups/jaci
BACKUP_RETENTION_DAYS=30
```

O script de publicação exige a versão (`MAJOR.MINOR.PATCH`, com prefixo `v`
opcional) e recebe um arquivo de ambiente opcional, por padrão `.env.production`.
Ele atualiza `APP_VERSION` nesse arquivo antes de criar o banco quando necessário,
aplicar migrações e publicar o container. Requer Python 3 e Docker Compose no host.

```bash
./publish.sh 1.5.0
./publish.sh v1.5.0 .env.production
./publish.sh 1.5.0 /caminho/ambiente.env
```

O arquivo de ambiente deve existir e permitir escrita. As demais configurações
e permissões são preservadas. Se uma etapa do Docker falhar, o script interrompe
a publicação e mantém a versão informada no arquivo.

Comandos úteis
```bash
# Ver logs
docker-compose logs -f

# Parar
docker-compose down

# Recriar após alterações
docker-compose up -d --build --force-recreate
```

### Backup automático do PostgreSQL

O container servidor cria um dump diário às 02:30 no fuso
`America/Sao_Paulo`, mantém 30 dias por padrão e persiste os arquivos do
container em `/opt/jaci/backups` no host. A rotina ignora SQLite.

Para executar manualmente e consultar o log:

```bash
docker compose exec jaci /app/scripts/backup_database.sh
docker compose exec jaci tail -n 100 /var/log/backup.log
```

Consulte o procedimento completo, incluindo retenção e restauração segura em
banco isolado, em
[docs/operations/postgresql-backups.md](docs/operations/postgresql-backups.md).
O dump diário com retenção padrão de 30 dias é a política mantida pelo usuário.
As cópias externas são feitas manualmente. Em 2026-11-10, BL-0007 e BL-0009
foram abortadas; não há criptografia ou replicação externa automática nesta entrega.

## Banco de dados e migrações

- Desenvolvimento: SQLite configurado em `.env`.
- Produção: PostgreSQL em nuvem configurado no arquivo de ambiente de produção.
- Migrações: Alembic, aplicadas por `run.py` e `publish.sh`.

Para criar o banco e aplicar migrações manualmente:

```bash
python -m scripts.create_database
python -m scripts.apply_migrations
```

Para criar uma nova migração:

```bash
alembic revision --autogenerate -m "descricao"
alembic upgrade head
```

### Migrar SQLite para PostgreSQL

Primeiro aplique as migrações no PostgreSQL. Depois execute:

```bash
DATABASE_URL='postgresql+psycopg://usuario:senha@host:5432/jaci' \
python -m scripts.migrate_sqlite_to_postgres \
  --source /opt/jaci/data/jaci.db
```

O argumento `--source` aceita tanto o caminho do arquivo quanto uma URL
`sqlite:///`. O destino vem de `DATABASE_URL` no arquivo indicado por `ENV_FILE`,
ou pode ser informado com `--target`. O migrador preserva IDs e relacionamentos
e recusa destinos já populados. Use `--replace` somente quando quiser substituir
explicitamente todos os dados do destino.

## 📁 Estrutura do projeto
```text
jaci/
├── app/
│   ├── models/           # Modelos SQLAlchemy
│   ├── routers/          # Rotas da aplicação
│   ├── services/         # Lógica de negócio
│   ├── utils/            # Segurança, e-mail
│   ├── websocket/        # Gerenciador WebSocket
│   ├── static/           # CSS, JS, imagens
│   └── templates/        # Templates Jinja2
├── data-dev/             # Banco SQLite local de desenvolvimento
├── Dockerfile
├── docker-compose.yml
├── migrations/           # Migrações Alembic
├── run.py                # Inicialização local/produção
├── requirements.txt
├── .env.example
└── README.md
```

## 🔄 Fluxo principal
1. Crie uma conta — a identidade e a sessão são gerenciadas pelo Tupã
2. Crie ou entre em um grupo — convide outras pessoas pelo e-mail
3. Configure categorias — organize seus itens (já vem com 8 categorias padrão)
4. Crie templates — defina listas recorrentes com orçamento
5. Execute compras — gere execuções a partir dos templates
6. Colabore em tempo real — marque itens enquanto outros também compram
7. Acompanhe na agenda — visualize todas as compras no calendário

## Fluxos e evolução

Os fluxos implementados e os contratos futuros são guiados por
[docs/domain/user-flows.md](docs/domain/user-flows.md):

- Implementados: onboarding, templates, geração e execução de compras, colaboração,
  grupos, Home operacional, consulta básica da agenda/histórico, aprendizado de
  templates e operação offline de execuções com fila local, sincronização e
  resolução explícita de conflitos.
- Em evolução: histórico de preços e análise de gastos. A cobertura offline da
  1.4.0 foi publicada e validada, conforme o backlog.

O [backlog ativo](docs/domain/backlog/README.md) é a fonte de verdade para o
estado das demandas. Contratos futuros usam `xfail(strict=True)` até a
implementação aprovada; contratos legados divergentes são rastreados no item
correspondente do backlog.

### Home operacional

A tela inicial prioriza a compra em andamento ou a próxima compra agendada,
apresenta indicadores isolados pelo grupo ativo, ações rápidas, até três alertas
contextuais e as três compras finalizadas mais recentes. O indicador global de
sincronização informa quando a aplicação está offline, e páginas já visitadas
podem ser recuperadas pelo cache do service worker.

As regras detalhadas estão em
[docs/domain/home-dashboard.md](docs/domain/home-dashboard.md).

### PWA e acesso offline parcial

O Jaci possui manifesto instalável para Android e iOS, abre em modo standalone e
mantém em cache o shell da aplicação, recursos estáticos, APIs GET recentes e
páginas visitadas recentemente. Em caso de indisponibilidade da rede, o
indicador global comunica sincronizado, sincronizando, offline ou erro de
sincronização, e uma tela própria explica quando o conteúdo solicitado ainda não
está armazenado.

No PWA instalado, um indicador global de carregamento aparece em navegações,
formulários e requisições HTMX para evitar múltiplos toques durante o delay de
carregamento.

Também há cache local em IndexedDB para grupos, categorias, listas/templates,
execuções recentes e itens. Durante uma execução, alterações suportadas são
aplicadas primeiro ao estado local e registradas numa fila persistente. Ao
reconectar, a fila sincroniza em ordem, preserva operações com falha e exige
resolução explícita quando há conflito.

Iniciar uma execução existente, editar seu agendamento e alterar itens são
operações locais enfileiradas. Criar grupos, categorias, templates e execuções
continua exigindo API. A finalização offline é provisória até sincronizar; a
recorrência é gerada somente no servidor. Abra a compra online antes de precisar
usá-la sem rede: páginas e dados ainda não armazenados não ficam disponíveis.

O escopo implementado, as limitações atuais e o roteiro de validação manual
estão em
[docs/domain/pwa-offline-foundation.md](docs/domain/pwa-offline-foundation.md).
A matriz de operações e os contratos reconciliados estão no
[BL-0001](docs/domain/backlog/items/BL-0001-operacao-offline-cobertura-rastreabilidade.md).

## Testes

Instale as dependências de desenvolvimento e execute a suíte:

```bash
pip install -r requirements-dev.txt
npm ci --ignore-scripts
bash scripts/run_tests.sh
```

Node.js 22+ é necessário para os contratos da fila JavaScript; o CI utiliza Node 24.
`npm test` executa apenas esses contratos com fake-indexeddb fixado no lockfile.
Essa dependência é exclusiva de desenvolvimento e não entra no frontend publicado.

A rastreabilidade entre regras, fluxos e testes está em
[tests/README.md](tests/README.md). Uma execução saudável pode conter casos `XFAIL`
para os dois contratos futuros FL-08 (histórico de preços e análise de gastos);
um `XPASS` é tratado como falha até que o contrato seja revisado.

### AUTH_MOCK — bypass do Tupã (BL-0028)

Com `APP_ENV=test` e `AUTH_MOCK=true`, o formulário de login aceita o e-mail de
qualquer usuário existente e ativo na base configurada. A senha é opcional e
ignorada; não é consultada no Tupã nem no hash legado. Usuários desconhecidos ou
inativos são recusados, sem cadastro automático. IDs, vínculo Tupã e grupos são
preservados, inclusive quando o usuário ainda não possui `tupa_user_id`.

Essas duas flags habilitam o modo com o banco já configurado, SQLite ou PostgreSQL.
Não é necessário nome especial de arquivo de ambiente, seed ou marcador de banco.
Por exemplo, usando suas configurações de desenvolvimento em `development.env`:

```bash
ENV_FILE=development.env venv/bin/python run.py --port 8007 --no-restart
```

A autorização por grupo continua normal e a interface mostra autenticação
simulada. Cadastro/migração externa e envio de e-mail ficam indisponíveis no mock.
Tokens são assinados localmente; refresh/logout e revogação usam cache privado
criado automaticamente, separado por projeto/conexão. Reiniciar o processo mantém
as sessões enquanto esse cache existir; nenhuma preparação manual é necessária.
AUTH_MOCK é desativado por padrão e recusado com APP_ENV diferente de test.
Com AUTH_MOCK=false, a autenticação utiliza a configuração normal do Tupã.

### Ambiente sintético de testes (BL-0026)

Prepare um banco SQLite isolado, sem Tupã ou credenciais reais:

```bash
bash scripts/setup_test_env.sh
```

O setup cria `.env.test`, banco migrado e seed idempotente em `.test-runtime/manual/`.
Ele recusa bancos externos, arquivos de produção e diretórios ocupados sem marcador.
O diretório e o arquivo de ambiente ficam fora do Git e da imagem Docker.
Não copie configurações de produção: o setup gera as configurações sintéticas.

As contas são `owner@example.com` e `member@example.com` na Casa A e
`outsider@example.com` na Casa B. As automações podem preencher `jaci-test-only`,
mas a senha é ignorada pelo bypass. Esse seed é uma conveniência para testes.

Os scripts de setup/seed/servidor/UI exigem .env.test e banco marcado para isolar
as execuções automatizadas. Essas restrições são das ferramentas; o AUTH_MOCK da
aplicação exige somente as duas flags e um usuário ativo na base configurada.

Inicie o servidor local, sem reload e limitado a `127.0.0.1`:

```bash
bash scripts/run_test_server.sh                     # porta 8014
bash scripts/run_test_server.sh --port 8015
ENV_FILE=/tmp/jaci-test-exemplo/.env.test bash scripts/run_test_server.sh
```

Para um ambiente temporário separado (nome começando com `jaci-test-`):

```bash
bash scripts/setup_test_env.sh --env-file /tmp/jaci-test-exemplo/.env.test --runtime-dir /tmp/jaci-test-exemplo
```

O setup aplica migrações e seed somente no banco marcado. O servidor exige setup
prévio e mantém esse banco entre reinícios. Para limpar explicitamente o ambiente
manual padrão e seu `.env.test`, use `venv/bin/python -m scripts.test_environment --clean`.
A limpeza recusa configurações que não correspondem ao diretório marcado.

Execute a suíte Python ou selecione testes, sem carregar `.env`/`.env.production`:

```bash
bash scripts/run_tests.sh
bash scripts/run_tests.sh -q tests/test_business_rules.py
```

O runner cria configuração temporária, usa as fixtures Python em memória e deixa
`AUTH_MOCK=false` nesse processo (os contratos de mock criam seus próprios ambientes).
Ele elimina configurações herdadas da aplicação, exclui `tests/ui`, propaga erros
e limpa seu diretório e processos próprios. `TEST_PYTHON` permite selecionar outro
executável Python; o padrão é `venv/bin/python`. Instale previamente
`pip install -r requirements-dev.txt`; os scripts não instalam pacotes automaticamente.
Instale também `npm ci --ignore-scripts` para os contratos FL-09. Playwright e o
runner isolado já foram entregues na BL-0011; veja a seção de testes de navegador.

## 🔐 Segurança

- Senhas armazenadas exclusivamente pelo Tupã
- JWT do Tupã validado via JWKS e armazenado em cookie httpOnly
- Renovação de sessão com refresh token
- Recuperação pelo login e troca de senha pelo perfil, com novo login em todos os dispositivos
- Isolamento de dados por grupo
- Bloqueio otimista em edições simultâneas

## Migração de usuários existentes

Configure `TUPA_URL`, `TUPA_PRODUCT_ID` e `TUPA_SERVICE_TOKEN`, depois execute:

```bash
python3 -m scripts.migrate_auth_to_tupa
```

O script envia os hashes existentes para `/auth/migrate`, associa o UUID retornado
ao perfil local e remove o hash local após cada migração concluída.

## 📧 Configuração de e-mail
O Jaci usa o Resend para envio de e-mails.

1. Crie uma conta gratuita (100 e-mails/dia)
2. Gere uma API Key
3. Configure no .env:
    - SMTP_USER=resend
    - SMTP_PASSWORD=re_sua_api_key
4. Para usar um domínio personalizado, verifique-o no painel do Resend

## 🌐 Deploy
### Com Caddy (HTTPS automático)
Adicione ao docker-compose.yml:

```yaml
services:
  caddy:
    image: caddy:2-alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile
```

Caddyfile:

```text
jaci.app {
    reverse_proxy jaci:8000
}
```

### Cookies seguros
Em produção, altere no código:

- secure=True nos cookies
- APP_URL=https://seu-dominio.com

## 📝 Licença
Este projeto é de uso pessoal. Sinta-se livre para usar, modificar e compartilhar.

## 🌙 Sobre o nome
Jaci, na mitologia Tupi-Guarani, é a deusa da lua e mãe dos frutos. Protetora das plantas, dos ciclos e da fertilidade da terra — o espírito perfeito para um aplicativo que ajuda a organizar a despensa com cuidado e conexão com a natureza.

Feito com 🌙 por vguerrax

### Cobertura e testes de navegador — BL-0011

```bash
bash scripts/run_tests.sh --coverage
# Instalação explícita de browser e bundles de teste:
PLAYWRIGHT_BROWSERS_PATH="$PWD/.cache/playwright" venv/bin/python -m playwright install chromium
venv/bin/python -m scripts.setup_ui_assets
bash scripts/setup_test_env.sh
# Executar somente após autorização da validação UI:
ENV_FILE=.env.test bash scripts/run_ui_tests.sh
ENV_FILE=.env.test bash scripts/run_ui_tests.sh tests/ui/test_purchase_playwright.py -k login
```

O piso atual é 60% para linhas/branches Python de `app` (processo pytest). Relatórios
em `reports/coverage`; seleções focais podem usar `--cov-fail-under=0` sem baixar
a baseline versionada. UI/JavaScript não entram nessa porcentagem.

O runner UI valida `.env.test`, cria novo banco e servidor local em porta efêmera,
e remove somente esses recursos ao terminar. Não reutiliza o servidor manual.
`UI_TEST_WORKERS=1` é obrigatório nesta entrega. Chromium inicia com viewport
390x844; há um smoke desktop 1280x800. A suíte Python exclui `tests/ui`; a coleta
UI direta permanece desabilitada sem `JACI_RUN_PLAYWRIGHT=1`, definido pelo runner.

O runner exige assets previamente preparados e usa os bundles reais de Bootstrap
e HTMX, verificados por hash. Recursos externos opcionais de fontes/ícones são
bloqueados no ambiente UI. Capturas sintéticas de falha e status ficam em
`reports/playwright/<execução>/`; traces e vídeos ficam desativados para não
publicar cookies ou payloads de login. Não usar dados reais nas fixtures.

### CI no GitHub

O workflow `Jaci tests` executa em PRs e pushes para `develop`/`main`, além de
disparo manual. O job Python aplica o piso de cobertura e libera o job Chromium
apenas após sucesso. Ambos usam os scripts locais e dados sintéticos, sem
segredos Tupã ou de produção. Artifacts são retidos por sete dias; não há deploy.

Depois que o workflow executar no repositório, configure nas regras de proteção
da branch os checks `Python coverage` e `Chromium mobile and desktop` como
obrigatórios. Criar o YAML não altera automaticamente as regras do GitHub.

### Sessão persistida da BL-0019

A sessão persistida está disponível em modo de teste com `APP_ENV=test`,
`AUTH_MOCK=true` e `SESSION_GUARD_ENABLED=true`, após a migração do banco
selecionado. Cada requisição autenticada renova oito horas de inatividade.
Pings e mensagens WebSocket apenas verificam a sessão. Após expiração ou
logout, alterações offline continuam disponíveis para sincronizar na mesma conta.

A configuração padrão é `SESSION_GUARD_ENABLED=false`. Para integrar o
Tupã, use a versão 1.1.0 ou posterior e configure produto, credencial de
serviço e chave de proteção da sessão. `TUPA_JWT_ISSUER` tem padrão `tupa`.
A consulta de validade é autenticada por produto e distingue revogação de
indisponibilidade. O procedimento de teste e a preparação da ativação estão no [refinamento da BL-0019](docs/domain/tasks/BL-0019-sessao-autenticada-oito-horas-inatividade.md).


### Recuperação e troca de senha — BL-0010

O login oferece **Esqueci minha senha**. O Tupã envia o link; depois de escolher
uma nova senha, entre novamente. No perfil, informe a senha atual e confirme a
nova. A alteração encerra as sessões em todos os dispositivos. Compras pendentes
continuam na fila da mesma conta e retomam após autenticação e autorização.
As operações de senha precisam de conexão e não são enfileiradas.

A integração usa Tupã 1.1.0 ou posterior, `AUTH_MOCK=false`,
`SESSION_GUARD_ENABLED=true`, `SESSION_TOKEN_ENCRYPTION_KEY`, `TUPA_URL`,
`TUPA_PRODUCT_ID` e `TUPA_SERVICE_TOKEN`. A chave Fernet protege o contexto de
reset e os tokens de sessão; mantenha a mesma chave privada em todos os workers.
O bypass `AUTH_MOCK=true` continua autenticando usuários locais ativos sem
validar senha; operações de recuperação/troca ficam indisponíveis nesse modo.

A migração `20261111_0007` cria apenas `auth_rate_limits`. `run.py` aplica as
migrações antes de iniciar o servidor; atualizar um processo já aberto requer
reiniciá-lo. Nenhum arquivo de ambiente é reescrito por essa implementação.

Limites padrão em janela de 15 minutos: cinco envios por e-mail/produto e vinte
solicitações por origem. Exceder o limite por e-mail mantém a confirmação genérica;
exceder o limite de origem retorna 429. Configurações e unidades:

```dotenv
PASSWORD_RECOVERY_EMAIL_LIMIT=5
PASSWORD_RECOVERY_ORIGIN_LIMIT=20
PASSWORD_RECOVERY_WINDOW_SECONDS=900
PASSWORD_RECOVERY_MIN_RESPONSE_SECONDS=0.5
```

Os contadores compartilham o banco e guardam HMAC, número de tentativas e
vencimento. Registros vencidos são removidos na próxima solicitação. A duração
mínima reduz diferenças locais de resposta; não garante tempo constante da rede.
O PWA v34 exclui as rotas de senha do cache sem apagar a fila offline.

Antes de publicar, o operador precisa conferir `Product.base_url` do Jaci no
Tupã, o envio real de e-mail e HTTPS/cookies seguros. O link emitido deve chegar
à raiz `/reset-password?token=...` do Jaci correto. Validar que Caddy e qualquer
coletor não registram a query dessas rotas. O servidor usa a origem fornecida
pelo Uvicorn para o limite: atrás de proxy, conferir os proxies confiáveis e a
origem percebida, sem confiar em `X-Forwarded-For` enviado diretamente pelo cliente.
A aplicação filtra seus logs; isso não configura os logs do proxy.

Para os testes completos e os cenários novos de navegador:

```bash
./scripts/run_tests.sh --coverage
JACI_UI_PASSWORD_FLOWS=1 ./scripts/run_ui_tests.sh
```

No segundo comando, o runner lê apenas o seletor de ambiente de `.env.test`,
cria banco/servidor/provedor e e-mails sintéticos em recursos descartáveis, e
ignora as credenciais e o banco configurados nesse arquivo. Não envia e-mail real,
não usa o Tupã existente e não modifica `.env.test`.


### Publicação da 1.5.0

[Notas da release](docs/releases/1.5.0.md) e
[roteiro de publicação](docs/releases/1.5.0-publicacao.md).
O código de BL-0010/BL-0019 foi integrado à develop pelo PR #48 e teve aceite
manual aprovado. Antes de publicar, preparar a ativação do guard e a chave de
sessão em produção conforme o roteiro; o padrão permanece desativado.


### Exclusão de conta — candidata 1.6.0 (BL-0008)

Perfil → Gerenciar exclusão da conta permite solicitar, consultar e cancelar
no Tupã (carência de 30 dias). Requer sessão protegida e Tupã 1.2.0. O callback
DELETE /internal/users/{UUID-Tupã} valida JWT RS256 emitido pela saga, não token
de serviço. Proprietário de grupo com outros membros deve transferir a propriedade antes
de solicitar a exclusão. Grupos individuais são listados para aceite e excluídos
logicamente junto com a conta, preservando o histórico.
Histórico de compras permanece com identidade anonimizada. Após sucesso,
reconexão confirmada remove a partição local da conta; a solicitação não apaga fila.
Migração 20261126_0008 é aplicada na inicialização; não foi aplicada a seus bancos.

A integração real e o aceite da 1.6.0 estão pendentes. Manter o callback
**desabilitado no Tupã** até homologação/publicação. Cadastro da URL e ativação
são ações do operador. Não executar exclusões em contas reais como teste.

Testes sintéticos, sem usar seu banco nem reescrever .env.test:

```bash
./scripts/run_tests.sh --coverage
JACI_UI_PASSWORD_FLOWS=1 ./scripts/run_ui_tests.sh tests/ui/test_password_recovery_playwright.py tests/ui/test_account_deletion_playwright.py
```

Se restaurar backup anterior a uma exclusão, reaplicar os registros de exclusão
antes de liberar acesso. Textos livres de compras eventualmente preenchidos com
dados pessoais precisam de análise específica; a anonimização não modifica
nomes/observações de itens nem valores por comparação textual.

Notas da candidata homologada: [Jaci 1.6.0](docs/releases/1.6.0.md).
Procedimento operacional: [publicação 1.6.0](docs/releases/1.6.0-publicacao.md).
