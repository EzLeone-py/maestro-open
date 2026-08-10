"""O mapa `pedido -> skill`, semeado pelo censo e editado por quem usa.

O censo descobre o que existe. A rota decide o que usar. Sao coisas diferentes
de proposito: a descoberta e' automatica, a decisao e' sua.

O arquivo nasce em `~/.maestro-open/rotas.json` e e' **seu**. O Maestro Open
so semeia a primeira versao a partir das descricoes das suas skills; dali em
diante quem manda e' o que voce escreveu. Rodar o censo de novo nao apaga o
que voce editou — so acrescenta rota para skill nova.
"""

import json
import os
import re
import unicodedata

from . import registro

VERSAO_FORMATO = 1
_NOME = "rotas.json"

# Palavras que nao ajudam a decidir nada. Duas familias:
# ligacao (de, para, the) e verbo generico (fazer, criar, gerar) — este segundo
# grupo e' o que mais estragava o mapa, porque toda descricao de skill comeca
# com "criar" ou "gerar" alguma coisa.
_VAZIAS = {
    # ligacao
    "de", "da", "do", "das", "dos", "em", "no", "na", "nos", "nas", "um", "uma",
    "para", "por", "com", "que", "se", "ao", "aos", "sua", "seu", "isso", "ele",
    "ela", "mais", "menos", "the", "and", "for", "with", "when", "this", "that",
    "your", "you", "any", "all", "not", "are", "its", "from", "into", "onto",
    # verbo e substantivo generico
    "usar", "use", "uso", "usado", "usada", "quando", "skill", "skills", "sempre",
    "todo", "toda", "todos", "todas", "qualquer", "fazer", "faz", "feito",
    "criar", "cria", "criacao", "gerar", "gera", "geracao", "montar", "monta",
    "ativar", "ativa", "trigger", "using", "used", "create", "creates", "make",
    "makes", "build", "builds", "generate", "generates", "should", "helps",
    "help", "want", "wants", "need", "needs", "user", "usuario", "pedido",
    "projeto", "arquivo", "arquivos", "novo", "nova", "outro", "outra",
    "conteudo", "trabalho", "coisa", "coisas", "tudo", "nada", "aqui", "onde",
    "esta", "este", "essa", "esse", "sobre", "entre", "cada", "pode", "deve",
    "ser", "sao", "tem", "vai", "ate", "bem", "mal", "muito", "pouco", "quer",
    "nao", "sim", "como", "porque", "depois", "antes", "agora", "ainda", "so",
    "ja", "la", "ca", "seja", "sendo", "foi", "era", "sera", "havia", "have",
    "has", "was", "will", "can", "may", "also", "than", "then", "there", "here",
}


def caminho():
    return os.path.join(registro.pasta(), _NOME)


def _sem_acento(texto):
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _palavras(texto):
    """Palavras aproveitaveis de um texto, sem acento e sem as vazias.

    Minimo de 3 letras — com 2 o mapa passou a casar "re" dentro de "preciso" e
    a sugerir qualquer coisa. Duas letras so passam se tiverem digito ("3d",
    "v2"), que ai e' termo tecnico de verdade.
    """
    texto = _sem_acento((texto or "").lower())
    saida = []
    for p in re.findall(r"[a-z0-9][a-z0-9\-]+", texto):
        if p in _VAZIAS:
            continue
        if len(p) >= 3 or any(c.isdigit() for c in p):
            saida.append(p)
    return saida


# Peso por origem. A ordem importa mais do que parece: ranquear so por raridade
# fez o mapa escolher "reve" e "une" em vez de "animacao", porque palavra rara
# costuma ser acidente de redacao, nao assunto. O assunto esta no comeco da
# descricao e no que a skill declara como disparo.
_PESO_DECLARADO = 4      # entre aspas, ou depois de "use quando"
_PESO_ASSUNTO = 3        # primeira frase da descricao: e' onde o tema aparece
_PESO_NOME = 2           # pedaco do nome da skill
_PESO_RESTO = 1          # resto da descricao

