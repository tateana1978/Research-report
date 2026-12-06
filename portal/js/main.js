/* 油山山麓古墳群ポータル 共通スクリプト（外部ライブラリ不使用・file:// でも動作） */
{
  const S = window.SITE || {clusters: [], search: [], news: []};
  const G = window.GEO || {};
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));

  /* ---- ナビゲーション ---- */
  const hd = document.getElementById('hd');
  const mb = hd && hd.querySelector('.menu-btn');
  if (mb) mb.addEventListener('click', () => {
    const o = hd.classList.toggle('open');
    mb.setAttribute('aria-expanded', o);
    mb.setAttribute('aria-label', o ? 'メニューを閉じる' : 'メニューを開く');
  });
  document.querySelectorAll('.nav button.top').forEach(b => b.addEventListener('click', () => {
    const li = b.parentElement, o = !li.classList.contains('open');
    document.querySelectorAll('.nav li.open').forEach(x => { x.classList.remove('open'); x.querySelector('button').setAttribute('aria-expanded', 'false'); });
    if (o) { li.classList.add('open'); b.setAttribute('aria-expanded', 'true'); }
  }));
  document.addEventListener('click', ev => { if (!ev.target.closest('.nav')) document.querySelectorAll('.nav li.open').forEach(x => x.classList.remove('open')); });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape') document.querySelectorAll('.nav li.open').forEach(x => x.classList.remove('open')); });

  /* ---- サイト内検索（ページ内に候補を表示） ---- */
  const form = document.getElementById('srch'), q = document.getElementById('q'), res = document.getElementById('srch-res');
  const norm = s => s.normalize('NFKC').toLowerCase().replace(/[ヶケが]/g, 'ケ').replace(/\s+/g, '');
  const find = t => { const n = norm(t); if (!n) return []; return S.search.filter(x => norm(x.t + x.k).includes(n)).slice(0, 8); };
  const show = () => {
    const r = find(q.value);
    if (!q.value.trim()) { res.hidden = true; return; }
    res.innerHTML = r.length ? r.map((x, i) => `<a href="${esc(x.u)}"${i === 0 ? ' class="on"' : ''}>${esc(x.t)}</a>`).join('') : '<p>該当するページはありません</p>';
    res.hidden = false;
  };
  if (form) {
    q.addEventListener('input', show);
    q.addEventListener('focus', show);
    form.addEventListener('submit', ev => { ev.preventDefault(); const r = find(q.value); if (r[0]) location.href = r[0].u; else show(); });
    document.addEventListener('click', ev => { if (!ev.target.closest('#srch')) res.hidden = true; });
  }

  /* ---- お知らせ（トップ） ---- */
  const nt = document.getElementById('news-top');
  if (nt) nt.innerHTML = S.news.slice(0, 3).map(n => `<li><time>${esc(n.d)}</time><a href="${esc(n.u)}">${esc(n.t)}</a></li>`).join('');

  /* ---- 分布図（KML座標から描画） ---- */
  const lat0 = 33.535, kx = Math.cos(lat0 * Math.PI / 180);
  const pts = c => (G[c.geo] || []).filter(f => f.tomb);
  const hull = p => {
    if (p.length < 3) return p;
    p = p.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], up = [];
    for (const v of p) { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], v) <= 0) lo.pop(); lo.push(v); }
    for (const v of p.slice().reverse()) { while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], v) <= 0) up.pop(); up.push(v); }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  };
  // 地図上のラベル位置（古墳群が近接するため個別に指定）
  const LAB = {'鳥越': 'e', '早苗田': 'ne', '倉瀬戸': 'nw', '大谷': 'n', '駄ヶ原': 'w', '霧ヶ滝': 'w', '西油山': 'sw', '太平寺': 'n', '柏原': 's'};

  function draw(svg, W, H, o) {
    const cls = S.clusters.filter(c => o.planned || c.status === 'target');
    const all = cls.flatMap(pts);
    if (!all.length) { svg.innerHTML = `<text x="${W / 2}" y="${H / 2}" text-anchor="middle" font-size="13" fill="#888">分布データを読み込めませんでした</text>`; return; }
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (const f of all) { const x = f.lon * kx, y = f.lat; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const pad = o.pad, s = Math.min((W - pad[1] - pad[3]) / (x1 - x0), (H - pad[0] - pad[2]) / (y1 - y0));
    const ox = pad[3] + ((W - pad[1] - pad[3]) - (x1 - x0) * s) / 2, oy = pad[0] + ((H - pad[0] - pad[2]) - (y1 - y0) * s) / 2;
    const P = f => [ox + (f.lon * kx - x0) * s, oy + (y1 - f.lat) * s];
    let out = `<rect width="${W}" height="${H}" fill="${o.bg}"/>`;
    // 経緯線（0.005度ごと）
    // 経緯線（0.005度ごと）と、地図の縁の経緯度目盛り（o.ticks のとき）
    let ticks = '';
    if (o.grid) {
      const st = .005, pxs = st * s, evX = Math.max(1, Math.ceil(84 / (pxs * kx))), evY = Math.max(1, Math.ceil(34 / pxs));
      const loS = Math.floor((x0 - ox / s) / kx / st) * st, loE = (x0 + (W - ox) / s) / kx;
      for (let i = 0, lo = loS; lo <= loE; lo = loS + (++i) * st) {
        const x = ox + (lo * kx - x0) * s; if (x <= 0 || x >= W) continue;
        out += `<line x1="${x.toFixed(1)}" y1="0" x2="${x.toFixed(1)}" y2="${H}" stroke="${o.grid}" stroke-width="1"/>`;
        if (o.ticks && Math.round(lo / st) % evX === 0 && x > 40 && x < W - 60) ticks += `<text class="map-tick" x="${x.toFixed(1)}" y="13" text-anchor="middle">${lo.toFixed(3)}°E</text>`;
      }
      const laS = Math.ceil((y1 + oy / s) / st) * st, laE = y1 - (H - oy) / s;
      for (let i = 0, la = laS; la >= laE; la = laS - (++i) * st) {
        const y = oy + (y1 - la) * s; if (y <= 0 || y >= H) continue;
        out += `<line x1="0" y1="${y.toFixed(1)}" x2="${W}" y2="${y.toFixed(1)}" stroke="${o.grid}" stroke-width="1"/>`;
        if (o.ticks && Math.round(la / st) % evY === 0 && y > 60 && y < H - 8) ticks += `<text class="map-tick" x="${W - 4}" y="${(y - 4).toFixed(1)}" text-anchor="end">${la.toFixed(3)}°N</text>`;
      }
    }
    const focus = o.focus;
    for (const c of cls) {
      const p = pts(c).map(P), dim = focus && c.geo !== focus, plan = c.status === 'planned';
      const col = plan ? '#9aa39a' : c.color;
      if (o.hull && p.length > 2) out += `<polygon points="${hull(p).map(v => v.map(n => n.toFixed(1)).join(',')).join(' ')}" fill="${col}" fill-opacity="${dim ? .06 : .2}" stroke="${o.dark ? col : '#4a544d'}" stroke-opacity="${dim ? .25 : .55}" stroke-dasharray="3 3" stroke-linejoin="round"/>`;
      out += `<g opacity="${dim ? .3 : 1}">` + p.map(v => `<circle cx="${v[0].toFixed(1)}" cy="${v[1].toFixed(1)}" r="${o.r}" fill="${plan ? 'none' : col}" stroke="${plan ? col : (o.dark ? 'rgba(0,0,0,.45)' : '#2b332e')}" stroke-width="${plan ? 1.3 : .6}"/>`).join('') + '</g>';
      if (o.labels && p.length) {
        const xs = p.map(v => v[0]), ys = p.map(v => v[1]);
        const L = Math.min(...xs), R = Math.max(...xs), T = Math.min(...ys), B = Math.max(...ys), cx = (L + R) / 2, cy = (T + B) / 2;
        const d = LAB[c.geo] || 'e';
        let x = cx, y = cy, a = 'middle';
        if (d.includes('n')) y = T - 8; if (d.includes('s')) y = B + 16;
        if (d === 'e') { x = R + 8; a = 'start'; y = cy + 4; } if (d === 'w') { x = L - 8; a = 'end'; y = cy + 4; }
        if (d === 'ne') { x = R + 2; a = 'start'; } if (d === 'nw') { x = L - 2; a = 'end'; } if (d === 'sw') { x = L; a = 'end'; }
        const id = (S.clusters.find(k => k.geo === c.geo) || {}).id;
        out += `<a href="kofun-${esc(id)}.html"><text class="map-lab${dim ? ' dim' : ''}" x="${x.toFixed(1)}" y="${y.toFixed(1)}" text-anchor="${a}">${esc(o.short ? c.geo : c.name)}${plan && !o.short ? '（追加予定）' : ''}</text></a>`;
      }
    }
    out += ticks;
    // 縮尺（500m）と方位
    if (o.scale) {
      const m = 500, px = m / (111320 * kx) * kx * s; // 経度方向1度=111320*cos(lat) m
      const bx = 16, by = H - 18;
      out += `<g font-size="11" fill="#3c4640"><rect x="${bx}" y="${by - 4}" width="${px.toFixed(1)}" height="5" fill="#fff" stroke="#3c4640"/><rect x="${bx}" y="${by - 4}" width="${(px / 2).toFixed(1)}" height="5" fill="#3c4640"/><text x="${bx}" y="${by - 9}">0</text><text x="${(bx + px).toFixed(1)}" y="${by - 9}" text-anchor="middle">500m</text></g>`;
      out += `<g transform="translate(${W - 26},28)" fill="#3c4640"><path d="M0 -16 L6 6 L0 2 L-6 6Z"/><text y="20" text-anchor="middle" font-size="11">N</text></g>`;
    }
    svg.innerHTML = out;
  }

  const mini = document.getElementById('mini-map');
  if (mini) draw(mini, 220, 170, {pad: [12, 12, 12, 12], bg: 'rgba(0,0,0,0)', r: 2.1, dark: true, hull: true});
  const th = document.getElementById('gis-thumb');
  if (th) draw(th, 240, 150, {pad: [14, 14, 14, 14], bg: '#173222', grid: 'rgba(255,255,255,.08)', r: 1.8, dark: true, hull: true, planned: true});
  const ov = document.getElementById('ov-map');
  if (ov) {
    const box = document.getElementById('ov-fig');
    const focus = box && box.dataset.focus;
    const run = () => {
      const W = ov.clientWidth, H = ov.clientHeight; if (!W || !H) return;
      ov.setAttribute('viewBox', `0 0 ${W} ${H}`);
      const narrow = W < 520;
      draw(ov, W, H, {pad: narrow ? [46, 64, 40, 50] : [48, 130, 40, 120], bg: '#fbfaf6', grid: '#ebe7dc', r: narrow ? 2.4 : 3.2, hull: true, labels: true, scale: true, ticks: true, short: narrow, planned: true, focus});
    };
    const ro = new ResizeObserver(run); ro.observe(ov); run();
  }
}
