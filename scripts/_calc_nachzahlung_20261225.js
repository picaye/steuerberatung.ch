const E=require('./tax_engine.js');
for (const c of ['ZH','LU','BS','TI','VD','GE','BE','AG']){
  const r=E.calcGross({canton:c, gross:90000, married:false, children:0, age:38});
  console.log(c, JSON.stringify({federal:r.federal, cantonTax:r.cantonTax, cityTax:r.cityTax, personnel:r.personnelTax, total:r.total, taxableCant:r.taxableCant, taxableFed:r.taxableFed}));
}
// with 3a max 2026 for employee with pension (7258) and kk
const r=E.calcGross({canton:'ZH', gross:90000, married:false, children:0, age:38, deductions:{pillar3a:7258}});
console.log('ZH+3a7258', JSON.stringify(r));
const r2=E.calcGross({canton:'ZH', gross:90000, married:false, children:0, age:38, deductions:{pillar3a:7258, kk:3000}});
console.log('ZH+3a+kk', JSON.stringify(r2));
