"""Testes do mapa de rotas.

O que estes testes protegem sao decisoes que ja custaram uma reescrita:

  - palavra generica ("site" em 60 skills) nao pode virar gatilho
  - palavra rara e acidental ("une", "reve") nao pode ganhar do assunto
  - fragmento curto nao pode casar dentro de outra palavra
  - o que a pessoa editou a mao nunca e' sobrescrito pelo censo
"""

from maestro_open import rotas


def skill(nome, descricao=""):
    return {"nome": nome, "descricao": descricao}


def registro_com(*skills):
    return {"achados": {"skills": list(skills)}}


class TestPalavras:
    def test_tira_acento(self):
        assert "animacao" in rotas._palavras("animação")

    def test_ignora_fragmento_de_duas_letras(self):
        assert "re" not in rotas._palavras("re preciso")

    def test_aceita_duas_letras_com_digito(self):
        assert "3d" in rotas._palavras("cena 3d")

    def test_tira_verbo_generico(self):
        # "criar" e "fazer" aparecem em quase toda descricao; nao decidem nada
        assert rotas._palavras("criar e fazer um flyer") == ["flyer"]


class TestEscolhaDeGatilho:
    def test_palavra_em_muitas_skills_e_descartada(self):
        # "site" em todas: nao distingue nenhuma
        skills = [skill(f"site-{i}", "site para cliente") for i in range(30)]
        skills.append(skill("motion", "animação web e transição"))
        mapa = rotas.semear(registro_com(*skills))
        motion = [r for r in mapa["rotas"] if r["use"] == "motion"][0]
        assert "site" not in motion["quando"]
        assert "animacao" in motion["quando"]

    def test_assunto_ganha_de_palavra_rara(self):
        # "jabuticaba" e' raro mas acidental; "pdf" e' o assunto e esta no comeco
        s = skill("gerador-pdf", "Gera PDF de proposta. Exemplo com jabuticaba no rodape.")
        outras = [skill(f"x-{i}", "outra coisa qualquer") for i in range(10)]
        mapa = rotas.semear(registro_com(s, *outras))
        gat = [r for r in mapa["rotas"] if r["use"] == "gerador-pdf"][0]["quando"]
        assert gat.index("pdf") < gat.index("jabuticaba")

    def test_termo_entre_aspas_tem_prioridade(self):
        s = skill("x", 'Faz coisas. Ativar quando o pedido disser "carrossel".')
        outras = [skill(f"y-{i}", "outra") for i in range(10)]
        mapa = rotas.semear(registro_com(s, *outras))
        assert "carrossel" in [r for r in mapa["rotas"] if r["use"] == "x"][0]["quando"]


class TestRotar:
    def mapa(self):
        return {"rotas": [
            {"use": "pdf", "quando": ["pdf", "proposta"]},
            {"use": "motion", "quando": ["animar", "parallax"]},
            {"use": "mobile", "quando": ["celular"]},
        ]}

    def test_palavra_inteira_vale_dois(self):
        r = rotas.rotar("quero um pdf", self.mapa())
        assert r[0]["use"] == "pdf" and r[0]["pontos"] == 2

    def test_dois_gatilhos_somam(self):
        r = rotas.rotar("pdf de proposta", self.mapa())
        assert r[0]["pontos"] == 4

    def test_familia_da_mesma_palavra_bate_por_prefixo(self):
        # "animar" no mapa x "animacao" no pedido: nenhuma e' prefixo da outra
        r = rotas.rotar("preciso de animacao", self.mapa())
        assert r and r[0]["use"] == "motion"

    def test_fragmento_curto_nao_casa_dentro_de_palavra(self):
        # "pdf" nao pode aparecer por causa de outra palavra qualquer
        assert rotas.rotar("preciso de um relatorio", self.mapa()) == []

    def test_pedido_sem_nada_conhecido_devolve_vazio(self):
        assert rotas.rotar("xyzabc", self.mapa()) == []

    def test_ordena_do_mais_forte_para_o_mais_fraco(self):
        r = rotas.rotar("pdf proposta celular", self.mapa())
        assert [x["use"] for x in r] == ["pdf", "mobile"]


class TestPreservaEdicao:
    def test_rota_editada_a_mao_nao_e_sobrescrita(self):
        minha = {"rotas": [{"use": "motion", "quando": ["meu-gatilho"]}]}
        mapa = rotas.semear(registro_com(skill("motion", "animação web")), minha)
        motion = [r for r in mapa["rotas"] if r["use"] == "motion"][0]
        assert motion["quando"] == ["meu-gatilho"]
        assert "semeado" not in motion

    def test_rota_de_skill_que_sumiu_continua_no_mapa(self):
        minha = {"rotas": [{"use": "skill-que-desinstalei", "quando": ["x"]}]}
        mapa = rotas.semear(registro_com(skill("outra", "outra coisa")), minha)
        assert any(r["use"] == "skill-que-desinstalei" for r in mapa["rotas"])
