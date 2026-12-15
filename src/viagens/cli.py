"""CLI do ARA 527 — Viagens."""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import analisar, carregar, checklist, demo_roteiro, grafico_svg, mala
from .server import PORTA, servir


def _mostrar(a: dict) -> None:
    print(f"{a['titulo']} — {a['inicio']} → {a['fim']}")
    print(f"{a['dias']} dias · {a['noites']} noites · cidades: {', '.join(a['cidades'])}")
    print(f"Distância dos trechos (linha reta): {a['distancia_km']} km")
    for chave, rotulo in (("transporte", "Transporte"), ("hospedagem", "Hospedagem"),
                          ("atividades", "Atividades"), ("alimentacao", "Alimentação")):
        print(f"  {rotulo:<12} R$ {a['categorias'][chave]:>9.2f}")
    print(f"  {'Total':<12} R$ {a['total']:>9.2f}  (R$ {a['por_dia']:.2f}/dia)")
    if a["saldo_teto"] is not None:
        print(f"  Teto R$ {a['teto']:.2f} → saldo R$ {a['saldo_teto']:.2f}")
    for aviso in a["avisos"]:
        print(f"  ⚠ {aviso}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="ara527", description="ARA 527 — Viagens (local e privado)")
    p.add_argument("--version", action="version", version=f"ara527 {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração offline com roteiro de exemplo")
    r = sub.add_parser("roteiro", help="analisa um roteiro JSON seu")
    r.add_argument("arquivo")
    r.add_argument("--json", action="store_true")
    m = sub.add_parser("mala", help="lista de mala por dias/clima")
    m.add_argument("--dias", type=int, default=7)
    m.add_argument("--clima", default="ameno", choices=("quente", "ameno", "frio"))
    c = sub.add_parser("checklist", help="documentos e itens essenciais")
    c.add_argument("--internacional", action="store_true")
    g = sub.add_parser("grafico", help="gera assets/grafico.svg (ou o arquivo dado)")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help=f"interface web em 127.0.0.1:{PORTA}")
    s.add_argument("--porta", type=int, default=PORTA)
    args = p.parse_args(argv)

    if args.comando == "demo":
        _mostrar(analisar(demo_roteiro()))
        print("Mala (10 dias, ameno): " + ", ".join(
            f"{i['quantidade']}× {i['item']}" for i in mala(10, "ameno")[:4]) + " …")
    elif args.comando == "roteiro":
        a = analisar(carregar(args.arquivo))
        print(json.dumps(a, ensure_ascii=False, indent=2)) if args.json else _mostrar(a)
    elif args.comando == "mala":
        for i in mala(args.dias, args.clima):
            print(f"{i['quantidade']:>2}× {i['item']}")
    elif args.comando == "checklist":
        for item in checklist(args.internacional):
            print(f"☐ {item}")
    elif args.comando == "grafico":
        with open(args.arquivo, "w", encoding="utf-8") as f:
            f.write(grafico_svg(analisar(demo_roteiro())))
        print(f"gráfico escrito em {args.arquivo}")
    elif args.comando == "serve":
        servir(args.porta)
    else:
        p.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
