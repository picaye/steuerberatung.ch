const E = require("./tax_engine.js");
for (const c of ["ZH","GE","LU","TI","BS","VD"]) {
  const r = E.calcGross({canton:c, gross:130000, married:false, children:0, age:35});
  console.log(c, JSON.stringify(r));
}
const r2 = E.calcGross({canton:"ZH", gross:130000, married:false, children:0, age:35, deductions:{kk:2800, pillar3a:7056}});
console.log("ZH+ded", JSON.stringify(r2));
