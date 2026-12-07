"""Resumo dos arquivos .claude/settings*.json de um projeto SEM imprimir valores.

Uso: python resumo_settings.py [pasta_do_projeto]   (padrao: pasta atual)

Por que existe: o /auditar-docs precisa saber se ha credencial literal nas regras,
se existe hook Stop e quais bloqueios (deny) existem. Ler os arquivos direto colocaria
eventuais senhas no contexto e nos logs. Este script le, analisa e devolve so contagens,
posicoes e nomes de categorias. Nunca imprime o texto de uma regra, comando ou valor.
"""
import json
import re
import sys
from pathlib import Path

# Palavras que indicam credencial (comparacao sem diferenciar maiusculas).
CREDENCIAL = re.compile(
    r"senha|password|passwd|token|secret|api_key|apikey|bearer |authorization|-u\s+\S+:\S+",
    re.IGNORECASE,
)
# Referencia a variavel em vez de valor literal: $VAR, ${VAR}, %VAR%, $env:VAR, process.env
VARIAVEL = re.compile(r"\$\{?[A-Za-z_]\w*\}?|%[A-Za-z_]\w*%|\$env:\w+|process\.env", re.IGNORECASE)

# Categorias de bloqueio que o checklist (item 10) espera ver no deny.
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


def tem_credencial_literal(texto: str) -> bool:
    return any(rx.search(texto) for rx in LITERAL)


def analisar(caminho: Path) -> list[str]:
    nome = caminho.as_posix().split("/.claude/")[-1]
    if not caminho.exists():
        return [f".claude/{nome}: nao existe"]
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return [f".claude/{nome}: existe, mas NAO e JSON valido (Claude Code ignora o arquivo)"]

    linhas = [f".claude/{nome}:"]
    perms = dados.get("permissions", {}) or {}
    for lista in ("allow", "ask", "deny"):
        regras = perms.get(lista, []) or []
        suspeitas = [i for i, r in enumerate(regras, 1) if isinstance(r, str) and tem_credencial_literal(r)]
        txt = f"regras {', '.join(map(str, suspeitas))} com credencial literal" if suspeitas else "nenhuma com credencial literal"
        linhas.append(f"  permissions.{lista}: {len(regras)} regras; {txt}")

    deny = " ".join(r for r in perms.get("deny", []) or [] if isinstance(r, str))
    cobertas = [c for c, rx in CATEGORIAS_DENY.items() if rx.search(deny)]
    faltam = [c for c in CATEGORIAS_DENY if c not in cobertas]
    linhas.append(f"  deny cobre: {', '.join(cobertas) or 'nada'} | nao cobre: {', '.join(faltam) or 'nada'}")

    env = dados.get("env", {}) or {}
    # Nome de credencial como palavra inteira (MAX_MCP_OUTPUT_TOKENS nao conta) e valor literal nao numerico.
    nome_cred = re.compile(r"(^|_)(TOKEN|SECRET|PASSWORD|PASSWD|SENHA|PWD|API_?KEY|APIKEY|CLIENT_SECRET)(_|$)", re.IGNORECASE)
    env_susp = sum(
        1 for k, v in env.items()
        if nome_cred.search(str(k)) and not VARIAVEL.search(str(v)) and len(str(v)) >= 6 and not str(v).isdigit()
    )
    if env:
        linhas.append(f"  env: {len(env)} variaveis; {env_susp} com nome de credencial e valor literal")

    hooks = dados.get("hooks", {}) or {}
    if hooks:
        for evento, grupos in hooks.items():
            cmds = [h.get("command", "") for g in grupos or [] for h in (g.get("hooks", []) or []) if isinstance(h, dict)]
            exit2 = any(re.search(r"exit\s+2", c) for c in cmds)
            linhas.append(f"  hook {evento}: {len(cmds)} comando(s); usa 'exit 2': {'sim' if exit2 else 'nao'}")
    else:
        linhas.append("  hooks: nenhum")
    return linhas


def main() -> None:
    raiz = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    for arq in ("settings.json", "settings.local.json"):
        print("\n".join(analisar(raiz / ".claude" / arq)))


if __name__ == "__main__":
    main()
