"""Resumo dos arquivos de settings do Claude Code SEM imprimir valores.

Uso: python resumo_settings.py [pasta_do_projeto]   (padrao: pasta atual)

Le .claude/settings.json e .claude/settings.local.json do projeto e ~/.claude/settings.json
(global, vale para todos os projetos).

Por que existe: o /auditar-docs precisa saber se ha credencial literal nas regras, se existe
hook Stop que devolve o erro ao Claude (exit 2) e quais bloqueios (deny) existem. Ler os
arquivos direto colocaria eventuais senhas no contexto e nos logs. Este script devolve so
contagens, posicoes e nomes de categorias. Nunca imprime o texto de uma regra, comando ou valor.
"""
import json
import re
import sys
from pathlib import Path

# Referencia a variavel em vez de valor literal: $VAR, ${VAR}, %VAR%, $env:VAR, process.env
VARIAVEL = re.compile(r"\$\{?[A-Za-z_]\w*\}?|%[A-Za-z_]\w*%|\$env:\w+|process\.env", re.IGNORECASE)

# Categorias de bloqueio que o checklist (item 10) espera ver no deny. Testadas regra a regra,
# para que duas regras diferentes (ex.: "git push" e "rm -f") nao casem juntas.
CATEGORIAS_DENY = {
    "force push": re.compile(r"push\b.*(--force|-f\b)", re.IGNORECASE),
    "reset --hard": re.compile(r"reset\b.*--hard", re.IGNORECASE),
    "apagar banco/migracao": re.compile(r"drop\s|migrate\s+reset|db\s+reset|dropdb", re.IGNORECASE),
    "ler segredos (.env)": re.compile(r"\.env", re.IGNORECASE),
    "rm -rf": re.compile(r"rm\s+-(rf|fr)", re.IGNORECASE),
}

# Valor literal com cara de credencial. So a palavra "token" num caminho ou num grep NAO basta:
# precisa haver um valor atribuido (6+ caracteres, sem $ / % de variavel) ou um formato conhecido de chave.
_VALOR = r"[\"']?(?![$%{])[A-Za-z0-9_\-./+@!#]{6,}"
LITERAL = [
    re.compile(r"(senha|password|passwd|pwd|token|secret|api_?key)[\"']?\s*[=:]\s*" + _VALOR, re.IGNORECASE),
    re.compile(r"bearer\s+(?![$%{])[A-Za-z0-9._\-]{10,}", re.IGNORECASE),
    re.compile(r"-u\s+[^\s:$%]+:(?![$%{])[^\s\"')@]{3,}"),
    re.compile(r"\b(sk-ant-|sk-|ghp_|github_pat_|xox[bp]-|AKIA)[A-Za-z0-9_\-]{16,}"),
    re.compile(r"\beyJ[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{10,}"),  # JWT
    re.compile(r"[a-z]+://[A-Za-z0-9_.\-]+:(?![$%{])[^\s@\[\\/]{3,}@", re.IGNORECASE),  # usuario:senha@host
]

# Nome de variavel de credencial como palavra inteira (MAX_MCP_OUTPUT_TOKENS nao conta).
NOME_CRED = re.compile(r"(^|_)(TOKEN|SECRET|PASSWORD|PASSWD|SENHA|PWD|API_?KEY|APIKEY|CLIENT_SECRET)(_|$)", re.IGNORECASE)

# Hook: saida com codigo 2, inline ou dentro do script chamado.
EXIT2 = re.compile(r"exit\s+(/b\s+)?2\b|exit\(2\)|sys\.exit\(2\)|process\.exit\(2\)|process\.exitCode\s*=\s*2|SetShouldExit\(2\)", re.IGNORECASE)
# Arquivo de script citado no comando do hook.
# Entre aspas o caminho pode ter espacos (ex.: "C:/Area de Trabalho/x.sh"); sem aspas, nao.
_EXT = r"\.(?:sh|bash|py|js|mjs|cjs|ts|ps1|bat|cmd)"
SCRIPT = re.compile(r"\"([^\"]+" + _EXT + r")\"|'([^']+" + _EXT + r")'|([^\s\"']+" + _EXT + r")\b", re.IGNORECASE)


