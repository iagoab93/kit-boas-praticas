---
name: pedido
description: Transforma um pedido solto do usuário num pedido de tarefa completo para o Claude (objetivo, limite, pronto quando, prova, como executar), usando as regras do projeto atual. Use quando o usuário digitar /pedido, ou pedir "monta o prompt", "gera o pedido", "transforma isso num prompt", "como eu peço isso pro Claude". Não usar para perguntas gerais sobre o que é prompt ou skill.
disallowed-tools: Edit Write NotebookEdit
---

# /pedido — gerador de pedidos

Só monta o pedido: não editar nada neste turno (Edit/Write bloqueados); executar só depois do "sim".
Entrada: o pedido do usuário como ele escreveu. Saída: um pedido pronto para executar aqui, abrir numa sessão
nova ou copiar. Resposta curta, no formato de resposta que o usuário definiu no CLAUDE.md (se houver); o pedido
em si dentro de um bloco de código, para copiar.
Regras gerais, se precisar de detalhe: skill `boas-praticas`, seção 2.

## Passo 1 — Ler o projeto (pouco e direcionado)
- Ler, se existirem (sem diferenciar maiúsculas): `CLAUDE.md`; o arquivo de boas práticas que ele aponta;
  `decisoes.md`/`DECISIONS.md`; o estado da área (`estado/<area>.md`, `HANDOFF*.md`, `ESTADO.md`).
- Dizer qual ÁREA da tarefa foi identificada (pelo mapa de módulos do CLAUDE.md, se houver).
- Achar o arquivo/tela de entrada com grep pontual pelo termo da tarefa. Teto: ~6 leituras/buscas; não varrer
  o código nem abrir arquivo grande inteiro.
- REGRA x EXEMPLO: travas, "não mexer" e comandos obrigatórios do projeto entram no pedido. Exemplos
  ilustrativos da documentação só servem se o objetivo for o mesmo.
- Pedido que reabre algo de `decisoes.md`: avisar e perguntar se quer reabrir. Decisão só tangencial: ignorar.
- Faltou `decisoes.md` ou arquivo de estado: seguir, avisar em 1 linha no fim e sugerir `/auditar-docs`.

## Passo 2 — Trava do "pronto quando" (obrigatória)
Critério verificável: comando que passa, número que bate, tela conferida, amostra checada na fonte.
NÃO aceitar: "melhorar", "ficar bom", "funcionar", "ajeitar", "arrumar", "ficar bonito".
PERGUNTAR ANTES de gerar o pedido quando:
- o usuário não disse o que é pronto E o projeto não tem verificação que cubra exatamente esta tarefa
  (checagem genérica — tsc, lint, hook Stop, "testes passam" — NÃO conta); ou
- o verbo é vago ("melhorar", "arrumar", "ver") e há mais de um problema possível; ou
- a tarefa é arriscada (produção, banco, ERP, apagar, dinheiro) e o limite não está claro.
Como perguntar: no máximo 2 perguntas, cada uma com 2–3 opções concretas tiradas do projeto. Parar ali.
Se faltar tanto que 2 perguntas não bastam: oferecer como opção "pedido de entrevista" — o Claude entrevista o
usuário e escreve `SPEC.md`; a execução vem depois, em sessão nova, a partir dele.
Critério dado pelo usuário: manter como escrito. Pode acrescentar checagens OBRIGATÓRIAS do projeto marcadas
"(regra do projeto)". Extras opcionais ficam como sugestão fora do bloco.

## Passo 3 — Montar o pedido (dentro de bloco de código)
```
**Objetivo:** <resultado, não o passo a passo>
**Contexto:** <arquivo/tela de entrada com caminho · sintoma ou exemplo concreto · preferência de caminho> · ler antes: <estado/regra da área>
**Escopo:** <só se importar: mínimo | completo, incluindo ...>
**Não mexer:** <regras do projeto + limites que o usuário deu>
**Pronto quando:** <critério verificável>
**Prova no fim:** <comando executado + saída real / antes x depois / print / amostra conferida>
**Como executar:** <plano antes? etapas com parada? esforço? revisão? subagente?>
```
- Contexto só com o que o Claude não acha sozinho no código: arquivo de entrada, sintoma, exemplo, preferência
  entre dois caminhos, armadilha do projeto. Não descrever pastas, stack nem o que o código já mostra.
- Objetivo e critério, não roteiro. NÃO incluir persona, "pense passo a passo" nem o formato de resposta.
- Como executar — incluir só o que se aplica:
  - Plano antes: obrigatório se mexe em banco/schema, financeiro/fiscal/ERP ou é irreversível; se depender do
    tamanho, "se passar de 3 arquivos, plano antes".
  - Esforço: "`/effort high` antes" para bug em código desconhecido, teste instável ou mudança de schema.
  - Revisão: tarefa importante → "revisão por subagente que não escreveu o código, contra o Pronto quando,
    só o que afeta correção, ignorar estilo".
  - Subagente Sonnet/Haiku: só quando houver parte mecânica (ler logs, contar, buscar).
- Limite que não pode falhar nunca (ex.: nunca tocar em X): manter no pedido e sugerir, fora do bloco, virar
  deny/hook (`/auditar-docs` item 10).
- Indicar skill existente quando a tarefa bater com uma. Havendo duas parecidas: seguir as regras de desempate
  de `~/.claude/CLAUDE.md` (se existirem) e citar só a escolhida.

## Passo 4 — Fechar
Uma linha com onde rodar ("aqui" se pequeno e do mesmo assunto; "sessão nova" se outra área, sessão longa ou
depois de entrevista/SPEC), e terminar com UMA pergunta: **"Executo aqui ou abro uma sessão nova?"** Onde não houver como abrir sessão
daqui (ex.: terminal), perguntar: **"Executo aqui ou você copia para uma sessão nova?"**
