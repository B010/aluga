"""Importa anúncios de CSVs em ./dados/*.csv (cabeçalho com os nomes de db.CAMPOS;
`fonte` e `id_externo` opcionais). Útil para dados exportados manualmente
ou vindos de APIs/feeds oficiais de parceiros."""
import csv
from pathlib import Path

PASTA = Path(__file__).parent.parent / "dados"


def coletar(cidade: str = "São Paulo") -> list[dict]:
    out = []
    for arq in sorted(PASTA.glob("*.csv")):
        with open(arq, encoding="utf-8-sig", newline="") as f:
            for i, row in enumerate(csv.DictReader(f)):
                if row.get("cidade", cidade) != cidade or not row.get("aluguel"):
                    continue
                row.setdefault("cidade", cidade)
                row["fonte"] = row.get("fonte") or "csv"
                row["id_externo"] = row.get("id_externo") or f"{arq.stem}-{i}"
                out.append({k: (v if v != "" else None) for k, v in row.items()})
    return out
