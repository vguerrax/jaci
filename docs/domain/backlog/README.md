# Backlog de produção

Este diretório é a fonte de verdade para novas demandas de produção do Jaci.
Ele acompanha bugs, ajustes e melhorias desde a entrada até a publicação, sem
substituir o refinamento técnico obrigatório em `docs/domain/tasks/`.

Para automações Codex, usar a skill global `vgx-doc-management`; este documento,
os templates e o índice abaixo definem o perfil local autoritativo do Jaci.

O [backlog legado](../decisions/backlog.md) registra entregas anteriores à
adoção deste processo. Seus identificadores não participam da numeração
`BL-NNNN` e nunca devem ser reutilizados no backlog atual.

## Planejamento por versão

A [visão de releases](releases.md) associa os itens ativos a versões-alvo, sem
substituir seus estados. Versão-alvo não é versão publicada nem aprovação.
Dependências ficam na triagem; tarefas, progresso e comandos/evidências no refinamento.

## Entrada rápida

1. Localize o maior identificador `BL-NNNN` em
   `docs/domain/backlog/items/`.
2. Some um ao número, independentemente de tipo, prioridade ou estado. Se não
   houver item, comece em `BL-0001`.
3. Gere um slug curto, estável, em minúsculas, sem acentos e separado por
   hífens.
4. Copie o [template de entrada](TEMPLATE.md) para
   `docs/domain/backlog/items/BL-NNNN-slug.md`.
5. Preencha a entrada, adicione o item à visão ativa e registre mudanças
   relevantes no histórico cronológico.

O identificador nunca é reutilizado, inclusive para demandas duplicadas,
rejeitadas ou não reproduzidas. Renomear o slug não altera o identificador.
Antes de reservar um número, considere arquivos ainda não integrados por outras
pessoas para evitar colisões.

## Classificações

### Tipo

| Valor | Uso |
| --- | --- |
| `bug` | Comportamento existente difere do esperado ou causa falha em produção. |
| `ajuste` | Mudança limitada em comportamento, regra, conteúdo ou operação existente. |
| `melhoria` | Evolução de produto, experiência, arquitetura ou processo. |

### Severidade de produção

Severidade mede o impacto do defeito observado; prioridade define a ordem de
implementação. Os campos permanecem separados.

| Valor | Definição |
| --- | --- |
| `S0` | Incidente crítico, vulnerabilidade, exposição entre grupos, perda ou corrupção de dados ou indisponibilidade. |
| `S1` | Fluxo crítico bloqueado sem alternativa aceitável. |
| `S2` | Degradação relevante com alternativa disponível. |
| `S3` | Impacto pequeno, localizado ou visual. |
| `N/A` | Demanda que não representa defeito de produção. |
| `a_triar` | Valor transitório permitido antes da classificação na triagem. |

Uma demanda `S0` deve ser escalada imediatamente pelo canal de incidente. O
registro no backlog não substitui contenção, comunicação ou recuperação.

### Prioridade de implementação

| Valor | Definição |
| --- | --- |
| `P0` | Ação imediata. |
| `P1` | Próxima janela de trabalho. |
| `P2` | Trabalho planejável. |
| `P3` | Trabalho oportunístico. |
| `a_definir` | Valor inicial antes da triagem. |

Prioridade deve considerar severidade, frequência, alcance, valor, risco,
dependências, custo e capacidade.

## Ciclo de vida

O fluxo principal é:

```text
recebido -> em_triagem -> pronto_para_refinamento -> em_refinamento
         -> pronto_para_implementacao -> em_implementacao -> em_validacao
         -> concluido
```

Durante a triagem, um item pode ir para `aguardando_informacao` e retornar a
`em_triagem` quando a informação chegar.

| Estado | Critério de entrada e saída |
| --- | --- |
| `recebido` | Registro mínimo criado; deve seguir para triagem. |
| `em_triagem` | Evidências, impacto, classificação, riscos e duplicidades estão sendo avaliados. |
| `aguardando_informacao` | Falta informação objetiva para concluir a triagem. |
| `pronto_para_refinamento` | Triagem suficiente e demanda apta a ganhar especificação técnica. |
| `em_refinamento` | Documento em `docs/domain/tasks/` está sendo criado ou revisado. |
| `pronto_para_implementacao` | Objetivo, escopo, fatias, cenários TDD e validações foram refinados. |
| `em_implementacao` | Uma ou mais fatias aprovadas estão em desenvolvimento. |
| `em_validacao` | Implementação encerrada no escopo e submetida às validações previstas. |
| `concluido` | Validações obrigatórias passaram e a publicação foi registrada. |
| `duplicado` | Demanda coberta por outro item, que deve ser referenciado. |
| `rejeitado` | Demanda recusada ou abortada pelo usuário, inclusive após implementação não publicada, com justificativa e histórico preservados. |
| `nao_reproduzido` | Tentativas registradas não confirmaram o comportamento. |

