"""Gera a versão estática do site em docs/ (publicada no GitHub Pages).

Uso: python exportar.py
"""
import json
import shutil
from pathlib import Path

import db

raiz = Path(__file__).parent
docs = raiz / "docs"
docs.mkdir(exist_ok=True)
con = db.conectar()
anuncios = [dict(r) for r in con.execute("SELECT * FROM anuncios ORDER BY id_externo")]
con.close()
(docs / "dados.json").write_text(json.dumps(anuncios, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
shutil.copy(raiz / "estatico" / "api.js", docs / "api.js")
html = (raiz / "static" / "index.html").read_text(encoding="utf-8")
assert "<script>\nconst $=" in html
(docs / "index.html").write_text(html.replace("<script>\nconst $=", '<script src="api.js"></script>\n<script>\nconst $=', 1),
                                 encoding="utf-8")
(docs / ".nojekyll").write_text("")
print(len(anuncios), "anúncios exportados para docs/")
