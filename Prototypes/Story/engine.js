// The engine of the Story prototype: the stage, the scenes, the words, the phone, the calls, the recovery
// stage, the rewind and the end card. story.js holds the content and the chapter's script.
import * as St from "./story.js";

const L = St.L;
const $ = id => document.getElementById(id);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const won = n => (St.lang === "ko" ? `${Math.round(n).toLocaleString("ko-KR")}원` : `₩${Math.round(n).toLocaleString("en-US")}`);
function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}

// ---------------------------------------------------------------- the stage, scaled to the window
const stage = $("stage");
function fit() {
  const k = Math.min(innerWidth / 1280, innerHeight / 720);
  stage.style.transform = `scale(${k})`;
  stage.style.left = `${(innerWidth - 1280 * k) / 2}px`;
  stage.style.top = `${(innerHeight - 720 * k) / 2}px`;
}
addEventListener("resize", fit);
fit();

// ---------------------------------------------------------------- state, log, and the hook for test tools
const S = {
  chaos: 20, balance: 0, frozen: false, scammed: 0, flags: {}, log: [], t0: 0, clock: "06:40",
  answers: {}, beat: -1, choices: [], nChoose: 0,
};
window.storyState = "title";
const report = s => { window.storyState = s; };
function log(kind, detail = "") { S.log.push({ t: Math.round((performance.now() - S.t0) / 100) / 10, clock: S.clock, kind, detail }); }

// ---------------------------------------------------------------- sound: tones made here, voices from voices/
let ac = null;
function actx() { return (ac ??= new (window.AudioContext || window.webkitAudioContext)()); }
function tone(freq, dur, vol = 0.1, type = "sine", when = 0) {
  try {
    const a = actx(), o = a.createOscillator(), g = a.createGain(), t = a.currentTime + when;
    o.type = type; o.frequency.value = freq;
    g.gain.setValueAtTime(vol, t);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(a.destination);
    o.start(t); o.stop(t + dur + 0.05);
  } catch { /* no sound */ }
}
const sfx = {
  buzz() { tone(170, 0.14, 0.07, "square"); tone(170, 0.14, 0.07, "square", 0.22); },
  ring() { for (const w of [0, 0.42]) { tone(880, 0.32, 0.06, "sine", w); tone(1108, 0.32, 0.04, "sine", w); } },
  hang() { tone(480, 0.14, 0.08); tone(360, 0.24, 0.08, "sine", 0.16); },
  pick() { tone(660, 0.06, 0.05); },
  good() { tone(660, 0.1, 0.06); tone(990, 0.16, 0.06, "sine", 0.1); },
  bad() { tone(200, 0.28, 0.08, "sawtooth"); },
  tick() { tone(1300, 0.03, 0.03, "square"); },
  thud() { tone(70, 0.4, 0.25, "sine"); },
};
let ringTimer = null;
function ringStart() { sfx.ring(); ringTimer = setInterval(sfx.ring, 1900); }
function ringStop() { clearInterval(ringTimer); ringTimer = null; }

let manifest = {};
const norm = s => s.replace(/\s+/g, " ").trim();
async function loadVoices() {
  try { manifest = await (await fetch("voices/manifest.json")).json(); } catch { manifest = {}; }
}
let voiceEl = null;
/** Starts a voiced line; resolves with its length in seconds (0 without a clip). */
function speak(voice, text) {
  hush();
  const file = manifest[`${voice}|${norm(text)}`];
  if (!file) return Promise.resolve(0);
  return new Promise(res => {
    const a = new Audio(file);
    voiceEl = a;
    let done = false;
    const finish = d => { if (!done) { done = true; res(d); } };
    a.addEventListener("loadedmetadata", () => finish(a.duration || 0));
    a.addEventListener("error", () => finish(0));
    a.play().catch(() => finish(0));
    setTimeout(() => finish(0), 2500);
  });
}
function hush() { if (voiceEl) { voiceEl.pause(); voiceEl = null; } }