`concluido`, `duplicado`, `rejeitado` e `nao_reproduzido` são terminais.
Impedimentos não são estados: devem registrar impacto, responsável ou
dependência e próximo acompanhamento.

## Triagem e refinamento

A triagem confirma a demanda, classifica severidade e prioridade, identifica
domínio e regras afetadas, avalia riscos de segurança, LGPD, isolamento por
grupo, offline/sincronização, histórico financeiro, recorrência e separação
entre template e execução, procura duplicidades e define responsável e próximo
passo.

Ao entrar em `pronto_para_refinamento`, crie o documento técnico a partir do
[template de refinamento](../tasks/TEMPLATE.md) e adicione links recíprocos. O
item `BL` permanece como resumo operacional; objetivo técnico, escopo, fatias,
arquivos, cenários TDD e validações pertencem ao refinamento.

O estado `pronto_para_implementacao` é um gate: testes executáveis e código só
começam depois da aprovação explícita do refinamento.

## Git Flow

Antes de alterar arquivos versionados de uma demanda:

1. Confirme `git status --short` e `git branch --show-current`.
2. Parta de `develop` e crie `feature/BL-NNNN-slug`.
3. Não misture demandas distintas na mesma branch.
4. Registre a branch no refinamento.
5. Não faça merge, finalize ou remova a branch sem solicitação explícita.

## Evidências e dados sensíveis

Sanitize textos, imagens, logs e anexos. Nunca registre credenciais, tokens,
cookies, chaves, dados pessoais, dados financeiros identificáveis ou
informações de outro grupo. Material sensível deve permanecer em armazenamento
restrito e ser citado apenas por identificador seguro.

## Manutenção das visões

Os arquivos permanecem em `docs/domain/backlog/items/` durante todo o ciclo.
Arquivar significa mover a linha do índice ativo para o arquivado; o arquivo
não muda de caminho nem é apagado.

### Itens ativos

| ID | Título | Tipo | Severidade | Prioridade | Estado | Responsável | Atualizado em |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [BL-0002](items/BL-0002-unidades-medida.md) | Adicionar unidades de medida | `melhoria` | `N/A` | `P1` | `pronto_para_refinamento` | Engenharia Jaci | `2026-11-10` |
| [BL-0003](items/BL-0003-historico-precos.md) | Disponibilizar histórico de preços por grupo e item | `melhoria` | `N/A` | `P1` | `pronto_para_refinamento` | Engenharia Jaci | `2026-11-10` |
| [BL-0004](items/BL-0004-analise-gastos-dashboard-financeiro.md) | Disponibilizar análise de gastos e dashboard financeiro | `melhoria` | `N/A` | `P2` | `pronto_para_refinamento` | Engenharia Jaci | `2026-11-10` |
| [BL-0005](items/BL-0005-inteligencia-compras.md) | Evoluir inteligência de compras | `melhoria` | `N/A` | `P2` | `pronto_para_refinamento` | Engenharia Jaci | `2026-11-10` |
| [BL-0006](items/BL-0006-integracoes-externas.md) | Exportar compras para calendário e compartilhar listas, compras e convites | `melhoria` | `N/A` | `P3` | `pronto_para_refinamento` | Engenharia Jaci | `2026-11-10` |
| [BL-0008](items/BL-0008-autoexclusao-anonimizacao-conta.md) | Homologar reset e implementar callback de exclusão via Tupã | `melhoria` | `N/A` | `P1` | `pronto_para_implementacao` | Engenharia Jaci | `2026-11-24` |
| [BL-0021](items/BL-0021-api-integracoes-execucoes.md) | Expor API externa para criar e editar execuções | `melhoria` | `N/A` | `P2` | `pronto_para_implementacao` | Engenharia Jaci | `2026-11-10` |
| [BL-0022](items/BL-0022-unificar-lista-categorias.md) | Unificar a gestão de categorias em uma única lista | `melhoria` | `N/A` | `P2` | `pronto_para_refinamento` | Engenharia Jaci | `2026-11-10` |
| [BL-0023](items/BL-0023-priorizar-compras-status-data.md) | Priorizar compras abertas por status e data | `melhoria` | `N/A` | `P1` | `pronto_para_refinamento` | Engenharia Jaci | `2026-11-10` |
| [BL-0024](items/BL-0024-autocomplete-itens-historico.md) | Autocompletar nomes de itens pelo histórico do grupo | `melhoria` | `N/A` | `P2` | `pronto_para_refinamento` | Engenharia Jaci | `2026-11-10` |

