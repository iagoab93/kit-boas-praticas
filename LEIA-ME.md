# Kit de boas práticas para o Claude Code

Três skills que funcionam juntas:

| Skill | Para que serve | Como usar |
|---|---|---|
| `boas-praticas` | Referência: como pedir tarefas, o que vai no CLAUDE.md, travas, testes, como escrever skills | O Claude consulta sozinho quando o assunto é organizar o trabalho com ele; ou digite `/boas-praticas` |
| `pedido` | Transforma um pedido solto num pedido completo (objetivo, limite, pronto quando, prova) | `/pedido <sua tarefa do seu jeito>` |
| `auditar-docs` | Avalia a documentação e as travas de um projeto e lista o que falta, sem alterar nada | Numa sessão aberta na pasta do projeto: `/auditar-docs` (1x por mês) |

Feito para o **Claude Code** (app desktop, aba Code, ou terminal). Outras ferramentas (Gemini CLI, Codex,
Cursor) leem o formato SKILL.md, mas os caminhos e campos usados aqui (`.claude/settings.json`, hooks,
`disallowed-tools`) são do Claude Code; nelas, só o conteúdo das regras vale. Para Gemini, o kit só confere
se o `GEMINI.md` aponta para o `CLAUDE.md`.

Na skill `boas-praticas`:
- **Vale em qualquer agente** (Gemini, Codex, Cursor): seções 2 (como pedir), 3 (sessões), 5 (testes por
  exemplo), 9 (como escrever instruções), 11 (segurança) e os princípios de 4 (o que documentar), 7 (revisão)
  e 8 (skills).
- **Só do Claude Code**: os comandos (`/init`, `/doctor`, `/effort`, `/code-review`, `ultrathink`), os arquivos
  `.claude/...` e `CLAUDE.local.md` (seções 1 e 4), hooks e deny (seção 6), modelos (seção 10) e a revisão
  mensal com `/auditar-docs` (seção 12).
 O `/auditar-docs` precisa de
**Python** instalado para checar settings e segredos sem expor valores.

## Instalar (jeito simples: .zip)
1. Pegue os arquivos da pasta `zips/` (ou só `todas-as-skills.zip`).
2. Descompacte dentro da pasta de skills pessoais:
   - Windows: `C:\Users\<seu usuário>\.claude\skills\`
   - Mac/Linux: `~/.claude/skills/`
   Cada skill tem de ficar em sua própria pasta: `.claude/skills/pedido/SKILL.md`, etc.
3. Abra uma sessão NOVA do Claude Code. Digite `/` e confira se `pedido`, `auditar-docs` e `boas-praticas`
   aparecem. Se não aparecerem, rode `/reload-skills`.

claude.ai (web/app, fora do Claude Code): Configurações → Capabilities → Skills → enviar cada .zip.
Lá a skill não enxerga seus projetos locais e o bloqueio de edição do `/auditar-docs` é ignorado.

## Instalar como plugin (para receber atualizações)
No Claude Code (em vez dos .zip, não os dois juntos):
```
/plugin marketplace add iagoab93/kit-boas-praticas
/plugin install kit-boas-praticas@kit-boas-praticas
```
Para receber atualizações depois: `/plugin marketplace update`.
Como plugin, os comandos ganham prefixo: `/kit-boas-praticas:pedido`, `/kit-boas-praticas:auditar-docs`.

## Depois de instalar
- Coloque suas preferências pessoais (ex.: formato de resposta) em `~/.claude/CLAUDE.md`. As skills seguem esse
  formato quando existir.
- Cada skill tem `evals/casos.md` com casos de teste. Quando uma skill errar, corrija o SKILL.md (não só a
  conversa) e registre o caso.
- Segurança: leia os arquivos antes de instalar, como faria com qualquer skill de terceiros. O único código é
  `auditar-docs/scripts/resumo_settings.py`, que só lê `.claude/settings*.json` e imprime contagens.
