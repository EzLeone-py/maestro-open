"""O comando `maestro`.

    maestro censo      le o que voce tem e grava o registro
    maestro adapt      escreve o que a sua IA precisa saber
    maestro doutor     diagnostico do ambiente (ja sai redigido)
    maestro rotas      semeia e mostra o mapa pedido -> skill
    maestro rotar      testa um pedido contra o mapa
    maestro redigir    tira dado pessoal de um texto ou do registro
    maestro --versao

Sem argumento, explica o que fazer. Nada aqui manda dado pela rede.
"""

import argparse
import json
import os
import sys

from . import adaptadores, censo, doutor, registro, rotas
from . import redigir as _redigir

VERSAO = "0.1.0"

_LARANJA = "\033[38;5;208m"
_CINZA = "\033[90m"
_FIM = "\033[0m"


def _cor(texto, cor):
    if not sys.stdout.isatty():
        return texto
    return cor + texto + _FIM


def _titulo(texto):
    print("\n" + _cor(texto, _LARANJA))


def cmd_censo(args):
    reg = censo.levantar()
    destino = registro.gravar(reg)

    _titulo("O que voce tem")
    print(registro.resumo(reg))
    print("\n" + _cor("registro: " + destino, _CINZA))

    if args.detalhe:
        _titulo("Detalhe")
        print(json.dumps(reg["achados"], ensure_ascii=False, indent=1))

    total = sum(reg["contagens"].values())
    if total == 0:
        print("\nNao achei nada. Isso costuma ser um destes:")
        print("  - voce ainda nao instalou skill nenhuma (normal no comeco)")
        print("  - sua IA guarda a configuracao em outro lugar")
        print("  Conte o seu caso em: github.com/EzLeone-py/maestro-open/issues")
    return 0


def cmd_adapt(args):
    reg = registro.ler()
    if reg is None:
        print("Ainda nao ha registro. Rode primeiro:  maestro censo")
        return 1
    mapa = rotas.ler() or rotas.semear(reg)

    casa = os.path.expanduser("~")
    projeto = os.getcwd()

    if args.ia:
        alvos = []
        for nome in args.ia:
            a = adaptadores.por_nome(nome)
            if a is None:
                conhecidas = ", ".join(x.nome for x in adaptadores.TODOS)
                print(f"Nao conheco a IA '{nome}'. Conheco: {conhecidas}")
                return 1
            alvos.append(a)
    elif args.todas:
        alvos = adaptadores.detectados(casa, projeto)
        if not alvos:
            print("Nao achei nenhuma das IAs que eu sei configurar nesta maquina.")
            print("  Conheco: " + ", ".join(a.nome for a in adaptadores.TODOS))
            print("  Para escrever mesmo assim:  maestro adapt --ia claude")
            return 1
    else:
        _titulo("Escolha para qual IA escrever")
        achados = adaptadores.detectados(casa, projeto)
        for a in adaptadores.TODOS:
            marca = "encontrada" if a in achados else _cor("nao vi por aqui", _CINZA)
            print(f"  {a.nome:<10} {a.arquivo:<28} {marca}")
        print("\n  maestro adapt --todas          escreve para as encontradas")
        print("  maestro adapt --ia claude      escreve so para uma")
        return 0

    _titulo("Escrevendo")
    for a in alvos:
        destino, acao = a.escrever(reg, mapa, casa, projeto)
        print(f"  {a.nome:<10} {acao:<10} {destino}")
    print("\n" + _cor("So o trecho entre os marcadores MAESTRO-OPEN foi tocado. "
                      "O que voce escreveu continua onde estava.", _CINZA))
    return 0


def cmd_doutor(args):
    print(doutor.diagnosticar())
    return 0