### Itens arquivados

| ID | Título | Tipo | Severidade | Prioridade | Estado terminal | Encerrado em |
| --- | --- | --- | --- | --- | --- | --- |
| [BL-0010](items/BL-0010-reset-senha-login-area-logada.md) | Disponibilizar reset de senha via login e área logada | `melhoria` | `N/A` | `P1` | `concluido` | `2026-11-11` |
| [BL-0019](items/BL-0019-sessao-autenticada-oito-horas-inatividade.md) | Manter sessão autenticada por oito horas de inatividade | `melhoria` | `N/A` | `P1` | `concluido` | `2026-11-11` |
| [BL-0007](items/BL-0007-replicacao-externa-backups.md) | Replicar backups em armazenamento externo | `melhoria` | `N/A` | `P1` | `rejeitado` | `2026-11-10` |
| [BL-0009](items/BL-0009-criptografia-repouso.md) | Implementar criptografia de dados em repouso | `melhoria` | `N/A` | `P1` | `rejeitado` | `2026-11-10` |
| [BL-0001](items/BL-0001-operacao-offline-cobertura-rastreabilidade.md) | Completar cobertura e rastreabilidade da operação offline | `melhoria` | `N/A` | `P1` | `concluido` | `2026-10-29` |
| [BL-0011](items/BL-0011-ampliar-cobertura-testes-ui.md) | Ampliar cobertura automatizada e testes de UI | `melhoria` | `N/A` | `P1` | `concluido` | `2026-10-29` |
| [BL-0026](items/BL-0026-ferramentas-ambiente-testes.md) | Ferramentas, ambiente de testes e rastreabilidade das releases | `melhoria` | `N/A` | `P1` | `concluido` | `2026-10-29` |
| [BL-0027](items/BL-0027-incorporar-item-sem-categoria.md) | Incorporar item sem categoria ao finalizar compra | `bug` | `S2` | `P1` | `concluido` | `2026-10-29` |
| [BL-0028](items/BL-0028-auth-mock-bypass-local.md) | Usar AUTH_MOCK como bypass do Tupã para usuários locais | `ajuste` | `N/A` | `P1` | `concluido` | `2026-10-29` |
| [BL-0012](items/BL-0012-vgx-doc-management.md) | Gestão documental compartilhada dos projetos VGX | `ajuste` | `N/A` | `P2` | `concluido` | `2026-08-01` |
| [BL-0013](items/BL-0013-filtrar-itens-lista-compra.md) | Buscar itens e padronizar categorias nas telas de Lista e Compra | `melhoria` | `N/A` | `P2` | `concluido` | `2026-08-05` |
| [BL-0014](items/BL-0014-fixar-orcamento-compra.md) | Fixar resumo de orçamento durante a compra | `melhoria` | `N/A` | `P2` | `concluido` | `2026-08-05` |
| [BL-0015](items/BL-0015-adicionar-item-comprado.md) | Adicionar item como comprado durante execução | `melhoria` | `N/A` | `P2` | `concluido` | `2026-08-05` |
| [BL-0016](items/BL-0016-botao-flutuante-adicionar-itens.md) | Disponibilizar botão flutuante para adicionar itens | `melhoria` | `N/A` | `P2` | `concluido` | `2026-08-05` |
| [BL-0017](items/BL-0017-nome-execucao-avulsa.md) | Permitir informar um nome para execução avulsa | `ajuste` | `N/A` | `P2` | `concluido` | `2026-08-05` |
| [BL-0018](items/BL-0018-corrigir-backdrop-modal-completar-item.md) | Corrigir backdrop sobre o modal de completar item | `bug` | `S1` | `P0` | `concluido` | `2026-08-05` |
| [BL-0020](items/BL-0020-bloquear-renomeacao-item-vinculado.md) | Bloquear renomeação de item vinculado ao template | `ajuste` | `N/A` | `P1` | `concluido` | `2026-10-28` |
| [BL-0025](items/BL-0025-release-1-3-0.md) | Preparar e publicar versão 1.3.0 | `ajuste` | `N/A` | `P1` | `concluido` | `2026-10-28` |

