"""Testes dos adaptadores.

O que estes testes protegem, acima de tudo: **o arquivo e da pessoa**.
`CLAUDE.md` e `AGENTS.md` costumam ter meses de regra escrita a mao. Um
adaptador que sobrescreve isso destroi trabalho sem avisar — e seria a
primeira e ultima vez que alguem rodaria o Maestro Open.
"""

import os

import pytest

from maestro_open import adaptadores
from maestro_open.adaptadores.base import FIM, INICIO

REGISTRO = {
    "contagens": {"skills": 3, "agentes": 1, "comandos": 0, "mcp": 2},
    "achados": {
        "skills": [{"nome": "pdf", "descricao": "Gera PDF"}],
        "agentes": [{"nome": "revisor"}],
        "mcp": [{"nome": "github"}, {"nome": "postgres"}],
    },
}
MAPA = {"rotas": [{"use": "pdf", "quando": ["pdf", "proposta"]}]}


@pytest.fixture
def projeto(tmp_path):
    return str(tmp_path)


class TestNaoDestruirOArquivoDaPessoa:
    def test_conteudo_anterior_sobrevive(self, projeto):
        alvo = os.path.join(projeto, "CLAUDE.md")
        with open(alvo, "w", encoding="utf-8") as f:
            f.write("# Minhas regras\n\nNunca use emoji.\n")

        adaptadores.Claude().escrever(REGISTRO, MAPA, projeto, projeto)

        with open(alvo, encoding="utf-8") as f:
            depois = f.read()
        assert "Nunca use emoji." in depois
        assert INICIO in depois

    def test_bloco_da_pessoa_fica_no_topo(self, projeto):
        # o nosso bloco vai para o FIM: no comeco empurraria para baixo
        # justamente o que a pessoa considera mais importante
        alvo = os.path.join(projeto, "CLAUDE.md")
        with open(alvo, "w", encoding="utf-8") as f:
            f.write("REGRA IMPORTANTE\n")

        adaptadores.Claude().escrever(REGISTRO, MAPA, projeto, projeto)
        with open(alvo, encoding="utf-8") as f:
            depois = f.read()
        assert depois.index("REGRA IMPORTANTE") < depois.index(INICIO)

    def test_rodar_duas_vezes_nao_duplica(self, projeto):
        a = adaptadores.Claude()
        a.escrever(REGISTRO, MAPA, projeto, projeto)
        a.escrever(REGISTRO, MAPA, projeto, projeto)

        with open(os.path.join(projeto, "CLAUDE.md"), encoding="utf-8") as f:
            depois = f.read()
        assert depois.count(INICIO) == 1
        assert depois.count(FIM) == 1

    def test_segunda_rodada_troca_o_conteudo_do_bloco(self, projeto):
        a = adaptadores.Claude()
        a.escrever(REGISTRO, MAPA, projeto, projeto)

        outro = dict(REGISTRO)
        outro["contagens"] = {"skills": 99, "agentes": 0, "comandos": 0, "mcp": 0}
        a.escrever(outro, MAPA, projeto, projeto)

        with open(os.path.join(projeto, "CLAUDE.md"), encoding="utf-8") as f:
            depois = f.read()
        assert "99 skills" in depois
        assert "3 skills" not in depois

    def test_texto_fora_do_bloco_nao_e_tocado_na_segunda_rodada(self, projeto):
        alvo = os.path.join(projeto, "CLAUDE.md")
        a = adaptadores.Claude()
        a.escrever(REGISTRO, MAPA, projeto, projeto)
        with open(alvo, encoding="utf-8") as f:
            conteudo = f.read()
        with open(alvo, "w", encoding="utf-8") as f:
            f.write(conteudo + "\n## Escrevi isto depois\n")

        a.escrever(REGISTRO, MAPA, projeto, projeto)
        with open(alvo, encoding="utf-8") as f:
            assert "## Escrevi isto depois" in f.read()


class TestArquivoNovo:
    def test_cria_quando_nao_existe(self, projeto):
        destino, acao = adaptadores.Codex().escrever(REGISTRO, MAPA, projeto, projeto)
        assert acao == "criado"
        assert os.path.isfile(destino)
        assert destino.endswith("AGENTS.md")

    def test_cursor_cria_a_pasta_de_regras(self, projeto):
        destino, _ = adaptadores.Cursor().escrever(REGISTRO, MAPA, projeto, projeto)
        assert os.path.isfile(destino)
        assert os.path.join(".cursor", "rules") in destino

    def test_cursor_escreve_o_frontmatter(self, projeto):
        # sem frontmatter o Cursor ignora a regra EM SILENCIO — a pior falha
        destino, _ = adaptadores.Cursor().escrever(REGISTRO, MAPA, projeto, projeto)
        with open(destino, encoding="utf-8") as f:
            conteudo = f.read()
        assert conteudo.startswith("---\n")
        assert "alwaysApply:" in conteudo


class TestConteudo:
    def test_leva_a_contagem_e_as_rotas(self, projeto):
        destino, _ = adaptadores.Codex().escrever(REGISTRO, MAPA, projeto, projeto)
        with open(destino, encoding="utf-8") as f:
            c = f.read()
        assert "3 skills" in c
        assert "`pdf`" in c
        assert "proposta" in c

    def test_aguenta_registro_vazio(self, projeto):
        vazio = {"contagens": {}, "achados": {}}
        destino, _ = adaptadores.Codex().escrever(vazio, {"rotas": []}, projeto, projeto)
        assert os.path.isfile(destino)

    def test_quebra_de_linha_e_sempre_lf(self, projeto):
        # CRLF num arquivo lido por ferramenta unix-first e pedido de problema
        destino, _ = adaptadores.Codex().escrever(REGISTRO, MAPA, projeto, projeto)
        with open(destino, "rb") as f:
            assert b"\r\n" not in f.read()


class TestDeteccao:
    def test_acha_claude_pela_pasta_de_configuracao(self, tmp_path):
        casa = tmp_path / "casa"
        (casa / ".claude").mkdir(parents=True)
        achados = adaptadores.detectados(str(casa), str(tmp_path / "proj"))
        assert any(a.nome == "claude" for a in achados)

    def test_maquina_limpa_nao_detecta_nada(self, tmp_path):
        casa = tmp_path / "vazia"
        casa.mkdir()
        proj = tmp_path / "proj"
        proj.mkdir()
        assert adaptadores.detectados(str(casa), str(proj)) == []

    def test_por_nome_e_indiferente_a_caixa(self):
        assert adaptadores.por_nome("CLAUDE").nome == "claude"
        assert adaptadores.por_nome("naoexiste") is None

    def test_cada_adaptador_escreve_num_arquivo_diferente(self, projeto):
        destinos = {a.destino(projeto, projeto) for a in adaptadores.TODOS}
        assert len(destinos) == len(adaptadores.TODOS)
