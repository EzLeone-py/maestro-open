"""Le o ambiente de IA da maquina e devolve o retrato dele.

Regra de fronteira: este modulo **descobre e devolve dado**. Ele nao grava
arquivo, nao conhece adaptador e nao decide nada. Quem grava e' `registro.py`;
quem traduz e' `adaptadores/`.

O que ele le, e so isso:

  ~/.claude/skills/*/SKILL.md      nome e descricao das skills
  ~/.claude/agents/*.md            nome e descricao dos agentes
  ~/.claude/commands/*.md          nome dos comandos
  ~/.claude/settings.json          nomes dos plugins habilitados
  ~/.claude.json                   NOMES dos servidores MCP (nunca a config)
  AGENTS.md CLAUDE.md GEMINI.md    o fato de existirem, e o tamanho
  .cursor/rules/*                  idem

O que ele NAO le, por decisao e nao por esquecimento: `.env`, arquivo de
credencial, e o conteudo dos seus projetos. Se encontrar um `.env` no caminho,
ele nem registra o nome.
"""

import json
import os
import time

# Nunca abrir, nem citar. Se aparecer, e' como se nao existisse.
_PROIBIDOS = (".env", ".env.local", "credentials", "credenciais",
              ".npmrc", ".netrc", "id_rsa", ".pem")

_LIMITE_LEITURA = 4000   # bytes; so o cabecalho interessa
_LIMITE_DESC = 180       # caracteres da descricao


def _seguro(nome):
    baixo = nome.lower()
    return not any(p in baixo for p in _PROIBIDOS)


def _cabecalho(caminho):
    try:
        with open(caminho, encoding="utf-8", errors="replace") as f:
            return f.read(_LIMITE_LEITURA)
    except OSError:
        return ""


def _descricao(texto):
    """Puxa `description:` do frontmatter, sem depender de biblioteca de YAML.

    Formato aceito: uma linha, ou `>` seguido de linhas indentadas.
    """
    linhas = texto.splitlines()
    for i, linha in enumerate(linhas):
        if not linha.lower().startswith("description:"):
            continue
        resto = linha.split(":", 1)[1].strip()
        if resto and resto not in (">", "|", ">-", "|-"):
            return resto[:_LIMITE_DESC]
        juntas = []
        for seguinte in linhas[i + 1:]:
            if seguinte.strip() and not seguinte.startswith((" ", "\t")):
                break
            juntas.append(seguinte.strip())
        return " ".join(x for x in juntas if x)[:_LIMITE_DESC]
    return ""


def _skills(base):
    achados = []
    if not os.path.isdir(base):
        return achados
    try:
        nomes = sorted(os.listdir(base))
    except OSError:
        return achados
    for nome in nomes:
        if nome.startswith((".", "_")) or not _seguro(nome):
            continue
        arquivo = os.path.join(base, nome, "SKILL.md")
        if os.path.isfile(arquivo):
            achados.append({"nome": nome, "descricao": _descricao(_cabecalho(arquivo))})
    return achados


def _markdowns(base, com_descricao=True):
    achados = []
    if not os.path.isdir(base):
        return achados
    try:
        nomes = sorted(os.listdir(base))
    except OSError:
        return achados
    for nome in nomes:
        if not nome.endswith(".md") or not _seguro(nome):
            continue
        item = {"nome": nome[:-3]}
        if com_descricao:
            item["descricao"] = _descricao(_cabecalho(os.path.join(base, nome)))
        achados.append(item)
    return achados


def _plugins(settings):
    try:
        with open(settings, encoding="utf-8") as f:
            dados = json.load(f)
    except (OSError, ValueError):
        return []
    habilitados = dados.get("enabledPlugins", {})
    if not isinstance(habilitados, dict):
        return []
    return [{"nome": k} for k, v in sorted(habilitados.items()) if v]


def _mcp(config):
    """SO os nomes dos servidores.

    A configuracao de MCP costuma ter token e caminho de credencial no bloco
    `env`. Lemos a chave do dicionario e paramos ali.
    """
    try:
        with open(config, encoding="utf-8") as f:
            dados = json.load(f)
    except (OSError, ValueError):
        return []
    nomes = set(dados.get("mcpServers", {}) or {})
    for cfg in (dados.get("projects", {}) or {}).values():
        if isinstance(cfg, dict):
            nomes.update(cfg.get("mcpServers", {}) or {})
    return [{"nome": n} for n in sorted(nomes)]


def _regras(casa, projeto):
    """Arquivos de regra que ja existem, na casa e no projeto atual."""
    achados = []
    alvos = ["AGENTS.md", "CLAUDE.md", "GEMINI.md", ".windsurfrules"]
    for onde, rotulo in ((projeto, "projeto"), (casa, "casa")):
        if not onde:
            continue
        for alvo in alvos:
            caminho = os.path.join(onde, alvo)
            if os.path.isfile(caminho):
                try:
                    tamanho = os.path.getsize(caminho)
                except OSError:
                    tamanho = 0
                achados.append({"nome": alvo, "onde": rotulo, "bytes": tamanho})
        regras = os.path.join(onde, ".cursor", "rules")
        if os.path.isdir(regras):
            try:
                quantos = len([x for x in os.listdir(regras) if not x.startswith(".")])
            except OSError:
                quantos = 0
            achados.append({"nome": ".cursor/rules", "onde": rotulo, "arquivos": quantos})
    return achados


def levantar(casa=None, projeto=None):
    """Monta o retrato do ambiente. Nao grava nada."""
    casa = os.path.expanduser("~") if casa is None else casa
    projeto = os.getcwd() if projeto is None else projeto

    claude = os.path.join(casa, ".claude")
    achados = {
        "skills": _skills(os.path.join(claude, "skills")),
        "agentes": _markdowns(os.path.join(claude, "agents")),
        "comandos": _markdowns(os.path.join(claude, "commands"), com_descricao=False),
        "plugins": _plugins(os.path.join(claude, "settings.json")),
        "mcp": _mcp(os.path.join(casa, ".claude.json")),
        "regras": _regras(casa, projeto),
    }

    return {
        "gerado_em": time.strftime("%Y-%m-%d %H:%M:%S"),
        "contagens": {k: len(v) for k, v in sorted(achados.items())},
        "achados": achados,
    }
