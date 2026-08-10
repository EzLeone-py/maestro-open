"""Gemini CLI e Antigravity — leem `GEMINI.md` na raiz do projeto."""

import os

from .base import Adaptador


class Gemini(Adaptador):
    nome = "gemini"
    arquivo = "GEMINI.md"
    no_projeto = True
    comentario = "html"

    def cabecalho(self):
        return "# Seu ambiente de IA (mapeado pelo Maestro Open)"

    def instalada(self, casa, projeto):
        return (os.path.isfile(self.destino(casa, projeto))
                or os.path.isdir(os.path.join(casa, ".gemini"))
                or os.path.isdir(os.path.join(casa, ".antigravity")))