// ---------------------------------------------------------------- the scenes, drawn as pixel art
const cv = $("scene"), cx = cv.getContext("2d");
cx.imageSmoothingEnabled = false;
const R = (c, x, y, w, h) => { cx.fillStyle = c; cx.fillRect(x, y, w, h); };
function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
function kitchen(night) {
  R(night ? "#1b2030" : "#3b4a63", 0, 0, 320, 132);
  R(night ? "#2a2230" : "#5a4636", 0, 132, 320, 48);
  for (let x = 0; x < 320; x += 16) R(night ? "#241d2a" : "#514031", x, 132, 1, 48);
  // window: dawn, or the moon
  R("#20212a", 34, 22, 74, 56);
  for (let i = 0; i < 52; i++) {
    const t = i / 52;
    R(night ? `rgb(${18 + t * 10},${22 + t * 14},${48 + t * 20})` : `rgb(${110 + t * 140},${120 + t * 60},${170 - t * 60})`, 37, 25 + i, 68, 1);
  }
  if (night) R("#e8e2c8", 86, 32, 8, 8);
  R("#20212a", 70, 22, 3, 56);
  // cabinets, counter, fridge
  R(night ? "#3a2f2a" : "#6f5f52", 170, 36, 116, 30);
  R(night ? "#4a3d35" : "#8a7a6a", 170, 98, 116, 34);
  R(night ? "#2e2a2a" : "#4b4038", 170, 96, 116, 3);
  R(night ? "#5a6470" : "#cfd6dd", 290, 40, 28, 92);
  R("#8892a0", 292, 80, 2, 10);
  // table and what is on it
  R(night ? "#4a3322" : "#7a5233", 92, 116, 92, 7);
  R(night ? "#3a2618" : "#5a3a24", 96, 123, 4, 20); R(night ? "#3a2618" : "#5a3a24", 176, 123, 4, 20);
  R("#c9483a", 118, 110, 15, 7); R("#f2e4c4", 120, 112, 11, 1);
  R("#f8efda", 146, 112, 3, 3); R("#f8efda", 151, 113, 3, 3); R("#f8efda", 156, 112, 3, 3);
  // the TV on its stand (morning), a lamp's glow (night)
  if (!night) { R("#1c1c22", 6, 92, 34, 24); R("#6fa8dc", 9, 95, 28, 18); R("#3a3a44", 18, 116, 10, 16); }
  else {
    for (let r = 40; r > 0; r -= 4) { cx.fillStyle = `rgba(255,200,110,${0.02 + (40 - r) / 900})`; cx.beginPath(); cx.arc(138, 100, r, 0, 7); cx.fill(); }
    R("#d8b070", 160, 104, 6, 6); R("#2a2a2a", 162, 111, 2, 5);
    // Dad's watch
    R("#c0c0c8", 104, 112, 7, 4); R("#1a1620", 106, 113, 3, 2);
  }
}
const SCENES = {
  home: () => kitchen(false),
  night: () => kitchen(true),
  plant(late) {
    R(late ? "#c89f73" : "#d3cdb4", 0, 0, 320, 120);
    R(late ? "#7a6450" : "#8f8a7a", 0, 120, 320, 60);
    for (let x = 10; x < 320; x += 60) R(late ? "#fff0c0" : "#ffffff", x, 6, 34, 4);
    // machines
    R("#7d8590", 8, 40, 70, 70); R("#646b75", 14, 48, 58, 10); R("#c9483a", 60, 66, 6, 6);
    R("#7d8590", 250, 30, 62, 80); R("#646b75", 256, 40, 50, 12); R("#4f8a47", 296, 70, 6, 6);
    // the yellow logo on the wall
    R("#e3c13c", 120, 24, 80, 22); R("#2b2b2b", 120, 46, 80, 2); R("#fff4b8", 126, 30, 14, 10); R("#8a6a1a", 146, 32, 48, 2); R("#8a6a1a", 146, 37, 36, 2);
    // the conveyor and its bottles
    R("#2f2f36", 0, 108, 320, 10);
    for (let x = 0; x < 320; x += 8) R("#4a4a52", x, 112, 4, 2);
    for (let x = 12; x < 320; x += 22) { R("#f3d34a", x, 94, 8, 14); R("#fff2a8", x + 2, 96, 2, 8); R("#d6b02a", x + 2, 91, 4, 3); }
    // safety stripes
    for (let x = 0; x < 320; x += 12) { R("#e3a53c", x, 130, 6, 3); R("#1a1620", x + 6, 130, 6, 3); }
    if (late) { cx.fillStyle = "rgba(255,140,60,0.12)"; cx.fillRect(0, 0, 320, 180); }
  },
  breakroom() {
    R("#d9cdb0", 0, 0, 320, 124); R("#9a8566", 0, 124, 320, 56);
    for (let y = 124; y < 180; y += 10) R("#8a7656", 0, y, 320, 1);
    R("#20212a", 132, 26, 64, 44);
    for (let i = 0; i < 40; i++) R(`rgb(${150 + i},${200 + i / 2},${240})`, 135, 29 + i, 58, 1);
    R("#6b7f8f", 18, 40, 84, 86); for (let x = 18; x < 102; x += 21) R("#4f5f6c", x, 40, 2, 86);
    for (let x = 28; x < 102; x += 21) R("#c0c8cc", x, 74, 4, 2);
    R("#c9483a", 228, 34, 56, 92); R("#9ad4e8", 234, 42, 32, 52); R("#1a1620", 270, 50, 8, 30);
    for (let y = 46; y < 90; y += 10) for (let x = 237; x < 262; x += 9) R("#f3d34a", x, y, 5, 6);
    R("#6f5a40", 110, 128, 104, 6); R("#4a3a28", 114, 134, 4, 14); R("#4a3a28", 206, 134, 4, 14);
    R("#f8efda", 214, 14, 16, 16); R("#1a1620", 221, 16, 2, 7); R("#1a1620", 221, 22, 6, 2);
  },
  bus() {
    R("#1d1b28", 0, 0, 320, 180);
    R("#121522", 0, 34, 320, 58);
    const r = rng(7);
    for (let i = 0; i < 90; i++) { const x = r() * 320, y = 36 + r() * 54; R(r() > 0.7 ? "#f3d34a" : "#cfd6ff", x, y, 2, r() > 0.8 ? 3 : 2); }
    for (let x = 0; x < 320; x += 80) R("#2d2a3a", x, 30, 6, 66);
    R("#2d2a3a", 0, 92, 320, 8);
    for (let x = 6; x < 320; x += 80) { R("#3a4a6a", x, 112, 60, 40); R("#2f3d58", x, 104, 60, 10); }
    for (let x = 40; x < 320; x += 80) R("#b8b8c0", x, 0, 3, 112);
    for (let x = 20; x < 320; x += 40) { R("#b8b8c0", x, 18, 2, 10); R("#e3a53c", x - 3, 28, 8, 6); }
  },
  black() { R("#000", 0, 0, 320, 180); },
};
SCENES.plant_late = () => SCENES.plant(true);
function bg(name) { (SCENES[name] || SCENES.black)(); }

