"""Cursor — le uma PASTA de regras, nao um arquivo unico.

E o adaptador que mais foge do padrao dos outros tres, por dois motivos:

1. o destino e `.cursor/rules/<algo>.mdc`, um arquivo nosso e so nosso. Como
   ele nasce do Maestro Open e nada mais escreve ali, os marcadores existem
   por coerencia, mas o arquivo pode ser reescrito inteiro sem risco;
2. o `.mdc` do Cursor comeca com frontmatter, que decide se a regra entra em
   todo pedido ou so quando o modelo acha relevante. Sem esse cabecalho a
   regra e' ignorada em silencio — o pior tipo de falha.
"""

import os

from .base import Adaptador


class Cursor(Adaptador):
    nome = "cursor"
    arquivo = ".cursor/rules/maestro-open.mdc"
    no_projeto = True
    comentario = "html"

    def instalada(self, casa, projeto):
        return (os.path.isdir(os.path.join(projeto, ".cursor"))
                or os.path.isdir(os.path.join(casa, ".cursor")))

    def cabecalho(self):
        return "# Seu ambiente de IA (mapeado pelo Maestro Open)"

    def bloco(self, registro, mapa):
        # `alwaysApply: false` de proposito: este mapa e' um atalho util, nao
        # instrucao que precisa entrar em todo pedido. Forcar em tudo gastaria
        # contexto da pessoa a toa.
        frontmatter = (
            "---\n"
            "description: O que esta maquina tem de skills, agentes e MCPs, "
            "e qual usar em cada pedido\n"
            "alwaysApply: false\n"
            "---\n"
        )
        return frontmatter + "\n" + super().bloco(registro, mapa)