_ASSUNTO_PALAVRAS = 2    # quantas palavras uteis bastam para o assunto estar dito
_ASSUNTO_MAX = 200       # teto de caracteres, para descricao sem ponto final


def _assunto(desc):
    """A primeira frase da descricao — onde o tema esta declarado.

    Duas tentativas anteriores erraram aqui, e as duas de um jeito instrutivo:

    - contar caracteres puxava a frase de exemplo junto com a do assunto, e
      uma palavra acidental ("jabuticaba") empatava com a do tema ("pdf");
    - exigir um minimo de caracteres tinha o mesmo efeito em descricao curta.

    O que funciona e' contar PALAVRAS UTEIS: assim que a primeira frase ja
    disse duas coisas, ela basta. So descricao que comeca com meia frase
    puxa a seguinte.
    """
    if not desc:
        return ""
    corte, uteis = 0, 0
    for pedaco in re.split(r"(?<=[.!?\n])\s+", desc.strip()):
        corte += len(pedaco) + 1
        uteis += len(_palavras(pedaco))
        if uteis >= _ASSUNTO_PALAVRAS:
            break
    return desc[:min(corte, _ASSUNTO_MAX)]


def _candidatos(skill):
    """Todas as palavras que PODERIAM ser gatilho, com o peso da origem.

    Quem decide quais sobram e' `_escolher`, que precisa ver o conjunto inteiro
    para saber o que e' raro. Aqui so levantamos.
    """
    nome = skill.get("nome", "")
    desc = skill.get("descricao", "") or ""
    baixo = _sem_acento(desc.lower())

    peso = {}

    def por(palavras, valor):
        for p in palavras:
            if peso.get(p, 0) < valor:
                peso[p] = valor

    # 1) termos entre aspas: a skill esta dizendo "me chame assim"
    for aspas in re.findall(r"[\"'“‘]([^\"'”’]{2,40})[\"'”’]", desc):
        por(_palavras(aspas), _PESO_DECLARADO)

    # 2) o trecho depois de "use quando", "ativar quando", "trigger"
    m = re.search(r"(?:use quando|usar quando|use when|trigger[:s]?|ativar quando|"
                  r"ativa[r]? em|use sempre que|use this when)(.{0,240})", baixo)
    if m:
        por(_palavras(m.group(1)), _PESO_DECLARADO)

    # 3) o resto da descricao
    por(_palavras(desc), _PESO_RESTO)

    # 4) o nome, quebrado nos hifens
    por(_palavras(nome.replace("-", " ")), _PESO_NOME)

    # 5) a primeira frase: onde o assunto realmente esta
    por(_palavras(_assunto(desc)), _PESO_ASSUNTO)

    return peso


QUANTOS_GATILHOS = 6


