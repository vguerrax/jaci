# Refinamento — BL-0008 — Homologar reset e implementar callback de exclusão via Tupã

## Rastreabilidade

- Item de backlog: [BL-0008](../backlog/items/BL-0008-autoexclusao-anonimizacao-conta.md)
- Versão-alvo: `1.6.0`
- Branch: `feature/BL-0008-autoexclusao-anonimizacao-conta`
- Responsável pelo refinamento: Engenharia Jaci
- Estado do refinamento: `em_validacao`

## Objetivo e critérios de sucesso

### Objetivo

Homologar o reset de senha publicado na 1.5.0 contra o Tupã 1.2.0 e concluir a
jornada de exclusão com solicitação/acompanhamento/cancelamento, callback
interno idempotente e anonimização local segura, preservando grupos, compras,
histórico e funcionamento offline.

### Critérios de sucesso

1. O reset existente continua usando somente `POST /auth/forgot-password` e
   `POST /auth/reset-password`, com `/reset-password?token=...`, resposta
   genérica e token ausente de URL/log/HTML/cache antes da interação.
2. A jornada mobile-first cria, acompanha e cancela a solicitação no Tupã,
   informa carência/efeitos e depende de confirmação remota.
3. `DELETE /internal/users/{user_id}` valida JWT RS256 e claims completos e é
   atômico/idempotente, com `204`, `404` e `409` conforme o contrato.
4. Proprietário de grupo com outros membros recebe `409` sem mutação e não
   pode solicitar exclusão antes da transferência. Grupos individuais são
   excluídos logicamente junto com a conta, com aviso e aceite prévios.
5. Sessões, caches e filas identificáveis são revogados/limpos sem reintroduzir
   PII, enquanto templates, execuções, itens, valores e recorrência permanecem.
6. Jaci 1.6.0 é homologado com Tupã 1.2.0 antes da ativação do callback.

## Escopo

### Incluído

- Homologar regressivamente o reset da BL-0010/versão 1.5.0.
- Integrar solicitação, consulta e cancelamento de exclusão ao fluxo do Tupã.
- Implementar rota interna, validação JWKS/JWT, serviço/repositório transacional,
  pseudonimização e revogação local.
- Inventariar PII em perfil, autoria, auditoria, notificações, sessões, cache,
  IndexedDB/service worker e filas de sincronização.
- Preservar histórico compartilhado e separar claramente template de execução.
- Atualizar Termos, Política de Privacidade, README e documentação de domínio.

### Excluído

- Reimplementar credenciais ou tokens no Jaci.
- Alterar a saga/endpoints/claims no Tupã.
- Excluir fisicamente compras, itens, valores ou auditoria de retenção legítima.
- Transferir ownership automaticamente ou escolher outro owner sem ação humana.
- Fazer a exclusão depender de WebSocket/conexão contínua.
- Recalcular recorrências ou propagar anonimização entre templates e snapshots.

## Decisões e contratos

- O reset é homologação do comportamento existente, não nova fonte de senha.
  Token permanece opaco e somente em memória no envio; URL é sanitizada antes
  de telemetria, cache ou interação.
- O callback não chama o Tupã de volta. `204` cobre sucesso/já anonimizado;
  `404`, identidade inexistente/estranha ao produto; `409`, proprietário de grupo
  com outros membros. Todos os grupos bloqueadores precisam ser resolvidos antes.
- `409` não revoga sessão, não limpa fila e não altera PII ou membership.
- JWT exige RS256/JWKS, expiração, issuer, audience, `type=deletion_callback`,
  `product_id` do Jaci e `sub` igual ao usuário do path.
- A anonimização preserva uma chave técnica não identificável para autoria e
  histórico. Sincronização posterior não pode restaurar nome/e-mail antigos.
- `deletion_callback_enabled` permanece falso até publicação/homologação da 1.6.0.

## Riscos e regras preservadas

- Regras de negócio afetadas: isolamento por grupo, ownership, colaboração,
  offline-first, bloqueio otimista, recorrência e independência template/execução.
