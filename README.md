# Aluga

Base de preços de aluguel por bairro/distrito, começando por São Paulo.
Mapa da cidade pintado por valor mediano, filtros (quartos, vagas, área, mobiliado, pet, metrô) e simulação de orçamento.

## Rodar

```
pip install fastapi uvicorn
python coletar.py quintoandar   # coleta anúncios reais (~30 min)
python -m uvicorn app:app --port 8000
```

```
python coletar.py grande_sp     # demais municípios da Grande SP
```

Abra http://localhost:8000.

## Fontes

- `quintoandar`: páginas públicas de busca do QuintoAndar (permitidas no robots.txt), 1 requisição a cada 2s. Uso pessoal/estudo — respeite os termos de uso do site.
- `csv`: importa planilhas de `dados/*.csv` com as colunas de `db.CAMPOS`.
- `exemplo`: dados simulados (não reais).

O banco `aluga.db` já vem com a última coleta; rode o coletor para atualizar.

## Publicar

`python exportar.py` gera a versão estática em `docs/`, servida pelo GitHub Pages. Depois, commit e push.
