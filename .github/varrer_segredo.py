#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Varre o repositorio atras de segredo e de dado pessoal. Sai 1 se achar.

Roda no CI a cada PR. O repositorio e publico: chave, token ou caminho com
nome de usuario tem que BARRAR o merge, nao virar assunto de revisao humana —
revisao humana cansa, e basta escapar uma vez.

Dependencia zero, igual ao resto do projeto: nao adianta pregar uma regra e
depois pedir `pip install` para verifica-la.

## Sobre as excecoes

O modulo que APAGA segredo precisa de segredo falso para poder ser testado.
Nao da para testar um redator sem dar a ele o que apagar. Esses arquivos estao
listados em EXCECOES, com o motivo — e a lista e curta de proposito: cada nome
ali e um lugar onde a rede de protecao nao existe.
"""

import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (arquivo, por que ele pode ter o que os outros nao podem)
EXCECOES = {
    "src/maestro_open/redigir.py":
        "o modulo que apaga segredo documenta os formatos que reconhece",
    "tests/unit/test_redigir.py":
        "nao da para testar um redator sem segredo falso para ele apagar",
    ".github/varrer_segredo.py":
        "este arquivo E a lista de padroes",
}

PULAR_PASTA = {".git", "__pycache__", ".ruff_cache", ".pytest_cache", "node_modules",
               ".venv", "venv", "assets"}
EXTENSOES = {".py", ".md", ".txt", ".toml", ".yml", ".yaml", ".json", ".sh",
             ".ps1", ".cmd", ".bat", ".cfg", ".ini", ".mdc"}

PADROES = [
    ("chave de API",        r"\bsk-[A-Za-z0-9_\-]{16,}"),
    ("chave Anthropic",     r"\bsk-ant-[A-Za-z0-9_\-]{16,}"),
    ("token do GitHub",     r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    ("chave da AWS",        r"\bAKIA[0-9A-Z]{16}\b"),
    ("chave do Google",     r"\bAIza[0-9A-Za-z_\-]{30,}"),
    ("token do Slack",      r"\bxox[baprs]-[A-Za-z0-9\-]{10,}"),
    ("chave privada",       r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("senha no codigo",     r"(?i)\b(senha|password|passwd)\s*[:=]\s*[\"'][^\"'\s]{4,}"),
    ("caminho pessoal",     r"[A-Za-z]:\\Users\\(?!ana\b)[A-Za-z0-9_.\-]+"),
    ("caminho pessoal",     r"/(?:home|Users)/(?!ana\b|runner\b)[A-Za-z0-9_.\-]+/"),
]


def arquivos():
    for pasta, subs, nomes in os.walk(RAIZ):
        subs[:] = [s for s in subs if s not in PULAR_PASTA]
        for nome in nomes:
            if os.path.splitext(nome)[1].lower() in EXTENSOES:
                caminho = os.path.join(pasta, nome)
                rel = os.path.relpath(caminho, RAIZ).replace(os.sep, "/")
                if rel not in EXCECOES:
                    yield rel, caminho


def main():
    achados = []
    for rel, caminho in arquivos():
        try:
            with open(caminho, encoding="utf-8", errors="replace") as f:
                linhas = f.readlines()
        except OSError:
            continue
        for n, linha in enumerate(linhas, 1):
            for rotulo, padrao in PADROES:
                m = re.search(padrao, linha)
                if m:
                    trecho = m.group(0)
                    if len(trecho) > 24:
                        trecho = trecho[:12] + "…" + trecho[-6:]
                    achados.append((rel, n, rotulo, trecho))

    if not achados:
        print("Varredura limpa. Nenhum segredo nem caminho pessoal.")
        print(f"({len(EXCECOES)} arquivos com excecao declarada — veja EXCECOES no script.)")
        return 0

    print("REPROVADO: achei o que nao pode entrar num repositorio publico.\n")
    for rel, n, rotulo, trecho in achados:
        print(f"::error file={rel},line={n}::{rotulo}: {trecho}")
        print(f"  {rel}:{n}  {rotulo}  ->  {trecho}")

    print("\nSe for exemplo ficticio de proposito, declare em EXCECOES no")
    print(".github/varrer_segredo.py — com o motivo escrito. Nao remova o padrao.")
    print("\nSe for real: REVOGUE a chave antes de qualquer outra coisa. Apagar")
    print("num commit novo nao basta, o conteudo fica no historico.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
