"""Gera anúncios SIMULADOS para SP (fonte='exemplo'), com preços de referência
aproximados por bairro. Serve para desenvolver o app enquanto a coleta real
não está ligada. Não são dados reais."""
import random

# bairro: (região, R$/m² médio aproximado, perto de metrô?)
BAIRROS_SP = {
    "Jardim Paulista": ("Oeste", 88, True), "Itaim Bibi": ("Oeste", 92, True),
    "Vila Olímpia": ("Sul", 86, True), "Pinheiros": ("Oeste", 82, True),
    "Vila Madalena": ("Oeste", 76, True), "Perdizes": ("Oeste", 62, False),
    "Lapa": ("Oeste", 55, False), "Butantã": ("Oeste", 47, True),
    "Moema": ("Sul", 78, True), "Vila Mariana": ("Sul", 67, True),
    "Brooklin": ("Sul", 68, False), "Santo Amaro": ("Sul", 46, True),
    "Campo Limpo": ("Sul", 32, True), "Capão Redondo": ("Sul", 28, True),
    "Bela Vista": ("Centro", 66, True), "Consolação": ("Centro", 72, True),
    "República": ("Centro", 62, True), "Liberdade": ("Centro", 57, True),
    "Santana": ("Norte", 47, True), "Tucuruvi": ("Norte", 40, True),
    "Tatuapé": ("Leste", 50, True), "Mooca": ("Leste", 49, False),
    "Penha": ("Leste", 36, True), "Itaquera": ("Leste", 30, True),
    "Ipiranga": ("Sul", 44, False),
}

# Demais distritos oficiais de SP (96 no total): região → {distrito: R$/m² aproximado}
_OUTROS = {
    "Centro": {"Bom Retiro": 45, "Cambuci": 48, "Santa Cecília": 62, "Sé": 50},
    "Oeste": {"Alto de Pinheiros": 70, "Barra Funda": 60, "Jaguara": 36, "Jaguaré": 42,
              "Morumbi": 52, "Raposo Tavares": 33, "Rio Pequeno": 40, "Vila Leopoldina": 60,
              "Vila Sônia": 46},
    "Sul": {"Campo Belo": 66, "Campo Grande": 48, "Cidade Ademar": 33, "Cidade Dutra": 30,
            "Cursino": 45, "Grajaú": 25, "Jabaquara": 46, "Jardim Ângela": 26,
            "Jardim São Luís": 32, "Marsilac": 20, "Parelheiros": 22, "Pedreira": 30,
            "Sacomã": 38, "Saúde": 60, "Socorro": 40, "Vila Andrade": 45},
    "Norte": {"Anhanguera": 26, "Brasilândia": 28, "Cachoeirinha": 32, "Casa Verde": 42,
              "Freguesia do Ó": 40, "Jaçanã": 32, "Jaraguá": 30, "Limão": 38, "Mandaqui": 42,
              "Perus": 26, "Pirituba": 36, "São Domingos": 34, "Tremembé": 34,
              "Vila Guilherme": 42, "Vila Maria": 38, "Vila Medeiros": 34},
    "Leste": {"Água Rasa": 44, "Aricanduva": 36, "Artur Alvim": 33, "Belém": 47, "Brás": 46,
              "Cangaíba": 32, "Carrão": 42, "Cidade Líder": 30, "Cidade Tiradentes": 22,
              "Ermelino Matarazzo": 30, "Guaianases": 24, "Iguatemi": 23, "Itaim Paulista": 25,
              "Jardim Helena": 25, "José Bonifácio": 27, "Lajeado": 23, "Pari": 42,
              "Parque do Carmo": 30, "Ponte Rasa": 30, "São Lucas": 35, "São Mateus": 30,
              "São Miguel": 29, "São Rafael": 24, "Sapopemba": 30, "Vila Curuçá": 25,
              "Vila Formosa": 42, "Vila Jacuí": 29, "Vila Matilde": 40, "Vila Prudente": 42},
}
_METRO = {"Santa Cecília", "Sé", "Barra Funda", "Saúde", "Jabaquara", "Vila Prudente",
          "Artur Alvim", "Belém", "Brás", "Carrão", "Vila Matilde", "Guaianases", "Sacomã",
          "Campo Belo", "Vila Sônia", "Morumbi", "Vila Andrade", "Cidade Tiradentes"}
for _reg, _d in _OUTROS.items():
    for _b, _m2 in _d.items():
        BAIRROS_SP[_b] = (_reg, _m2, _b in _METRO)


def coletar(cidade: str = "São Paulo", n_por_bairro: int = 40) -> list[dict]:
    if cidade != "São Paulo":
        return []
    rnd = random.Random(42)
    out = []
    for bairro, (regiao, m2, metro) in BAIRROS_SP.items():
        for i in range(n_por_bairro):
            tipo = rnd.choices(["apartamento", "studio", "casa"], [70, 18, 12])[0]
            quartos = 1 if tipo == "studio" else rnd.choices([1, 2, 3, 4], [30, 40, 23, 7])[0]
            area = {"studio": rnd.uniform(22, 40)}.get(tipo, quartos * rnd.uniform(24, 38) + 10)
            if tipo == "casa":
                area *= 1.3
            mob = rnd.random() < (0.5 if tipo == "studio" else 0.2)
            fator = rnd.gauss(1, 0.15) * (1.12 if mob else 1) * (1.15 if tipo == "studio" else 1)
            aluguel = round(area * m2 * fator / 10) * 10
            out.append({
                "fonte": "exemplo", "id_externo": f"{bairro}-{i}", "cidade": cidade,
                "regiao": regiao, "bairro": bairro, "tipo": tipo,
                "aluguel": aluguel,
                "condominio": 0 if tipo == "casa" else round(area * rnd.uniform(9, 18) / 10) * 10,
                "iptu": round(area * rnd.uniform(1, 4)),
                "area_m2": round(area), "quartos": quartos,
                "vagas": rnd.choices([0, 1, 2], [35, 50, 15])[0],
                "mobiliado": int(mob), "aceita_pet": int(rnd.random() < 0.55),
                "perto_metro": int(metro and rnd.random() < 0.7), "url": None,
            })
    return out
