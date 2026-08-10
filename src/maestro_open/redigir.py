"""Tira dado pessoal de texto antes de ele sair da maquina.

Esta e a peca de seguranca do projeto. Por isso ela **nao importa nada do
resto do Maestro Open** — precisa ser lida, entendida e testada sozinha por
quem quiser conferir se e' confiavel. Nao adicione import daqui para dentro.

O que ela troca:

    C:\\Users\\ana\\projetos   ->  <casa>\\projetos
    /home/ana/projetos        ->  <casa>/projetos
    ana                       ->  <usuario>        (o nome de login)
    ana@empresa.com           ->  <email>
    sk-abc123...              ->  <segredo>

O que ela NAO faz: adivinhar nome proprio no meio de uma frase. Redigir texto
livre com seguranca e' problema em aberto, e prometer isso seria mentira. Ela
cobre o que aparece em caminho, configuracao e saida de erro — que e' de onde
o vazamento realmente vem.
"""

import os
import re

CASA = "<casa>"
USUARIO = "<usuario>"
EMAIL = "<email>"
SEGREDO = "<segredo>"

# Chaves e tokens com formato reconhecivel. Prefixo + tamanho minimo, para nao
# transformar qualquer palavra comprida em <segredo>.
_SEGREDOS = [
    re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}"),          # OpenAI e parecidos
    re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{16,}"),      # Anthropic
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),      # GitHub
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),              # AWS
    re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}"),         # Google
    re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}"),   # Slack
    re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"),  # JWT
]

_EMAIL = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")

# Caminho de casa de OUTROS usuarios, nao so o de quem roda.
_CASAS_ALHEIAS = [
    re.compile(r"[A-Za-z]:\\Users\\[^\\/:*?\"<>|\r\n]+", re.IGNORECASE),
    re.compile(r"/home/[^/\s:]+"),
    re.compile(r"/Users/[^/\s:]+"),
]


def _nome_de_usuario():
    """O login de quem esta rodando. Vazio se nao der para saber."""
    for chave in ("USER", "USERNAME", "LOGNAME"):
        v = os.environ.get(chave)
        if v and v.strip():
            return v.strip()
    try:
        return os.path.basename(os.path.expanduser("~")) or ""
    except Exception:
        return ""


def redigir(texto, usuario=None, casa=None):
    """Devolve o texto sem caminho de casa, nome de usuario, e-mail nem chave.

    `usuario` e `casa` existem para o teste poder fixar valores e nao depender
    da maquina onde roda.
    """
    if not texto:
        return texto

    usuario = _nome_de_usuario() if usuario is None else usuario
    casa = os.path.expanduser("~") if casa is None else casa

    # 1) Segredo primeiro: antes que outra regra parta a string no meio.
    for padrao in _SEGREDOS:
        texto = padrao.sub(SEGREDO, texto)

    # 2) E-mail antes do usuario, senao "ana@x.com" viraria "<usuario>@x.com".
    texto = _EMAIL.sub(EMAIL, texto)

    # 3) A casa de quem roda, nas duas formas de barra.
    if casa:
        for forma in {casa, casa.replace("\\", "/"), casa.replace("/", "\\")}:
            if forma:
                texto = texto.replace(forma, CASA)

    # 4) Casa de outros usuarios que apareca no texto.
    for padrao in _CASAS_ALHEIAS:
        texto = padrao.sub(CASA, texto)

    # 5) O login solto, so como palavra inteira. Nome curto demais viraria
    #    ruido — trocar "ana" dentro de "banana" seria pior que nao trocar.
    if usuario and len(usuario) >= 3:
        texto = re.sub(r"(?<![A-Za-z0-9_])" + re.escape(usuario) + r"(?![A-Za-z0-9_])",
                       USUARIO, texto)

    return texto


def redigir_estrutura(dado, usuario=None, casa=None):
    """Mesma coisa, mas percorrendo dicionario e lista — inclusive as chaves."""
    if isinstance(dado, str):
        return redigir(dado, usuario, casa)
    if isinstance(dado, dict):
        return {redigir(str(k), usuario, casa): redigir_estrutura(v, usuario, casa)
                for k, v in dado.items()}
    if isinstance(dado, (list, tuple)):
        tipo = type(dado)
        return tipo(redigir_estrutura(v, usuario, casa) for v in dado)
    return dado