def cmd_rotas(args):
    reg = registro.ler()
    if reg is None:
        print("Ainda nao ha registro. Rode primeiro:  maestro censo")
        return 1

    mapa = rotas.semear(reg, rotas.ler() or {})
    destino = rotas.gravar(mapa)

    _titulo("Mapa de rotas")
    if not mapa["rotas"]:
        print("  nenhuma rota — o censo nao achou skill com descricao aproveitavel")
    for rota in mapa["rotas"][:args.limite]:
        marca = " " if rota.get("semeado") else "*"
        print("  {} {:<28} {}".format(marca, rota["use"], ", ".join(rota["quando"][:5])))
    if len(mapa["rotas"]) > args.limite:
        print("  ... e mais {}".format(len(mapa["rotas"]) - args.limite))

    print("\n" + _cor("arquivo: " + destino, _CINZA))
    print(_cor("* = rota que voce editou. Sem marca = semeada, pode mudar.", _CINZA))
    return 0


def cmd_rotar(args):
    pedido = " ".join(args.pedido)
    achados = rotas.rotar(pedido)

    _titulo(f'Para: "{pedido}"')
    if not achados:
        print("  nenhuma rota bateu.")
        print("  Edite " + rotas.caminho() + " e acrescente o gatilho que faltou.")
        return 0
    for r in achados[:args.limite]:
        print("  {:>3}  {:<28} {}".format(r["pontos"], r["use"], ", ".join(r["bateram"])))
    return 0


def cmd_redigir(args):
    if args.registro:
        reg = registro.ler()
        if reg is None:
            print("Ainda nao ha registro. Rode primeiro:  maestro censo")
            return 1
        print(json.dumps(_redigir.redigir_estrutura(reg), ensure_ascii=False, indent=1))
        return 0

    texto = sys.stdin.read() if args.texto == ["-"] else " ".join(args.texto)
    if not texto.strip():
        print("Nada para redigir. Use:  maestro redigir \"texto\"   ou   ... | maestro redigir -")
        return 1
    print(_redigir.redigir(texto))
    return 0


def montar():
    p = argparse.ArgumentParser(
        prog="maestro",
        description="Le o que voce ja tem de IA e se molda a isso.",
        epilog="Nada aqui manda dado pela rede. github.com/EzLeone-py/maestro-open")
    p.add_argument("--versao", action="version", version="maestro-open " + VERSAO)
    sub = p.add_subparsers(dest="comando")

    c = sub.add_parser("censo", help="le o que voce tem e grava o registro")
    c.add_argument("--detalhe", action="store_true", help="mostra tudo que foi achado")
    c.set_defaults(func=cmd_censo)

    a = sub.add_parser("adapt", help="escreve o que sua IA precisa saber")
    a.add_argument("--ia", nargs="+", metavar="NOME",
                   help="claude, codex, cursor ou gemini")
    a.add_argument("--todas", action="store_true",
                   help="escreve para todas as IAs encontradas na maquina")
    a.set_defaults(func=cmd_adapt)

    dr = sub.add_parser("doutor", help="diagnostico do ambiente, pronto para colar numa issue")
    dr.set_defaults(func=cmd_doutor)

    r = sub.add_parser("rotas", help="semeia e mostra o mapa pedido -> skill")
    r.add_argument("--limite", type=int, default=20)
    r.set_defaults(func=cmd_rotas)

    t = sub.add_parser("rotar", help="testa um pedido contra o mapa")
    t.add_argument("pedido", nargs="+")
    t.add_argument("--limite", type=int, default=5)
    t.set_defaults(func=cmd_rotar)

    d = sub.add_parser("redigir", help="tira dado pessoal de um texto")
    d.add_argument("texto", nargs="*", default=["-"])
    d.add_argument("--registro", action="store_true", help="redige o registro inteiro")
    d.set_defaults(func=cmd_redigir)

    return p


def main(argv=None):
    p = montar()
    args = p.parse_args(argv)
    if not getattr(args, "func", None):
        p.print_help()
        return 0
    try:
        return args.func(args)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
