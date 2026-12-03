// Substitui a API do app.py na versão estática: mesmas rotas, calculadas no navegador.
(() => {
  const original = window.fetch.bind(window);
  let base;
  const carregar = () => base ??= original('dados.json').then(r => r.json());
  const total = a => a.aluguel + (a.condominio || 0) + (a.iptu || 0);
  const mediana = v => { const s = [...v].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
  const m2 = a => a.area_m2 ? a.aluguel / a.area_m2 : null;

  function filtrar(todos, q) {
    const semFiltros = q.get('sem_filtros') === 'true', bairros = q.getAll('bairro');
    const num = k => semFiltros ? 0 : +q.get(k), txt = k => semFiltros ? '' : q.get(k);
    const [regiao, tipo, quartos, vagas, min, max] = [txt('regiao'), txt('tipo'), num('quartos'), num('vagas'), num('area_min'), num('area_max')];
    return todos.filter(a => a.cidade === (q.get('cidade') || 'São Paulo')
      && (!bairros.length || bairros.includes(a.bairro))
      && (!regiao || a.regiao === regiao) && (!tipo || a.tipo === tipo)
      && (!quartos || (quartos >= 4 ? a.quartos >= quartos : a.quartos === quartos))
      && (!vagas || a.vagas >= vagas)
      && (!txt('mobiliado') || a.mobiliado) && (!txt('pet') || a.aceita_pet) && (!txt('metro') || a.perto_metro)
      && (!min || a.area_m2 >= min) && (!max || (a.area_m2 != null && a.area_m2 <= max)));
  }

  function cidades(todos) {
    const c = {}, f = {};
    todos.forEach(a => {
      (c[a.cidade] ??= new Set()).add(a.regiao);
      const x = f[a.fonte] ??= {fonte: a.fonte, n: 0, ultima: ''};
      x.n++; if (a.coletado_em > x.ultima) x.ultima = a.coletado_em;
    });
    return {cidades: Object.fromEntries(Object.entries(c).map(([k, v]) => [k, [...v].sort()])), fontes: Object.values(f)};
  }

  function precos(todos, q) {
    const rows = filtrar(todos, q), orc = +q.get('orcamento'), grupos = {};
    rows.forEach(a => (grupos[a.bairro + '|' + a.regiao] ??= []).push(a));
    const bairros = Object.values(grupos).map(l => {
      const todosM2 = l.filter(a => a.area_m2).map(m2);
      if (todosM2.length >= 5) { // descarta valores absurdos
        const med = mediana(todosM2);
        l = l.filter(a => !a.area_m2 || (m2(a) >= med / 3 && m2(a) <= med * 3));
      }
      const totais = l.map(total).sort((a, b) => a - b), comArea = l.filter(a => a.area_m2);
      return {bairro: l[0].bairro, regiao: l[0].regiao, n: l.length,
        aluguel_mediano: Math.round(mediana(l.map(a => a.aluguel))), total_mediano: Math.round(mediana(totais)),
        p25: Math.round(totais[Math.floor(totais.length / 4)]), p75: Math.round(totais[Math.floor(3 * totais.length / 4)]),
        m2_mediano: comArea.length ? Math.round(mediana(comArea.map(m2)) * 10) / 10 : null,
        area_mediana: comArea.length ? Math.round(mediana(comArea.map(a => a.area_m2))) : null,
        pct_no_orcamento: orc ? Math.round(100 * totais.filter(t => t <= orc).length / l.length) : null};
    }).sort((a, b) => a.total_mediano - b.total_mediano);
    return {n: rows.length, bairros, total_mediano_geral: rows.length ? Math.round(mediana(rows.map(total))) : null};
  }

  function anuncios(todos, q) {
    const ordem = q.get('ordem') || 'total_asc', pagina = +q.get('pagina') || 1, pp = +q.get('por_pagina') || 20;
    const chave = ordem.startsWith('m2') ? m2 : ordem.startsWith('area') ? a => a.area_m2 : total;
    const sinal = ordem.endsWith('desc') ? -1 : 1;
    // sem valor: primeiro na ordem crescente, por último na decrescente (como no SQLite)
    const l = filtrar(todos, q).map(a => ({...a, total: total(a)}))
      .sort((a, b) => sinal * ((chave(a) ?? -1) - (chave(b) ?? -1)) || a.id_externo.localeCompare(b.id_externo));
    return {total: l.length, pagina, por_pagina: pp, paginas: Math.max(1, Math.ceil(l.length / pp)),
      itens: l.slice((pagina - 1) * pp, pagina * pp)};
  }

  const rotas = {'/api/cidades': cidades, '/api/precos': precos, '/api/anuncios': anuncios};
  window.fetch = async (url, opts) => {
    const [caminho, query] = String(url).split('?');
    if (!rotas[caminho]) return original(url, opts);
    return new Response(JSON.stringify(rotas[caminho](await carregar(), new URLSearchParams(query))));
  };
})();
