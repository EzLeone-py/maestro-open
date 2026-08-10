"""Onde o registro mora e como ele e' lido e gravado.

Este e' o unico modulo que toca no arquivo do registro. Um dono por arquivo:
se o censo tambem gravasse, dois lugares decidiriam o formato e um dia eles
discordariam.

O registro fica em `~/.maestro-open/registro.json` — **fora de qualquer pasta
versionada**. Ele guarda o retrato do ambiente da pessoa, o que inclui caminho
com o nome dela e nomes de projeto. Isso nunca pode cair num `git add .`.
"""

import json
import os

VERSAO_FORMATO = 1

_PASTA_PADRAO = os.path.join(os.path.expanduser("~"), ".maestro-open")
_NOME = "registro.json"


def pasta():
    """A pasta do Maestro Open na casa de quem usa.

    `MAESTRO_OPEN_HOME` existe para o teste rodar sem sujar a casa de verdade.
    """
    return os.environ.get("MAESTRO_OPEN_HOME") or _PASTA_PADRAO


def caminho():
    return os.path.join(pasta(), _NOME)


def existe():
    return os.path.isfile(caminho())


def gravar(registro):
    """Grava o registro e devolve o caminho.

    Escreve num arquivo temporario e so entao renomeia: se faltar energia no
    meio, a pessoa fica com o registro anterior inteiro em vez de um arquivo
    pela metade.
    """
    destino = caminho()
    os.makedirs(os.path.dirname(destino), exist_ok=True)

    registro = dict(registro)
    registro["versao_formato"] = VERSAO_FORMATO

    temporario = destino + ".parcial"
    with open(temporario, "w", encoding="utf-8") as f:
        json.dump(registro, f, ensure_ascii=False, indent=1, sort_keys=True)
    os.replace(temporario, destino)
    return destino


def ler():
    """Devolve o registro, ou None se ainda nao houve censo."""
    if not existe():
        return None
    with open(caminho(), encoding="utf-8") as f:
        return json.load(f)


def resumo(registro):
    """Uma linha por categoria, para imprimir no terminal."""
    if not registro:
        return "nenhum registro ainda — rode: maestro censo"
    achados = registro.get("achados", {})
    linhas = []
    for chave in sorted(achados):
        itens = achados[chave]
        if isinstance(itens, list) and itens:
            linhas.append(f"  {chave:<22} {len(itens)}")
    if not linhas:
        return "  o censo rodou e nao achou nada — veja 'maestro censo --detalhe'"
    return "\n".join(linhas)
