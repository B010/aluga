"""Coleta anúncios REAIS de aluguel do QuintoAndar.

Lê as páginas públicas de busca (/alugar/imovel/<distrito>-sao-paulo-sp-brasil[/filtro]),
que o robots.txt do site permite, e extrai os anúncios embutidos no JSON da página
(__NEXT_DATA__). Cada página traz ~24 anúncios; variando filtros (quartos, tipo)
cobrimos mais anúncios por distrito. Faz uma requisição a cada ~2s para não
sobrecarregar o site. Uso pessoal/estudo: respeite os termos de uso do QuintoAndar.
"""
import json
import re
import time
import unicodedata
import urllib.request

import db
from .exemplo import BAIRROS_SP  # distrito -> (região, ...)

BASE = "https://www.quintoandar.com.br/alugar/imovel/"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
FILTROS = ["", "1-quarto", "2-quartos", "3-quartos", "4-quartos",
           "apartamento", "casa", "kitnet"]
NAO_DISTRITOS = {"Vila Olímpia", "Brooklin", "Vila Madalena"}  # já cobertos pelos distritos
TIPOS = {"Apartamento": "apartamento", "Casa": "casa", "Casa de Condomínio": "casa",
         "Casa Condomínio": "casa", "Studio e kitnet": "studio", "Kitnet": "studio",
         "Studio": "studio", "StudioOuKitchenette": "studio"}
PAUSA = 2.0


def slug(nome: str) -> str:
    s = unicodedata.normalize("NFD", nome).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def baixar(url: str) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR"})
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode("utf-8", "replace")
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return []
    st = json.loads(m.group(1))["props"]["pageProps"].get("initialState", {})
    return [h for h in st.get("houses", {}).values() if isinstance(h, dict) and h.get("forRent")]


def converter(h: dict, distrito: str, regiao: str) -> dict:
    texto = json.dumps(h.get("amenities", []) + h.get("installations", [])).upper()
    return {
        "fonte": "quintoandar", "id_externo": str(h["id"]), "cidade": "São Paulo",
        "regiao": regiao, "bairro": distrito,
        "tipo": TIPOS.get(h.get("type"), (h.get("type") or "").lower()),
        "aluguel": h.get("rentPrice"),
        "condominio": h.get("condoIptu") or 0, "iptu": 0,  # o site informa cond.+IPTU juntos
        "area_m2": h.get("area"), "quartos": h.get("bedrooms"), "vagas": h.get("parkingSpots"),
        "mobiliado": int(bool(h.get("isFurnished"))),
        "aceita_pet": int("PET" in texto or "ANIMA" in texto),
        "perto_metro": int("METRO" in texto or "METRÔ" in texto),
        "url": f"https://www.quintoandar.com.br/imovel/{h['id']}",
        "sub_bairro": (h.get("neighbourhood") or h.get("regionName") or "").strip() or None,
    }


def _chave(s: str) -> str:
    return slug(s or "")


def redistribuir() -> dict:
    """Atribui cada anúncio ao distrito certo a partir do sub-bairro que o próprio
    anúncio informa, em vez do distrito pesquisado (o site completa buscas com
    pouca oferta com anúncios de outras áreas).

    Regra por sub-bairro: se o nome é o de um distrito → esse distrito; senão,
    o distrito em cuja busca ele mais apareceu (votação). Anúncios sem
    sub-bairro reconhecível saem do banco.
    """
    distritos = {_chave(d): d for d in BAIRROS_SP if d not in NAO_DISTRITOS}
    distritos.update({_chave(d): alvo for d, alvo in
                      [("Vila Olímpia", "Itaim Bibi"), ("Brooklin", "Campo Belo"),
                       ("Vila Madalena", "Pinheiros")]})
    con = db.conectar()
    votos = {}
    for sub, dist, n in con.execute(
            "SELECT sub_bairro, distrito_busca, COUNT(*) FROM vistos "
            "WHERE fonte='quintoandar' AND sub_bairro IS NOT NULL GROUP BY 1, 2"):
        votos.setdefault(_chave(sub), {})[dist] = n
    destino = {}
    for sub, v in votos.items():
        destino[sub] = distritos.get(sub) or max(v, key=v.get)
    movidos = removidos = 0
    with con:
        for id_, sub, atual in con.execute(
                "SELECT id_externo, sub_bairro, bairro FROM anuncios WHERE fonte='quintoandar' "
                "AND COALESCE(regiao,'') NOT LIKE 'GSP%' AND COALESCE(regiao,'')<>'Baixada Santista'").fetchall():
            novo = destino.get(_chave(sub))
            if not novo:
                con.execute("DELETE FROM anuncios WHERE fonte='quintoandar' AND id_externo=?", (id_,))
                removidos += 1
            elif novo != atual:
                con.execute("UPDATE anuncios SET bairro=?, regiao=? WHERE fonte='quintoandar' AND id_externo=?",
                            (novo, BAIRROS_SP[novo][0], id_))
                movidos += 1
    con.close()
    return {"movidos": movidos, "removidos": removidos, "sub_bairros": len(destino)}


def coletar(cidade: str = "São Paulo") -> list[dict]:
    if cidade != "São Paulo":
        return []
    total = 0
    distritos = [d for d in BAIRROS_SP if d not in NAO_DISTRITOS]
    for i, distrito in enumerate(distritos, 1):
        regiao = BAIRROS_SP[distrito][0]
        achados = {}
        for f in FILTROS:
            url = BASE + slug(distrito) + "-sao-paulo-sp-brasil" + (f"/{f}" if f else "")
            try:
                for h in baixar(url):
                    # o site completa buscas pobres com anúncios de outras cidades
                    # (ex.: "Grajaú" também existe no Rio) → só São Paulo capital
                    cid = (h.get("address") or {}).get("city", "")
                    if h.get("rentPrice") and _chave(cid) == "sao-paulo":
                        achados[h["id"]] = converter(h, distrito, regiao)
            except Exception as e:  # página inexistente, timeout etc.
                print(f"  ! {url}: {e}")
            time.sleep(PAUSA)
        db.salvar(list(achados.values()))  # salva a cada distrito
        con = db.conectar()
        with con:
            con.executemany("INSERT OR REPLACE INTO vistos VALUES ('quintoandar', ?, ?, ?)",
                            [(a["id_externo"], distrito, a["sub_bairro"]) for a in achados.values()])
        con.close()
        total += len(achados)
        print(f"[{i}/{len(distritos)}] {distrito}: {len(achados)} anúncios", flush=True)
    print("redistribuição por sub-bairro:", redistribuir(), flush=True)
    return []  # já salvo incrementalmente
