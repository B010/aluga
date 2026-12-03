"""Coletores de anúncios. Cada coletor expõe `coletar(cidade: str) -> list[dict]`
retornando dicts com os campos de db.CAMPOS.

Para adicionar uma plataforma nova, crie um módulo aqui e registre em COLETORES.
"""
from . import exemplo, csv_import, quintoandar, grande_sp

COLETORES = {
    "quintoandar": quintoandar.coletar,
    "grande_sp": grande_sp.coletar,
    "exemplo": exemplo.coletar,
    "csv": csv_import.coletar,
}