def _escolher(candidatos_por_skill):
    """Fica com os gatilhos que de fato DISTINGUEM uma skill das outras.

    O problema real, visto numa maquina com 210 skills: a palavra "site"
    aparecia em 60 delas. Um pedido com "site" empatava as 60 e o mapa nao
    decidia nada. Palavra comum nao e' gatilho — e' ruido.

    Entao a nota de cada palavra e' `peso da origem / quantas skills a usam`.
    Palavra que so uma skill usa vale muito; palavra que meio mundo usa vale
    quase nada. E o mesmo raciocinio do TF-IDF, escrito a mao porque o projeto
    nao tem dependencia.
    """
    frequencia = {}
    for peso in candidatos_por_skill.values():
        for p in peso:
            frequencia[p] = frequencia.get(p, 0) + 1

    total = len(candidatos_por_skill)
    # Palavra em mais de um quinto das skills nao distingue nada ("site" estava
    # em 60 de 210). Sai da lista, mesmo vindo do nome.
    teto = max(3, total // 5)

    escolhidos = {}
    for nome, peso in candidatos_por_skill.items():
        # Ordena por PESO primeiro e raridade depois. Invertido, o mapa escolhe
        # o acidente raro em vez do assunto.
        notas = sorted(peso.items(),
                       key=lambda kv: (-kv[1], frequencia[kv[0]], kv[0]))
        bons = [p for p, _ in notas if frequencia[p] <= teto][:QUANTOS_GATILHOS]
        escolhidos[nome] = bons or [p for p, _ in notas[:1]]
    return escolhidos


def semear(reg, existentes=None):
    """Monta as rotas a partir do registro, preservando o que ja foi editado."""
    existentes = existentes or {}
    ja = {r.get("use"): r for r in existentes.get("rotas", []) if r.get("use")}

    skills = reg.get("achados", {}).get("skills", [])
    porNome = {s.get("nome"): s for s in skills if s.get("nome")}

    # A escolha precisa ver TODAS as skills para saber o que e' raro — inclusive
    # as que voce ja editou, senao a conta de frequencia sai torta.
    pool = {nome: _candidatos(s) for nome, s in porNome.items()}
    escolhidos = _escolher(pool)

    rotas = [ja[n] for n in porNome if n in ja]          # o que voce escreveu vence
    for nome in porNome:
        if nome in ja:
            continue
        gatilhos = escolhidos.get(nome) or []
        if not gatilhos:
            continue
        rotas.append({
            "use": nome,
            "quando": gatilhos,
            "porque": (porNome[nome].get("descricao") or "")[:120],
            "semeado": True,
        })

    for nome, rota in ja.items():
        if not any(r.get("use") == nome for r in rotas):
            rotas.append(rota)              # skill sumiu, mas a rota e' sua

    rotas.sort(key=lambda r: r.get("use", ""))
    return {
        "versao_formato": VERSAO_FORMATO,
        "explicacao": "Este arquivo e seu. 'quando' sao as palavras que disparam "
                      "a skill em 'use'. Apague, edite e acrescente a vontade — "
                      "rodar o censo de novo nao desfaz o que voce escreveu.",
        "rotas": rotas,
        "padrao": existentes.get("padrao"),
    }


def gravar(mapa):
    destino = caminho()
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    temporario = destino + ".parcial"
    with open(temporario, "w", encoding="utf-8") as f:
        json.dump(mapa, f, ensure_ascii=False, indent=1)
    os.replace(temporario, destino)
    return destino


def ler():
    if not os.path.isfile(caminho()):
        return None
    with open(caminho(), encoding="utf-8") as f:
        return json.load(f)


def rotar(pedido, mapa=None):
    """Devolve as rotas que combinam com o pedido, da mais forte para a mais fraca.

    Pontuacao simples e explicavel de proposito: cada gatilho que aparece no
    pedido vale 1, e gatilho de palavra inteira vale 2. Quem usa precisa
    conseguir prever por que uma rota ganhou — modelo esperto e opaco aqui
    seria pior.
    """
    mapa = mapa or ler() or {"rotas": []}
    palavras = _palavras(pedido)
    inteiras = set(palavras)

    placar = []
    for rota in mapa.get("rotas", []):
        pontos, bateram = 0, []
        for g in rota.get("quando", []):
            if g in inteiras:
                pontos += 2                       # palavra inteira: certeza
                bateram.append(g)
            elif len(g) >= 5 and any(len(p) >= 5 and p[:5] == g[:5] for p in palavras):
                # Mesmo comeco de 5 letras. E' o que liga "animar" a "animacao"
                # e "instalar" a "instalacao" — familias da mesma palavra que
                # nenhuma das duas e' prefixo da outra. Exigir 5 letras impede
                # que "re" case dentro de "preciso".
                pontos += 1
                bateram.append(g)
        if pontos:
            placar.append({"use": rota.get("use"), "pontos": pontos,
                           "bateram": bateram, "porque": rota.get("porque", "")})

    placar.sort(key=lambda r: (-r["pontos"], r["use"]))
    return placar
