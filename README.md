# 🏠 Aluga

**Qual região cabe no seu bolso?**

👉 **[Abre aí e testa: b010.github.io/aluga](https://b010.github.io/aluga/)**

Eu fiz o Aluga porque **quero me mudar** e nenhuma plataforma de aluguel me entrega análise suficiente pra definir regiões. Elas mostram anúncio por anúncio, mas eu queria saber antes *onde* procurar.

Então fiz um mapa pintado pelo preço: você bate o olho e já vê onde dá pra morar e onde só sonhando. 😅

Começou só com São Paulo capital, depois foi pra Grande SP e desceu a serra até a praia.

## O que dá pra fazer

- 🗺️ **Ver o mapa** por distrito e município, colorido pelo total mensal, aluguel, R$/m² ou quanto cabe no seu orçamento
- 💸 **Colocar seu orçamento** e ver quantos anúncios cabem nele, já com condomínio e IPTU
- 🔎 **Filtrar** por região, tipo, quartos, vagas, área, mobiliado, pet e metrô
- 📋 **Clicar numa área** (no mapa ou na tabela) e ver os anúncios, com link pro original

## Onde tem

| Lugar | Como aparece |
|---|---|
| São Paulo capital | por distrito |
| Grande SP | por município, e alguns divididos por bairro |
| Baixada Santista | Santos, Guarujá, Praia Grande e São Vicente |

São uns **9 mil anúncios**, coletados em dezembro de 2026.

## Pra não se enganar

- É uma **foto do momento da coleta**, não é tempo real. O anúncio pode já ter sido alugado.
- Os dados vêm só do QuintoAndar, então não representam o mercado inteiro.
- Área com pouco anúncio aparece marcada como **"poucos dados"**. Não leva muito a sério.
- Alguns municípios não retornaram nada (Cubatão, por exemplo).

## Rodando na sua máquina

Precisa de Python.

```bash
pip install fastapi uvicorn
python -m uvicorn app:app --port 8000
```

Abre http://localhost:8000 e pronto. O banco `aluga.db` já vem com a última coleta.

### Quer atualizar os preços?

```bash
python coletar.py quintoandar   # capital (~30 min, vai pegar um café ☕)
python coletar.py grande_sp     # Grande SP + Baixada
```

Também dá pra importar planilhas de `dados/*.csv` com `python coletar.py csv` (colunas em `db.CAMPOS`).

> ⚠️ Existe um coletor `exemplo` que gera dados **inventados**, só pra desenvolvimento. Não misture com os reais.

### Publicando o site

```bash
python exportar.py
```

Isso gera a pasta `docs/`. Depois é só commit e push que o GitHub Pages atualiza.

## Como é feito

- **Python + FastAPI + SQLite** no back
- **HTML e JavaScript puro + Leaflet** no front, sem framework
- Contornos do mapa do [distritos-sp](https://github.com/codigourbano/distritos-sp) e do IBGE, fundo do OpenStreetMap
- No GitHub Pages não tem Python, então o [`estatico/api.js`](estatico/api.js) faz as contas no navegador

## Sobre os dados

Projeto **pessoal e de estudo**, sem vínculo com o QuintoAndar. A coleta usa páginas públicas de busca, com uma requisição a cada 2 segundos pra não pesar no site. Os anúncios pertencem a quem publicou; se for usar, respeite os termos de uso.
