# BL-0008 — Homologar reset e implementar callback de exclusão via Tupã

## Identificação e entrada

| Campo | Valor |
| --- | --- |
| ID | `BL-0008` |
| Título | Homologar reset e implementar callback de exclusão via Tupã |
| Versão-alvo | `1.6.0` |
| Tipo | `melhoria` |
| Estado | `em_validacao` |
| Severidade | `N/A` |
| Prioridade | `P1` |
| Data de entrada | `2026-07-24` |
| Origem | Limitação do MVP registrada nos Termos de Uso e na Política de Privacidade |
| Ambiente/versão | Estado de `develop` em `2026-07-24` |
| Responsável | Engenharia Jaci |
| Atualizado em | `2026-11-26` |

### Comportamento observado

O reset de senha foi publicado no Jaci 1.5.0, mas ainda precisa ser homologado
contra o contrato de `Product.base_url` do Tupã 1.2.0. O usuário não pode
solicitar e acompanhar a exclusão da própria conta pela aplicação, e o Jaci não
expõe o callback idempotente esperado pela saga do Tupã.

### Comportamento esperado

O reset existente deve continuar delegado ao Tupã, com token opaco e sem
vazamento. O usuário deve dispor de fluxo seguro para solicitar exclusão e
anonimização, e o Jaci deve expor `DELETE /internal/users/{user_id}` com JWT
RS256, respeitando vínculos em grupos compartilhados, preservação legítima do
histórico, propriedade e os prazos informados nos documentos legais.

### Impacto e abrangência

- Impacto: o exercício do direito depende de atendimento manual, com maior
  esforço e risco operacional.
- Abrangência: conta, identidade Tupã, dados pessoais, grupos compartilhados,
  histórico e auditoria.
- Frequência: sempre que um usuário solicita exclusão ou anonimização.

### Passos de reprodução

1. Acessar as opções de conta do usuário.
2. Procurar uma ação de exclusão ou solicitação de anonimização.
3. Observar que os Termos orientam contato externo com o suporte.

### Evidências sanitizadas

- [Termos de Uso](../../../../app/templates/pages/legal/terms.html).
- [Política de Privacidade](../../../../app/templates/pages/legal/privacy.html).

### Workaround

Enviar a solicitação por escrito ao canal de suporte informado nos documentos
legais e aguardar processamento manual.

## Triagem

| Campo | Valor |
| --- | --- |
| Confirmação | `confirmado` |
| Classificação | Melhoria de conformidade e integração para homologar o reset existente e integrar o Jaci ao fluxo central de solicitações LGPD/callback sem apagar dados compartilhados ou históricos legítimos |
| Domínio afetado | Reset de senha, conta e perfil local, identidade Tupã, grupos e propriedade, autoria de execuções, auditoria, sessões e estado offline |
| Regras de negócio afetadas | Limitar a solicitação ao produto Jaci; preservar grupos e registros históricos após anonimização, inclusive quando o solicitante for o único membro; transferir ou desvincular propriedade sem cruzar grupos; não restaurar identificadores por sincronização; preservar recorrência e snapshots independentes de templates e execuções |
| Risco de segurança | Alto — solicitação, cancelamento e callback são operações sensíveis; exigem autenticação forte, validação integral do JWT do Tupã, idempotência, menor privilégio e revogação de sessões sem expor identificadores ou permitir exclusão de outra conta |
| Risco de LGPD | Alto — o fluxo exerce direitos do titular e precisa distinguir anonimização, eliminação e retenção legítima, registrar prazos e evidências e manter os documentos legais coerentes com o tratamento efetivo |
| Risco de isolamento por grupo | Alto — a conta pode participar ou ser proprietária de vários grupos; anonimização, transferência de propriedade e remoção de vínculos devem atuar somente nos grupos autorizados, sem revelar ou alterar dados de terceiros |
| Risco offline/sincronização | Alto — caches, filas e conflitos pendentes não podem reintroduzir dados pessoais nem continuar mutações autenticadas após a exclusão; a jornada deve informar que a solicitação e o cancelamento dependem de confirmação remota |
| Risco ao histórico financeiro | Alto — valores, itens e execuções compartilhados devem permanecer íntegros e atribuídos a uma identidade anonimizada, sem exclusão em cascata ou perda da rastreabilidade legítima |
| Risco à recorrência | Médio — anonimização e mudança de propriedade não podem recalcular ciclos, duplicar próximas execuções nem deixar processamento futuro dependente de uma conta desativada |
| Risco à separação template/execução | Médio — a anonimização não pode propagar mudanças entre templates e execuções nem remover snapshots e vínculos históricos existentes |
| Dependências | Tupã 1.2.0; `Product.base_url` do Jaci; fluxo `POST/GET /requests`, cancelamento e carência; callback `DELETE /internal/users/{user_id}` autenticado por JWT; inventário local de identificadores/restrições; transferência prévia em grupo com outros membros; aviso/aceite e exclusão lógica dos grupos individuais |
| Duplicidades | Nenhuma identificada no Jaci; a saga e o contrato de exclusão já entregues pelo Tupã são dependências externas, não uma duplicidade desta adaptação local |
| Responsável pela próxima etapa | Engenharia Jaci |
| Próximo passo | Homologação aprovada; código integrado à release/v1.6.0, aguardando publicação e ativação coordenada em produção |