- Segurança e permissões: autenticação forte no fluxo do titular; validação
  completa do callback; sem JWT/token/PII em logs; menor privilégio.
- LGPD: inventário e scrub explícitos, retenção legítima documentada e evidência
  auditável sem reidentificação excessiva.
- Isolamento por grupo: descobrir apenas memberships do usuário alvo; nenhuma
  consulta ou alteração cruza grupos ou expõe membros.
- Offline e sincronização: invalidar partição de identidade, caches e fila após
  sucesso remoto; preservar fila até o desfecho e nunca restaurar PII.
- Histórico financeiro: valores e compras compartilhadas permanecem íntegros e
  atribuídos a identidade anonimizada, sem cascade destrutivo.
- Recorrência: ciclos, próximas execuções e eventos não são recalculados ou duplicados.
- Separação entre template e execução: snapshots existentes não são reescritos;
  mudanças futuras em template continuam independentes.

## Plano de implementação

### Etapa 1 — Contratos e inventário

#### Ticket 1.1 — Fixar comportamento antes do código

##### Fatia 1.1.1 — Homologar contratos do reset

- Ordem: `1`
- Objetivo da fatia: estender testes existentes com contrato Tupã 1.2.0,
  isolamento por produto, privacidade do token e falhas remotas.
- Dependências: aprovação explícita deste refinamento.
- Arquivos esperados:
  - `tests/test_password_recovery.py`
  - `tests/test_password_privacy.py`
  - `tests/test_password_http.py`
  - `tests/ui/test_password_recovery_playwright.py`
  - `tests/js/password_cache.test.cjs`
- Validações focadas:
  - pytest, Node e Playwright focados no reset.
- Documentação a atualizar:
  - `docs/domain/user-flows.md`

##### Fatia 1.1.2 — Inventariar PII e escrever contratos de exclusão

- Ordem: `2`
- Objetivo da fatia: mapear campos/vínculos e escrever testes RED de jornada,
  JWT, ownership, anonimização, histórico, concorrência e offline.
- Dependências: aprovação explícita deste refinamento.
- Arquivos esperados:
  - `tests/test_account_deletion.py`
  - `tests/test_account_deletion_http.py`
  - `tests/test_account_deletion_privacy.py`
  - `tests/js/account_deletion_cache.test.cjs`
  - `tests/ui/test_account_deletion_playwright.py`
- Validações focadas:
  - pytest/Node/Playwright dos cenários BL8-C06 a BL8-C18.
- Documentação a atualizar:
  - inventário no próprio refinamento e documentos legais afetados.

### Etapa 2 — Jornada do titular

#### Ticket 2.1 — Solicitar, acompanhar e cancelar no Tupã

##### Fatia 2.1.1 — Implementar serviço e UI mobile-first

- Ordem: `3`
- Objetivo da fatia: integrar requests do Tupã com confirmação, status, prazo e
  cancelamento remoto, sem prometer execução offline.
- Dependências: fatia 1.1.2; contrato de requests do Tupã disponível.
- Arquivos esperados:
  - `app/services/tupa_auth_service.py`
  - `app/routers/account.py`
  - `app/templates/pages/profile.html`
  - novos parciais mínimos de confirmação/status, se necessários.
- Validações focadas:
  - unidade, HTTP e UI; acessibilidade/mobile; falhas e repetição.
- Documentação a atualizar:
  - `README.md`, Termos, Política de Privacidade e fluxos.

### Etapa 3 — Callback e anonimização

#### Ticket 3.1 — Executar exclusão local segura

##### Fatia 3.1.1 — Implementar borda autenticada e caso de uso atômico

- Ordem: `4`
- Objetivo da fatia: validar JWT, bloquear único owner, pseudonimizar e revogar
  sessões/caches/filas em transação idempotente.
