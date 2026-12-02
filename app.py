"""API + site. Rode: uvicorn app:app --reload  → http://localhost:8000"""
from statistics import median
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
import db

app = FastAPI(title="Aluga — base de preços de aluguel")


def _filtrar(cidade, regiao, tipo, quartos, vagas, mobiliado, pet, metro, area_min, area_max):
    where, args = ["cidade = ?"], [cidade]
    if regiao: where.append("regiao = ?"); args.append(regiao)
    if tipo: where.append("tipo = ?"); args.append(tipo)
    if quartos: where.append("quartos >= ?" if quartos >= 4 else "quartos = ?"); args.append(quartos)
    if vagas: where.append("vagas >= ?"); args.append(vagas)
    if mobiliado: where.append("mobiliado = 1")
    if pet: where.append("aceita_pet = 1")
    if metro: where.append("perto_metro = 1")
    if area_min: where.append("area_m2 >= ?"); args.append(area_min)
    if area_max: where.append("area_m2 <= ?"); args.append(area_max)
    con = db.conectar()
    rows = [dict(r) for r in con.execute(f"SELECT * FROM anuncios WHERE {' AND '.join(where)}", args)]
    con.close()
    return rows


@app.get("/api/cidades")
def cidades():
    con = db.conectar()
    r = [dict(x) for x in con.execute(
        "SELECT cidade, regiao, COUNT(*) n FROM anuncios GROUP BY cidade, regiao ORDER BY cidade, regiao")]
    fontes = [dict(x) for x in con.execute(
        "SELECT fonte, COUNT(*) n, MAX(coletado_em) ultima FROM anuncios GROUP BY fonte")]
    con.close()
    out = {}
    for x in r:
        out.setdefault(x["cidade"], []).append(x["regiao"])
    return {"cidades": out, "fontes": fontes}


@app.get("/api/precos")
def precos(cidade: str = "São Paulo", regiao: str | None = None, tipo: str | None = None,
           quartos: int | None = None, vagas: int | None = None, mobiliado: bool = False,
           pet: bool = False, metro: bool = False, area_min: float | None = None,
           area_max: float | None = None, orcamento: float | None = Query(None, description="total mensal máx.")):
    rows = _filtrar(cidade, regiao, tipo, quartos, vagas, mobiliado, pet, metro, area_min, area_max)
    por_bairro = {}
    for r in rows:
        r["total"] = r["aluguel"] + (r["condominio"] or 0) + (r["iptu"] or 0)
        por_bairro.setdefault((r["bairro"], r["regiao"]), []).append(r)

    bairros = []
    for (bairro, regiao), lst in por_bairro.items():
        # descarta valores absurdos: R$/m² fora de 1/3x–3x a mediana do distrito
        m2s = [x["aluguel"] / x["area_m2"] for x in lst if x["area_m2"]]
        if len(m2s) >= 5:
            med = median(m2s)
            lst = [x for x in lst if not x["area_m2"] or med / 3 <= x["aluguel"] / x["area_m2"] <= med * 3]
        totais = sorted(x["total"] for x in lst)
        m2 = [x["aluguel"] / x["area_m2"] for x in lst if x["area_m2"]]
        cabe = sum(t <= orcamento for t in totais) if orcamento else None
        bairros.append({
            "bairro": bairro, "regiao": regiao, "n": len(lst),
            "aluguel_mediano": round(median(x["aluguel"] for x in lst)),
            "total_mediano": round(median(totais)),
            "p25": round(totais[len(totais) // 4]), "p75": round(totais[3 * len(totais) // 4]),
            "m2_mediano": round(median(m2), 1) if m2 else None,
            "area_mediana": round(median(x["area_m2"] for x in lst if x["area_m2"])) if m2 else None,
            "pct_no_orcamento": round(100 * cabe / len(lst)) if orcamento else None,
        })
    bairros.sort(key=lambda b: b["total_mediano"])
    return {"n": len(rows), "bairros": bairros,
            "total_mediano_geral": round(median(r["total"] for r in rows)) if rows else None}


@app.get("/api/anuncios")
def anuncios(cidade: str = "São Paulo", bairro: str = "", limite: int = 50):
    con = db.conectar()
    r = [dict(x) for x in con.execute(
        "SELECT *, aluguel+COALESCE(condominio,0)+COALESCE(iptu,0) total FROM anuncios "
        "WHERE cidade=? AND bairro=? ORDER BY total LIMIT ?", (cidade, bairro, limite))]
    con.close()
    return r


app.mount("/", StaticFiles(directory="static", html=True), name="static")