// ---------------------------------------------------------------- the top bar
function buildPath() {
  const p = $("path");
  [...p.querySelectorAll(".node")].forEach(n => n.remove());
  St.BEATS().forEach((b, i) => {
    const n = el("div", "node");
    n.append(el("span", "dot"), el("span", null, `${b.time} ${b.label}`));
    n.dataset.i = i;
    p.append(n);
  });
}
function setPath(i) {
  document.querySelectorAll("#path .node").forEach(n => {
    const k = +n.dataset.i;
    n.classList.toggle("done", k < i);
    n.classList.toggle("now", k === i);
  });
  const nodes = St.BEATS().length;
  document.querySelector("#path .fill").style.width = `${(i / (nodes - 1)) * 88}%`;
}
function setClock(t) { S.clock = t; $("clock").textContent = t; $("ptime").textContent = t; }
function showMoney() {
  $("moneyLabel").textContent = S.frozen ? L("Nuri Bank · frozen", "누리은행 · 지급정지") : L("Nuri Bank", "누리은행");
  $("moneyValue").textContent = won(S.balance);
  $("money").classList.toggle("frozen", S.frozen);
}
function showChaos(bump) {
  const c = $("chaos");
  c.querySelector("i").style.width = `${S.chaos}%`;
  c.classList.toggle("high", S.chaos >= 50);
  if (bump) { c.classList.remove("bump"); void c.offsetWidth; c.classList.add("bump"); }
}

// ---------------------------------------------------------------- people on screen
function art(key) { return `art/pt_${key || "unknown"}.png`; }
function setWho(slot, key) {
  const w = $(slot === "L" ? "whoL" : "whoR");
  if (!key) { w.classList.add("hidden"); w.dataset.key = ""; return; }
  const c = St.CAST()[key];
  w.querySelector("img").src = art(c?.art);
  w.querySelector("span").textContent = c?.name ?? "";
  w.dataset.key = key;
  w.classList.remove("hidden");
}
function show(left, right) { setWho("L", left); setWho("R", right); }
function focusWho(key) {
  for (const id of ["whoL", "whoR"]) {
    const w = $(id);
    w.classList.toggle("quiet", !!key && w.dataset.key !== key && !w.classList.contains("hidden"));
  }
}

