// Worked example + 26-canton table for elektronischer-rechtsverkehr article (2026-12-08).
// Profile: single, self-employed (Einzelfirma), taxable income CHF 95'000,
// fortune CHF 150'000, average municipal factor per canton (ESTV-parity engine 2026).
"use strict";
const E = require("./tax_engine.js");

const CANTONS = ["AG","AR","AI","BE","BL","BS","FR","GE","GR","JU","LI","LU","NE","NW","OW","SG","SH","SO","SZ","TG","UR","VD","VS","ZG","ZH","ZO"];

const r = E.estimate({ taxable: 95000, canton: "ZH", married: false, children: 0, fortune: 150000 });
console.log("ZH detail:", JSON.stringify({
  taxable: r.taxable, federal: r.federal, cantonalCommunal: r.cantonTax + r.cityTax,
  fortuneTax: r.fortuneTax, personnel: r.personnelTax, total: r.total,
  effectivePct: (r.effective * 100).toFixed(1)
}, null, 1));

const rows = [];
for (const c of CANTONS) {
  const x = E.estimate({ taxable: 95000, canton: c, married: false, children: 0, fortune: 150000 });
  rows.push([c, Math.round(x.federal), Math.round(x.cantonTax + x.cityTax), Math.round(x.fortuneTax), Math.round(x.personnelTax), Math.round(x.total)]);
}
rows.sort((a, b) => a[5] - b[5]);
console.log("sorted by total asc:");
for (const row of rows) console.log(row.join("\t"));
