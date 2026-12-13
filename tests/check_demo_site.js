const fs = require("fs");
const path = require("path");
const vm = require("vm");

const root = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(root, "outputs", "demo_site.html"), "utf8");
const grab = id => html.match(new RegExp(`<script id="${id}"[^>]*>([\\s\\S]*?)</script>`))[1];
const D = JSON.parse(grab("data"));
const ctx = { module: { exports: {} } };
vm.createContext(ctx);
vm.runInContext(grab("core"), ctx);
const { buildModel, tagWords, tokenise } = ctx.module.exports;
const model = buildModel(D.model);

const tsv = f => fs.readFileSync(path.join(root, f), "utf8").split(/\r?\n/).filter(Boolean).slice(1).map(l => l.split("\t"));
let fails = 0;
const report = (name, ok, total) => { console.log(`${ok === total ? "PASS" : "FAIL"}  ${name}: ${ok} / ${total}`); if (ok !== total) fails++; };

const sents = new Map();
for (const [sid, , w, gold, hmm] of tsv("outputs/test_predictions.tsv")) {
  if (!sents.has(sid)) sents.set(sid, { words: [], hmm: [] });
  sents.get(sid).words.push(w); sents.get(sid).hmm.push(hmm);
}
let ok = 0, total = 0;
for (const s of sents.values()) {
  const r = tagWords(model, s.words);
  r.tags.forEach((t, i) => { total++; if (t === s.hmm[i]) ok++; });
}
report("WIC test tags match Python", ok, total);

const gp = new Map();
for (const [sid, w, tag, sym] of tsv("data/gpac/gpac_auto_tagged.tsv")) {
  if (!gp.has(sid)) gp.set(sid, []);
  gp.get(sid).push({ w, tag, sym: sym || "" });
}
let tokOk = 0, tagOk = 0, symOk = 0, n = 0, nTok = 0;
for (const [sid, , , text] of tsv("data/gpac/gpac_sentences.tsv")) {
  const gold = gp.get(sid), toks = tokenise(text);
  nTok++; if (JSON.stringify(toks) === JSON.stringify(gold.map(g => g.w))) tokOk++;
  const r = tagWords(model, gold.map(g => g.w));
  gold.forEach((g, i) => { n++; if (r.tags[i] === g.tag) tagOk++; if ((r.mapped[i].unk ? r.mapped[i].sym : "") === g.sym) symOk++; });
}
report("GPAC tokenisation matches Python (sentences)", tokOk, nTok);
report("GPAC <UNK> symbols match Python", symOk, n);
report("GPAC tags match Python", tagOk, n);

const w = tagWords(model, D.worked.words);
report("worked example path", w.path.every((t, i) => t === D.worked.path[i]) ? 1 : 0, 1);
report("worked example score", Math.abs(w.score - D.worked.score) < 1e-3 ? 1 : 0, 1);
process.exit(fails ? 1 : 0);