// ---------------------------------------------------------------- the words: advancing, choosing
let advance = null, typing = null, pick = null, skipLine = null;
function onAdvance() {
  if (typing) { typing(); return; }
  if (skipLine) { skipLine(); return; }
  if (advance) { const a = advance; advance = null; $("more").classList.remove("on"); a(); }
}
addEventListener("keydown", e => {
  if (e.repeat || e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
  if (e.code === "Space" || e.code === "Enter") { e.preventDefault(); if (incoming) incoming(); else onAdvance(); }
  const n = parseInt(e.key, 10);
  if (n >= 1 && n <= 4 && pick) pick(n - 1);
});
$("box").addEventListener("click", e => { if (!e.target.closest("button")) onAdvance(); });

function typeInto(node, text, seconds) {
  return new Promise(res => {
    let i = 0;
    const step = Math.max(8, (seconds * 1000) / Math.max(1, text.length));
    const done = () => { clearInterval(t); node.textContent = text; typing = null; res(); };
    const t = setInterval(() => { i++; node.textContent = text.slice(0, i); if (i >= text.length) done(); }, step);
    typing = done;
  });
}
function waitAdvance() { return new Promise(r => { advance = r; $("more").classList.add("on"); }); }

function mode(m) {
  const box = $("box");
  box.classList.toggle("tall", m !== "talk");
  $("name").hidden = $("text").hidden = m !== "talk";
  $("log").hidden = m === "talk";
  $("callhead").hidden = m === "talk";
  $("cast").style.visibility = m === "talk" ? "visible" : "hidden";
  $("choices").innerHTML = "";
  $("hint").textContent = "";
  if (m !== "talk") $("log").innerHTML = "";
}

async function say(who, text) {
  report("say");
  mode("talk");
  const c = who && St.CAST()[who];
  const name = $("name"), t = $("text");
  name.className = ""; t.className = "";
  if (who === "think") { name.textContent = St.CAST().doyun.name; name.className = "think"; t.className = "think"; focusWho("doyun"); }
  else if (!who) { name.textContent = ""; t.className = "narr"; focusWho(null); }
  else { name.textContent = c ? c.name : who; focusWho(who); }
  await typeInto(t, text, Math.min(2.6, text.length / 55));
  await waitAdvance();
}

function choose(opts, where = $("choices")) {
  report(`choose:${opts.length}:${++S.nChoose}`);
  return new Promise(res => {
    where.innerHTML = "";
    $("more").classList.remove("on");
    opts.forEach((o, i) => {
      const b = el("button", `choice ${o.kind || ""}`);
      b.append(el("span", "k", String(i + 1)), el("span", null, o.text ?? o.label));
      b.addEventListener("click", () => pick && pick(i));
      where.append(b);
    });
    pick = i => {
      if (i >= opts.length) return;
      pick = null;
      where.innerHTML = "";
      sfx.pick();
      const o = opts[i];
      if (o.chaos) addChaos(o.chaos, o.text);
      S.choices.push(`${S.clock} ${o.text ?? o.label}`);
      log("choose", o.text ?? o.label);
      res(i);
    };
  });
}

function addChaos(d, why) {
  S.chaos = Math.max(0, Math.min(100, S.chaos + d));
  log("chaos", `${d > 0 ? "+" : ""}${d} ${why ?? ""}`);
  showChaos(true);
}

// ---------------------------------------------------------------- the phone
const P = { stack: ["home"], data: null, unread: {}, oncall: null, recovery: null, lookups: new Set(), result: null };
const APPS = () => [
  { key: "chats", name: L("Chats", "채팅"), color: "#F3D34A", ink: "#1A1620", glyph: L("Talk", "톡") },
  { key: "contacts", name: L("Contacts", "연락처"), color: "#E07A4A", glyph: L("Call", "전화") },
  { key: "bank", name: L("Nuri Bank", "누리은행"), color: "#2F7A5A", glyph: L("Bank", "은행") },
  { key: "check", name: "CheckFirst", color: "#4A6A9E", glyph: "?" },
];
function phonePush(s) { P.stack.push(s); renderPhone(); }
function phoneHome() { P.stack = ["home"]; renderPhone(); }
function phoneBack() { if (P.stack.length > 1) P.stack.pop(); renderPhone(); }
function bar2(title) {
  const b = el("div", "bar2");
  const back = el("button", null, "‹");
  back.setAttribute("aria-label", L("Back", "뒤로"));
  back.addEventListener("click", phoneBack);
  b.append(back, el("span", null, title));
  return b;
}
function contact(key) { return P.data.contacts.find(c => c.key === key); }
function unreadTotal() { return Object.values(P.unread).reduce((a, b) => a + b, 0); }

function renderPhone() {
  const v = $("view");
  v.innerHTML = "";
  const top = P.stack[P.stack.length - 1];
  const cb = $("callbar");
  cb.classList.toggle("on", !!P.oncall && !top.startsWith("call"));
  if (P.oncall) cb.textContent = L("Return to call", "통화로 돌아가기");
  if (top === "home") {
    const h = el("div", "home");
    h.append(el("div", "t", S.clock));
    for (const a of APPS()) {
      const b = el("button", "app");
      const i = el("i", null, a.glyph);
      i.style.background = a.color; i.style.color = a.ink || "#fff";
      b.append(i, el("span", null, a.name));
      if (a.key === "chats" && unreadTotal() > 0) b.append(el("span", "badge", String(unreadTotal())));
      b.addEventListener("click", () => { log("app", a.key); phonePush(a.key); });
      h.append(b);
    }
    v.append(h);
  } else if (top === "chats") {
    v.append(bar2(L("Chats", "채팅")));
    const list = el("div", "list");
    const threads = Object.entries(P.data.chats).sort((a, b) => (b[1].order ?? 0) - (a[1].order ?? 0));
    for (const [key, t] of threads) {
      const r = el("button", "row");
      const img = el("img"); img.src = art(t.art); img.alt = "";
      const last = t.msgs[t.msgs.length - 1];
      const mid = el("div", null, t.name); mid.append(el("small", null, last ? last.text.slice(0, 38) + (last.text.length > 38 ? "…" : "") : ""));
      r.append(img, mid, P.unread[key] ? el("span", "dot") : el("span"));
      r.addEventListener("click", () => { P.unread[key] = 0; log("chat", key); phonePush(`thread:${key}`); });
      list.append(r);
    }
    v.append(list);
  } else if (top.startsWith("thread:")) {
    const key = top.slice(7), t = P.data.chats[key];
    v.append(bar2(t.name));
    const m = el("div", "msgs");
    for (const msg of t.msgs) { const b = el("div", `msg ${msg.who === "me" ? "me" : ""}`, msg.text); b.append(el("small", null, msg.time)); m.append(b); }
    v.append(m);
    requestAnimationFrame(() => { m.scrollTop = m.scrollHeight; });
  } else if (top === "contacts") {
    v.append(bar2(L("Contacts", "연락처")));
    const list = el("div", "list");
    const callable = P.recovery ? P.recovery.callable : null;
    // In the recovery stage the numbers that can be called come first, in the stage's order.
    const rows = callable ? [...callable, ...P.data.contacts.filter(c => !callable.find(k => k.key === c.key))] : [...P.data.contacts];
    for (const c of rows) {
      const r = el("div", "row");
      const img = el("img"); img.src = art(c.art); img.alt = "";
      const mid = el("div", null, c.name); mid.append(el("small", null, c.number + (c.memo ? ` · ${c.memo}` : "")));
      r.append(img, mid);
      if (callable && callable.find(k => k.key === c.key)) {
        const call = el("button", "call", L("Call", "통화"));
        call.addEventListener("click", () => P.recovery.dial(c.key));
        r.append(call);
      } else r.append(el("span"));
      list.append(r);
    }
    v.append(list);
  } else if (top === "bank") {
    v.append(bar2(L("Nuri Bank", "누리은행")));
    const b = el("div", "bank");
    const bal = el("div", "bal", L("Balance", "잔액"));
    bal.append(el("b", null, won(S.balance)));
    b.append(bal);
    if (S.frozen) b.append(el("div", "frz", S.frozenNote));
    for (const m of P.data.bank.inbox) b.append(el("div", "inbox", m));
    for (const t of [...P.data.bank.tx].reverse()) {
      const row = el("div", "tx");
      const l = el("div", null, t.what); l.append(el("small", null, t.when));
      row.append(l, el("span", t.amount > 0 ? "in" : "out", `${t.amount > 0 ? "+" : "-"}${won(Math.abs(t.amount))}`));
      b.append(row);
    }
    v.append(b);
  } else if (top === "check") {
    v.append(bar2("CheckFirst"));
    const c = el("div", "check");
    c.append(el("div", null, L("Who owns this number or account?", "이 번호, 이 계좌의 주인은?")));
    const inp = el("input"); inp.placeholder = L("Number or account", "번호 또는 계좌"); inp.id = "checkInput";
    inp.addEventListener("keydown", e => { if (e.key === "Enter") lookup(inp.value); });
    const go = el("button", "chip", L("Check", "조회"));
    go.addEventListener("click", () => lookup(inp.value));
    c.append(inp, go);
    const chips = el("div", "chips");
    for (const n of P.lookups) { const ch = el("button", "chip", n); ch.addEventListener("click", () => lookup(n)); chips.append(ch); }
    c.append(chips);
    if (P.result) c.append(P.result);
    v.append(c);
  } else if (top === "call-in" || top === "call-on" || top === "call-out") {
    const o = P.oncall || P.ringing || P.dialing;
    const cs = el("div", "callscr");
    const img = el("img"); img.src = art(o.art); img.alt = "";
    cs.append(el("div", "st", top === "call-in" ? L("INCOMING CALL", "수신 전화") : top === "call-out" ? L("CALLING", "발신 중") : L("ON CALL", "통화 중")));
    cs.append(img, el("div", "nm", o.name), el("div", "no", o.number));
    const tm = el("div", "tm", ""); tm.id = "callTime"; cs.append(tm);
    const btns = el("div", "btns");
    if (top === "call-in") {
      const ans = el("button", "round green", L("Answer", "받기"));
      ans.addEventListener("click", () => incoming && incoming());
      btns.append(ans);
    } else if (top === "call-on") {
      const apps = el("button", "round grey", L("Apps", "앱"));
      apps.addEventListener("click", () => phonePush("home"));
      const hang = el("button", "round red", L("Hang up", "끊기"));
      hang.addEventListener("click", () => P.oncall && P.oncall.hangUp && P.oncall.hangUp());
      btns.append(apps, hang);
    }
    cs.append(btns);
    v.append(cs);
  }
}
$("callbar").addEventListener("click", () => { if (P.oncall) phonePush("call-on"); });

function lookup(q) {
  q = (q || "").trim();
  if (!q) return;
  log("lookup", q);
  const hit = St.CHECK()[q];
  const r = el("div", `result ${hit ? (hit.reports > 0 ? "bad" : "ok") : ""}`);
  if (hit) {
    r.append(el("b", null, hit.owner), el("div", null, hit.note));
    r.append(el("div", null, hit.reports > 0 ? L(`${hit.reports} fraud reports`, `사기 신고 ${hit.reports}건`) : L("No fraud reports", "사기 신고 없음")));
    if (hit.said) r.append(el("div", null, L(`Callers said: ${hit.said}`, `신고 내용: ${hit.said}`)));
  } else {
    r.append(el("b", null, q), el("div", null, L("Nothing on record.", "기록 없음.")));
  }
  P.result = r;
  renderPhone();
}
function seen(n) { if (n) P.lookups.add(n); }

let toastTimer = null;
function toast(title, text, onClick) {
  const t = $("toast");
  t.innerHTML = "";
  t.append(el("b", null, title), el("span", null, text.length > 70 ? text.slice(0, 70) + "…" : text));
  t.onclick = onClick || null;
  t.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("on"), 4200);
}

