"""Claude Code — le `CLAUDE.md` no projeto e `~/.claude/CLAUDE.md` na casa."""

import os

from .base import Adaptador


class Claude(Adaptador):
    nome = "claude"
    arquivo = "CLAUDE.md"
    no_projeto = True
    comentario = "html"

    def cabecalho(self):
        return "# Seu ambiente de IA (mapeado pelo Maestro Open)"

    def instalada(self, casa, projeto):
        # O sinal mais confiavel nao e o CLAUDE.md (que pode nem existir ainda)
        # e sim a pasta de configuracao do Claude Code.
        return (os.path.isdir(os.path.join(casa, ".claude"))
                or os.path.isfile(self.destino(casa, projeto)))
