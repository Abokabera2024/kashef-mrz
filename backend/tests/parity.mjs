// بيقارن محرك المتصفح (engine.js) بكود البايثون على حالات متولدة
import { createRequire } from "module"; import fs from "fs";
const require = createRequire(import.meta.url);
const E = require("../../frontend/engine.js");
const cases = JSON.parse(fs.readFileSync(new URL("./parity_cases.json", import.meta.url)));
const T = new Date(Date.UTC(2026, 11, 8)); let bad = 0;
for (const c of cases) {
  const r = E.check(c.a, c.b, c.src, c.lc, T);
  const same = r.level === c.level && r.risk_score === c.score && JSON.stringify(r.checks.map(x => [x.id, x.status])) === JSON.stringify(c.checks) && JSON.stringify(r.fields) === JSON.stringify(c.fields) && JSON.stringify(r.lines)===JSON.stringify(c.lines);
  if (!same && bad++ < 3) console.log(JSON.stringify({a:c.a,b:c.b,src:c.src,py:[c.level,c.score,c.checks.filter(x=>x[1]!="pass"),c.fields],js:[r.level,r.risk_score,r.checks.filter(x=>x.status!="pass").map(x=>[x.id,x.status]),r.fields]}));
}
console.log(`mismatch ${bad} / ${cases.length}`);
const s = E.samples(); console.log(s.map(x => x.label + " → " + E.check(x.line1, x.line2).level).join("\n"));