// ---------------------------------------------------------------- chats, the bank
const order = { n: 100 };
async function text(thread, body, time) {
  if (time) setClock(time);
  let t = P.data.chats[thread];
  if (!t) {
    t = P.data.chats[thread] = thread === "unknown"
      ? { name: L("Unknown", "알 수 없음"), art: "unknown", msgs: [] }
      : { name: St.CAST()[thread]?.name ?? thread, art: St.CAST()[thread]?.art, msgs: [] };
  }
  t.msgs.push({ who: "them", time: time || S.clock, text: body });
  t.order = ++order.n;
  P.unread[thread] = (P.unread[thread] || 0) + 1;
  sfx.buzz();
  log("message", `${thread}: ${body.slice(0, 40)}`);
  toast(t.name, body, () => { P.unread[thread] = 0; P.stack = ["home", "chats", `thread:${thread}`]; renderPhone(); });
  renderPhone();
  report(`message:${thread}`);
  await sleep(700);
}
function deposit(amount, from, time) {
  if (time) setClock(time);
  S.balance += amount;
  P.data.bank.tx.push({ when: L(`Today ${time || S.clock}`, `오늘 ${time || S.clock}`), what: from, amount });
  showMoney();
  toast(L("Nuri Bank", "누리은행"), L(`+${won(amount)} from ${from}`, `${from} +${won(amount)}`));
  sfx.buzz();
  renderPhone();
}
function pay(amount, to) {
  S.balance = Math.max(0, S.balance - amount);
  P.data.bank.tx.push({ when: L(`Today ${S.clock}`, `오늘 ${S.clock}`), what: to, amount: -amount });
  log("paid", `${amount} ${to}`);
  showMoney();
  renderPhone();
}
function freeze(note) {
  S.frozen = true;
  S.frozenNote = note;
  showMoney();
  toast(L("Nuri Bank", "누리은행"), note);
  sfx.bad();
  renderPhone();
}

// ---------------------------------------------------------------- calls
let incoming = null;
function transcript(kind, text, artKey) {
  const row = el("div", `ln ${kind}`);
  const b = el("div", "b", "");
  if (kind === "them") { const i = el("img"); i.src = art(artKey); i.alt = ""; row.append(i, b); }
  else if (kind === "me") { const i = el("img"); i.src = art(St.CAST().doyun.art); i.alt = ""; row.append(b, i); }
  else row.append(b);
  $("log").append(row);
  $("log").scrollTop = $("log").scrollHeight;
  if (text != null) b.textContent = text;
  return b;
}
async function voiced(def, line, artKey) {
  const text = typeof line === "string" ? line : line.text;
  const spoken = typeof line === "string" ? line : line.spoken || line.text;
  if (line.facts) line.facts.forEach(seen);
  const bubble = transcript("them", "", artKey);
  const dur = await speak(def.voice, spoken);
  const secs = dur > 0 ? dur : Math.min(5, Math.max(1.4, text.length / 16));
  let skipped = false;
  const wait = new Promise(r => { skipLine = () => { skipped = true; r(); }; setTimeout(r, secs * 1000 + 350); });
  const typed = typeInto(bubble, text, secs * 0.9);
  await wait;
  skipLine = null;
  if (typing) typing();
  await typed;
  if (skipped) hush();
  $("log").scrollTop = $("log").scrollHeight;
}

