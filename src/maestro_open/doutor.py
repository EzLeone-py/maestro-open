"""Diagnostico do ambiente: o que existe, o que falta e o que fazer.

Existe porque "nao funcionou" e o relato mais inutil que uma pessoa pode mandar,
e a culpa disso e de quem escreveu a ferramenta, nao dela. Ela nao tem como
saber qual informacao importa.

`maestro doutor` imprime, num bloco so, tudo que a gente perguntaria numa issue:
versao de Python, sistema, onde ele procurou, o que achou, o que nao achou e
qual e o proximo passo. A saida ja sai **redigida** — da para colar sem medo.

Fronteira: este modulo LE e imprime. Nao conserta nada. Ferramenta que conserta
sozinha sem avisar e ferramenta em que nao se confia.
"""

import os
import platform
import sys

from . import adaptadores, registro, rotas
from . import redigir as _redigir

MINIMO = (3, 9)


def _bom(v):
    return "ok  " if v else "!!  "


def _versao_python():
    v = sys.version_info
    ok = v[:2] >= MINIMO
    linhas = [(ok, f"Python {v.major}.{v.minor}.{v.micro}")]
    if not ok:
        linhas.append((False, f"precisa de {MINIMO[0]}.{MINIMO[1]} ou mais novo"))
    return linhas


def _sistema():
    return [(True, f"{platform.system()} {platform.release()} ({platform.machine()})")]


def _onde_procurei(casa):
    """O que o censo olha, e se cada lugar existe.

    E a secao que mais resolve issue: metade dos 'nao achou nada' e a pessoa
    guardando a configuracao em outro lugar, nao um defeito.
    """
    alvos = [
        ("skills", os.path.join(casa, ".claude", "skills")),
        ("agentes", os.path.join(casa, ".claude", "agents")),
        ("comandos", os.path.join(casa, ".claude", "commands")),
        ("config do Claude", os.path.join(casa, ".claude", "settings.json")),
        ("servidores MCP", os.path.join(casa, ".claude.json")),
    ]
    saida = []
    for nome, caminho in alvos:
        existe = os.path.exists(caminho)
        quantos = ""
        if existe and os.path.isdir(caminho):
            try:
                quantos = f" ({len(os.listdir(caminho))} itens)"
            except OSError:
                quantos = " (sem permissao de leitura)"
        saida.append((existe, f"{nome:<18} {'achei' if existe else 'nao existe'}{quantos}"))
    return saida


def _registro_atual():
    reg = registro.ler()
    if reg is None:
        return [(False, "nenhum censo ainda — rode: maestro censo")]
    c = reg.get("contagens", {})
    total = sum(c.values())
    linhas = [(total > 0, f"censo de {reg.get('gerado_em', '?')}")]
    for chave in sorted(c):
        linhas.append((True, f"  {chave:<16} {c[chave]}"))
    return linhas


def _rotas_atuais():
    mapa = rotas.ler()
    if mapa is None:
        return [(False, "nenhum mapa ainda — rode: maestro rotas")]
    todas = mapa.get("rotas", [])
    minhas = [r for r in todas if not r.get("semeado")]
    return [(bool(todas), f"{len(todas)} rotas, {len(minhas)} editadas por voce")]


def _ias(casa, projeto):
    achadas = adaptadores.detectados(casa, projeto)
    saida = []
    for a in adaptadores.TODOS:
        tem = a in achadas
        destino = a.destino(casa, projeto)
        escrito = os.path.isfile(destino) and "MAESTRO-OPEN" in _leia(destino)
        estado = "nao vi por aqui"
        if tem:
            estado = "configurada" if escrito else "encontrada, ainda sem o bloco"
        saida.append((tem, f"{a.nome:<10} {estado}"))
    return saida


def _leia(caminho):
    try:
        with open(caminho, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def _proximo_passo(casa, projeto):
    if registro.ler() is None:
        return "maestro censo      — ainda nao sei o que voce tem"
    if rotas.ler() is None:
        return "maestro rotas      — o censo rodou, falta o mapa"
    achadas = adaptadores.detectados(casa, projeto)
    faltando = [a for a in achadas
                if "MAESTRO-OPEN" not in _leia(a.destino(casa, projeto))]
    if faltando:
        return f"maestro adapt --todas   — {len(faltando)} IA(s) ainda sem o bloco"
    return "nada pendente. Se algo nao funcionou mesmo assim, abra uma issue com esta saida."


def diagnosticar(casa=None, projeto=None):
    casa = os.path.expanduser("~") if casa is None else casa
    projeto = os.getcwd() if projeto is None else projeto

    blocos = [
        ("Ambiente", _versao_python() + _sistema()),
        ("Onde eu procurei", _onde_procurei(casa)),
        ("O que eu sei de voce", _registro_atual() + _rotas_atuais()),
        ("Suas IAs", _ias(casa, projeto)),
    ]

    linhas = []
    for titulo, itens in blocos:
        linhas.append("")
        linhas.append(titulo)
        for ok, texto in itens:
            linhas.append(f"  {_bom(ok)}{texto}")

    linhas += ["", "Proximo passo", f"  ->  {_proximo_passo(casa, projeto)}"]
    linhas += ["", "Onde as coisas ficam",
               f"  registro   {registro.caminho()}",
               f"  rotas      {rotas.caminho()}"]

    # A saida inteira sai redigida: ela existe para ser colada numa issue publica,
    # e ate aqui aparece caminho com o nome de usuario.
    return _redigir.redigir("\n".join(linhas))
