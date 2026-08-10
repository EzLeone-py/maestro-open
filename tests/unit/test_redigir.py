"""Testes da peca de seguranca.

Estes sao os testes mais importantes do projeto: se `redigir` falhar, alguem
cola um registro numa issue publica e vaza o proprio nome, os proprios projetos
ou uma chave. Por isso aqui se testa o que DEVE sumir e tambem o que NAO pode
sumir — redigir demais quebra a utilidade tanto quanto redigir de menos.
"""

from maestro_open.redigir import CASA, EMAIL, SEGREDO, USUARIO, redigir, redigir_estrutura


def r(texto):
    """Redige fixando usuario e casa, para o teste nao depender da maquina."""
    return redigir(texto, usuario="ana", casa="/home/ana")


class TestCaminho:
    def test_casa_de_quem_roda(self):
        assert r("/home/ana/projetos/loja") == CASA + "/projetos/loja"

    def test_casa_no_windows(self):
        saida = redigir(r"C:\Users\ana\Documentos", usuario="ana", casa=r"C:\Users\ana")
        assert saida == CASA + r"\Documentos"

    def test_casa_de_outro_usuario(self):
        assert "carlos" not in r("erro em /home/carlos/app/main.py")
        assert CASA in r("erro em /home/carlos/app/main.py")

    def test_casa_do_mac(self):
        assert "joao" not in r("/Users/joao/Library/Caches")


class TestUsuario:
    def test_login_solto_some(self):
        assert r("o usuario ana rodou o comando") == "o usuario " + USUARIO + " rodou o comando"

    def test_nao_corta_dentro_de_outra_palavra(self):
        # "ana" dentro de "banana" precisa sobreviver, senao a saida vira sopa
        assert r("comprei uma banana") == "comprei uma banana"

    def test_nome_curto_demais_e_ignorado(self):
        # com 2 letras o risco de estragar o texto e' maior que o de vazar
        assert redigir("eu vi o ze hoje", usuario="ze", casa="/home/ze") == "eu vi o ze hoje"


class TestSegredo:
    def test_chave_openai(self):
        assert r("OPENAI_API_KEY=sk-proj-abcdefghij1234567890") .endswith(SEGREDO)

    def test_token_github(self):
        assert SEGREDO in r("token: ghp_abcdefghijklmnopqrstuvwxyz0123456789")

    def test_chave_aws(self):
        assert SEGREDO in r("AKIAIOSFODNN7EXAMPLE")

    def test_jwt(self):
        jwt = ("eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0."
               "dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U")
        assert SEGREDO in r(jwt)

    def test_palavra_comprida_comum_nao_vira_segredo(self):
        # sem isso, qualquer identificador longo do codigo da pessoa sumiria
        assert r("responsabilidade compartilhada") == "responsabilidade compartilhada"


class TestEmail:
    def test_email_some(self):
        assert r("escreva para ana@empresa.com.br") == "escreva para " + EMAIL

    def test_email_vem_antes_do_usuario(self):
        # se o usuario fosse trocado primeiro, sobraria "<usuario>@empresa.com"
        assert r("ana@empresa.com") == EMAIL


class TestEstrutura:
    def test_percorre_dicionario_e_lista(self):
        dado = {"caminho": "/home/ana/x", "itens": ["/home/ana/y", {"e": "ana@x.com"}]}
        saida = redigir_estrutura(dado, usuario="ana", casa="/home/ana")
        assert saida["caminho"] == CASA + "/x"
        assert saida["itens"][0] == CASA + "/y"
        assert saida["itens"][1]["e"] == EMAIL

    def test_redige_tambem_a_chave_do_dicionario(self):
        saida = redigir_estrutura({"/home/ana/p": 1}, usuario="ana", casa="/home/ana")
        assert list(saida) == [CASA + "/p"]

    def test_numero_e_booleano_passam_intactos(self):
        saida = redigir_estrutura({"n": 42, "b": True, "z": None},
                                  usuario="ana", casa="/home/ana")
        assert saida == {"n": 42, "b": True, "z": None}


class TestBordas:
    def test_texto_vazio(self):
        assert r("") == ""
        assert redigir(None) is None

    def test_texto_sem_nada_sensivel_nao_muda(self):
        texto = "rodei o censo e apareceram 12 skills"
        assert r(texto) == texto
