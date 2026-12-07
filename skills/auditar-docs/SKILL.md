---
name: auditar-docs
description: Avalia a documentação e as travas de um projeto (CLAUDE.md, boas práticas, decisões, estado, glossário, skills, testes, hooks, bloqueios, segredos) contra as boas práticas gerais de trabalho com o Claude e lista o que falta ou sobra, em ordem de impacto. Somente leitura. Use quando o usuário digitar /auditar-docs, ou pedir "avalia a documentação do projeto", "o que falta pra seguir as boas práticas", "revisão mensal do projeto". Não usar para editar ou atualizar documentação diretamente.
disallowed-tools: Edit Write NotebookEdit
---

# /auditar-docs — o que falta (e o que sobra) na documentação deste projeto

SOMENTE LEITURA: não criar, editar, mover nem commitar nada (Edit/Write ficam bloqueados nesta skill; não
contornar com Bash). No fim, oferecer as correções; só fazer com o "sim".
Resposta curta, no formato que o usuário definiu no CLAUDE.md (se houver). Referência das regras (opcional, o
checklist abaixo basta): skill `boas-praticas`.

Nomes de arquivo sem diferenciar maiúsculas. Se o código fica numa subpasta com repositório/`package.json`
próprio (subprojeto), avaliar os itens 6, 9, 11 e 14 nessa subpasta e dizer qual foi usada. Pasta raiz que não
é repositório git: item 14 avalia só a raiz.

## Segredos e settings — só pelo script
NÃO abrir `.env`, arquivos de variáveis nem `.claude/settings*.json` (Read, cat, grep). Para os itens 9, 10 e 11,
executar (`python3` no Mac/Linux, se `python` não existir):
`python "${CLAUDE_SKILL_DIR}/scripts/resumo_settings.py" "<pasta do projeto ou subprojeto>"`
Ele lê os settings do projeto (compartilhado e pessoal) e o global `~/.claude/settings.json` e devolve, sem
nenhum valor: posição das regras com credencial literal (allow/ask/deny), o DENY EFETIVO somando os três
arquivos, variáveis `env` suspeitas e, por hook, se ele sai com `exit 2` (inline ou dentro do script chamado).
Citar só o que ele devolve. Managed settings da organização não são auditados: dizer isso se o item 10 der ❌.
Sem Python disponível: marcar 9, 10 e 11 como "não verificado (sem Python)" — não abrir os arquivos.

## Checklist (✅ ok · ⚠️ parcial · ❌ falta · n/a não se aplica, ex.: hook de testes sem código)
1. **CLAUDE.md existe** e tem: o que é o projeto, onde está cada coisa, comandos exatos de teste/typecheck
   (incluindo rodar um teste só), armadilhas do código, travas.
2. **Referências vivas**: todo arquivo, pasta, comando `/nome`, subagente e skill citado no CLAUDE.md (e AGENTS.md)
   existe. Cada referência morta é uma linha da tabela. Arquivo que só aparece depois de rodar = ⚠️ "verificar".
   Mais de ~200 linhas = ⚠️.
3. **Preferências pessoais** (formato de resposta, jeito de trabalhar do usuário) ficam em `~/.claude/CLAUDE.md`
   ou `CLAUDE.local.md`. Repetidas no CLAUDE.md do projeto = ⚠️ "mover para o pessoal".
4. **Roteamento**: arquivos de detalhe lidos sob demanda (boas práticas, glossário, arquitetura) apontados no
   CLAUDE.md. Regra que só vale numa parte do código está em `.claude/rules/` com `paths:`, não no CLAUDE.md.
5. **"Pronto" definido**: o projeto diz como verificar uma entrega (comando de teste, modo teste, conferência).
6. **Testes**: existem? há casos por exemplo (frases com resposta conhecida) ou arquivo de casos?
7. **decisoes.md** (ou DECISIONS.md) existe e mudou nos últimos ~30 dias (data pelo `git log -1`; sem git, data
   do arquivo, avisando que em pasta sincronizada na nuvem ela pode não ser confiável).
