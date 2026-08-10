"""Os adaptadores: um por IA, todos cumprindo o mesmo contrato.

Cada IA le um lugar diferente e nenhuma le o das outras. Nao existe arquivo
unico que sirva para as quatro — por isso existe traducao, e nao um arquivo so.

Para escrever um adaptador novo, veja `docs/ADAPTADOR-NOVO.md`.
"""

import os

from .base import Adaptador
from .claude import Claude
from .codex import Codex
from .cursor import Cursor
from .gemini import Gemini

TODOS = [Claude(), Codex(), Cursor(), Gemini()]

__all__ = ["Adaptador", "Claude", "Codex", "Cursor", "Gemini", "TODOS",
           "por_nome", "detectados"]


def por_nome(nome):
    """O adaptador com este nome, ou None."""
    alvo = (nome or "").strip().lower()
    for a in TODOS:
        if a.nome.lower() == alvo:
            return a
    return None


def detectados(casa=None, projeto=None):
    """Quais IAs dao sinal de existir nesta maquina.

    Serve para o `--all`: escrever `GEMINI.md` na casa de quem nunca usou
    Gemini e' sujeira, nao ajuda.
    """
    casa = os.path.expanduser("~") if casa is None else casa
    projeto = os.getcwd() if projeto is None else projeto
    return [a for a in TODOS if a.instalada(casa, projeto)]