- Dependências: fatia 1.1.2; JWKS/issuer/audience do Tupã.
- Arquivos esperados:
  - `app/routers/internal_users.py`
  - `app/services/account_deletion_service.py`
  - `app/services/access_session_service.py`
  - `app/services/offline_cache_service.py`
  - `app/models/user.py`
  - `app/models/group.py`
  - migration Alembic aditiva somente se necessária.
- Validações focadas:
  - integração PostgreSQL, concorrência/rollback, isolamento por grupo e Node offline.
- Documentação a atualizar:
  - `README.md`, regras/fluxos e documentos legais.

### Etapa 4 — Homologação e release

#### Ticket 4.1 — Validar Jaci 1.6.0 com Tupã 1.2.0

##### Fatia 4.1.1 — Consolidar testes, manual e ativação

- Ordem: `5`
- Objetivo da fatia: validar reset, jornada e callback ponta a ponta, publicar e
  só depois habilitar o callback no cadastro do produto.
- Dependências: etapas anteriores; candidatos Jaci/Tupã disponíveis.
- Arquivos esperados:
  - item/refinamento, README, release notes/roteiro do Jaci.
- Validações focadas:
  - Alembic, lint, Python/Node/UI focados, roteiro offline/manual e regressão total.
- Documentação a atualizar:
  - matriz do Tupã e publicação Jaci 1.6.0.

## Cenários TDD

| Contrato | Garantia futura |
| --- | --- |
| BL8-C01 | Forgot-password conhecido/desconhecido tem resposta pública indistinguível. |
| BL8-C02 | Token válido redefine apenas no Tupã e exige novo login conforme contrato existente. |
| BL8-C03 | Token inválido, expirado, reutilizado ou de outro produto não altera estado. |
| BL8-C04 | Token sai da URL e não aparece em logs, HTML, cache, SW ou analytics. |
| BL8-C05 | Falha do Tupã não cria credencial/token local e permite nova tentativa. |
| BL8-C06 | Solicitação, consulta e cancelamento exigem titular autenticado e confirmação remota. |
| BL8-C07 | Callback sem JWT ou com assinatura/claims inválidos é recusado sem efeitos. |
| BL8-C08 | `sub` divergente, usuário desconhecido ou outro produto retorna `404`. |
| BL8-C09 | Callback de membro anonimiza, revoga sessões e retorna `204` atomicamente. |
| BL8-C10 | Repetição retorna `204` sem duplicar efeitos/auditoria. |
| BL8-C11 | Proprietário de grupo compartilhado recebe `409`, inclusive antes da solicitação; grupo individual é excluído com aviso/aceite. |
| BL8-C12 | Após transferência em todos os grupos, o callback conclui com `204`. |
| BL8-C13 | Falha intermediária faz rollback; concorrência converge para um estado final. |
| BL8-C14 | Outro grupo/usuário não é observado nem alterado. |
| BL8-C15 | Templates, execuções, itens, valores e histórico permanecem íntegros. |
| BL8-C16 | Recorrência e próxima execução não são recalculadas/duplicadas. |
| BL8-C17 | Cache/IndexedDB/SW/fila não restauram PII nem enviam mutação autenticada após sucesso. |
| BL8-C18 | Callback não chama o Tupã de volta e logs não contêm token/JWT/PII. |

### Contratos de etapas futuras

- BL8-C01–C05 passam a GREEN na homologação/ajustes da fatia 1.1.1.
- BL8-C06 pertence à fatia 2.1.1.
- BL8-C07–C18 passam a GREEN na fatia 3.1.1.
- Qualquer `xfail(strict=True)` futuro deve apontar sua fatia e ser removido
  antes da regressão da release.

## Estratégia de validação

### Por fatia

- Aplicar migrações quando houver mudança de banco.
- Executar lint e apenas testes Python/Node/UI relacionados.
- Validar manualmente fluxos críticos, mobile e conexão intermitente.
- Atualizar documentação e regras na mesma fatia.

### Validação manual

