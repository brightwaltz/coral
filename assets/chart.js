// 水槽のサンゴ 5 種の平均重量のグラフ（強調の形：選んだ 1 種を青、ほかを灰色）
// データはページの <script type="application/json" id="growth-data"> から読む。
// 表（details）にも同じ値があるので、グラフが描けなくても値は読める。
(() => {
  const root = document.querySelector("[data-chart]");
  const src = document.getElementById("growth-data");
  if (!root || !src) return;
  const data = JSON.parse(src.textContent);
  const months = data.months;
  const series = data.series;
  let current = data.default;

  const NS = "http://www.w3.org/2000/svg";
  const el = (name, attrs = {}, parent) => {
    const n = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (parent) parent.appendChild(n);
    return n;
  };
  const fmt = (v) => v.toFixed(1);

  const svgWrap = root.querySelector(".chart");
  const tip = root.querySelector(".tip");
  const sub = root.querySelector("[data-sub]");
  const buttons = [...root.querySelectorAll(".picker button")];

  let svg, geo, hover = -1;

  function draw() {
    const W = Math.max(200, Math.round(svgWrap.clientWidth)); // 下限を本文の幅より小さくし、狭い画面で縮めて描かない
    const narrow = W < 560;
    const H = narrow ? 290 : 310;
    const m = { top: 14, right: narrow ? 78 : 170, bottom: 30, left: 42 };
    const pw = W - m.left - m.right;
    const ph = H - m.top - m.bottom;
    const yMax = 40;
    const x = (i) => m.left + (pw * i) / (months.length - 1);
    const y = (v) => m.top + ph - (ph * v) / yMax;
    geo = { W, H, m, pw, ph, x, y, narrow };

    if (svg) svg.remove();
    svg = el("svg", {
      viewBox: `0 0 ${W} ${H}`, width: W, height: H, tabindex: "0", role: "img",
      "aria-label": "水槽のサンゴ5種の平均重量の推移（2025年2月〜10月）。左右の矢印キーで月を選ぶと値が出ます。値の一覧はグラフの下の表にもあります。",
    });
    svgWrap.prepend(svg);

    // 目盛りと格子
    const grid = el("g", { class: "grid" }, svg);
    const axis = el("g", { class: "axis" }, svg);
    for (let v = 0; v <= yMax; v += 10) {
      el("line", { x1: m.left, x2: m.left + pw, y1: y(v), y2: y(v) }, grid);
      const t = el("text", { x: m.left - 8, y: y(v) + 4, "text-anchor": "end" }, axis);
      t.textContent = v === yMax ? `${v}\u00A0g` : String(v);
    }
    months.forEach((mo, i) => {
      if (narrow && i % 2 === 1) return;
      const t = el("text", { x: x(i), y: H - 8, "text-anchor": "middle" }, axis);
      t.textContent = mo;
    });

    // 線（強調する種を最後に描いて上に重ねる）
    const order = [...series].sort((a, b) => (a.id === current) - (b.id === current));
    const lines = el("g", {}, svg);
    for (const s of order) {
      const g = el("g", { class: "series" + (s.id === current ? " on" : "") }, lines);
      const d = s.values.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("");
      el("path", { d }, g);
      if (s.id === current) {
        const last = s.values.length - 1;
        el("circle", { cx: x(last), cy: y(s.values[last]), r: 4.5 }, g);
      }
    }

    // 線の端の名前（重ならないよう縦にずらす）
    const lab = el("g", {}, svg);
    const ends = series.map((s) => ({ s, yy: y(s.values[s.values.length - 1]) }));
    ends.sort((a, b) => a.yy - b.yy);
    const gap = 17;
    for (let i = 1; i < ends.length; i++) {
      if (ends[i].yy - ends[i - 1].yy < gap) ends[i].yy = ends[i - 1].yy + gap;
    }
    const overflow = ends[ends.length - 1].yy - (m.top + ph);
    if (overflow > 0) ends.forEach((e) => (e.yy -= overflow));
    for (const e of ends) {
      const t = el("text", {
        class: "endlabel" + (e.s.id === current ? " on" : ""),
        x: m.left + pw + 10, y: e.yy + 4,
      }, lab);
      const last = e.s.values[e.s.values.length - 1];
      t.textContent = narrow ? e.s.short : `${e.s.name} ${fmt(last)}`;
    }

    // 縦の線と、月の点
    geo.cross = el("line", { class: "cross", y1: m.top, y2: m.top + ph, visibility: "hidden" }, svg);
    geo.hot = el("g", { class: "hot", visibility: "hidden" }, svg);

    svg.addEventListener("pointermove", onMove);
    svg.addEventListener("pointerdown", onMove);
    svg.addEventListener("click", onMove); // pointer を送らない環境で触れたときの受け口
    // 指を離すと pointerleave が来るので、消すのはマウスが出たときだけ
    svg.addEventListener("pointerleave", (ev) => { if (ev.pointerType === "mouse") show(-1); });
    // 縦にスワイプしてページが動き始めたら消す
    svg.addEventListener("pointercancel", () => show(-1));
    svg.addEventListener("keydown", onKey);
    svg.addEventListener("blur", () => show(-1));
    if (hover >= 0) show(hover);
  }

  function onMove(ev) {
    const r = svg.getBoundingClientRect();
    const px = ((ev.clientX - r.left) / r.width) * geo.W;
    const i = Math.round(((px - geo.m.left) / geo.pw) * (months.length - 1));
    show(Math.min(months.length - 1, Math.max(0, i)));
  }

  function onKey(ev) {
    if (ev.key === "ArrowRight" || ev.key === "ArrowLeft") {
      ev.preventDefault();
      const step = ev.key === "ArrowRight" ? 1 : -1;
      const start = hover < 0 ? (step > 0 ? -1 : months.length) : hover;
      show(Math.min(months.length - 1, Math.max(0, start + step)));
    } else if (ev.key === "Escape") {
      show(-1);
    }
  }

  function show(i) {
    hover = i;
    if (i < 0) {
      geo.cross.setAttribute("visibility", "hidden");
      geo.hot.setAttribute("visibility", "hidden");
      tip.hidden = true;
      return;
    }
    const X = geo.x(i);
    geo.cross.setAttribute("x1", X);
    geo.cross.setAttribute("x2", X);
    geo.cross.setAttribute("visibility", "visible");
    geo.hot.replaceChildren();
    for (const s of series) {
      const on = s.id === current;
      el("circle", {
        cx: X, cy: geo.y(s.values[i]), r: on ? 5 : 4,
        style: `fill: var(${on ? "--mark" : "--context"})`,
      }, geo.hot);
    }
    geo.hot.setAttribute("visibility", "visible");

    // 吹き出し：値を先に、名前を後に。値の大きい順。
    tip.replaceChildren();
    const mm = document.createElement("p");
    mm.className = "m";
    mm.textContent = `2025年${months[i]}の平均重量`;
    tip.appendChild(mm);
    const ol = document.createElement("ol");
    [...series].sort((a, b) => b.values[i] - a.values[i]).forEach((s) => {
      const li = document.createElement("li");
      if (s.id === current) li.className = "on";
      li.appendChild(document.createElement("i"));
      const b = document.createElement("b");
      b.textContent = `${fmt(s.values[i])}\u00A0g`;
      li.appendChild(b);
      const sp = document.createElement("span");
      sp.textContent = s.name;
      li.appendChild(sp);
      ol.appendChild(li);
    });
    tip.appendChild(ol);
    tip.hidden = false;

    const scale = svg.getBoundingClientRect().width / geo.W;
    const tw = tip.offsetWidth;
    let left = X * scale + 14;
    if (left + tw > svgWrap.clientWidth) left = X * scale - tw - 14;
    tip.style.left = `${Math.max(0, left)}px`;
    tip.style.top = `${geo.m.top * scale}px`;
  }

  function select(id) {
    current = id;
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.id === id)));
    const s = series.find((t) => t.id === id);
    const a = s.values[0];
    const z = s.values[s.values.length - 1];
    sub.replaceChildren();
    const name = document.createElement("strong");
    name.textContent = s.name;
    sub.append(name, `の平均重量は、2月の `);
    const sa = document.createElement("strong");
    sa.textContent = `${fmt(a)}\u00A0g`;
    sub.append(sa, " から 10月の ");
    const sz = document.createElement("strong");
    sz.textContent = `${fmt(z)}\u00A0g`;
    sub.append(sz, " になりました。");
    draw();
  }

  buttons.forEach((b) => b.addEventListener("click", () => select(b.dataset.id)));
  // グラフの外を押したら消す（触れて出した吹き出しを閉じる手段）
  // 押した点の丸は描き直しで作り直されるので、押した時点の経路で判定する
  const outside = (ev) => { if (svg && !ev.composedPath().includes(svg)) show(-1); };
  document.addEventListener("pointerdown", outside);
  document.addEventListener("click", outside);
  let lastW = 0;
  // 描き直しを次のコマに回し、ResizeObserver の中で大きさを変えない
  new ResizeObserver(() => requestAnimationFrame(() => {
    const w = Math.round(svgWrap.clientWidth);
    if (w !== lastW) { lastW = w; draw(); }
  })).observe(svgWrap);
  root.classList.add("ready");
  select(current);
})();
