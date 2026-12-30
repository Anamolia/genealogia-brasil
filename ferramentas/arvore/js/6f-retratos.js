/* Retrato de cada pessoa: na árvore em caixas, na ficha, na dica do mouse e no cartão do leque.
   Vem do campo "retrato" da ficha: { foto: 'retrato.jpg', corte: [x, y, largura], por: 'A legenda do quadro diz quem é.' }
   O corte é um pedaço 3 por 4 de uma foto que já está na página como documento: assim o retrato quase não pesa. As medidas são frações da foto. */
const retDe = x => { const r = x?.retrato; return r && D.fotos[r.foto] ? { ...r, chave: [r.foto, ...(r.corte || [])].join('|') } : null; };
const retPronto = new Map(); // chave: o recorte já feito
const retPoe = (e, src) => e.localName === 'image' ? e.setAttribute('href', src) : (e.src = src);

/* Recorta uma vez só, quando a página abre. Quem já foi desenhado recebe a imagem assim que ela fica pronta */
{
  const todos = new Map(D.pessoas.flatMap(p => [p, ...(p.irmaos || []), ...(p.pares || [])]).map(retDe).filter(Boolean).map(r => [r.chave, r]));
  for (const f of new Set([...todos.values()].map(r => r.foto))) {
    const img = new Image();
    img.onload = () => {
      const W = img.naturalWidth, H = img.naturalHeight;
      for (const r of todos.values()) if (r.foto === f) {
        const l = r.corte ? r.corte[2] * W : Math.min(W, H * 3 / 4), a = l * 4 / 3, x = r.corte ? r.corte[0] * W : (W - l) / 2, y = r.corte ? r.corte[1] * H : (H - a) / 4; // sem corte: o meio da foto, um pouco para cima
        const c = document.createElement('canvas'); c.width = Math.round(Math.min(300, l)); c.height = Math.round(c.width * 4 / 3);
        const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(img, x, y, l, a, 0, 0, c.width, c.height);
        const src = c.toDataURL('image/jpeg', .9); retPronto.set(r.chave, src); $$('[data-ret]').filter(e => e.dataset.ret === r.chave).forEach(e => retPoe(e, src));
      }
    };
    img.src = D.fotos[f];
  }
}
const retImg = (r, cls, alt = '') => `<img class="${cls}" data-ret="${esc(r.chave)}" alt="${esc(alt)}"${retPronto.has(r.chave) ? ` src="${retPronto.get(r.chave)}"` : ''}>`;

/* ---- Árvore em caixas: a foto 3x4 fica presa no canto de cima, à direita (a bandeira fica à esquerda), e o nome desce um pouco ---- */
{
  const FW = 34, FH = FW * 4 / 3, DENTRO = 18; // DENTRO: quanto da foto entra no cartão
  const prende = (e, r, w, topo, base, letras, folga = 0) => {
    const x = w / 2 - 4 - FW - folga, y = topo - (FH - DENTRO), im = S('image', { x: n2(x), y: n2(y), width: FW, height: n2(FH), preserveAspectRatio: 'xMidYMid slice', 'data-ret': r.chave });
    if (retPronto.has(r.chave)) retPoe(im, retPronto.get(r.chave));
    e.append(S('g', { class: 'ret' }, S('rect', { class: 'fundo', x: n2(x - 1.6), y: n2(y - 1.6), width: FW + 3.2, height: n2(FH + 3.2), rx: 1.5 }), im));
    const t = $$('text', letras), a = t[0], z = t[t.length - 1]; if (!a) return;
    const v = (q, n) => +q.getAttribute(n), y0 = v(a, 'y') - v(a, 'font-size') * .8, y1 = v(z, 'y') + v(z, 'font-size') * .22, t0 = topo + DENTRO + 3, t1 = base - 4, k = Math.min(1, (t1 - t0) / (y1 - y0));
    letras.setAttribute('transform', `translate(0 ${n2((t0 + t1) / 2 - k * (y0 + y1) / 2)}) scale(${n2(k)})`);
  };
  const cartao0 = arvore.cartao;
  arvore.cartao = function (pos, z) {
    const e = cartao0.call(this, pos, z), r = this.C.get(pos)?.tipo === 'pessoa' && retDe(PES.get(pos)), t = r && $('.rot', e);
    if (t) prende(e, r, z.w, -CY, 0, t, $('.imp-selo', e) ? 11 : 0);
    return e;
  };
  const irm0 = desenhaIrm;
  desenhaIrm = function (pos, z) {
    const g = irm0(pos, z); if (!g) return g;
    for (const e of g.querySelectorAll('.irm:not(.filho)')) { // os sobrinhos levam a chave do pai ou da mãe
      const r = retDe(doIrm(e.dataset.irm)), q = $('rect', e), h = +q.getAttribute('height') + 1.2; if (r && h > IH + 8) prende(e, r, +q.getAttribute('width') + 1.2, 0, h, $('.rotI', e));
    }
    return g;
  };
}

/* ---- Ficha: o retrato no alto, com a origem e o caminho para a foto de onde ele saiu ---- */
{
  const ficha = (html, r, quem) => {
    if (!r) return html;
    const d = D.documentos.find(x => x.foto === r.foto), im = retImg(r, 'retF', `Retrato de ${quem}`);
    return html.replace(/<header class="pcab[^>]*>/, m => `${m}<figure class="retP">${d ? `<button type="button" data-doc="${esc(d.slug)}" aria-label="Abrir a foto">${im}</button>` : im}<figcaption>${r.por ? `<span>${T(r.por)}</span>` : ''}${d ? `<a href="#" class="lk" data-doc="${esc(d.slug)}">Ver a foto</a>` : ''}</figcaption></figure>`);
  };
  const pessoa0 = htmlPessoa; htmlPessoa = pos => ficha(pessoa0(pos), retDe(PES.get(pos)), nome(pos));
  const irmao0 = htmlIrmao; htmlIrmao = x => ficha(irmao0(x), retDe(x), nomeIrm(x));

  /* Dica do mouse e cartão do leque */
  const dica0 = htmlDica; htmlDica = c => { const r = !c.portal && c.tipo !== 'falta' && retDe(PES.get(c.pos)); return (r ? retImg(r, 'retD') : '') + dica0(c); };
  const dicaI0 = htmlDicaIrm; htmlDicaIrm = x => { const r = retDe(x); return (r ? retImg(r, 'retD') : '') + dicaI0(x); };
  const cartao0 = leque.cartaoPoe;
  leque.cartaoPoe = function (pos) { cartao0.call(this, pos); const r = retDe(PES.get(pos)); if (r) $('h2', this.cartao)?.insertAdjacentHTML('beforebegin', retImg(r, 'retC', `Retrato de ${nome(pos)}`)); };
}