1. Reset: abrir link, confirmar remoção do token, concluir e efetuar novo login.
2. Titular: solicitar, consultar e cancelar; repetir com falhas de rede controladas.
3. Callback: membro, repetição, outro produto e único owner antes/depois da transferência.
4. Offline: limpar identidade após sucesso e confirmar que fila/cache não a restaura.

### Regressão total

Depois das cinco fatias e sem `xfail(strict=True)` pendente:

- runner oficial Python/Node do Jaci com `.env.test` e paralelismo configurado;
- suíte Playwright completa e validação manual mobile/offline.

## Progresso

| Etapa/ticket | Fatias concluídas | Fatias restantes | Estado |
| --- | ---: | ---: | --- |
| Etapa 1 — Contratos/inventário | `2/2` | `0` | Contratos locais e inventário implementados |
| Etapa 2 — Jornada | `1/1` | `0` | Solicitação/consulta/cancelamento e UI implementados |
| Etapa 3 — Callback | `1/1` | `0` | JWT, atomicidade, idempotência, fila e propriedade implementados |
| Etapa 4 — Homologação | `1/1` | `0` | Homologação Tupã e aceite aprovados; publicação pendente |

## Fechamento

- Commits/PRs: ainda não iniciados.
- Evidências por execução: nenhuma; entrega atual é documental.
- Resultado das validações focadas: não executadas.
- Resultado da validação manual: não executada.
- Resultado da regressão total: não executada.
- `xfail(strict=True)` pendentes no escopo: nenhum criado nesta etapa.
- Documentação atualizada: item, refinamento, índice e roadmap da 1.6.0.


## Implementação autorizada — 2026-11-26

Usuário aprovou o refinamento 42c95c0 e solicitou implementação. Branch pai
feature/BL-0008-autoexclusao-anonimizacao-conta, mesma worktree, base develop
42c95c0. Não integrar ou ativar callback em ambiente real sem liberação.

### Inventário e contratos iniciais — 2026-11-26

Perfil: users.email/name/password_hash/tupa_user_id/last_login_at; sessão:
access_sessions.subject/encrypted_tokens; vínculos: groups.owner_id e group_members;
notificações: destinatário e ator em mensagem; auditoria: snapshots livres e ator.
Histórico financeiro e textos livres de compras são mantidos, sem varrer nomes
por substring em itens/valores. Tombstone SHA-256 por produto/UUID impede recriação
sem manter UUID em claro no perfil. Trata-se de pseudonimização técnica para
idempotência, não garantia de impossibilidade absoluta de reidentificação.

Contratos RED executados antes do núcleo: ausência dos módulos/rotas confirmada.
Primeira rodada GREEN: 39 testes de exclusão e reset/privacidade aprovados.
Etapa 1: 2/2 contratos locais; jornada e callback ainda em implementação.
Homologação com serviço Tupã 1.2.0 real e aceite manual continuam posteriores.


## Entrega local e homologação pendente — 2026-11-26

Primeiro commit c2f0faa registra contratos e núcleo. Implementação complementar
fica no commit que acompanha esta evidência. Branch pai preservada na mesma
worktree; nenhum merge/push/deploy ou ambiente real alterado.

### Decisões de implementação

- Migração aditiva 20261126_0008: deleted_identities com hash por produto/UUID,
  ID local e instante. Perfil recebe endereço aleatório invalid.example, nome
  Usuário removido e estado inativo; vínculo Tupã e credenciais são removidos.
  O marcador impede recriação por login antigo e permite 204 repetido.
- Callback RS256/JWKS valida issuer, audience, sub/path, product_id, ticket_id,
  jti, type e prazo de até cinco minutos. Não usa sessão de navegador nem CSRF,
  não retorna detalhe interno, não chama Tupã e redige UUID do access log.
- Locks de sessões/usuário/grupos e uma transação protegem a anonimização.
  Qualquer ownership bloqueia com 409 sem mutação; o modelo tem um owner por
  grupo. Transferência explícita para membro ativo na página do grupo resolve
  o bloqueio; nunca escolhemos proprietário automaticamente nesse fluxo.