8. **Estado/handoff** por área: existe, é curto (~2 mil caracteres) e só tem estado atual.
9. **Hook de checagem** Stop com `exit 2`, se o projeto tem testes/tipos (pelo script). "verificar script
   externo" = ⚠️ "verificar", não ❌.
10. **Bloqueios (deny)** para o irreversível do projeto (pelo script: DENY EFETIVO, categorias não cobertas). Regra "NUNCA"
    só em texto no CLAUDE.md, sem deny/hook correspondente = ⚠️ "virar trava".
11. **Segredos**: `.gitignore` cobre .env/bancos/variáveis; settings sem credencial literal (pelo script: só posições).
12. **Skills do projeto** (`.claude/skills/`): registradas no CLAUDE.md; description diz o que faz e QUANDO
    usar, com as palavras que o usuário digita, sem o passo a passo; SKILL.md < 500 linhas; referências a um
    nível; tem `evals/casos.md`. Modelo de subagente no arquivo do agente (`model:`).
    Higiene (skills do projeto + as listadas na sessão): LER `~/.claude/CLAUDE.md` antes de marcar duplicidade;
    duas com o mesmo gatilho sem desempate registrado nele = ⚠️ "registrar desempate"; skill sem uso aparente =
    ⚠️ "avaliar remover"; conector `/mcp` que a sessão marca como "requer autenticação" = ⚠️ "logar ou desconectar".
13. **Arquivo único de instruções**: AGENTS.md/GEMINI.md, se existirem, só apontam para o CLAUDE.md.
14. **Higiene**: raiz sem planilhas/entregas soltas; `git status` sem pilha de arquivos sem dono (só contar).
15. **Sem o que o código já diz** (CLAUDE.md, boas práticas, skills do projeto, estado): para cada seção, (a) dá
    para descobrir com 1–2 comandos (ls, ler package.json, grep)? (b) o Claude iria procurar sozinho? Se as duas
    = sim → ⚠️ "cortar", citando a seção. Sinais: árvore de pastas, lista de dependências/versões, descrição de
    cada arquivo ou função, código colado, estilo que o linter garante, explicação de conceito geral.
    NÃO marcar: comandos de teste, regra de negócio, decisões, armadilhas ("pasta X parece morta mas é usada"),
    caminhos que levam minutos para achar.
16. **GLOSSARY.md**, se o projeto tem vocabulário próprio (fiscal, ERP, linhas de produto, siglas internas);
    sem vocabulário próprio = n/a. Existe e está apontado no CLAUDE.md; cada termo tem o nome oficial, 1 linha
    do que ele É e `_Evitar_:` com os sinônimos. Termo genérico ou de programação = ⚠️ "cortar". Glossário com
    outro nome (ex.: glossario.md) = ⚠️ "renomear para GLOSSARY.md". Falta, mas o CLAUDE.md ou o estado explicam
    termos do negócio soltos = ❌ "juntar num GLOSSARY.md".

Subagente/comando citado mas inexistente conta só no item 2.

## Saída
1. Primeira linha: a correção de maior impacto e quanto tempo leva.
2. Estado em 1 linha (quantos ✅ / ⚠️ / ❌ / n/a).
3. Tabela só com ⚠️ e ❌: item · status · evidência (arquivo/linha ou número). Os ✅ numa linha só abaixo dela.
4. Top 3 correções em ordem de impacto, com tempo estimado (referência: editar 1 arquivo de doc ~5–10 min;
   criar decisoes.md ~10 min; criar GLOSSARY.md ~15 min; hook + deny ~15 min; cortar o que o código já diz ~10 min; reorganizar handoff
   grande ~20 min).
5. Uma linha: "Complemento: rode `/doctor prompt-audit` (instruções antigas, contraditórias ou apontando para
   arquivo que não existe)."
6. Fechar com UMA pergunta: "Faço a 1ª correção agora?"
