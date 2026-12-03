"""Municípios da Grande São Paulo (sem a capital), via QuintoAndar.

Cada município é uma área; os com muitos anúncios são divididos por bairro
("Município · Bairro"). Todos ficam no mercado cidade='São Paulo'.
"""
import time
from collections import Counter

import db
from . import quintoandar as qa

SUBREGIOES = {
    "Baixada Santista": ["Santos", "Bertioga", "Cubatão", "Guarujá", "Itanhaém", "Mongaguá", "Peruíbe", "Praia Grande", "São Vicente"],
    "GSP Norte": ["Caieiras", "Cajamar", "Francisco Morato", "Franco da Rocha", "Mairiporã"],
    "GSP Leste": ["Arujá", "Biritiba Mirim", "Ferraz de Vasconcelos", "Guararema", "Guarulhos",
                  "Itaquaquecetuba", "Mogi das Cruzes", "Poá", "Salesópolis", "Santa Isabel", "Suzano"],
    "GSP ABC": ["Diadema", "Mauá", "Ribeirão Pires", "Rio Grande da Serra", "Santo André",
                "São Bernardo do Campo", "São Caetano do Sul"],
    "GSP Sudoeste": ["Cotia", "Embu das Artes", "Embu-Guaçu", "Itapecerica da Serra", "Juquitiba",
                     "São Lourenço da Serra", "Taboão da Serra", "Vargem Grande Paulista"],
    "GSP Oeste": ["Barueri", "Carapicuíba", "Itapevi", "Jandira", "Osasco",
                  "Pirapora do Bom Jesus", "Santana de Parnaíba"],
}
MIN_DIVIDIR = 100  # anúncios no município para dividir por bairro
MIN_BAIRRO = 20    # anúncios para um bairro virar área própria


def dividir() -> None:
    """Recalcula a área (coluna bairro) de cada anúncio dos municípios."""
    con = db.conectar()
    with con:
        for municipios in SUBREGIOES.values():
            for m in municipios:
                linhas = con.execute(
                    "SELECT id_externo, sub_bairro FROM anuncios WHERE fonte='quintoandar' "
                    "AND (bairro=? OR bairro LIKE ?)", (m, m + " · %")).fetchall()
                n = Counter(r["sub_bairro"] for r in linhas if r["sub_bairro"])
                grandes = {b for b, q in n.items() if q >= MIN_BAIRRO} if len(linhas) >= MIN_DIVIDIR else set()
                for r in linhas:
                    area = m
                    if grandes:
                        area = f"{m} · {r['sub_bairro'] if r['sub_bairro'] in grandes else 'outros bairros'}"
                    con.execute("UPDATE anuncios SET bairro=? WHERE fonte='quintoandar' AND id_externo=?",
                                (area, r["id_externo"]))
    con.close()


def coletar(cidade: str = "São Paulo", so: set | None = None) -> list[dict]:
    if cidade != "São Paulo":
        return []
    for regiao, municipios in SUBREGIOES.items():
        for m in municipios:
            if so and m not in so:
                continue
            achados = {}
            for f in qa.FILTROS:
                url = qa.BASE + qa.slug(m) + "-sp-brasil" + (f"/{f}" if f else "")
                try:
                    for h in qa.baixar(url):
                        if h.get("rentPrice") and qa.slug((h.get("address") or {}).get("city", "")) == qa.slug(m):
                            achados[h["id"]] = qa.converter(h, m, regiao)
                except Exception as e:
                    print(f"  ! {url}: {e}")
                time.sleep(qa.PAUSA)
                if not f and not achados:  # sem oferta: não insiste nos filtros
                    break
            db.salvar(list(achados.values()))
            print(f"{m}: {len(achados)} anúncios", flush=True)
    dividir()
    return []  # já salvo incrementalmente