## Acompanhamento até produção

- Documento refinado: [Refinamento BL-0008](../../tasks/BL-0008-autoexclusao-anonimizacao-conta.md).
- Implementação (commits/PRs): ainda não iniciada.
- Validações: refinamento documental confrontado com o reset publicado na 1.5.0,
  os modelos/vínculos do Jaci e os contratos do Tupã; validações executáveis de
  implementação ainda não iniciadas.
- Publicação: ainda não publicada.
- Itens relacionados: contrato de exclusão de conta e saga do repositório Tupã.

### Impedimentos

- A ativação depende da publicação do Tupã 1.2.0 e da configuração da URL do
  produto. Isso não impede a implementação local depois da aprovação.

## Histórico

| Data/hora | Autor | Mudança | Motivo/evidência |
| --- | --- | --- | --- |
| `2026-07-24 00:48 -03` | Codex | Item criado em `recebido` | Migração da limitação de MVP documentada |
| `2026-08-05 22:24 -03` | Usuário/Codex | `recebido` -> `em_triagem` | Prioridade P1, escopo restrito ao Jaci e preservação anonimizada dos grupos confirmados; fluxo legal e integração existente com o Tupã confrontados |
| `2026-08-05 22:24 -03` | Codex | `em_triagem` -> `pronto_para_refinamento` | Classificação, riscos, dependências, duplicidades, responsável e próximo passo definidos |
| `2026-10-28 20:40 -03` | Codex | Versão-alvo 1.7.0 associada | Roadmap aprovado para formalização; estado e prioridade preservados, sem autorizar implementação |
| `2026-11-10` | Usuário/Codex | Versão-alvo 1.7.0 → 1.6.0 | Roadmap refeito após aborto da BL-0007/BL-0009; escopo remanescente antecipado em uma versão, estados e gates preservados |
| `2026-11-24` | Usuário/Codex | Escopo ampliado para homologação do reset e callback; `pronto_para_refinamento` → `em_refinamento` | Dependências externas do Tupã 1.2.0 e solicitação de uma task combinada por consumidor |
| `2026-11-24` | Codex | `em_refinamento` → `pronto_para_implementacao` | Jornada, ownership, contratos de reset/callback, fatias, TDD futuro e validações definidos; nenhum artefato executável criado |


## Implementação autorizada — 2026-11-26

Usuário aprovou o refinamento 42c95c0 e solicitou implementação. Branch pai
feature/BL-0008-autoexclusao-anonimizacao-conta, mesma worktree, base develop
42c95c0. Não integrar ou ativar callback em ambiente real sem liberação.


## Implementação local entregue — 2026-11-26

Etapas 1–3 implementadas (4/5 fatias); etapa 4 com automação local preparada,
aguarda serviço real, aceite e publicação. Núcleo em c2f0faa; complementos e
resultados finais no refinamento e commit desta entrega. Estado em_validacao.
Sem integração automática, mudança de ambiente real ou ativação do callback.


### Correção durante homologação — 2026-11-26

Usuário rejeitou o bloqueio de exclusão para grupo individual. Nova regra:
excluir logicamente esse grupo com a conta, após aviso e aceite no formulário.
Proprietário de grupo com outros membros deve transferir antes de solicitar;
backend bloqueia o POST e reavalia no callback. Histórico financeiro preservado.
Correção na própria BL-0008, mesma branch, sem ativação ou migração remota.


### Homologação com Tupã aprovada — 2026-11-26

Usuário confirmou homologação completa e prontidão para publicação. Cinco
fatias aprovadas; código 2e18c6c integrado à release/v1.6.0 na mesma worktree.
Descrição da release em docs/releases/1.6.0.md. Estado em_validacao preservado
até confirmação da publicação. Nenhuma mudança em ambiente real neste registro.