- Memberships e notificações do titular são removidos. Mensagens de notificações
  nos seus grupos que começam com o ator são minimizadas; auditoria do titular
  conserva ocorrência/entidade/resolução, remove snapshots e mensagem livre.
  Textos livres de compras não são varridos por substring: exigem análise do
  operador se contiverem PII voluntária. Valores/snapshots/ciclos não são alterados.
- Sessões recebem motivo account_deleted e perdem tokens/subject em claro.
  Cookie opaco remanescente apenas identifica a revogação na próxima resposta.
  HTTP confirma exclusão por cabeçalho/página; navegador remove somente a
  partição dessa conta (IndexedDB, caches e contadores), comunica às abas por
  storage e bloqueia sincronização. Um dispositivo offline não pode receber
  apagamento remoto antes de voltar ao servidor. 409 não limpa a fila.
- Worker v35 não guarda páginas de conta nem callbacks; scripts reutilizam
  renderização e Bootstrap existentes. AUTH_MOCK não chama contratos LGPD;
  jornada/transferência exigem guard ativo. Requests usam exclusivamente Bearer
  do titular; IDs e produto cliente não escolhem outra identidade.
- Criação repetida consulta solicitações anteriores e reutiliza ticket ativo;
  timeout de resultado incerto oferece consulta, nunca replay automático.

### Validações já executadas

Contratos RED antes da implementação. Focais iniciais: 39 aprovados (callback,
reset, privacidade); rodada focada de exclusão: 15 aprovados. PostgreSQL 15
local descartável: cadeia de migrações até 0008, downgrade/upgrade e oito
callbacks concorrentes aprovados. SQLite legado passa pela adoção técnica.
UI sintética: recuperação, troca/perfil/fila, desktop sem JS e solicitação/
cancelamento aprovados. Resultados finais de regressão registrados abaixo.
Não há xfail novo da BL-0008; os dois FL-08 permanecem fora do escopo.

### Pendências externas da etapa 4

Homologar com Tupã 1.2.0 publicado e URL do produto correta, com dados de teste
explicitamente destinados à exclusão. Validar reset, solicitação/cancelamento,
JWT real da saga, 409 antes/204 depois da transferência, dois dispositivos e
fila/cache. Aceite manual do usuário, integração e publicação Jaci 1.6.0 ainda
pendentes. Não habilitar deletion_callback_enabled no produto até esse aceite.
A autorização de código não autoriza excluir contas reais nem alterar Caddy,
Tupã ou arquivos de ambiente por iniciativa do agente.

### Resultados finais da automação local — 2026-11-26

Regressão: 402 aprovados, dois xfail FL-08, cobertura 67,70%, 42,44s.
UI de senha/jornada: quatro cenários aprovados, 5,77s, artifacts sintéticos em
reports/playwright/1be90dc55c3e45c38256c1ae71fa8416. PostgreSQL: oito callbacks
concorrentes, criação/downgrade/upgrade da migração aprovados. AST Python,
Jinja, sintaxe JavaScript e diff sem erros. Não foram criados testes apenas para
literais de implementação; o novo contrato financeiro compara snapshot inteiro.
Uma execução da suíte de compras foi iniciada equivocadamente com guard ativo:
quatro falhas por contratos legados de API/storage. Reexecutada em modos separados
(guard focal e suíte legada sem guard), sem mudar o comportamento esperado desses
contratos. Os resultados dessa correção de invocação constam no fechamento abaixo.

Fechamento: guard focal 2 aprovados (2,19s); compras legadas 10 aprovados,
6 skips de modos separados (12,47s), artifacts 582be95526674c4d999cf330fb776b10 e
d7956a3c9c914dcaad6fd1385aa477af. Somados aos quatro cenários novos/reset,
16 cenários UI aprovados. Ajustes posteriores à regressão se limitaram a
refresh de estado sob lock e prefixos de notificações, com focais reexecutados.
Etapas 1/2/3 entregues: 2/2, 1/1, 1/1; etapa 4: 0/1 para homologação real/aceite.

