"""As fronteiras entre modulos, como teste.

O `AGENTS.md` diz que `censo.py` nao conhece adaptador, que adaptador nao le
disco, que so `registro.py` toca no arquivo do registro e que `redigir.py` nao
importa nada do projeto.

Regra escrita em documento e recomendacao. Regra com teste e contrato.

Estes testes existem porque o projeto foi feito para ser mexido por agentes de
IA de modelos diferentes, e a coisa mais facil do mundo e um deles "resolver" um
problema importando o modulo errado. Aqui isso reprova o PR.

A conferencia e feita lendo a arvore sintatica (`ast`), sem importar nada: e
mais confiavel que procurar texto e nao executa codigo de terceiro.
"""

import ast
from pathlib import Path

FONTE = Path(__file__).resolve().parents[2] / "src" / "maestro_open"


def importados(caminho):
    """Todo modulo que este arquivo importa, absoluto e relativo."""
    arvore = ast.parse(caminho.read_text(encoding="utf-8"), filename=str(caminho))
    nomes = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            for a in no.names:
                nomes.add(a.name.split(".")[0])
        elif isinstance(no, ast.ImportFrom):
            if no.level:                       # from . import x  /  from .base import y
                if no.module:
                    nomes.add(no.module.split(".")[0])
                for a in no.names:
                    nomes.add(a.name)
            elif no.module:
                nomes.add(no.module.split(".")[0])
    return nomes


def chamadas(caminho):
    """Nomes de funcao chamados no arquivo, incluindo `os.path.isfile`."""
    arvore = ast.parse(caminho.read_text(encoding="utf-8"), filename=str(caminho))
    saida = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Call):
            f = no.func
            if isinstance(f, ast.Name):
                saida.add(f.id)
            elif isinstance(f, ast.Attribute):
                partes = []
                atual = f
                while isinstance(atual, ast.Attribute):
                    partes.append(atual.attr)
                    atual = atual.value
                if isinstance(atual, ast.Name):
                    partes.append(atual.id)
                saida.add(".".join(reversed(partes)))
    return saida


class TestFronteiras:
    def test_censo_nao_conhece_adaptador(self):
        """O censo descobre e devolve. Quem traduz e outro."""
        assert "adaptadores" not in importados(FONTE / "censo.py")

    def test_censo_nao_grava_arquivo(self):
        """Quem grava e o registro.py. Um dono por arquivo.

        Conferido pela arvore sintatica, nao por procura de texto: o que importa
        e o MODO com que `open` foi chamado, e isso so o `ast` responde direito.
        """
        arvore = ast.parse((FONTE / "censo.py").read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if not isinstance(no, ast.Call):
                continue
            nome = getattr(no.func, "id", None) or getattr(no.func, "attr", None)

            if nome == "open":
                # 2o posicional ou `mode=`: qualquer coisa que nao seja leitura reprova
                modo = None
                if len(no.args) > 1 and isinstance(no.args[1], ast.Constant):
                    modo = no.args[1].value
                for k in no.keywords:
                    if k.arg == "mode" and isinstance(k.value, ast.Constant):
                        modo = k.value.value
                assert modo in (None, "r", "rb", "rt"), (
                    f"censo abriu arquivo em modo '{modo}' — ele so pode LER")

            assert nome not in ("mkdir", "makedirs", "replace", "rename", "unlink"), (
                f"censo chamou {nome}(): ele nao mexe no disco, so le")

    def test_redigir_nao_importa_nada_do_projeto(self):
        """E a peca de seguranca: precisa ser lida e testada sozinha.

        Quem quiser conferir se o redator e confiavel tem que conseguir ler um
        arquivo so. Cada import daqui para dentro e mais um arquivo para auditar.
        """
        do_projeto = importados(FONTE / "redigir.py") & {
            "censo", "registro", "rotas", "cli", "adaptadores", "maestro_open"}
        assert not do_projeto, f"redigir importou do projeto: {do_projeto}"

    def test_adaptadores_nao_leem_disco_atras_de_skill(self):
        """Adaptador recebe o registro pronto. Se ele varrer, sao duas verdades."""
        for arq in (FONTE / "adaptadores").glob("*.py"):
            imp = importados(arq)
            assert "censo" not in imp, f"{arq.name} chama o censo"
            texto = arq.read_text(encoding="utf-8")
            assert "listdir" not in texto and "rglob" not in texto, (
                f"{arq.name} esta varrendo o disco — o registro ja vem pronto")

    def test_so_o_registro_grava_o_registro(self):
        """Dois lugares decidindo o formato acabam discordando um dia."""
        for arq in FONTE.rglob("*.py"):
            if arq.name in ("registro.py", "rotas.py"):
                continue          # rotas grava o PROPRIO arquivo, nao o registro
            texto = arq.read_text(encoding="utf-8")
            assert "registro.json" not in texto, (
                f"{arq.name} cita registro.json — so registro.py conhece esse nome")


class TestDependenciaZero:
    """A regra que define o projeto: so biblioteca padrao."""

    PADRAO = {
        "argparse", "ast", "json", "os", "re", "ssl", "sys", "time", "typing",
        "unicodedata", "urllib", "pathlib", "datetime", "shutil", "zipfile",
        "struct", "hashlib", "io", "collections", "itertools", "functools",
        "textwrap", "subprocess", "tempfile", "glob", "math", "string",
    }

    def test_nenhum_import_de_terceiro(self):
        proprios = {"maestro_open", "censo", "registro", "rotas", "redigir",
                    "adaptadores", "base", "claude", "codex", "cursor", "gemini",
                    "cli", "Adaptador", "Claude", "Codex", "Cursor", "Gemini",
                    "TODOS", "por_nome", "detectados"}
        for arq in FONTE.rglob("*.py"):
            fora = importados(arq) - self.PADRAO - proprios
            assert not fora, (
                f"{arq.relative_to(FONTE)} importa de terceiro: {fora}. "
                "O projeto e dependencia zero — ver README, 'Por que dependencia zero'.")


class TestTamanho:
    def test_nenhum_arquivo_gigante(self):
        """Arquivo que cresce demais esta fazendo coisa demais.

        Nao e' estetica: arquivo grande e' arquivo que ninguem le inteiro antes
        de mexer, e e' onde as fronteiras acima comecam a vazar.
        """
        for arq in FONTE.rglob("*.py"):
            linhas = len(arq.read_text(encoding="utf-8").splitlines())
            assert linhas < 400, (
                f"{arq.relative_to(FONTE)} tem {linhas} linhas. "
                "Passou de 400: provavelmente da para separar.")
