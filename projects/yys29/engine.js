/* Mesin animasi deterministik kecil.
   Semua visual adalah fungsi murni dari waktu t (detik). Tidak ada jam sistem,
   tidak ada Math.random(). Render frame-by-frame selalu menghasilkan gambar sama.

   ?r=45  → versi 4:5 (1080x1350), selain itu 9:16 (1080x1920)
   ?t=7.2 → bekukan di detik tertentu (untuk cek)
   Tanpa parameter: autoplay + loop. Spasi = jeda, R = ulang.            */
(function () {
  const Q = new URLSearchParams(location.search);
  const R45 = Q.get('r') === '45';
  document.documentElement.classList.add(R45 ? 'r45' : 'r916');

  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, p) => a + (b - a) * p;
  const ease = {
    lin: p => p,
    out2: p => 1 - (1 - p) * (1 - p),
    out3: p => 1 - Math.pow(1 - p, 3),
    out4: p => 1 - Math.pow(1 - p, 4),
    in2: p => p * p,
    in3: p => p * p * p,
    io2: p => (p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2),
    io3: p => (p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
    back: p => { const c1 = 1.5, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
    backS: p => { const c1 = .9, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
  };
  // progres 0..1 antara detik a dan b, dengan easing
  const P = (t, a, b, e = ease.out3) => e(clamp((t - a) / (b - a)));

  // tulis transform/opacity/blur ke elemen
  function put(el, o) {
    if (!el) return;
    const x = o.x || 0, y = o.y || 0, s = o.s == null ? 1 : o.s, r = o.r || 0;
    const sx = o.sx == null ? s : o.sx, sy = o.sy == null ? s : o.sy;
    let tf = `translate3d(${x.toFixed(2)}px,${y.toFixed(2)}px,0)`;
    if (o.ry) tf += ` perspective(${o.persp || 1800}px) rotateY(${o.ry.toFixed(2)}deg)`;
    if (o.rx) tf += ` perspective(${o.persp || 1800}px) rotateX(${o.rx.toFixed(2)}deg)`;
    if (r) tf += ` rotate(${r.toFixed(3)}deg)`;
    if (sx !== 1 || sy !== 1) tf += ` scale(${sx.toFixed(4)},${sy.toFixed(4)})`;
    el.style.transform = tf;
    if (o.o != null) {
      const op = clamp(o.o);
      el.style.opacity = op.toFixed(3);
      el.style.visibility = op <= 0.001 ? 'hidden' : 'visible';
    }
    if (o.blur != null) el.style.filter = o.blur > 0.05 ? `blur(${o.blur.toFixed(2)}px)` : 'none';
  }

  // masuk-keluar standar: muncul dari arah (dx,dy) dengan blur, keluar ke arah lain
  function inout(t, a, b, inDur = .5, outDur = .4, o = {}) {
    const pi = P(t, a, a + inDur, o.ein || ease.out4);
    const po = b == null ? 0 : P(t, b - outDur, b, o.eout || ease.in3);
    const dx = o.dx || 0, dy = o.dy == null ? 40 : o.dy;
    const odx = o.odx == null ? 0 : o.odx, ody = o.ody == null ? -30 : o.ody;
    return {
      x: (1 - pi) * dx + po * odx + (o.x || 0),
      y: (1 - pi) * dy + po * ody + (o.y || 0),
      s: (o.s || 1) * lerp(o.s0 || 1, 1, pi) * lerp(1, o.s1 || 1, po),
      o: pi * (1 - po),
      blur: (1 - pi) * (o.bl == null ? 10 : o.bl) + po * (o.bl == null ? 8 : o.bl),
    };
  }

  // pecah teks elemen menjadi span per huruf (untuk efek ketik)
  function splitChars(el) {
    const txt = el.textContent; el.textContent = '';
    const spans = [];
    for (const ch of txt) {
      const s = document.createElement('span');
      s.className = 'ch'; s.textContent = ch; el.appendChild(s); spans.push(s);
    }
    return spans;
  }
  // pecah per kata (menjaga elemen <em>/<b> sebagai kelas)
  function splitWords(el) {
    const out = [];
    const walk = (node, cls) => {
      for (const n of [...node.childNodes]) {
        if (n.nodeType === 3) {
          const parts = n.textContent.split(/(\s+)/);
          const frag = document.createDocumentFragment();
          for (const p of parts) {
            if (!p) continue;
            if (/^\s+$/.test(p)) { frag.appendChild(document.createTextNode(' ')); continue; }
            const s = document.createElement('span'); s.className = 'w' + (cls ? ' ' + cls : ''); s.textContent = p;
            frag.appendChild(s); out.push(s);
          }
          n.replaceWith(frag);
        } else if (n.nodeType === 1) walk(n, n.className || n.tagName.toLowerCase());
      }
    };
    walk(el, '');
    return out;
  }

  // hitung angka berjalan
  const count = (t, a, b, to) => Math.round(P(t, a, b, ease.out3) * to);

  window.E = { clamp, lerp, ease, P, put, inout, splitChars, splitWords, count, R45 };

  // pemutar: setelah video memanggil E.mount(render, DURATION)
  E.mount = function (render, DURATION) {
    window.STAGE = { DURATION, render, ready: false };
    const go = () => {
      if (window.onStageReady) window.onStageReady();
      STAGE.ready = true;
      const ft = Q.get('t');
      if (ft != null) { render(parseFloat(ft)); return; }
      if (Q.get('clean') === '1') { render(0); return; }
      let t0 = null, paused = false, acc = 0, last = null;
      const loop = ts => {
        if (last == null) last = ts;
        if (!paused) acc += (ts - last) / 1000;
        last = ts;
        if (acc >= DURATION) acc = 0;
        render(acc);
        requestAnimationFrame(loop);
      };
      addEventListener('keydown', e => {
        if (e.code === 'Space') paused = !paused;
        if (e.key === 'r' || e.key === 'R') acc = 0;
      });
      requestAnimationFrame(loop);
    };
    document.fonts.ready.then(() => setTimeout(go, 50));
  };
})();