Não foram alterados .env.test/.env.production, serviços Oracle, banco do usuário,
Tupã ou configuração de produto. A migração deverá ser aplicada na inicialização
do ambiente selecionado pelo operador. Não houve integração à develop/main.


## Correção de regra aprovada pelo usuário — 2026-11-26

Subtarefa da própria BL-0008, na mesma branch/worktree, solicitada durante a
homologação. Substitui a proibição anterior de excluir qualquer proprietário:

1. Grupo em que apenas o solicitante participa é excluído junto com a conta.
   Antes de confirmar a solicitação, listar os grupos e exigir checkbox explícito.
2. Se a pessoa possui grupo com outros membros, bloquear a solicitação no servidor
   antes de qualquer criação no Tupã e desabilitar o botão; orientar transferência.
3. Revalidar no POST e no callback. Alteração dos grupos individuais após abrir o
   formulário exige revisar/aceitar novamente a lista (HMAC por usuário/IDs/nomes).
   Callback de grupo que passou a ter outros membros retorna 409 sem efeitos.
4. Exclusão do grupo é lógica, via groups.deleted_at (migração 20261126_0009),
   removendo membership e acesso e recusando novos convites/vínculos. Nenhum
   cascade apaga compras, snapshots ou valores. Grupos compartilhados permanecem.
5. Locks do grupo serializam novas memberships com callback. A operação completa
   continua atômica: um grupo compartilhado bloqueador impede qualquer exclusão
   parcial dos grupos individuais. Transferência é sempre explícita.

Não há nova demanda ou gate. A regra anterior registrada nas evidências históricas
fica superada por esta decisão. Não executamos migração ou retry no ambiente do
usuário; atualizar a imagem e aplicar a nova migração antes de repetir a saga.

Validação da correção: 406 testes Python aprovados, dois xfail FL-08, cobertura
67,94% (42,38s). Cinco cenários Chromium aprovados (6,11s), incluindo aceite
explícito do grupo individual, bloqueio compartilhado antes da solicitação e
regressão de senha. PostgreSQL descartável: migração 0009, downgrade/upgrade e
oito callbacks concorrentes excluindo grupo individual aprovados. Nenhuma
migração foi executada no banco do usuário. Artifacts UI:
reports/playwright/a66644b9fdad4a81afcde128f82e457e.

### Página de conta excluída no padrão visual — 2026-11-26

Correção solicitada pelo usuário durante a homologação, na própria BL-0008.
Substituído HTML literal do middleware por pages/account_deleted.html, herdando
base.html, CSS/Bootstrap, logo, card responsivo e retorno ao login com pergunta
em texto menor/link verde. Navbar e painel offline omitidos como nas telas de
acesso. Um bloco de metadados anterior aos scripts mantém a limpeza da partição
confirmada, sem alterar o status 401, no-store ou os contratos JSON.

Validação focal: 33 testes de conta/privacidade/acesso/sessão aprovados (2,32s),
cinco cenários de navegador aprovados (6,14s), templates/diff válidos e grafo
atualizado por AST. Sem nova migração, alteração de ambiente ou deploy.
Estado continua em_validacao; homologação real/aceite e publicação pendentes.


## Homologação aprovada e integração à release — 2026-11-26

Usuário confirmou homologação completa com Tupã e autorizou integrar à release.
Criada release/v1.6.0 da develop 42c95c0 e integrado o candidato 2e18c6c,
incluindo correção de grupos e página de confirmação. Mesma worktree, checkout
na release. Cinco fatias entregues e homologadas; estado em_validacao até
publicação informada. Sem merge à develop/main, push, tag ou deploy automático.
Metadados 1.6.0 e descrição pública preparados; ambientes reais preservados.

Integração autorizada: cbc12f4 na release/v1.6.0. Notas públicas e roteiro em
docs/releases/1.6.0.md e 1.6.0-publicacao.md. Metadados 1.6.0/override,
sintaxe publish.sh e diff conferidos. Preparação fica no commit deste registro.