/** Rings, plays the caller's lines, offers the choice (with an optional deadline), plays the ending. Returns the option id, "hangup" or "timeout". */
async function call(id) {
  const def = St.CALLS()[id];
  log("call", id);
  seen(def.number);
  P.ringing = def;
  P.stack = ["call-in"];
  renderPhone();
  $("phone").classList.add("ring");
  ringStart();
  report(`call:ringing:${id}`);
  await new Promise(r => { incoming = r; });
  incoming = null;
  $("phone").classList.remove("ring");
  ringStop();
  sfx.pick();
  P.ringing = null;
  log("answer", id);
  mode("call");
  $("callTitle").textContent = `${def.name} · ${def.number}`;
  let hungUp = null;
  const hang = new Promise(r => { hungUp = r; });
  P.oncall = { ...def, hangUp: () => hungUp("hangup") };
  P.stack = ["call-on"];
  renderPhone();
  const started = performance.now();
  const timer = setInterval(() => {
    const s = Math.floor((performance.now() - started) / 1000);
    const t = $("callTime"); if (t) t.textContent = `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
  }, 500);
  report(`call:lines:${id}`);
  let result = null;
  for (const line of def.lines) {
    const r = await Promise.race([voiced(def, line, def.art).then(() => null), hang]);
    if (r === "hangup") {
      result = "hangup";
      if (skipLine) skipLine();
      hush();
      transcript("sys", L("You hung up.", "전화를 끊었다."));
      break;
    }
  }
  if (!result && def.options) {
    report(`call:ask:${id}`);
    $("hint").textContent = L("The caller waits. Check your phone if you like, then decide.", "상대가 기다린다. 필요하면 휴대폰을 확인하고 결정하라.");
    let opts = [...def.options];
    let deadline = null, tick = null;
    if (def.deadline) {
      const end = performance.now() + def.deadline * 1000;
      $("timer").classList.add("on");
      deadline = new Promise(r => {
        tick = setInterval(() => {
          const left = Math.max(0, end - performance.now());
          const s = Math.ceil(left / 1000);
          $("timerText").textContent = `${def.deadlineLabel} · ${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
          $("timer").querySelector("i").style.width = `${(left / (def.deadline * 1000)) * 100}%`;
          if (left <= 0) r("timeout");
        }, 200);
      });
    }
    for (;;) {
      transcript("sys", def.prompt);
      const choice = choose(opts.map(o => ({ text: o.label, kind: o.kind })));
      const r = await Promise.race([choice.then(i => opts[i]), hang, ...(deadline ? [deadline] : [])]);
      if (r === "hangup" || r === "timeout") { pick = null; $("choices").innerHTML = ""; result = r; break; }
      if (r.again) {
        for (const a of r.aside) { transcript("sys", a); await sleep(1200); }
        opts = opts.filter(o => o !== r);
        continue;
      }
      if (r.say) { transcript("me", r.say); await sleep(800); }
      result = r.id;
      break;
    }
    clearInterval(tick);
    $("timer").classList.remove("on");
    $("hint").textContent = "";
    const ending = result === "timeout" ? def.timeout : def.endings?.[result];
    if (result === "timeout") transcript("sys bad", L("Time's up.", "시간이 다 됐다."));
    for (const line of ending || []) await voiced(def, line, def.art);
  }
  clearInterval(timer);
  hush();
  sfx.hang();
  transcript("sys", L("Call ended", "통화 종료"));
  log("call_end", `${id} ${result ?? "heard"}`);
  report(`call:ended:${id}:${result ?? "heard"}`);
  P.oncall = null;
  await sleep(1300);
  phoneHome();
  mode("talk");
  return result ?? "heard";
}