## Checklist de passagem ponta a ponta

1. A entrada recebe identificador, arquivo, estado `recebido` e linha ativa.
2. A triagem completa classificação, riscos, duplicidades e próximo passo.
3. Em `pronto_para_refinamento`, a tarefa é criada e ligada nos dois sentidos.
4. Somente com cenários TDD e validações definidos o item chega a
   `pronto_para_implementacao`.
5. Commits, resultados focados e impedimentos são ligados antes da validação.
6. Depois das validações e da publicação, o item muda para `concluido` e sua
   linha vai para a visão arquivada.


## Decisão operacional de backups — 2026-11-10

BL-0007 e BL-0009 abortadas pelo usuário e arquivadas em rejeitado. Manter dump
PostgreSQL diário existente, com retenção de 30 dias por padrão e cópia externa
manual pelo usuário. Não integrar criptografia age, replicador SFTP ou seus testes.
Código e evidências das implementações ficam no histórico das branches, sem
reutilizar IDs. A elevação independente do piso de cobertura para 60% permanece.


## Refinamento de acesso e sessão — 1.5.0 / 2026-11-10

BL-0019 triada (N/A/P1) e ambas BL-0019/BL-0010 em pronto_para_implementacao,
aguardando aprovação explícita dos refinamentos versionados. A
[coordenação da release](../tasks/release-1.5.0-acesso-conta-sessao.md) descreve
seis fatias por task e a dependência externa D-01, ainda sem registro/ID no Tupã.
Cada HTTP autenticado renova a janela de oito horas, inclusive automáticos; ping
WS não conta. Troca/reset exige novo login em todos os dispositivos, sem perder
fila. Nenhum código, migration, teste executável ou ambiente alterado nesta etapa.


## Dependência externa publicada — 2026-11-11

O usuário confirmou a publicação do Tupã 1.1.0 e disponibilizou testes na
porta 8005. A D-01 está disponível para integrar a BL-0019. A publicação do
provedor e seu contrato estão registrados na coordenação da release 1.5.0.


BL-0019 em `em_validacao` após integração real, regressão com cobertura,
cenário Playwright e concorrência PostgreSQL. O aceite manual e a publicação
seguem registrados na demanda.


### Entrega para validação da BL-0010 — 2026-11-11

BL-0019 tem aceite manual aprovado. BL-0010 passa a em_validacao após autorização,
seis fatias implementadas, 382 testes aprovados/2 xfail FL-08, cobertura 67,07%,
três cenários UI de senha e regressão de sessão/compras. Evidências nos refinamentos.
Ambas aguardam publicação Jaci; integração depende da liberação do usuário.


### Aceite manual da BL-0010 — 2026-11-11

Usuário confirmou a validação como finalizada e aprovada, após o ajuste visual
080a571. BL-0010 e BL-0019 têm aceite manual aprovado e permanecem em_validacao
até publicação da 1.5.0. Integração e publicação aguardam liberação do usuário.


### Candidata 1.5.0 preparada — 2026-11-11

Código BL-0010/BL-0019 integrado à release e à develop pelo PR #48 (5e9d777),
com aceite manual aprovado. Notas e roteiro em docs/releases/; metadados 1.5.0
na release, regressão de 382 aprovados/2 xfail, cobertura 67,07%, UI e imagem
Docker candidatas validadas. Publicação, ativação guard/chave e integração dessa
preparação pendentes; ambas as demandas continuam em_validacao.


### Publicação 1.5.0 — 2026-11-11

Publicação confirmada pelo usuário; BL-0010 e BL-0019 concluídas e movidas à
visão arquivada, após aceite manual e validações aprovados. O roteiro distingue
a tag observada do commit implantado, não informado. Próxima versão planejada:
1.6.0, BL-0008, ainda pronto_para_refinamento; nenhum código novo iniciado.


### Refinamento da 1.6.0 — 2026-11-24

BL-0008 ampliada para homologar o reset publicado na 1.5.0 e implementar a
jornada/callback de exclusão do Tupã. Refinamento versionado em
`pronto_para_implementacao`, com cinco fatias e 18 contratos futuros. Único
owner exige transferência prévia; `409` não produz mutação parcial. Nenhum
teste executável, código, migration, template ou ativo foi iniciado; aguarda
aprovação explícita.
