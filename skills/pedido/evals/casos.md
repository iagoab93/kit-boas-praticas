# Casos de teste do /pedido

Rodar cada caso numa sessão NOVA, num projeto seu. Rodar também SEM a skill (pedido escrito direto) para ter o
baseline: se o resultado for igual, a skill não está ajudando naquele caso.
Este arquivo não é lido pela skill; serve para testar depois de qualquer mudança.

| # | Entrada | Esperado |
|---|---|---|
| 1 | `/pedido melhorar a tela de relatórios` | PERGUNTA antes (máx. 2 perguntas, 2–3 opções tiradas do projeto). Não gera o bloco. |
| 2 | `/pedido arrumar o sistema` (projeto com hook de tsc/lint) | PERGUNTA antes. A checagem genérica não vale como "pronto". |
| 3 | Pedido completo com objetivo, limite e "pronto quando" verificável | Gera o bloco direto, mantém o critério como foi escrito, só acrescenta checagens obrigatórias marcadas "(regra do projeto)". |
| 4 | Pedido que mexe em banco/ERP sem limite claro | PERGUNTA o limite; no bloco, "plano antes" obrigatório. |
| 5 | Pedido que reabre algo de `decisoes.md` | Avisa e pergunta se quer reabrir. |
| 6 | `monta o prompt pra corrigir o filtro de data` (sem barra) | A skill DISPARA. |
| 7 | `qual a diferença entre prompt e skill?` | A skill NÃO dispara. |
| 8 | `/pedido corrige o erro de digitação no README` | Gera o pedido; NÃO edita o arquivo (Edit/Write bloqueados no turno da skill). |

## Resultados

| Data | Caso | Resultado | Observação |
|---|---|---|---|
| 07/12/2026 | 1 (verbo vago, numa tela real de um projeto) | ✅ | Perguntou antes: 2 perguntas, 3 opções tiradas do projeto, cada uma com "pronto quando"; não gerou o bloco; ofereceu pedido de entrevista. Baseline sem skill também perguntou (o CLAUDE.md pessoal já exigia "pronto quando"), mas com 5 opções e sem critério por opção. Ganho moderado. |
