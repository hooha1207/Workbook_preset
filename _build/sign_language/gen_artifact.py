# -*- coding: utf-8 -*-
"""문제집 데이터(gen_sign_workbook.Q)로 웹에서 바로 풀어 보는 퀴즈 페이지(아티팩트)를 생성
사용법: python gen_artifact.py
결과: artifact/한국수어_문제집.html (미디어는 media/*.webp 상대 경로로 참조)
"""
import json
import os
import random
import re

import gen_sign_workbook as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "artifact", "한국수어_문제집.html")


def items():
    out = []
    for num, it in enumerate(G.Q, start=1):
        rng = random.Random(f"{G.SEED}-{num}")   # HTML 문제집과 같은 보기 순서
        media = re.findall(r'src="media/([^"]+)\.webp"', it["passage"])
        d = dict(n=num, section=it["section"], title=it["title"], media=media,
                 question=it["question"], explain=it["explain"], kind=it["kind"])
        if it["kind"] == "short":
            d["answer"] = it["answer"]
        else:
            opts = list(it["options"])
            right = opts[0]
            if not it["fixed"]:
                rng.shuffle(opts)
            d["options"] = opts
            d["correct"] = opts.index(right)
        out.append(d)
    return out


TEMPLATE = r"""<title>한국수어 문제집</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Do+Hyeon&family=IBM+Plex+Sans+KR:wght@400;500;600&family=IBM+Plex+Mono:wght@500&display=swap">
<style>
/* 레이아웃: 상단 진행 바 + 왼쪽 수어 화면(정사각) / 오른쪽 문제·보기, 좁으면 위아래로 쌓음 */
:root {
  --bg: #e9eef5;
  --surface: #f8fafc;
  --ink: #1b2740;
  --muted: #56647d;
  --line: #c9d3e1;
  --accent: #2f4fb4;
  --accent-soft: #dfe6f7;
  --mark: #e9a21b;
  --good: #1f7a4d;
  --good-soft: #dcefe4;
  --bad: #b2372b;
  --bad-soft: #f6e0dc;
  --stage: #c9ccd1;
  --f-display: "Do Hyeon", "IBM Plex Sans KR", "Malgun Gothic", sans-serif;
  --f-body: "IBM Plex Sans KR", "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
  --f-mono: "IBM Plex Mono", ui-monospace, Consolas, monospace;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #111827; --surface: #1a2335; --ink: #e6ebf4; --muted: #9aa7bd; --line: #2e3a52;
    --accent: #8ea7ff; --accent-soft: #24304d; --mark: #f0b43a;
    --good: #6fd19c; --good-soft: #17352a; --bad: #ff8f80; --bad-soft: #3d1f1d; --stage: #2a3346;
    color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --bg: #111827; --surface: #1a2335; --ink: #e6ebf4; --muted: #9aa7bd; --line: #2e3a52;
  --accent: #8ea7ff; --accent-soft: #24304d; --mark: #f0b43a;
  --good: #6fd19c; --good-soft: #17352a; --bad: #ff8f80; --bad-soft: #3d1f1d; --stage: #2a3346;
  color-scheme: dark;
}
* { box-sizing: border-box; }
body {
  background: var(--bg); color: var(--ink); font-family: var(--f-body); font-size: 16px; line-height: 1.6;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  padding-block: 20px 40px;
}
.wrap { max-width: 1040px; margin: 0 auto; display: flex; flex-direction: column; gap: 20px; }
header.top { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 12px 24px; }
h1 { font-family: var(--f-display); font-weight: 400; font-size: clamp(2rem, 5vw, 2.8rem); line-height: 1.1; margin: 0; letter-spacing: 0.01em; text-wrap: balance; }
.sub { margin: 4px 0 0; color: var(--muted); font-size: 0.95rem; }
.score { font-family: var(--f-mono); font-size: 0.9rem; color: var(--muted); display: flex; gap: 14px; font-variant-numeric: tabular-nums; }
.score b { color: var(--ink); font-weight: 500; }

nav.sections { display: flex; flex-wrap: wrap; gap: 8px; }
.chip {
  font: inherit; font-size: 0.88rem; border: 1px solid var(--line); background: var(--surface); color: var(--ink);
  padding: 5px 12px; border-radius: 999px; cursor: pointer;
}
.chip[aria-pressed="true"] { background: var(--ink); color: var(--bg); border-color: var(--ink); }
.chip .cnt { font-family: var(--f-mono); font-size: 0.78rem; opacity: 0.7; margin-left: 4px; }

.dots { display: flex; flex-wrap: wrap; gap: 6px; }
.dot {
  width: 30px; height: 30px; border-radius: 8px; border: 1px solid var(--line); background: var(--surface);
  font-family: var(--f-mono); font-size: 0.75rem; color: var(--muted); cursor: pointer; padding: 0;
  font-variant-numeric: tabular-nums;
}
.dot.good { background: var(--good-soft); border-color: var(--good); color: var(--good); }
.dot.bad { background: var(--bad-soft); border-color: var(--bad); color: var(--bad); }
.dot.cur { outline: 2px solid var(--accent); outline-offset: 1px; color: var(--ink); }
.dot[hidden] { display: none; }

main.card {
  background: var(--surface); border: 1px solid var(--line); border-radius: 14px;
  display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr); gap: 0; overflow: hidden;
}
main.card.nomedia { grid-template-columns: minmax(0, 1fr); }
.stage { background: var(--stage); display: flex; flex-direction: column; gap: 2px; align-items: stretch; justify-content: center; }
.stage img { width: 100%; height: auto; display: block; aspect-ratio: 1 / 1; object-fit: cover; }
.stage .cap { font-size: 0.8rem; color: var(--muted); padding: 6px 12px; background: var(--surface); }
.pane { padding: 24px 26px 26px; display: flex; flex-direction: column; gap: 16px; min-width: 0; }
.eyebrow { font-size: 0.78rem; letter-spacing: 0.08em; color: var(--accent); font-weight: 600; display: flex; gap: 10px; align-items: baseline; }
.eyebrow .no { font-family: var(--f-mono); color: var(--muted); letter-spacing: 0; font-weight: 500; }
h2.q { font-family: var(--f-body); font-weight: 600; font-size: 1.2rem; line-height: 1.45; margin: 0; text-wrap: balance; }
h2.q strong { color: var(--accent); }

.opts { display: grid; gap: 8px; }
.opts.img { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.opt {
  font: inherit; text-align: left; display: flex; gap: 12px; align-items: center; width: 100%;
  border: 1px solid var(--line); background: var(--bg); color: var(--ink); border-radius: 10px; padding: 10px 14px; cursor: pointer;
}
.opt .k { font-family: var(--f-mono); font-size: 0.82rem; width: 24px; height: 24px; border-radius: 6px; display: grid; place-items: center; border: 1px solid var(--line); flex: none; color: var(--muted); }
.opts.img .opt { flex-direction: column; align-items: stretch; padding: 8px; gap: 6px; }
.opts.img .opt img { width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 6px; display: block; }
.opt:hover:not(:disabled) { border-color: var(--accent); }
.opt:disabled { cursor: default; }
.opt.right { border-color: var(--good); background: var(--good-soft); }
.opt.right .k { border-color: var(--good); color: var(--good); }
.opt.wrong { border-color: var(--bad); background: var(--bad-soft); }
.opt.wrong .k { border-color: var(--bad); color: var(--bad); }

form.short { display: flex; gap: 8px; flex-wrap: wrap; }
form.short input {
  font: inherit; flex: 1 1 180px; min-width: 0; padding: 10px 14px; border-radius: 10px; border: 1px solid var(--line);
  background: var(--bg); color: var(--ink);
}
.btn {
  font: inherit; font-weight: 600; padding: 10px 18px; border-radius: 10px; border: 1px solid var(--ink);
  background: var(--ink); color: var(--bg); cursor: pointer;
}
.btn.ghost { background: transparent; color: var(--ink); border-color: var(--line); font-weight: 500; }
.btn:disabled { opacity: 0.4; cursor: default; }

.verdict { border-radius: 10px; padding: 14px 16px; display: flex; flex-direction: column; gap: 6px; border: 1px solid var(--line); }
.verdict.good { background: var(--good-soft); border-color: var(--good); }
.verdict.bad { background: var(--bad-soft); border-color: var(--bad); }
.verdict .head { font-weight: 600; }
.verdict.good .head { color: var(--good); }
.verdict.bad .head { color: var(--bad); }
.verdict p { margin: 0; }
.verdict strong { font-weight: 600; }

.nav { display: flex; justify-content: space-between; gap: 8px; margin-top: auto; padding-top: 4px; }

:focus-visible { outline: 2px solid var(--mark); outline-offset: 2px; }

footer.notes { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 20px; font-size: 0.86rem; color: var(--muted); }
footer h3 { font-size: 0.78rem; letter-spacing: 0.08em; color: var(--ink); margin: 0 0 6px; font-weight: 600; }
footer table { border-collapse: collapse; font-size: 0.86rem; }
footer td { padding: 2px 10px 2px 0; }
footer td:first-child { font-family: var(--f-mono); color: var(--ink); }
footer ul { margin: 0; padding-left: 18px; }
footer p { margin: 0; }

@media (max-width: 760px) {
  main.card { grid-template-columns: minmax(0, 1fr); }
  .pane { padding: 18px 16px 20px; }
}
@media (prefers-reduced-motion: no-preference) {
  .opt, .chip, .dot { transition: border-color .15s, background-color .15s; }
}
</style>

<div class="wrap">
  <header class="top">
    <div>
      <h1>한국수어 문제집</h1>
      <p class="sub">3D 캐릭터의 수어를 보고 지문자·지숫자·어휘의 뜻을 맞혀 보세요. 데모 __COUNT__문항</p>
    </div>
    <div class="score" aria-live="polite"><span>푼 문제 <b id="s-done">0</b>/__COUNT__</span><span>맞힌 문제 <b id="s-good">0</b></span></div>
  </header>

  <nav class="sections" id="sections" aria-label="영역"></nav>
  <div class="dots" id="dots" aria-label="문항 이동"></div>

  <main class="card" id="card">
    <div class="stage" id="stage"></div>
    <section class="pane">
      <div class="eyebrow"><span id="sec"></span><span class="no" id="no"></span></div>
      <h2 class="q" id="q"></h2>
      <div id="answer"></div>
      <div id="verdict"></div>
      <div class="nav">
        <button class="btn ghost" id="prev" type="button">← 이전</button>
        <button class="btn ghost" id="reset" type="button">다시 풀기</button>
        <button class="btn" id="next" type="button">다음 →</button>
      </div>
    </section>
  </main>

  <footer class="notes">
    <div>
      <h3>손가락 번호</h3>
      <p>한국수어사전은 지숫자를 기준으로 손가락에 번호를 붙입니다.</p>
      <table><tbody>
        <tr><td>1지</td><td>검지</td></tr><tr><td>2지</td><td>중지</td></tr><tr><td>3지</td><td>약지</td></tr>
        <tr><td>4지</td><td>새끼손가락</td></tr><tr><td>5지</td><td>엄지</td></tr>
      </tbody></table>
    </div>
    <div>
      <h3>방향 읽는 법</h3>
      <ul>
        <li><b>밖</b>: 보는 사람 쪽, <b>안</b>: 수어하는 사람 쪽</li>
        <li><b>왼쪽·오른쪽</b>: 수어하는 사람 기준</li>
        <li>화면 속 캐릭터는 마주 보고 있으므로 캐릭터의 오른손이 화면 왼쪽에 보입니다.</li>
      </ul>
    </div>
    <div>
      <h3>출처</h3>
      <p>동작은 국립국어원 한국수어사전의 수형 설명과 그림을 참고해 3D로 새로 만들었고, 해설은 직접 썼습니다. 법령은 「한국수화언어법」, 문법은 국립국어원 『한국수어 문법』(2021)을 따랐습니다. 데모 캐릭터는 MPFB(CC0) 에셋으로 만들었습니다.</p>
    </div>
  </footer>
</div>

<script>
const DATA = __DATA__;
const KEY = "ksl-demo-progress-v1";
let state = {};      // n -> {pick, ok}
let cur = 0;
let filter = "전체";
try { state = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { state = {}; }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} };
const $ = (id) => document.getElementById(id);
const visible = () => DATA.filter(d => filter === "전체" || d.section === filter);

function el(tag, attrs = {}, html) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (html !== undefined) e.innerHTML = html;
  return e;
}

function renderSections() {
  const secs = ["전체", ...new Set(DATA.map(d => d.section))];
  const box = $("sections"); box.innerHTML = "";
  secs.forEach(s => {
    const n = s === "전체" ? DATA.length : DATA.filter(d => d.section === s).length;
    const b = el("button", { type: "button", class: "chip", "aria-pressed": String(s === filter) }, `${s}<span class="cnt">${n}</span>`);
    b.onclick = () => { filter = s; const v = visible(); if (!v.includes(DATA[cur])) cur = DATA.indexOf(v[0]); renderAll(); };
    box.appendChild(b);
  });
}

function renderDots() {
  const box = $("dots"); box.innerHTML = "";
  DATA.forEach((d, i) => {
    const st = state[d.n];
    const b = el("button", { type: "button", class: "dot" + (st ? (st.ok ? " good" : " bad") : "") + (i === cur ? " cur" : ""), "aria-label": `${d.n}번 문제` }, String(d.n));
    b.hidden = !(filter === "전체" || d.section === filter);
    b.onclick = () => { cur = i; renderAll(); };
    box.appendChild(b);
  });
  const vals = Object.values(state);
  $("s-done").textContent = vals.length;
  $("s-good").textContent = vals.filter(v => v.ok).length;
}

function verdict(d, ok, picked) {
  const box = $("verdict");
  let head = ok ? "정답입니다" : "아쉬워요";
  if (!ok && d.kind === "short") head += ` · 정답은 ‘${d.answer}’`;
  if (!ok && d.kind !== "short") head += ` · 정답은 ${d.correct + 1}번`;
  box.innerHTML = "";
  const v = el("div", { class: "verdict " + (ok ? "good" : "bad") });
  v.appendChild(el("div", { class: "head" }, head));
  v.appendChild(el("p", {}, d.explain));
  box.appendChild(v);
}

function choose(d, i) {
  if (state[d.n]) return;
  state[d.n] = { pick: i, ok: i === d.correct };
  save(); renderAll();
}

function renderCard() {
  const d = DATA[cur];
  const card = $("card"), stage = $("stage");
  stage.innerHTML = "";
  card.classList.toggle("nomedia", d.media.length === 0);
  stage.hidden = d.media.length === 0;
  d.media.forEach((m, k) => {
    stage.appendChild(el("img", { src: `media/${m}.webp`, alt: d.media.length > 1 ? `지문 그림 ${k + 1}` : "지문 수어", width: "480", height: "480" }));
  });
  $("sec").textContent = d.section;
  $("no").textContent = `${String(d.n).padStart(2, "0")} / ${DATA.length} · ${d.title}`;
  $("q").innerHTML = d.question;
  const box = $("answer"); box.innerHTML = ""; $("verdict").innerHTML = "";
  const st = state[d.n];

  if (d.kind === "short") {
    const f = el("form", { class: "short" });
    const inp = el("input", { id: `ans-${d.n}`, type: "text", placeholder: "한글로 입력", autocomplete: "off", "aria-label": "답 입력" });
    const btn = el("button", { class: "btn", type: "submit" }, "확인");
    f.append(inp, btn);
    f.onsubmit = (e) => {
      e.preventDefault();
      const val = inp.value.trim();
      if (!val || state[d.n]) return;
      state[d.n] = { pick: val, ok: val.toLowerCase() === d.answer.toLowerCase() };
      save(); renderAll();
    };
    if (st) { inp.value = st.pick; inp.disabled = true; btn.disabled = true; }
    box.appendChild(f);
  } else {
    const list = el("div", { class: "opts" + (d.kind === "image_choice" ? " img" : ""), role: "group", "aria-label": "보기" });
    d.options.forEach((o, i) => {
      const b = el("button", { type: "button", class: "opt" });
      const k = `<span class="k">${i + 1}</span>`;
      b.innerHTML = d.kind === "image_choice"
        ? `${k}<img src="media/${o}.webp" alt="보기 ${i + 1}" width="480" height="480">`
        : `${k}<span>${o}</span>`;
      if (st) {
        b.disabled = true;
        if (i === d.correct) b.classList.add("right");
        else if (i === st.pick) b.classList.add("wrong");
      }
      b.onclick = () => choose(d, i);
      list.appendChild(b);
    });
    box.appendChild(list);
  }
  if (st) verdict(d, st.ok, st.pick);

  const v = visible(), pos = v.indexOf(d);
  $("prev").disabled = pos <= 0;
  $("next").disabled = pos >= v.length - 1;
  $("reset").hidden = !Object.keys(state).length;
}

function renderAll() { renderSections(); renderDots(); renderCard(); }

$("prev").onclick = () => { const v = visible(); const p = v.indexOf(DATA[cur]); if (p > 0) { cur = DATA.indexOf(v[p - 1]); renderAll(); } };
$("next").onclick = () => { const v = visible(); const p = v.indexOf(DATA[cur]); if (p < v.length - 1) { cur = DATA.indexOf(v[p + 1]); renderAll(); } };
$("reset").onclick = () => { state = {}; save(); cur = DATA.indexOf(visible()[0]); renderAll(); };
document.addEventListener("keydown", (e) => {
  if (e.target.tagName === "INPUT") return;
  if (e.key === "ArrowRight") $("next").click();
  if (e.key === "ArrowLeft") $("prev").click();
  const d = DATA[cur];
  if (d.options && /^[1-9]$/.test(e.key) && +e.key <= d.options.length) choose(d, +e.key - 1);
});
renderAll();
</script>
"""


def main():
    data = items()
    html = TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace("__COUNT__", str(len(data)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    media = sorted({m for d in data for m in d["media"]} |
                   {o for d in data if d["kind"] == "image_choice" for o in d["options"]})
    print(OUT, len(data), "문항, 미디어", len(media))
    print(json.dumps(media))


if __name__ == "__main__":
    main()
