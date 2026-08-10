"""Codex — le `AGENTS.md` na raiz do projeto.

`AGENTS.md` virou convencao aberta: alem do Codex, varias ferramentas leem esse
nome. E o adaptador com maior alcance por arquivo escrito.
"""

import os

from .base import Adaptador


class Codex(Adaptador):
    nome = "codex"
    arquivo = "AGENTS.md"
    no_projeto = True
    comentario = "html"

    def cabecalho(self):
        return "# Seu ambiente de IA (mapeado pelo Maestro Open)"

    def instalada(self, casa, projeto):
        return (os.path.isfile(self.destino(casa, projeto))
                or os.path.isdir(os.path.join(casa, ".codex")))