def tem_credencial_literal(texto: str) -> bool:
    return any(rx.search(texto) for rx in LITERAL)


def categorias_cobertas(regras: list[str]) -> list[str]:
    return [c for c, rx in CATEGORIAS_DENY.items() if any(rx.search(r) for r in regras)]


def status_exit2(cmd: str, raiz: Path) -> str:
    """'sim', 'sim (no script)', 'nao', 'nao encontrado no script' ou 'verificar script externo'."""
    if EXIT2.search(cmd):
        return "sim"
    m = SCRIPT.search(cmd)
    if not m:
        return "nao"
    caminho = re.sub(r"^\$\{?CLAUDE_PROJECT_DIR\}?[/\\]?|^%CLAUDE_PROJECT_DIR%[/\\]?", "", next(g for g in m.groups() if g))
    alvo = Path(caminho).expanduser()
    if not alvo.is_absolute():
        alvo = raiz / alvo
    try:
        conteudo = alvo.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return "verificar script externo (nao achado)"
    return "sim (no script)" if EXIT2.search(conteudo) else "nao encontrado no script"


def analisar(caminho: Path, rotulo: str, raiz: Path) -> tuple[list[str], list[str]]:
    """Devolve (linhas do relatorio, regras deny) de um arquivo de settings."""
    if not caminho.exists():
        return [f"{rotulo}: nao existe"], []
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return [f"{rotulo}: existe, mas NAO e JSON valido (Claude Code ignora o arquivo)"], []

    linhas = [f"{rotulo}:"]
    perms = dados.get("permissions", {}) or {}
    for lista in ("allow", "ask", "deny"):
        regras = perms.get(lista, []) or []
        suspeitas = [i for i, r in enumerate(regras, 1) if isinstance(r, str) and tem_credencial_literal(r)]
        txt = f"regras {', '.join(map(str, suspeitas))} com credencial literal" if suspeitas else "nenhuma com credencial literal"
        linhas.append(f"  permissions.{lista}: {len(regras)} regras; {txt}")

    deny = [r for r in perms.get("deny", []) or [] if isinstance(r, str)]
    linhas.append(f"  deny deste arquivo cobre: {', '.join(categorias_cobertas(deny)) or 'nada'}")

    env = dados.get("env", {}) or {}
    if env:
        env_susp = sum(
            1 for k, v in env.items()
            if NOME_CRED.search(str(k)) and not VARIAVEL.search(str(v)) and len(str(v)) >= 6 and not str(v).isdigit()
        )
        linhas.append(f"  env: {len(env)} variaveis; {env_susp} com nome de credencial e valor literal")

    hooks = dados.get("hooks", {}) or {}
    if not hooks:
        linhas.append("  hooks: nenhum")
    for evento, grupos in hooks.items():
        cmds = [h.get("command", "") for g in grupos or [] for h in (g.get("hooks", []) or []) if isinstance(h, dict)]
        status = [status_exit2(c, raiz) for c in cmds if c]
        linhas.append(f"  hook {evento}: {len(cmds)} comando(s); 'exit 2': {', '.join(status) or 'sem comando'}")
    return linhas, deny


def main() -> None:
    raiz = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    arquivos = [
        (raiz / ".claude" / "settings.json", ".claude/settings.json (projeto, compartilhado)"),
        (raiz / ".claude" / "settings.local.json", ".claude/settings.local.json (projeto, pessoal)"),
        (Path.home() / ".claude" / "settings.json", "~/.claude/settings.json (global)"),
    ]
    todas_deny: list[str] = []
    for caminho, rotulo in arquivos:
        linhas, deny = analisar(caminho, rotulo, raiz)
        todas_deny += deny
        print("\n".join(linhas))
    cobertas = categorias_cobertas(todas_deny)
    faltam = [c for c in CATEGORIAS_DENY if c not in cobertas]
    print(f"DENY EFETIVO (projeto + pessoal + global) cobre: {', '.join(cobertas) or 'nada'} | nao cobre: {', '.join(faltam) or 'nada'}")
    print("Nao auditado: managed settings da organizacao (se houver).")


if __name__ == "__main__":
    main()
