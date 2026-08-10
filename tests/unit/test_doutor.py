"""Testes do diagnostico.

O que estes testes protegem: a saida do `doutor` existe para ser **colada numa
issue publica**. Se ela vazar o caminho ou o nome de quem rodou, ela vira uma
armadilha em vez de uma ajuda — a pessoa cola confiando e expoe o proprio nome.

O segundo teste, do "proximo passo", protege a razao de o comando existir: ele
nao serve para listar estado, serve para dizer o que fazer agora.
"""

import os

import pytest

from maestro_open import doutor
from maestro_open.redigir import CASA, USUARIO


@pytest.fixture
def ambiente(tmp_path, monkeypatch):
    """Uma casa e um projeto de mentira, para nao depender da maquina real."""
    casa = tmp_path / "casa"
    (casa / ".claude" / "skills").mkdir(parents=True)
    projeto = tmp_path / "projeto"
    projeto.mkdir()
    monkeypatch.setenv("MAESTRO_OPEN_HOME", str(tmp_path / "mo"))
    return str(casa), str(projeto)


class TestNaoVazar:
    def test_saida_nao_traz_o_caminho_da_casa(self, ambiente, monkeypatch):
        casa, projeto = ambiente
        monkeypatch.setenv("USER", "ana")
        monkeypatch.setenv("USERNAME", "ana")
        saida = doutor.diagnosticar(casa="/home/ana", projeto=projeto)
        assert "/home/ana" not in saida
        assert CASA in saida or "ana" not in saida

    def test_saida_nao_traz_o_login(self, ambiente, monkeypatch):
        casa, projeto = ambiente
        monkeypatch.setenv("USER", "carlos")
        monkeypatch.setenv("USERNAME", "carlos")
        saida = doutor.diagnosticar(casa="/home/carlos", projeto=projeto)
        assert "carlos" not in saida
        assert USUARIO in saida or CASA in saida


class TestProximoPasso:
    def test_maquina_sem_censo_manda_rodar_o_censo(self, ambiente):
        casa, projeto = ambiente
        saida = doutor.diagnosticar(casa=casa, projeto=projeto)
        assert "maestro censo" in saida

    def test_sempre_diz_um_proximo_passo(self, ambiente):
        casa, projeto = ambiente
        saida = doutor.diagnosticar(casa=casa, projeto=projeto)
        assert "Proximo passo" in saida
        depois = saida.split("Proximo passo", 1)[1]
        assert "->" in depois and len(depois.strip()) > 10


class TestOndeProcurei:
    def test_diz_o_que_achou_e_o_que_nao(self, ambiente):
        casa, projeto = ambiente
        saida = doutor.diagnosticar(casa=casa, projeto=projeto)
        # a pasta de skills existe no fixture; a de agentes nao
        assert "skills" in saida
        assert "nao existe" in saida, (
            "o doutor precisa dizer o que NAO achou — metade dos relatos de "
            "'nao funcionou' e configuracao em outro lugar")

    def test_aguenta_casa_que_nao_existe(self, tmp_path, monkeypatch):
        monkeypatch.setenv("MAESTRO_OPEN_HOME", str(tmp_path / "mo"))
        saida = doutor.diagnosticar(casa=str(tmp_path / "nao-existe"),
                                    projeto=str(tmp_path))
        assert "Ambiente" in saida        # nao explodiu

    def test_nao_conserta_nada(self, ambiente):
        """O doutor le e imprime. Ferramenta que conserta sozinha sem avisar
        e ferramenta em que nao se confia."""
        casa, projeto = ambiente
        antes = set(os.listdir(casa))
        doutor.diagnosticar(casa=casa, projeto=projeto)
        assert set(os.listdir(casa)) == antes
