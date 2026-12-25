#!/usr/bin/env python3
import pathlib
items={
 "ratgeber.html": '<li><a href="steuer-nachzahlung-veranlagung.html">Steuernachzahlung nach der Veranlagung: Warum die Rechnung steigt</a></li>',
 "en/ratgeber.html": '<li><a href="steuer-nachzahlung-veranlagung.html">Tax top-up after assessment: why the bill rises</a></li>',
 "fr/ratgeber.html": '<li><a href="steuer-nachzahlung-veranlagung.html">Complément d’impôt après taxation : pourquoi la facture augmente</a></li>',
 "it/ratgeber.html": '<li><a href="steuer-nachzahlung-veranlagung.html">Supplemento d’imposta dopo la tassazione: perché la fattura aumenta</a></li>',
}
for f, item in items.items():
    p=pathlib.Path(f); t=p.read_text()
    assert '<ul class="tick">' in t and 'steuer-nachzahlung-veranlagung.html' not in t, f
    t=t.replace('<ul class="tick">', '<ul class="tick">\n      '+item, 1)
    p.write_text(t); print('ok', f)
