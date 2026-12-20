// Collects every voiced line of the Story prototype (the calls and the recovery stage, both languages)
// into tools/lines.json for voices.py.   node Prototypes/Story/tools/lines.mjs
import * as St from "../story.js";
import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const norm = s => s.replace(/\s+/g, " ").trim();
const seen = new Set();
const out = [];
const add = (voice, text) => {
  const key = `${voice}|${norm(text)}`;
  if (!seen.has(key)) { seen.add(key); out.push({ voice, text: norm(text) }); }
};
for (const lang of ["en", "ko"]) {
  St.setLang(lang);
  for (const c of Object.values(St.CALLS())) {
    const lines = [...c.lines, ...Object.values(c.endings || {}).flat(), ...(c.timeout || [])];
    for (const l of lines) add(c.voice, l.spoken || l.text);
  }
  for (const r of Object.values(St.RECOVERY()))
    for (const c of r.contacts) for (const l of c.lines) add(c.voice, l);
}
writeFileSync(join(here, "lines.json"), JSON.stringify(out, null, 1));
console.log(`${out.length} voiced lines written to tools/lines.json`);
