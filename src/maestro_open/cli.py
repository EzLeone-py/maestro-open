"""O comando `maestro`.

    maestro censo      le o que voce tem e grava o registro
    maestro rotas      semeia e mostra o mapa pedido -> skill
    maestro rotar      testa um pedido contra o mapa
    maestro redigir    tira dado pessoal de um texto ou do registro
    maestro versao

Sem argumento, explica o que fazer. Nada aqui manda dado pela rede.
"""

import argparse
import json
import sys

from . import censo, registro, rotas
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