// ---------------------------------------------------------------- the recovery stage
/** The clock runs while the player calls the bank, the police, family. Returns what was lost and saved, and whether they told anyone. */
async function recovery(id, amount) {
  const def = St.RECOVERY()[id];
  report(`recovery:${id}`);
  log("recovery", id);
  mode("recovery");
  $("box").classList.add("tall");
  $("callTitle").textContent = def.title;
  const atRisk = amount ?? def.atRisk;
  let gone = 0, stopped = false, told = false, busy = false, finished = false;
  const head = el("div");
  head.append(el("p", null, def.intro));
  const time = el("div", "bigtime", "");
  const risk = el("div", "risk");
  const bar = el("div", "mbar"); const goneBar = el("div", "gone"); const safeBar = el("div", "safe"); bar.append(goneBar, safeBar);
  const legend = el("div", "legend");
  risk.append(el("div", null, `${def.risk}: ${won(atRisk)}`), bar, legend);
  head.append(time, risk);
  // Above the transcript, so the clock and the money stay in view as the calls scroll.
  head.className = "rechead";
  $("box").insertBefore(head, $("log"));
  const done = el("button", "choice", L("Done", "끝내기"));
  done.disabled = true;
  done.style.opacity = 0.5;
  $("choices").append(done);
  $("hint").textContent = L("Open Contacts on the phone and call. The clock keeps running while you talk.", "휴대폰 연락처를 열어 전화하라. 통화하는 동안에도 시간은 흐른다.");
  const draw = () => {
    goneBar.style.width = `${(gone / atRisk) * 100}%`;
    safeBar.style.width = stopped ? `${((atRisk - gone) / atRisk) * 100}%` : "0%";
    legend.innerHTML = "";
    legend.append(el("span", null, L(`Lost ${won(gone)}`, `잃음 ${won(gone)}`)), el("span", null, stopped ? L(`Stopped ${won(atRisk - gone)}`, `막음 ${won(atRisk - gone)}`) : L(`At risk ${won(atRisk - gone)}`, `위험 ${won(atRisk - gone)}`)));
  };
  draw();
  const callable = def.contacts.map(c => ({ ...contact(c.key), ...c }));
  let resolveEnd;
  const ended = new Promise(r => { resolveEnd = r; });
  const dial = async key => {
    if (busy || finished) return;
    const c = callable.find(k => k.key === key);
    busy = true;
    log("dial", key);
    report(`recovery:dial:${key}`);
    P.dialing = { name: c.name, number: c.number, art: c.art };
    P.stack = ["call-out"];
    renderPhone();
    tone(440, 0.6, 0.04); await sleep(1300);
    transcript("sys", L(`Calling ${c.name}`, `${c.name} · 전화 연결`));
    for (const line of c.lines) { if (finished) break; await voiced({ voice: c.voice }, line, c.art); }
    sfx.hang();
    if (c.effect === "stop" && !stopped) { stopped = true; transcript("sys", L("The money is stopped.", "돈을 막았다.")); sfx.good(); log("stopped", key); }
    if (c.effect === "tell") { told = true; log("told", key); }
    draw();
    P.dialing = null;
    busy = false;
    P.stack = ["home", "contacts"];
    renderPhone();
    report(`recovery:${def.id}`);
    if (stopped) { done.disabled = false; done.style.opacity = 1; }
  };
  P.recovery = { callable, dial };
  P.stack = ["home", "contacts"];
  renderPhone();
  done.addEventListener("click", () => { if (!done.disabled) resolveEnd("done"); });
  // For test tools: what a click on a contact's Call button, or on Done, does.
  window.storyRecovery = { dial, done: () => { if (!done.disabled) resolveEnd("done"); }, busy: () => busy };
  const end = performance.now() + def.seconds * 1000;
  let lastChunk = performance.now();
  const loop = setInterval(() => {
    const left = Math.max(0, end - performance.now());
    const s = Math.ceil(left / 1000);
    time.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
    if (def.mode === "drain" && !stopped && performance.now() - lastChunk >= def.every * 1000 && gone < atRisk) {
      lastChunk = performance.now();
      gone = Math.min(atRisk, gone + def.chunk);
      sfx.bad();
      draw();
    }
    if (left <= 0) resolveEnd("time");
  }, 200);
  const how = await ended;
  finished = true;
  clearInterval(loop);
  if (def.mode === "deadline" && !stopped) { gone = atRisk; draw(); }
  if (def.mode === "drain" && !stopped && how === "time") { gone = atRisk; draw(); }
  hush();
  P.recovery = null;
  window.storyRecovery = null;
  transcript(gone > 0 ? "sys bad" : "sys", gone > 0 ? L(`Lost: ${won(gone)}`, `잃은 돈: ${won(gone)}`) : L("Nothing was lost.", "잃은 돈은 없다."));
  log("recovery_end", `${id} lost ${gone} stopped ${stopped} told ${told}`);
  report(`recovery:ended:${id}`);
  await sleep(1600);
  head.remove();
  phoneHome();
  mode("talk");
  return { lost: gone, saved: stopped ? atRisk - gone : 0, stopped, told };
}

