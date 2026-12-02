"""Roda os coletores e grava no banco.

Uso: python coletar.py [fonte ...] [--cidade "São Paulo"]
Ex.: python coletar.py exemplo csv
"""
import argparse
import db
from coletores import COLETORES

p = argparse.ArgumentParser()
p.add_argument("fontes", nargs="*", default=list(COLETORES))
p.add_argument("--cidade", default="São Paulo")
p.add_argument("--limpar-exemplo", action="store_true", help="apaga os dados simulados")
a = p.parse_args()

if a.limpar_exemplo:
    con = db.conectar()
    with con:
        con.execute("DELETE FROM anuncios WHERE fonte='exemplo'")
    print("dados simulados removidos")

for nome in a.fontes:
    n = db.salvar(COLETORES[nome](a.cidade))
    print(f"{nome}: {n} anúncios salvos")
