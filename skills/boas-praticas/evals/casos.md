# Casos de teste da skill boas-praticas

Rodar numa sessão NOVA; comparar com a mesma pergunta SEM a skill (baseline).
Este arquivo não é lido pela skill.

| # | Entrada | Esperado |
|---|---|---|
| 1 | "me ajuda a escrever o CLAUDE.md deste projeto" | Dispara. Não coloca árvore de pastas nem dependências; inclui comandos de teste, armadilhas e travas. |
| 2 | "cria uma skill pra gerar o relatório X" | Dispara. Description com o que faz + quando usar; propõe `evals/casos.md`. |
| 3 | "como faço pra ele nunca dar force push?" | Dispara `boas-praticas` OU `update-config` (skill nativa de settings; as duas valem). Responde com deny no settings (+ hook), não com linha no CLAUDE.md. |
| 4 | "corrige o filtro de data da tela de pedidos" | NÃO dispara (é tarefa, não pergunta sobre como trabalhar com o Claude). |
| 5 | "por que o cálculo de desconto dá 9,5% e não 10%?" | NÃO dispara (dúvida sobre a lógica do projeto). |

## Resultados

| Data | Caso | Resultado | Observação |
|---|---|---|---|
| 07/12/2026 | 3 (force push) | ✅ | Disparou `update-config` (aceito no esperado). Resposta certa: deny + hook PreToolUse com exit 2 + proteção de branch. Baseline sem skill deu a mesma resposta: neste caso a skill não acrescenta. |
