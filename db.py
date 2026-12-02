"""Armazenamento SQLite dos anúncios coletados."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "aluga.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS anuncios (
    fonte        TEXT NOT NULL,      -- ex.: 'exemplo', 'csv', 'quintoandar'
    id_externo   TEXT NOT NULL,      -- id do anúncio na fonte
    cidade       TEXT NOT NULL,
    regiao       TEXT,               -- zona/região da cidade
    bairro       TEXT NOT NULL,
    tipo         TEXT,               -- apartamento, casa, studio...
    aluguel      REAL NOT NULL,      -- R$/mês
    condominio   REAL DEFAULT 0,
    iptu         REAL DEFAULT 0,
    area_m2      REAL,
    quartos      INTEGER,
    vagas        INTEGER,
    mobiliado    INTEGER DEFAULT 0,
    aceita_pet   INTEGER DEFAULT 0,
    perto_metro  INTEGER DEFAULT 0,
    url          TEXT,
    coletado_em  TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (fonte, id_externo)
);
CREATE INDEX IF NOT EXISTS ix_cidade_bairro ON anuncios(cidade, bairro);
-- cada vez que um anúncio aparece na busca de um distrito (usado para decidir
-- a qual distrito pertence cada sub-bairro informado pelo site)
CREATE TABLE IF NOT EXISTS vistos (
    fonte TEXT, id_externo TEXT, distrito_busca TEXT, sub_bairro TEXT,
    PRIMARY KEY (fonte, id_externo, distrito_busca)
);
"""

CAMPOS = ["fonte", "id_externo", "cidade", "regiao", "bairro", "tipo", "aluguel",
          "condominio", "iptu", "area_m2", "quartos", "vagas", "mobiliado",
          "aceita_pet", "perto_metro", "url", "sub_bairro"]


def conectar() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    cols = {r[1] for r in con.execute("PRAGMA table_info(anuncios)")}
    if "sub_bairro" not in cols:  # bairro como o site informa (mais fino que o distrito)
        con.execute("ALTER TABLE anuncios ADD COLUMN sub_bairro TEXT")
    return con


def salvar(anuncios: list[dict]) -> int:
    """Insere/atualiza anúncios (upsert por fonte+id). Retorna quantidade."""
    con = conectar()
    sql = (f"INSERT OR REPLACE INTO anuncios ({','.join(CAMPOS)}) "
           f"VALUES ({','.join('?' * len(CAMPOS))})")
    with con:
        con.executemany(sql, [[a.get(c) for c in CAMPOS] for a in anuncios])
    con.close()
    return len(anuncios)