// ---------------------------------------------------------------- beats, the rewind, the end
async function beat(i, scene) {
  const f = $("flash");
  f.classList.add("on");
  await sleep(450);
  S.beat = i;
  const b = St.BEATS()[i];
  setClock(b.time);
  setPath(i);
  bg(scene);
  show(null, null);
  report(`beat:${i}`);
  log("beat", `${b.time} ${b.label}`);
  f.classList.remove("on");
  await sleep(350);
}
async function rewind() {
  report("rewind");
  log("rewind");
  const r = $("rewind"), c = $("rewindClock");
  $("rewindText").textContent = "";
  r.classList.add("on");
  let m = 23 * 60 + 40;
  while (m > 6 * 60 + 40) {
    m = Math.max(6 * 60 + 40, m - 23);
    c.textContent = `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
    sfx.tick();
    await sleep(45);
  }
  $("rewindText").textContent = L("Friday. Payday. Again. And you remember everything.", "금요일. 월급날. 다시. 그리고 모든 게 기억난다.");
  await sleep(3200);
}
function card(nodes) {
  const c = el("div", "card");
  const i = el("div", "in");
  nodes.forEach(n => i.append(n));
  c.append(i);
  stage.append(c);
  return c;
}
async function end() {
  report("end");
  log("end");
  $("rewind").classList.remove("on");
  $("box").style.visibility = "hidden";
  $("cast").style.visibility = "hidden";
  const f = S.flags;
  const stats = el("div", "stats");
  const stat = (k, v) => { const d = el("div", null, k); d.append(el("b", null, v)); stats.append(d); };
  stat(L("Chaos", "혼돈"), `${S.chaos} / 100`);
  stat(L("Money you can use", "쓸 수 있는 돈"), S.frozen ? L("Frozen", "지급정지") : won(S.balance));
  stat(L("Taemin's favor", "태민의 부탁"), f.lent ? L("You lent your account", "계좌를 빌려줬다") : L("You said no", "거절했다"));
  stat(L("12:30, the loan call", "12:30 대출 전화"), f.loanReal
    ? (f.booked ? L("The real bank: booked", "진짜 은행: 예약함") : L("The real bank: hung up", "진짜 은행: 끊음"))
    : (f.paidLoan ? L("A scam: you paid", "사기: 돈을 보냄") : L("A scam: you hung up", "사기: 끊음")));
  stat(L("16:50, the police call", "16:50 경찰 전화"), f.lent
    ? (f.cooperated ? L("The real police: you'll go", "진짜 경찰: 가기로 함") : L("The real police: you dodged", "진짜 경찰: 피함"))
    : (f.movedSavings ? L("A fake: you moved your savings", "가짜: 예금을 옮김") : L("A fake: you hung up", "가짜: 끊음")));
  stat(L("19:00, the money", "19:00 돈"), f.momLost ? L("Mom's savings are gone", "엄마의 예금을 잃음") : f.saved != null ? L(`Stopped ${won(f.saved)}`, `${won(f.saved)} 막음`) : L("Mom's savings are safe", "엄마의 예금을 지킴"));
  const q1 = el("div", "row3"), q2 = el("div", "row3");
  const ask = (wrap, key, items) => items.forEach(t => {
    const b = el("button", "choice", t);
    b.addEventListener("click", () => { S.answers[key] = t; [...wrap.children].forEach(x => x.classList.remove("picked")); b.classList.add("picked"); save(); });
    wrap.append(b);
  });
  ask(q1, "chapter2", [L("Yes, now", "네, 지금"), L("Maybe later", "나중에"), L("No", "아니요")]);
  ask(q2, "suspect", [L("Taemin", "태민"), L("Ms. Seo", "서 상담사"), L("Manager Oh", "오 반장"), L("Arin", "아린"), L("No idea", "모르겠다")]);
  const notes = el("textarea"); notes.id = "notes"; notes.placeholder = L("Anything confusing, or anything you loved? (optional)", "헷갈린 점이나 좋았던 점이 있다면? (선택)");
  notes.addEventListener("input", () => { S.answers.notes = notes.value; save(); });
  const copy = el("button", "choice go", L("Copy my results", "결과 복사"));
  copy.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(JSON.stringify(results(), null, 1)); copy.textContent = L("Copied", "복사됨"); } catch { copy.textContent = L("Copy failed", "복사 실패"); }
  });
  const again = el("button", "choice", L("Play again", "다시 하기"));
  again.addEventListener("click", () => location.reload());
  const btns = el("div", "row3"); btns.append(copy, again);
  card([
    el("div", "kicker", L("Chapter 1 · Payday", "1장 · 월급날")),
    el("h2", null, L("The ring knows what you did.", "그들은 당신이 한 일을 알고 있다.")),
    el("p", null, L("Chapter 2 starts on the same morning. The scam you stopped will not come back the same way.", "2장은 같은 아침에 시작된다. 막아 낸 사기는 같은 방식으로 돌아오지 않는다.")),
    stats,
    el("div", "q", L("Do you want to play chapter 2?", "2장을 하고 싶나요?")), q1,
    el("div", "q", L("Who do you think is feeding the scammers?", "누가 사기범에게 정보를 흘리고 있을까요?")), q2,
    notes, btns,
  ]);
}
function results() {
  return { prototype: "story-ch1", lang: St.lang, minutes: Math.round((performance.now() - S.t0) / 6000) / 10, chaos: S.chaos, balance: S.balance, frozen: S.frozen, scammed: S.scammed, flags: S.flags, answers: S.answers, choices: S.choices, log: S.log };
}
function save() { try { localStorage.setItem("dcm-story-ch1", JSON.stringify(results())); } catch { /* private mode */ } }
window.storyResults = results;

// ---------------------------------------------------------------- the title, and the chapter
const g = {
  state: S,
  beat, say, show, choose, text, deposit, pay, freeze, call, recovery, rewind, end,
  chaos: addChaos,
  hint: t => { $("hint").textContent = t; },
  inbox: t => { P.data.bank.inbox.push(t); renderPhone(); },
};
function applyLang(l) {
  St.setLang(l);
  document.documentElement.lang = l;
  $("chaosLabel").textContent = L("CHAOS", "혼돈");
  buildPath();
  setPath(0);
}
function title() {
  const params = new URLSearchParams(location.search);
  let l = params.get("lang") === "ko" ? "ko" : "en";
  applyLang(l);
  bg("home");
  const h = el("h1"), sub = el("p"), note = el("p", "note");
  const langs = el("div", "row3");
  const start = el("button", "choice go");
  const paint = () => {
    h.textContent = L("Payday", "월급날");
    sub.textContent = L("Don't Call Me! · Chapter 1, a story prototype. Doyun is 25 and the only one bringing money home. Today is payday.", "Don't Call Me! · 1장, 스토리 프로토타입. 도윤은 스물다섯, 집에서 유일하게 돈을 버는 사람이다. 오늘은 월급날이다.");
    note.textContent = L("About 15 minutes. Sound on. Click or press Space to go on; 1 to 4 to choose. The portraits are placeholders.", "약 15분. 소리를 켜 주세요. 클릭하거나 Space로 넘기고, 1~4로 선택합니다. 인물 그림은 임시입니다.");
    start.textContent = L("Start", "시작");
  };
  for (const [k, n] of [["en", "English"], ["ko", "한국어"]]) {
    const b = el("button", `choice ${k === l ? "picked" : ""}`, n);
    b.addEventListener("click", () => { l = k; applyLang(k); [...langs.children].forEach(x => x.classList.remove("picked")); b.classList.add("picked"); paint(); });
    langs.append(b);
  }
  paint();
  const c = card([el("div", "kicker", "Don't Call Me!"), h, sub, langs, note, start]);
  report("title");
  return new Promise(res => start.addEventListener("click", () => { actx(); c.remove(); res(l); }));
}

(async function main() {
  await loadVoices();
  await title();
  const params = new URLSearchParams(location.search);
  S.t0 = performance.now();
  P.data = St.PHONE();
  S.balance = P.data.bank.balance;
  S.flags.loanReal = params.get("loan") ? params.get("loan") === "real" : Math.random() < 0.5;
  log("start", `lang ${St.lang} loan ${S.flags.loanReal ? "real" : "scam"}`);
  for (const k of Object.keys(P.data.chats)) P.unread[k] = 0;
  showMoney();
  showChaos(false);
  renderPhone();
  try {
    await St.chapter(g);
  } catch (e) {
    console.error(e);
    report(`error:${e.message}`);
  }
  save();
})();
