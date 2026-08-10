"""O contrato que todo adaptador cumpre, e a parte que todos compartilham.

Fronteira (vale para todos os adaptadores): eles **recebem** o registro e o
mapa de rotas ja prontos e **escrevem** o formato da IA deles. Nao chamam o
censo, nao leem a maquina, nao decidem nada. Se um adaptador precisar de um
dado novo, quem muda e o censo.

## A regra que importa mais que todas

O arquivo de destino **e da pessoa**, nao nosso. `CLAUDE.md` e `AGENTS.md`
costumam ter meses de regra escrita a mao. Sobrescrever isso seria destruir
trabalho, e sem aviso.

Por isso todo adaptador escreve **entre marcadores** e preserva o resto do
arquivo, byte a byte. Rodar de novo troca so o que esta entre eles.
"""

import os

INICIO = "<!-- MAESTRO-OPEN:INICIO -->"
FIM = "<!-- MAESTRO-OPEN:FIM -->"

AVISO = (
    "Bloco gerado pelo Maestro Open. O que estiver ENTRE os marcadores e"
    " reescrito a cada `maestro adapt` — edite fora deles."
)


class Adaptador:
    """Base. Um adaptador so precisa declarar `nome`, `arquivo` e `comentario`."""

    nome = "?"           # como aparece na tela
    arquivo = "?"        # caminho relativo ao alvo (casa ou projeto)
    no_projeto = True    # False = escreve na casa da pessoa
    comentario = "html"  # como o formato marca comentario: "html" ou "hash"

    # ---------------------------------------------------------------- deteccao
    def instalada(self, casa, projeto):
        """A IA deste adaptador da sinal de existir nesta maquina?

        Serve para o `--all` nao encher a casa de quem usa com arquivo de
        ferramenta que a pessoa nao tem.
        """
        return os.path.isfile(self.destino(casa, projeto))

    def destino(self, casa, projeto):
        base = projeto if self.no_projeto else casa
        return os.path.join(base, *self.arquivo.split("/"))

    # ---------------------------------------------------------------- conteudo
    def cabecalho(self):
        return "# Seu ambiente de IA"

    def corpo(self, registro, mapa):
        """O miolo. Igual para todos por padrao — o formato e' markdown."""
        contagens = registro.get("contagens", {})
        achados = registro.get("achados", {})
        linhas = [self.cabecalho(), ""]

        tem = [
            f"{contagens.get('skills', 0)} skills",
            f"{contagens.get('agentes', 0)} agentes",
            f"{contagens.get('comandos', 0)} comandos",
            f"{contagens.get('mcp', 0)} servidores MCP",
        ]
        linhas.append("Esta máquina tem " + ", ".join(tem) + ".")
        linhas.append("")

        rotas = [r for r in (mapa or {}).get("rotas", []) if r.get("quando")]
        if rotas:
            linhas += [
                "## Qual usar, e quando",
                "",
                "Antes de resolver na mão, veja se o pedido cai em alguma destas. "
                "A coluna da esquerda são as palavras que disparam.",
                "",
                "| Quando o pedido falar de | Use |",
                "|---|---|",
            ]
            for r in rotas[:60]:
                gatilhos = ", ".join(r["quando"][:5])
                linhas.append(f"| {gatilhos} | `{r['use']}` |")
            if len(rotas) > 60:
                linhas.append(f"| _(e mais {len(rotas) - 60})_ | |")
            linhas.append("")

        agentes = achados.get("agentes", [])
        if agentes:
            linhas += ["## Agentes disponíveis", "",
                       ", ".join(f"`{a['nome']}`" for a in agentes[:30]), ""]

        mcp = achados.get("mcp", [])
        if mcp:
            linhas += ["## Servidores MCP ligados", "",
                       ", ".join(f"`{m['nome']}`" for m in mcp[:30]), ""]

        linhas += [
            "## Regra",
            "",
            "Este mapa é um atalho, não uma ordem. Se nada aqui servir, resolva do "
            "seu jeito — e vale avisar que faltou uma rota, porque o arquivo de "
            "rotas é editável.",
        ]
        return "\n".join(linhas)

    # ---------------------------------------------------------------- escrita
    def _marcadores(self):
        if self.comentario == "hash":
            return "# MAESTRO-OPEN:INICIO", "# MAESTRO-OPEN:FIM"
        return INICIO, FIM

    def bloco(self, registro, mapa):
        ini, fim = self._marcadores()
        return "\n".join([ini, "", self.corpo(registro, mapa), "", fim])

    def escrever(self, registro, mapa, casa, projeto):
        """Grava preservando o que ja existia fora dos marcadores.

        Devolve (caminho, acao) onde acao e' 'criado' | 'atualizado'.
        """
        destino = self.destino(casa, projeto)
        ini, fim = self._marcadores()
        novo = self.bloco(registro, mapa)

        antigo = ""
        if os.path.isfile(destino):
            with open(destino, encoding="utf-8", errors="replace") as f:
                antigo = f.read()

        if ini in antigo and fim in antigo:
            antes = antigo.split(ini)[0]
            depois = antigo.split(fim, 1)[1]
            conteudo = antes + novo + depois
            acao = "atualizado"
        elif antigo.strip():
            # Arquivo existe e nunca passou por aqui: nosso bloco vai para o
            # FIM. No comeco ele empurraria para baixo o que a pessoa escreveu
            # de mais importante.
            conteudo = antigo.rstrip() + "\n\n" + novo + "\n"
            acao = "atualizado"
        else:
            conteudo = novo + "\n"
            acao = "criado"

        pasta = os.path.dirname(destino)
        if pasta:
            os.makedirs(pasta, exist_ok=True)
        temporario = destino + ".parcial"
        with open(temporario, "w", encoding="utf-8", newline="\n") as f:
            f.write(conteudo)
        os.replace(temporario, destino)
        return destino, acao
