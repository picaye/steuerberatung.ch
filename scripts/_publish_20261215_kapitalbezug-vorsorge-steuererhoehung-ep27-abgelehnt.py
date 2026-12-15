#!/usr/bin/env python3
# Build kapitalbezug-vorsorge-steuererhoehung-ep27-abgelehnt in de/en/fr/it via article_template.
# (Pin-aware picker pick for slot 2026-12-15, card t_4fa4b841.)
# Worked example computed against scripts/tax_engine.js (ESTV-parity engine, 2026):
#   federal capital tax = 1/5 of ordinary tariff (Art. 38 II DBG):
#   100k -> tariff 2'684.35 -> 536.87 (0.54%); 300k -> 26'103.35 -> 5'220.67 (1.74%);
#   500k -> 52'503.35 -> 10'500.67 (2.10%); stagger 5x100k = 2'684.35 total; 10x50k = 801.60.
# Official facts verified against the EFD Botschaft EP27 PDF (19.09.2025, extracted locally):
#   progressive special tariff: 3% >100k, 5% >250k, 7.5% >1M, 11.5% >10M; no extra burden <=100k;
#   Table 59 (2025 tariff): 500k current 2.101% vs reform 3.473%; 1M 2.300% vs 4.236%;
#   Table 58 (ESTV Steuerrechner): cantonal burden on 1M withdrawal, single 65, capital city.
# Parliament: Ständerat struck it (winter session 2025); FK-N followed 20.02.2026 (parlament.ch);
#   Nationalrat confirmed deletion 04.03.2026 (SVV). Package adopted reduced (EFD: 1.4/1.9/~2.0 Mrd).
# Number style: DE/FR/IT comma decimal + apostrophe thousands; EN dot decimal + comma thousands.
import sys, os
REPO = "/Users/pino/Code/steuerberatung.ch"
sys.path.insert(0, os.path.join(REPO, "scripts"))
import article_template as at

SLUG = "kapitalbezug-vorsorge-steuererhoehung-ep27-abgelehnt"

EFD_PAGE = "https://www.efd.admin.ch/de/entlastungspaket-27"
EFD_MSG  = "https://www.efd.admin.ch/dam/de/sd-web/RNU8WrkGOw4d/botschaft-entlastungspaket-2027-de.pdf"
DBG = "https://www.fedlex.admin.ch/eli/cc/1991/1184_1184_1184/"
WL  = "https://www.estv.admin.ch/dam/de/sd-web/oQ0wWcDmCJTS/2a-2026-{l}.pdf"
SVV = "https://svv.ch/de/news/medienmitteilung/parlament-verhindert-schwaechung-der-beruflichen-und-privaten-vorsorge"
CHCH = {"en": "https://www.ch.ch/en/3rd-pillar", "fr": "https://www.ch.ch/fr/3eme-pilier"}

SRC = {
 "de": [(EFD_PAGE, "EFD: Entlastungspaket 27 – aktueller Stand, Chronologie und Massnahmenliste"),
        (EFD_MSG, "EFD: Botschaft zum Entlastungspaket 2027 (19.09.2025) – Massnahme «Höhere Besteuerung von Kapitalbezügen», Tabellen 58/59"),
        (DBG+"de", "DBG (SR 642.11): Art. 38 – Kapitalleistungen aus Vorsorge, gesonderte Besteuerung zum Fünftel des Tarifs"),
        (WL.format(l="de"), "ESTV: Wegleitung zur Steuererklärung für natürliche Personen 2026 – Kapitalleistungen aus Vorsorge"),
        (SVV, "SVV: Nationalrat bestätigt die Streichung der Steuererhöhung auf Vorsorgekapitalbezüge (4. März 2026)")],
 "en": [(EFD_PAGE, "Federal Finance Administration (EFD): Relief package 27 – current status, chronology and list of measures"),
        (EFD_MSG, "EFD: Message on the 2027 relief package (19 Sep 2025) – measure 'higher taxation of capital payments', Tables 58/59"),
        (DBG+"en", "Federal Act on Direct Federal Tax (SR 642.11): Art. 38 – pension lump sums taxed separately at one-fifth of the tariff"),
        (WL.format(l="en"), "ESTV: Tax return guide for natural persons 2026 – capital payments from pension provision"),
        (CHCH["en"], "ch.ch: The 3rd pillar (pillar 3a)")],
 "fr": [(EFD_PAGE, "Administration fédérale des finances (AFC) : Paquet de décharges 27 – état actuel, chronologie et liste des mesures"),
        (EFD_MSG, "AFC : Message relatif au paquet de décharges 2027 (19.09.2025) – mesure «imposition plus élevée des prestations en capital», tableaux 58/59"),
        (DBG+"fr", "LIFD (SR 642.11) : art. 38 – prestations en capital de prévoyance, imposées séparément au cinquième du tarif"),
        (WL.format(l="fr"), "AFC : Guide de déclaration d'impôt pour personnes physiques 2026 – prestations en capital de prévoyance"),
        (CHCH["fr"], "ch.ch : Le 3e pilier (pilier 3a)")],
 "it": [(EFD_PAGE, "Amministrazione federale delle finanze (UFF) : Pacchetto di sgombero 27 – stato attuale, cronologia ed elenco delle misure"),
        (EFD_MSG, "UFF : Messaggio sul pacchetto di sgombero 2027 (19.09.2025) – misura «tassazione più elevata delle prestazioni in capitale», tabelle 58/59"),
        (DBG+"it", "LIFD (SR 642.11): art. 38 – prestazioni in capitale della previdenza, tassate separatamente a un quinto del tariffario"),
        (WL.format(l="it"), "AFC: Guida alla dichiarazione per persone fisiche 2026 – prestazioni in capitale della previdenza")],
}

TITLE = {
 "de": "Kapitalbezug 2. und 3. Säule: geplante Steuererhöhung ist vom Tisch",
 "en": "Lump sums from pillar 2 and pillar 3: the planned tax increase is off the table",
 "fr": "Retraits en capital du 2e et 3e pilier : l'augmentation d'impôt prévue est écartée",
 "it": "Prelievi in capitale del 2° e 3° pilastro: l'aumento d'imposta previsto è messo da parte",
}

META = {
 "de": "Das Entlastungspaket 27 wollte Kapitalbezüge aus Pensionskasse und Säule 3a ab CHF 100'000 höher besteuern. Das Parlament hat die Massnahme gestrichen. Was jetzt gilt und warum Bezüge staffeln trotzdem klug bleibt.",
 "en": "Relief package 27 wanted to tax pension-fund and pillar 3a lump sums above CHF 100,000 more heavily. Parliament struck the measure. What applies now and why staggering withdrawals still makes sense.",
 "fr": "Le paquet de décharges 27 voulait imposer plus lourdement les retraits en capital de la caisse de pension et du pilier 3a au-delà de CHF 100'000. Le Parlement a supprimé la mesure. Ce qui s'applique aujourd'hui et pourquoi échelonner les retraits reste judicieux.",
 "it": "Il pacchetto di sgombero 27 voleva tassare più pesantemente i prelievi in capitale dalla cassa di pensione e dal pilastro 3a oltre CHF 100'000. Il Parlamento ha cancellato la misura. Cosa vale oggi e perché scaglionare i prelievi resta sensato.",
}

# ============================ DEUTSCH ============================
DE = [
("Was EP27 plante: ein progressiver Spezialtarif statt des Fünftels",
 """<p>Das <strong>Entlastungspaket 27 (EP27)</strong> war das Sparpaket des Bundesrats für den Bundeshaushalt: Botschaft vom 19. September 2025, ursprünglicher Entwurf mit 2,4 Milliarden Franken Entlastung für 2027 und rund 3 Milliarden pro Jahr für 2028/2029; die Vernehmlassung lief vom 29. Januar bis 5. Mai 2025 und umfasste 59 Massnahmen. Auf der Einnahmenseite waren rund 300 Millionen Franken vorgesehen – unter anderem eine <strong>höhere Besteuerung von Kapitalbezügen aus der 2. Säule (Pensionskasse) und der Säule 3a</strong>. Betroffen war allein die direkte Bundessteuer; die Kantone und Gemeinden waren von der Massnahme nie erfasst.</p>
<p>Der Mechanismus: Heute werden Kapitalleistungen aus der Vorsorge gesondert zu <strong>einem Fünftel des ordentlichen Tarifs</strong> besteuert (Art. 38 Abs. 2 DBG) – dadurch bleibt die maximale Bundesteuer bei hohen Bezügen bei 2,3 Prozent. Die Massnahme sollte diesen Fünftel-Tarif durch einen <strong>progressiven Spezialtarif</strong> ersetzen: Bis CHF 100'000 keine Mehrbelastung (der neue Tarif bildet die heute milderen Tarife für Verheiratete ab); darüber steigen die Grenzsteuersätze auf <strong>3 Prozent</strong>, ab CHF 250'000 auf <strong>5 Prozent</strong>, ab CHF 1 Million auf <strong>7,5 Prozent</strong> und ab CHF 10 Millionen auf <strong>11,5 Prozent</strong> (Botschaft EP27).</p>
<p>Ziel der Reform war es, die steuerliche Begünstigung hoher Kapitalbezüge gegenüber Renten zu reduzieren – die Botschaft hielt die aktuelle Reduktion «insbesondere bei hohen Kapitalleistungen» für eine «zu weitgehende Entlastung» und wollte Mehreinnahmen bei der direkten Bundessteuer erzielen. Wer betroffen wäre: vor allem <strong>grosse Kapitalbezüge aus der 2. Säule</strong>. Säule-3a-Bezüge blieben wegen der typischen Staffelung über mehrere Konten und Jahre meist verschont – ausgenommen die höheren 3a-Guthaben von <strong>Selbständigerwerbenden ohne Pensionskasse</strong>, für die die Säule 3a den Ersatz der fehlenden 2. Säule bildet.</p>
<p><strong>Praxistipp:</strong> Die Botschaft zeigt selbst (Tabelle 59), dass Bezüge bis CHF 100'000 auch im Reformszenario keine Mehrbelastung gebracht hätten. Die eigentliche Bremse für grosse Bezüge wäre die Staffelung über mehrere Steuerjahre gewesen – die heute unverändert gilt.</p>"""),

("Was das Parlament entschied: die Massnahme ist gestrichen",
 """<p>Der <strong>Ständerat</strong> strich die Massnahme in der Wintersession 2025 (Dezember) als Erstrat. Die Finanzkommission des Nationalrates folgte ihm am 20. Februar 2026 weitgehend und nahm die Vorlage mit 17 zu 8 Stimmen an. Der <strong>Nationalrat bestätigte die Streichung am 4. März 2026</strong> als Zweitrat. Damit ist die geplante Steuererhöhung endgültig vom Tisch – ein Referendum gegen das Paket als Ganzes würde eine nicht verabschiedete Massnahme nicht wieder in Kraft setzen.</p>
<p>Das Paket overall wurde in abgespeckter Form verabschiedet: rund <strong>1,4 Milliarden Franken Entlastung für 2027, 1,9 Milliarden für 2028 und fast 2 Milliarden für 2029</strong> (EFD) – die höhere Besteuerung der Kapitalbezüge ist nicht Teil davon. Der Bundesrat warnt selbst, dass zusätzliche Korrekturen nötig bleiben (Ausgabenwachstum, namentlich im Verteidigungsbereich) – künftige Sparrunden könnten ein ähnliches Konzept wieder aufgreifen.</p>
<p>Für Ihre Planung ist allein das verabschiedete Recht massgebend: <strong>Art. 38 DBG gilt unverändert.</strong> Wer einen grossen Bezug plant, sollte die Staffelung weiter nutzen – sie bleibt das wichtigste Steuermittel bei grossen Kapitalbezügen.</p>"""),

("Was heute gilt: der Fünftel-Tarif – Rechenbeispiel",
 """<p>Rechtsgrundlage ist <strong>Art. 38 Abs. 1–3 DBG</strong>: Kapitalleistungen aus der Vorsorge werden gesondert vom übrigen Einkommen besteuert, unterliegen stets einer vollen Jahressteuer für das Jahr des Zuflusses und werden zu <strong>einem Fünftel des Tarifs nach Art. 36</strong> berechnet; Sozialabzüge gibt es nicht. Die Tarifmilderung begrenzt den Maximalsatz der direkten Bundessteuer bei hohen Kapitalleistungen auf 2,3 Prozent (Botschaft EP27).</p>
<p>Rechenbeispiel auf Bundesebene (alleinstehend, ESTV-Tarif 2026):</p>
<table><thead><tr><th>Kapitalbezug</th><th>Ordentlicher Tarif (Art. 36)</th><th>Kapitalsteuer (Fünftel)</th><th>Effektiv</th></tr></thead><tbody>
<tr><td>CHF 100'000</td><td>CHF 2'684,35</td><td><strong>CHF 536,87</strong></td><td>0,54 %</td></tr>
<tr><td>CHF 300'000</td><td>CHF 26'103,35</td><td><strong>CHF 5'220,67</strong></td><td>1,74 %</td></tr>
<tr><td>CHF 500'000</td><td>CHF 52'503,35</td><td><strong>CHF 10'500,67</strong></td><td>2,10 %</td></tr>
</tbody></table>
<p class="muted">Annahmen: direkte Bundessteuer 2026, alleinstehend; Kantons- und Gemeindesteuern kommen hinzu (siehe Abschnitt «Kantonale Unterschiede»). Die offiziellen Prozentwerte der Botschaft (Tarif 2025: 0,538 % bei CHF 100'000; 2,101 % bei CHF 500'000) bestätigen die Rechnung.</p>
<div class="cta-mid"><strong>Ihr Bezug ist grösser als CHF 100'000?</strong> Eine <a href="partner-pruefung.html">geprüfte Fachperson</a> rechnet Ihren Kapitalbezug für Ihren Kanton durch – inklusive Staffelungsplan über mehrere Steuerjahre: <a href="kontakt.html">Offerte anfragen</a>.</div>
<p><strong>Praxistipp:</strong> Ihre Gesamtlast hängt vom Wohnsitzkanton ab. Der <a href="bezugsrechner.html">Kapitalbezugsrechner</a> rechnet Bund und Kanton mit Kantonswahl; für Säule-3a-Fragen lohnt der <a href="3a-rechner.html">3a-Rechner</a>.</p>"""),

("Was die Reform gebracht hätte: die offiziellen Zahlen",
 """<p>Die Botschaft selbst bezifferte die Mehrbelastung im Reformszenario (Tabelle 59, direkte Bundessteuer nach dem Tarif 2025, alleinstehend):</p>
<table><thead><tr><th>Kapitalbezug</th><th>Geltendes Recht (heute)</th><th>Reformszenario (geplant)</th></tr></thead><tbody>
<tr><td>CHF 150'000</td><td>0,944 %</td><td>1,242 %</td></tr>
<tr><td>CHF 200'000</td><td>1,291 %</td><td>1,682 %</td></tr>
<tr><td>CHF 500'000</td><td>2,101 % (≈ CHF 10'505)</td><td>3,473 % (≈ CHF 17'365)</td></tr>
<tr><td>CHF 1'000'000</td><td>2,300 % (CHF 23'000)</td><td>4,236 % (≈ CHF 42'360)</td></tr>
</tbody></table>
<p class="muted">Die Frankenbeträge sind aus den offiziellen Prozentwerten der Botschaft gerechnet (Tarif 2025, alleinstehend, Bund). Auf CHF 500'000 bezogen hätte die Reform rund CHF 6'900 Mehrsteuer bedeutet, auf CHF 1 Million rund CHF 19'400.</p>
<p>Für <strong>Ehepaare</strong> hätte es sogar Entlastungen gegeben: Im Reformszenario wurden die Kapitalleistungen beider Ehegatten nicht mehr zusammengerechnet. Beispiel der Botschaft: Bezogen je Person CHF 50'000 im gleichen Jahr – heute werden die Beträge zu CHF 100'000 addiert und mit 0,363 % (CHF 363) besteuert; im Reformszenario hätte jede Person 0,081 % auf ihre CHF 50'000 gezahlt (je CHF 41). Alleinstehende bis CHF 100'000 hätten den milderen Verheirateten-Tarif gehabt.</p>
<p>Für <strong>Selbstständige</strong> wäre die Reform eine Mahnung gewesen: Die höheren Säule-3a-Guthaben von Selbständigerwerbenden ohne Pensionskasse wären «in deutlich geringerem Ausmass» betroffen worden – die Säule 3a erfüllt dort die Funktion der fehlenden 2. Säule und sollte daher steuerlich nicht schlechtergestellt werden. Die Botschaft sah die Massnahme deshalb «einzig auf den Entscheid zwischen Renten- und Kapitalbezug» gerichtet.</p>
<p><strong>Praxistipp:</strong> Die Massnahme ist tot, aber die Logik bleibt: Der Bund erachtet die Privilegierung grosser Kapitalbezüge als «zu weitgehend». In künftigen Sparpaketen kann ein ähnliches Konzept wiederkehren – wer heute staffelt, ist für beide Welten gerüstet.</p>"""),

("Kantonale Unterschiede: EP27 betraf nur den Bund",
 """<p>EP27 war eine rein bundesrechtliche Massnahme – die kantonale und kommunale Besteuerung von Kapitalbezügen war <strong>nie betroffen</strong>. Die Kantone mildern die Steuer bei Kapitalauszahlungen aus Vorsorge sehr unterschiedlich (Botschaft, Tabelle 58): Reduktion des satzbestimmenden Einkommens beim ordentlichen Tarif – über einen Rentensatz (TI, VS) oder einen fixen Multiplikator (ZH, SZ, GR); Reduktion ausgehend vom ordentlichen Tarif via Multiplikator (LU, OW, NW, SO, SH, AI, AG, VD, NE, GE); ein proportionaler Spezialtarif (UR, GL, SG, TG, JU); ein progressiver Spezialtarif (BE, ZG, FR, BS, BL, AR). Verbreitet ist die Kombination mit einem Mindeststeuersatz.</p>
<p>So hoch fiel die totale Steuerbelastung auf einen Kapitalbezug von <strong>CHF 1 Million</strong> aus (alleinstehend, Alter 65, Kantonshauptort; ESTV-Steuerrechner, wiedergegeben in Tabelle 58 der Botschaft):</p>
<table><thead><tr><th>Steuerort</th><th>Belastung auf CHF 1 Mio. Kapitalbezug</th></tr></thead><tbody>
<tr><td>Bund (direkte Bundessteuer)</td><td>2,30 %</td></tr>
<tr><td>Appenzell I.Rh.</td><td>3,04 %</td></tr>
<tr><td>Schaffhausen</td><td>3,39 %</td></tr>
<tr><td>Zug</td><td>3,98 %</td></tr>
<tr><td>Luzern</td><td>6,06 %</td></tr>
<tr><td>Waadt</td><td>6,77 %</td></tr>
<tr><td>Basel-Stadt</td><td>7,68 %</td></tr>
<tr><td>Schwyz</td><td>8,13 %</td></tr>
<tr><td>Zürich</td><td>8,86 %</td></tr>
</tbody></table>
<p class="muted">Totale Belastung (Bund + Kanton + Gemeinde) auf einen Kapitalbezug von CHF 1 Million, alleinstehend, Kantonshauptort – Quelle: ESTV-Steuerrechner via Botschaft EP27, Tabelle 58. Der Wohnsitzkanton kann die Last mehr als verdreifachen.</p>
<p><strong>Wichtig – Zusammenrechnung:</strong> Viele Kantone rechnen Kapitalleistungen aus derselben Quelle im gleichen Steuerjahr zusammen (u. a. Zürich, Luzern, Basel-Stadt) – wer Pensionskasse und Säule 3a im selben Jahr bezieht, rutscht in höhere Tarifstufen. Details im Beitrag <a href="saeule-3a-bezug-staffeln.html">Säule 3a Bezug: gestaffelt auszahlen</a>.</p>
<p><strong>Praxistipp:</strong> Rechnen Sie Ihren Wohnsitzkanton im <a href="bezugsrechner.html">Kapitalbezugsrechner</a> durch; verbindliche Sätze nennt Ihre kantonale Steuerverwaltung.</p>"""),

("Warum Staffelung trotzdem klug bleibt – und was Sie jetzt tun",
 """<p>Der Fünftel-Tarif ist <strong>progressiv</strong>: Ein grosses Einzel-Jahr kostet prozentual deutlich mehr als mehrere kleine Bezüge über Jahre. Rechenbeispiel auf Bundesebene (ESTV-Tarif 2026, alleinstehend): Ein Bezug von <strong>CHF 500'000 in einem Jahr</strong> kostet CHF 10'500,67. Verteilen Sie denselben Betrag auf <strong>fünf Bezüge zu je CHF 100'000 über fünf Jahre</strong>, zahlen Sie insgesamt nur CHF 2'684,35 – eine Ersparnis von <strong>CHF 7'816,32</strong>. Mit <strong>zehn Bezügen zu je CHF 50'000</strong> sinkt die Bundessteuer auf CHF 801,60 (Ersparnis CHF 9'699,07). Die kantonalen Tarife folgen demselben Muster.</p>
<p>Die zwei Fallen dabei: Erstens wird im <strong>gleichen Steuerjahr</strong> Zusammenrechnung angewendet (siehe Abschnitt oben). Zweitens gilt für die Säule 3a: <strong>Ein Konto = ein Bezug</strong> – Teilbezüge sind nicht zulässig, und bestehende Guthaben lassen sich nicht nachträglich in mehrere Konten aufteilen (ESTV-Kreisschreiben 18a). Wer staffeln will, muss mehrere 3a-Konten <em>vor</em> dem Bezugsjahr führen.</p>
<p><strong>Ihre nächsten Schritte:</strong></p>
<ul>
<li><strong>Bezüge über mehrere Steuerjahre planen</strong> – Teilpensionierung oder gestaffelte Auflösung mehrerer 3a-Konten (Details: <a href="saeule-3a-bezug-staffeln.html">Staffelung</a> und <a href="teilliquidation-pensionskasse-auszahlung.html">Teilliquidation</a>).</li>
<li><strong>Selbstständige:</strong> Beiträge in die Säule 3a sind vom Einkommen abziehbar; freiwillige Überobligatorik in der Pensionskasse (2. Säule) ebenso. Prüfen Sie, ob Ihr Guthaben die Staffelung erlaubt.</li>
<li><strong>Ehepaare:</strong> Bezugsjahr koordinieren – bei gemeinsamer Veranlagung werden Bezüge beider Partner im selben Jahr zusammengerechnet.</li>
<li><strong>Politisch bleiben:</strong> Der Bund braucht weitere Korrekturen (EFD); eine ähnliche Idee kann in künftigen Sparpaketen wiederkehren. Wer heute staffelt, ist gewappnet.</li>
</ul>
<p><strong>Jetzt rechnen:</strong> <a href="3a-rechner.html">3a-Rechner</a> (Abzug und Nachzahlung) · <a href="bezugsrechner.html">Kapitalbezugsrechner</a> (Bund + Kanton, mit Staffelungsvergleich) · <a href="rechner.html">Steuerrechner</a> für Ihre gesamte Einkommenssteuer · oder lassen Sie Ihren Bezugsplan von einer geprüften Fachperson durchsehen: <a href="kontakt.html">Beratung anfragen</a>. Grundlegend zum Vergleich Rente versus Kapital: <a href="pensionskasse-kapital-oder-rente-steuern.html">Pensionskasse: Kapitalbezug anstatt Rente</a>.</p>"""),
]

# ============================ ENGLISH ============================
EN = [
("What relief package 27 planned: a progressive special tariff instead of the one-fifth rule",
 """<p>The <strong>2027 relief package (EP27)</strong> was the Federal Council's savings package for the federal budget: message of 19 September 2025, original draft with CHF 2.4 billion of relief for 2027 and around CHF 3 billion per year for 2028/2029; the consultation ran from 29 January to 5 May 2025 and covered 59 measures. Around CHF 300 million was to come from the revenue side – including a <strong>higher taxation of lump-sum withdrawals from the second pillar (pension fund) and pillar 3a</strong>. Only the federal direct tax was affected; the cantons and communes were never part of the measure.</p>
<p>The mechanism: today, capital payments from pension provision are taxed separately at <strong>one-fifth of the ordinary tariff</strong> (Art. 38 para. 2 DTA) – which caps the maximum federal rate on large withdrawals at 2.3 per cent. The measure was to replace this one-fifth tariff with a <strong>progressive special tariff</strong>: no additional burden up to CHF 100,000 (the new tariff mirrors the milder rates currently applied to married couples); above that, marginal rates of <strong>3 per cent</strong>, rising to <strong>5 per cent</strong> above CHF 250,000, <strong>7.5 per cent</strong> above CHF 1 million and <strong>11.5 per cent</strong> above CHF 10 million (EP27 message).</p>
<p>The reform aimed to reduce the tax advantage of large capital withdrawals compared with pensions – the message considered the current reduction "an excessively generous relief, especially for high capital payments" and wanted additional revenue for the federal direct tax. Who would have been affected: above all <strong>large lump sums from the second pillar</strong>. Pillar 3a withdrawals would usually have escaped, because balances are typically spread over several accounts and years – except for the higher pillar 3a balances of the <strong>self-employed without a pension fund</strong>, for whom pillar 3a stands in for the missing second pillar.</p>
<p><strong>Practical tip:</strong> The message itself shows (Table 59) that withdrawals up to CHF 100,000 would not have cost more even in the reform scenario. The real brake on large withdrawals would have been staggering across several tax years – which remains unchanged today.</p>"""),

("What parliament decided: the measure was struck out",
 """<p>The <strong>Council of States</strong> struck the measure in the winter session of 2025 (December) as the first chamber. The National Council's finance committee largely followed it on 20 February 2026 and adopted the bill by 17 to 8 votes. The <strong>National Council confirmed the deletion on 4 March 2026</strong> as the second chamber. The planned tax increase is therefore definitively off the table – a referendum against the package as a whole would not reinstate a measure that was never adopted.</p>
<p>The package overall was adopted in reduced form: around <strong>CHF 1.4 billion of relief for 2027, CHF 1.9 billion for 2028 and almost CHF 2 billion for 2029</strong> (EFD) – the higher taxation of capital payments is not part of it. The Federal Council itself warns that further corrections will be needed (spending growth, notably in defence) – future savings rounds could pick up a similar idea again.</p>
<p>For your planning, only the adopted law matters: <strong>Art. 38 DTA applies unchanged.</strong> Anyone planning a large withdrawal should keep using staggering – it remains the most important tax lever for large capital payments.</p>"""),

("What applies today: the one-fifth tariff – a worked example",
 """<p>The legal basis is <strong>Art. 38 para. 1–3 DTA</strong>: capital payments from pension provision are taxed separately from other income, always subject to a full annual tax for the year in which they fall due, calculated at <strong>one-fifth of the tariff under Art. 36</strong>; social deductions are not granted. The tariff reduction caps the maximum federal direct tax rate on high capital payments at 2.3 per cent (EP27 message).</p>
<p>Worked example at federal level (single, ESTV tariff 2026):</p>
<table><thead><tr><th>Lump sum</th><th>Ordinary tariff (Art. 36)</th><th>Capital tax (one-fifth)</th><th>Effective</th></tr></thead><tbody>
<tr><td>CHF 100,000</td><td>CHF 2,684.35</td><td><strong>CHF 536.87</strong></td><td>0.54%</td></tr>
<tr><td>CHF 300,000</td><td>CHF 26,103.35</td><td><strong>CHF 5,220.67</strong></td><td>1.74%</td></tr>
<tr><td>CHF 500,000</td><td>CHF 52,503.35</td><td><strong>CHF 10,500.67</strong></td><td>2.10%</td></tr>
</tbody></table>
<p class="muted">Assumptions: federal direct tax 2026, single; cantonal and communal taxes are added (see the cantonal differences section below). The official percentage figures in the message (2025 tariff: 0.538% at CHF 100,000; 2.101% at CHF 500,000) confirm the calculation.</p>
<div class="cta-mid"><strong>Is your withdrawal larger than CHF 100,000?</strong> A <a href="partner-pruefung.html">verified professional</a> will calculate your capital withdrawal for your canton – including a staggering plan across several tax years: <a href="kontakt.html">request a quote</a>.</div>
<p><strong>Practical tip:</strong> Your total burden depends on your canton of residence. The <a href="bezugsrechner.html">capital-withdrawal tax calculator</a> computes federal and cantonal tax with a canton selector; for pillar 3a questions the <a href="3a-rechner.html">3a calculator</a> is worth using.</p>"""),

("What the reform would have cost: the official figures",
 """<p>The message itself quantified the additional burden in the reform scenario (Table 59, federal direct tax under the 2025 tariff, single):</p>
<table><thead><tr><th>Lump sum</th><th>Current law (today)</th><th>Reform scenario (planned)</th></tr></thead><tbody>
<tr><td>CHF 150,000</td><td>0.944%</td><td>1.242%</td></tr>
<tr><td>CHF 200,000</td><td>1.291%</td><td>1.682%</td></tr>
<tr><td>CHF 500,000</td><td>2.101% (≈ CHF 10,505)</td><td>3.473% (≈ CHF 17,365)</td></tr>
<tr><td>CHF 1,000,000</td><td>2.300% (CHF 23,000)</td><td>4.236% (≈ CHF 42,360)</td></tr>
</tbody></table>
<p class="muted">The franc amounts are calculated from the message's official percentage figures (2025 tariff, single, federal). On CHF 500,000 the reform would have meant roughly CHF 6,900 more tax; on CHF 1 million roughly CHF 19,400.</p>
<p>For <strong>married couples</strong> there would even have been relief: in the reform scenario the capital payments of both spouses were no longer added together. Example from the message: each person withdraws CHF 50,000 in the same year – today the amounts are added to CHF 100,000 and taxed at 0.363% (CHF 363); in the reform scenario each person would have paid 0.081% on their own CHF 50,000 (CHF 41 each). Single people up to CHF 100,000 would have had the milder married-couple tariff.</p>
<p>For the <strong>self-employed</strong>, the reform would have been a warning shot: the higher pillar 3a balances of self-employed people without a pension fund would have been affected "to a significantly lesser extent" – pillar 3a fulfils the function of the missing second pillar there and should not be taxed worse. The message therefore saw the measure as directed "solely at the decision between pension and capital withdrawal".</p>
<p><strong>Practical tip:</strong> The measure is dead, but the logic remains: the federal government considers the privileged treatment of large capital withdrawals "too generous". A similar concept can return in future savings packages – anyone who staggers today is prepared for both worlds.</p>"""),

("Cantonal differences: EP27 concerned only the federal government",
 """<p>EP27 was a purely federal measure – the cantonal and communal taxation of capital withdrawals was <strong>never affected</strong>. The cantons mitigate the tax on capital payments from pension provision in very different ways (message, Table 58): reducing the rate-determining income under the ordinary tariff – via a pension rate (TI, VS) or a fixed multiplier (ZH, SZ, GR); reducing from the ordinary tariff via a multiplier (LU, OW, NW, SO, SH, AI, AG, VD, NE, GE); a proportional special tariff (UR, GL, SG, TG, JU); a progressive special tariff (BE, ZG, FR, BS, BL, AR). Combination with a minimum rate is common.</p>
<p>This is how high the total tax burden on a capital withdrawal of <strong>CHF 1 million</strong> would have been (single, age 65, cantonal capital; ESTV tax calculator, reproduced in Table 58 of the message):</p>
<table><thead><tr><th>Tax jurisdiction</th><th>Burden on a CHF 1 million lump sum</th></tr></thead><tbody>
<tr><td>Federal (direct federal tax)</td><td>2.30%</td></tr>
<tr><td>Appenzell Innerrhoden</td><td>3.04%</td></tr>
<tr><td>Schaffhausen</td><td>3.39%</td></tr>
<tr><td>Zug</td><td>3.98%</td></tr>
<tr><td>Lucerne</td><td>6.06%</td></tr>
<tr><td>Vaud</td><td>6.77%</td></tr>
<tr><td>Basel-Stadt</td><td>7.68%</td></tr>
<tr><td>Schwyz</td><td>8.13%</td></tr>
<tr><td>Zurich</td><td>8.86%</td></tr>
</tbody></table>
<p class="muted">Total burden (federal + cantonal + communal) on a CHF 1 million capital withdrawal, single, cantonal capital – source: ESTV tax calculator via EP27 message, Table 58. The canton of residence can more than triple the burden.</p>
<p><strong>Important – aggregation:</strong> Many cantons add together capital payments from the same source within the same tax year (among them Zurich, Lucerne, Basel-Stadt) – anyone withdrawing from both the pension fund and pillar 3a in the same year slides into higher tariff brackets. Details in the article <a href="saeule-3a-bezug-staffeln.html">pillar 3a withdrawal: staggered payout</a>.</p>
<p><strong>Practical tip:</strong> Run your canton of residence through the <a href="bezugsrechner.html">capital-withdrawal tax calculator</a>; binding rates are provided by your cantonal tax administration.</p>"""),

("Why staggering still makes sense – and what to do now",
 """<p>The one-fifth tariff is <strong>progressive</strong>: one large year costs proportionally much more than several small withdrawals spread over years. Worked example at federal level (ESTV tariff 2026, single): a withdrawal of <strong>CHF 500,000 in one year</strong> costs CHF 10,500.67. Spread the same amount over <strong>five withdrawals of CHF 100,000 across five years</strong>, you pay only CHF 2,684.35 in total – a saving of <strong>CHF 7,816.32</strong>. With <strong>ten withdrawals of CHF 50,000</strong>, the federal tax drops to CHF 801.60 (saving CHF 9,699.07). Cantonal tariffs follow the same pattern.</p>
<p>Two traps along the way: first, the <strong>same tax year</strong> is aggregated (see the section above). Second, for pillar 3a: <strong>one account = one withdrawal</strong> – partial withdrawals are not permitted, and existing balances cannot be split into several accounts afterwards (ESTV circular letter 18a). Anyone who wants to stagger must hold several 3a accounts <em>before</em> the withdrawal year.</p>
<p><strong>Your next steps:</strong></p>
<ul>
<li><strong>Plan withdrawals over several tax years</strong> – partial retirement or staggered dissolution of several 3a accounts (details: <a href="saeule-3a-bezug-staffeln.html">staggering</a> and <a href="teilliquidation-pensionskasse-auszahlung.html">partial liquidation</a>).</li>
<li><strong>Self-employed:</strong> contributions to pillar 3a are deductible from income; voluntary excess contributions to the pension fund (second pillar) likewise. Check whether your balance allows staggering.</li>
<li><strong>Married couples:</strong> coordinate the withdrawal year – with joint assessment, both partners' withdrawals in the same year are added together.</li>
<li><strong>Stay politically aware:</strong> the federal government needs further corrections (EFD); a similar idea can return in future savings packages. Anyone who staggers today is prepared.</li>
</ul>
<p><strong>Calculate now:</strong> <a href="3a-rechner.html">3a calculator</a> (deduction and top-up) · <a href="bezugsrechner.html">capital-withdrawal tax calculator</a> (federal + cantonal, with staggering comparison) · <a href="rechner.html">income tax calculator</a> for your overall tax · or have your withdrawal plan reviewed by a verified professional: <a href="kontakt.html">request advice</a>. Fundamentals on the pension-versus-capital comparison: <a href="pensionskasse-kapital-oder-rente-steuern.html">pension fund: lump sum instead of pension</a>.</p>"""),
]

# ============================ FRANÇAIS ============================
FR = [
("Ce que le paquet de décharges 27 prévoyait : un tarif spécial progressif au lieu du cinquième",
 """<p>Le <strong>paquet de décharges 27 (EP27)</strong> était le paquet d'économies du Conseil fédéral pour le budget fédéral : message du 19 septembre 2025, projet initial avec 2,4 milliards de décharges pour 2027 et environ 3 milliards par an pour 2028/2029 ; la consultation a couru du 29 janvier au 5 mai 2025 et couvrait 59 mesures. Environ 300 millions de francs devaient provenir du côté des recettes – notamment une <strong>imposition plus élevée des retraits en capital de la 2e pilier (caisse de pension) et du pilier 3a</strong>. Seul l'impôt fédéral direct était concerné ; les cantons et communes n'ont jamais été visés par la mesure.</p>
<p>Le mécanisme : aujourd'hui, les prestations en capital de la prévoyance sont imposées séparément à <strong>un cinquième du tarif ordinaire</strong> (art. 38 al. 2 LIFD) – ce qui plafonne l'impôt fédéral maximal sur les gros retraits à 2,3 pour cent. La mesure devait remplacer ce tarif d'un cinquième par un <strong>tarif spécial progressif</strong> : aucune surcharge jusqu'à CHF 100'000 (le nouveau tarif reprend les taux plus doux actuellement appliqués aux mariés) ; au-delà, les taux marginaux montent à <strong>3 pour cent</strong>, à <strong>5 pour cent</strong> au-delà de CHF 250'000, à <strong>7,5 pour cent</strong> au-delà de CHF 1 million et à <strong>11,5 pour cent</strong> au-delà de CHF 10 millions (message EP27).</p>
<p>La réforme visait à réduire l'avantage fiscal des gros retraits en capital par rapport aux rentes – le message jugeait la réduction actuelle « une décharge trop généreuse, notamment pour les prestations en capital élevées » et voulait des recettes supplémentaires pour l'impôt fédéral direct. Qui aurait été touché : avant tout les <strong>gros retraits en capital de la 2e pilier</strong>. Les retraits du pilier 3a auraient généralement été épargnés, car les avoirs sont typiquement répartis sur plusieurs comptes et années – à l'exception des avoirs 3a plus élevés des <strong>indépendants sans caisse de pension</strong>, pour qui le pilier 3a tient lieu du 2e pilier manquant.</p>
<p><strong>Conseil pratique :</strong> Le message lui-même le montre (tableau 59) : les retraits jusqu'à CHF 100'000 n'auraient pas coûté plus cher, même dans le scénario de réforme. Le vrai frein sur les gros retraits aurait été l'échelonnement sur plusieurs années fiscales – qui reste inchangé aujourd'hui.</p>"""),

("Ce que le Parlement a décidé : la mesure est supprimée",
 """<p>Le <strong>Conseil des États</strong> a supprimé la mesure dans la session d'hiver 2025 (décembre) en tant que premier conseil. La commission des finances du Conseil national l'a suivi largement le 20 février 2026 et a adopté le projet par 17 voix contre 8. Le <strong>Conseil national a confirmé la suppression le 4 mars 2026</strong> en tant que second conseil. L'augmentation d'impôt prévue est donc définitivement écartée – un référendum contre le paquet dans son ensemble ne remettrait pas en vigueur une mesure qui n'a jamais été adoptée.</p>
<p>Le paquet global a été adopté sous une forme réduite : environ <strong>1,4 milliard de francs de décharges pour 2027, 1,9 milliard pour 2028 et près de 2 milliards pour 2029</strong> (AFC) – l'imposition plus élevée des retraits en capital n'en fait pas partie. Le Conseil fédéral lui-même avertit que des corrections supplémentaires seront nécessaires (croissance des dépenses, notamment dans la défense) – des rounds d'économies futurs pourraient reprendre une idée similaire.</p>
<p>Pour votre planification, seul le droit adopté compte : <strong>l'art. 38 LIFD s'applique inchangé.</strong> Celui qui planifie un gros retrait doit continuer à échelonner – cela reste le principal levier fiscal sur les grosses prestations en capital.</p>"""),

("Ce qui s'applique aujourd'hui : le tarif d'un cinquième – exemple chiffré",
 """<p>La base légale est l'<strong>art. 38 al. 1–3 LIFD</strong> : les prestations en capital de la prévoyance sont imposées séparément des autres revenus, toujours soumises à un impôt annuel plein pour l'année où elles échoient, calculées à <strong>un cinquième du tarif selon l'art. 36</strong> ; les déductions sociales ne sont pas accordées. La réduction de tarif plafonne le taux maximal de l'impôt fédéral direct sur les prestations en capital élevées à 2,3 pour cent (message EP27).</p>
<p>Exemple chiffré au niveau fédéral (célibataire, tarif ESTV 2026) :</p>
<table><thead><tr><th>Retrait en capital</th><th>Tarif ordinaire (art. 36)</th><th>Impôt sur le capital (cinquième)</th><th>Effectif</th></tr></thead><tbody>
<tr><td>CHF 100'000</td><td>CHF 2'684,35</td><td><strong>CHF 536,87</strong></td><td>0,54 %</td></tr>
<tr><td>CHF 300'000</td><td>CHF 26'103,35</td><td><strong>CHF 5'220,67</strong></td><td>1,74 %</td></tr>
<tr><td>CHF 500'000</td><td>CHF 52'503,35</td><td><strong>CHF 10'500,67</strong></td><td>2,10 %</td></tr>
</tbody></table>
<p class="muted">Hypothèses : impôt fédéral direct 2026, célibataire ; les impôts cantonaux et communaux s'ajoutent (voir la section sur les différences cantonales). Les pourcentages officiels du message (tarif 2025 : 0,538 % à CHF 100'000 ; 2,101 % à CHF 500'000) confirment le calcul.</p>
<div class="cta-mid"><strong>Votre retrait dépasse CHF 100'000 ?</strong> Une <a href="partner-pruefung.html">personne qualifiée vérifiée</a> calcule votre retrait en capital pour votre canton – avec un plan d'échelonnement sur plusieurs années fiscales : <a href="kontakt.html">demander un devis</a>.</div>
<p><strong>Conseil pratique :</strong> Votre charge totale dépend de votre canton de domicile. Le <a href="bezugsrechner.html">calculateur d'impôt sur les prestations en capital</a> calcule le fédéral et le cantonal avec un sélecteur de canton ; pour le pilier 3a, le <a href="3a-rechner.html">calculateur 3a</a> est à utiliser.</p>"""),

("Ce que la réforme aurait coûté : les chiffres officiels",
 """<p>Le message a lui-même chiffré la surcharge dans le scénario de réforme (tableau 59, impôt fédéral direct au tarif 2025, célibataire) :</p>
<table><thead><tr><th>Retrait en capital</th><th>Droit en vigueur (aujourd'hui)</th><th>Scénario de réforme (prévu)</th></tr></thead><tbody>
<tr><td>CHF 150'000</td><td>0,944 %</td><td>1,242 %</td></tr>
<tr><td>CHF 200'000</td><td>1,291 %</td><td>1,682 %</td></tr>
<tr><td>CHF 500'000</td><td>2,101 % (≈ CHF 10'505)</td><td>3,473 % (≈ CHF 17'365)</td></tr>
<tr><td>CHF 1'000'000</td><td>2,300 % (CHF 23'000)</td><td>4,236 % (≈ CHF 42'360)</td></tr>
</tbody></table>
<p class="muted">Les montants en francs sont calculés à partir des pourcentages officiels du message (tarif 2025, célibataire, fédéral). Sur CHF 500'000, la réforme aurait représenté environ CHF 6'900 d'impôt supplémentaire ; sur CHF 1 million, environ CHF 19'400.</p>
<p>Pour les <strong>mariés</strong>, il y aurait même eu un allègement : dans le scénario de réforme, les prestations en capital des deux conjoints ne seraient plus additionnées. Exemple du message : chaque personne retire CHF 50'000 la même année – aujourd'hui les montants sont additionnés à CHF 100'000 et imposés à 0,363 % (CHF 363) ; dans le scénario de réforme, chaque personne aurait payé 0,081 % sur ses CHF 50'000 (CHF 41 chacun). Les célibataires jusqu'à CHF 100'000 auraient bénéficié du tarif plus doux des mariés.</p>
<p>Pour les <strong>indépendants</strong>, la réforme aurait été un avertissement : les avoirs 3a plus élevés des indépendants sans caisse de pension auraient été touchés « dans une bien moindre mesure » – le pilier 3a y remplit la fonction du 2e pilier manquant et ne devrait pas être taxé plus lourdement. Le message a donc vu la mesure comme visant « uniquement la décision entre rente et retrait en capital ».</p>
<p><strong>Conseil pratique :</strong> La mesure est morte, mais la logique reste : le Conseil fédéral considère que la faveur fiscale accordée aux gros retraits en capital est « trop généreuse ». Un concept similaire peut revenir dans de futurs paquets d'économies – celui qui échelonne aujourd'hui est préparé pour les deux mondes.</p>"""),

("Différences cantonales : EP27 ne concernait que la Confédération",
 """<p>EP27 était une mesure purement fédérale – l'imposition cantonale et communale des retraits en capital n'a <strong>jamais été concernée</strong>. Les cantons atténuent l'impôt sur les prestations en capital de la prévoyance de très manières différentes (message, tableau 58) : réduction du revenu déterminant du taux sous le tarif ordinaire – via un taux de rente (TI, VS) ou un multiplicateur fixe (ZH, SZ, GR) ; réduction à partir du tarif ordinaire via un multiplicateur (LU, OW, NW, SO, SH, AI, AG, VD, NE, GE) ; un tarif spécial proportionnel (UR, GL, SG, TG, JU) ; un tarif spécial progressif (BE, ZG, FR, BS, BL, AR). La combinaison avec un taux minimal est fréquente.</p>
<p>Voici la charge fiscale totale sur un retrait en capital de <strong>CHF 1 million</strong> (célibataire, âge 65, chef-lieu cantonal ; calculateur fiscal ESTV, reproduit dans le tableau 58 du message) :</p>
<table><thead><tr><th>Établissement fiscal</th><th>Charge sur un retrait de CHF 1 million</th></tr></thead><tbody>
<tr><td>Fédération (impôt fédéral direct)</td><td>2,30 %</td></tr>
<tr><td>Appenzell Rhodes-Intérieures</td><td>3,04 %</td></tr>
<tr><td>Schaffhouse</td><td>3,39 %</td></tr>
<tr><td>Zoug</td><td>3,98 %</td></tr>
<tr><td>Lucerne</td><td>6,06 %</td></tr>
<tr><td>Vaud</td><td>6,77 %</td></tr>
<tr><td>Bâle-Ville</td><td>7,68 %</td></tr>
<tr><td>Schwytz</td><td>8,13 %</td></tr>
<tr><td>Zurich</td><td>8,86 %</td></tr>
</tbody></table>
<p class="muted">Charge totale (fédération + canton + commune) sur un retrait en capital de CHF 1 million, célibataire, chef-lieu cantonal – source : calculateur fiscal ESTV via message EP27, tableau 58. Le canton de domicile peut plus que tripler la charge.</p>
<p><strong>Important – addition :</strong> Beaucoup de cantons additionnent les prestations en capital de la même source au sein de la même année fiscale (entre autres Zurich, Lucerne, Bâle-Ville) – celui qui retire à la fois de la caisse de pension et du pilier 3a la même année glisse dans des tranches de tarif supérieures. Détails dans l'article <a href="saeule-3a-bezug-staffeln.html">retrait du pilier 3a : échelonné</a>.</p>
<p><strong>Conseil pratique :</strong> Passez votre canton de domicile au <a href="bezugsrechner.html">calculateur d'impôt sur les prestations en capital</a> ; les taux contraignants sont fournis par votre administration fiscale cantonale.</p>"""),

("Pourquoi l'échelonnement reste judicieux – et quoi faire maintenant",
 """<p>Le tarif d'un cinquième est <strong>progressif</strong> : une grande année unique coûte proportionnellement bien plus que plusieurs petits retraits répartis sur des années. Exemple chiffré au niveau fédéral (tarif ESTV 2026, célibataire) : un retrait de <strong>CHF 500'000 en une année</strong> coûte CHF 10'500,67. Répartissez le même montant sur <strong>cinq retraits de CHF 100'000 sur cinq ans</strong>, vous ne payez que CHF 2'684,35 au total – une économie de <strong>CHF 7'816,32</strong>. Avec <strong>dix retraits de CHF 50'000</strong>, l'impôt fédéral tombe à CHF 801,60 (économie CHF 9'699,07). Les tarifs cantonaux suivent le même schéma.</p>
<p>Deux pièges en chemin : premièrement, la <strong>même année fiscale</strong> est additionnée (voir la section ci-dessus). Deuxièmement, pour le pilier 3a : <strong>un compte = un retrait</strong> – les retraits partiels ne sont pas admis, et les avoirs existants ne peuvent pas être scindés après coup en plusieurs comptes (circulaire ESTV n° 18a). Celui qui veut échelonner doit détenir plusieurs comptes 3a <em>avant</em> l'année du retrait.</p>
<p><strong>Vos prochaines étapes :</strong></p>
<ul>
<li><strong>Planifiez les retraits sur plusieurs années fiscales</strong> – retraite partielle ou résolution échelonnée de plusieurs comptes 3a (détails : <a href="saeule-3a-bezug-staffeln.html">échelonnement</a> et <a href="teilliquidation-pensionskasse-auszahlung.html">liquidation partielle</a>).</li>
<li><strong>Indépendants :</strong> les cotisations au pilier 3a sont déductibles du revenu ; les cotisations volontaires surobligatoires à la caisse de pension (2e pilier) également. Vérifiez si votre avoir permet l'échelonnement.</li>
<li><strong>Mariés :</strong> coordonnez l'année de retrait – en cas d'imposition commune, les retraits des deux partenaires la même année sont additionnés.</li>
<li><strong>Rester informé :</strong> la Confédération a besoin de corrections supplémentaires (AFC) ; une idée similaire peut revenir dans de futurs paquets d'économies. Celui qui échelonne aujourd'hui est préparé.</li>
</ul>
<p><strong>Calculez maintenant :</strong> <a href="3a-rechner.html">calculateur 3a</a> (déduction et rattrapage) · <a href="bezugsrechner.html">calculateur d'impôt sur les prestations en capital</a> (fédéral + cantonal, avec comparaison échelonnée) · <a href="rechner.html">calculateur d'impôt sur le revenu</a> pour votre imposition globale · ou faites vérifier votre plan de retrait par une personne qualifiée vérifiée : <a href="kontakt.html">demander un conseil</a>. Pour la comparaison rente contre capital : <a href="pensionskasse-kapital-oder-rente-steuern.html">caisse de pension : capital plutôt que rente</a>.</p>"""),
]

# ============================ ITALIANO ============================
IT = [
("Che cosa prevedeva il pacchetto di sgombero 27: una tariffa speciale progressiva invece del quinto",
 """<p>Il <strong>pacchetto di sgombero 27 (EP27)</strong> era il pacchetto di risparmio del Consiglio federale per il bilancio federale: messaggio del 19 settembre 2025, progetto iniziale con 2,4 miliardi di riduzioni per il 2027 e circa 3 miliardi l'anno per il 2028/2029; la consultazione si è svolta dal 29 gennaio al 5 maggio 2025 e copriva 59 misure. Circa 300 milioni di franchi dovevano provenire dal lato delle entrate – tra cui una <strong>tassazione più elevata dei prelievi in capitale dal 2° pilastro (cassa di pensione) e dal pilastro 3a</strong>. Solo l'imposta federale diretta era interessata; i cantoni e i comuni non sono mai stati toccati dalla misura.</p>
<p>Il meccanismo: oggi le prestazioni in capitale della previdenza sono tassate separatamente a <strong>un quinto della tariffa ordinaria</strong> (art. 38 cpv. 2 LIFD) – ciò limita l'imposta federale massima sui grossi prelievi al 2,3 per cento. La misura doveva sostituire questa tariffa a un quinto con una <strong>tariffa speciale progressiva</strong>: nessun aggravio fino a CHF 100'000 (la nuova tariffa riprende le aliquote più favorevoli attualmente applicate ai coniugi); oltre, le aliquote marginali salgono al <strong>3 per cento</strong>, al <strong>5 per cento</strong> oltre CHF 250'000, al <strong>7,5 per cento</strong> oltre CHF 1 milione e al <strong>11,5 per cento</strong> oltre CHF 10 milioni (messaggio EP27).</p>
<p>La riforma mirava a ridurre il vantaggio fiscale dei grossi prelievi in capitale rispetto alle rendite – il messaggio considerava la riduzione attuale «uno sconto troppo generoso, in particolare per le prestazioni in capitale elevate» e voleva entrate supplementari per l'imposta federale diretta. Chi sarebbe stato colpito: soprattutto i <strong>grossi prelievi in capitale dal 2° pilastro</strong>. I prelievi dal pilastro 3a sarebbero di solito sfuggiti, perché gli avere sono tipicamente ripartiti su più conti e anni – fatta eccezione per gli avere 3a più elevati degli <strong>indipendenti senza cassa di pensione</strong>, per i quali il pilastro 3a sostituisce il 2° pilastro mancante.</p>
<p><strong>Suggerimento pratico:</strong> Il messaggio stesso lo mostra (tabella 59): i prelievi fino a CHF 100'000 non sarebbero costati di più, nemmeno nello scenario di riforma. Il vero freno sui grossi prelievi sarebbe stata la scaglionatura su più anni fiscali – che oggi resta invariata.</p>"""),

("Che cosa ha deciso il Parlamento: la misura è cancellata",
 """<p>Il <strong>Consiglio degli Stati</strong> ha cancellato la misura nella sessione invernale 2025 (dicembre) in qualità di primo consiglio. La commissione delle finanze del Consiglio nazionale l'ha seguito in larga parte il 20 febbraio 2026 e ha adottato il progetto con 17 voti contro 8. Il <strong>Consiglio nazionale ha confermato la cancellazione il 4 marzo 2026</strong> in qualità di secondo consiglio. L'aumento d'imposta previsto è quindi definitivamente messo da parte – un referendum contro il pacchetto nel suo complesso non rimetterebbe in vigore una misura mai adottata.</p>
<p>Il pacchetto nel suo complesso è stato adottato in forma ridotta: circa <strong>1,4 miliardi di franchi di riduzioni per il 2027, 1,9 miliardi per il 2028 e quasi 2 miliardi per il 2029</strong> (UFF) – la tassazione più elevata dei prelievi in capitale non ne fa parte. Il Consiglio federale stesso avverte che saranno necessarie correzioni supplementari (crescita della spesa, in particolare nella difesa) – ulteriori misure di risparmio potrebbero riprendere un'idea simile.</p>
<p>Per la sua pianificazione conta solo il diritto adottato: <strong>l'art. 38 LIFD si applica invariato.</strong> Chi pianifica un grosso prelievo dovrebbe continuare a scaglionare – resta la principale leva fiscale sui grossi prelievi in capitale.</p>"""),

("Che cosa vale oggi: la tariffa a un quinto – esempio di calcolo",
 """<p>La base legale è l'<strong>art. 38 cpv. 1–3 LIFD</strong>: le prestazioni in capitale della previdenza sono tassate separatamente dagli altri redditi, sempre soggette a un'imposta annua piena per l'anno in cui maturano, calcolate a <strong>un quinto della tariffa secondo l'art. 36</strong>; le deduzioni sociali non sono accordate. La riduzione della tariffa limita l'aliquota massima dell'imposta federale diretta sulle prestazioni in capitale elevate al 2,3 per cento (messaggio EP27).</p>
<p>Esempio di calcolo a livello federale (single, tariffa ESTV 2026):</p>
<table><thead><tr><th>Prelievo in capitale</th><th>Tariffa ordinaria (art. 36)</th><th>Imposta sul capitale (quinto)</th><th>Effettiva</th></tr></thead><tbody>
<tr><td>CHF 100'000</td><td>CHF 2'684,35</td><td><strong>CHF 536,87</strong></td><td>0,54 %</td></tr>
<tr><td>CHF 300'000</td><td>CHF 26'103,35</td><td><strong>CHF 5'220,67</strong></td><td>1,74 %</td></tr>
<tr><td>CHF 500'000</td><td>CHF 52'503,35</td><td><strong>CHF 10'500,67</strong></td><td>2,10 %</td></tr>
</tbody></table>
<p class="muted">Ipotesi: imposta federale diretta 2026, single; le imposte cantonali e comunali si aggiungono (vedi la sezione sulle differenze cantonali). Le percentuali ufficiali del messaggio (tariffa 2025: 0,538 % a CHF 100'000; 2,101 % a CHF 500'000) confermano il calcolo.</p>
<div class="cta-mid"><strong>Il suo prelievo è superiore a CHF 100'000?</strong> Una <a href="partner-pruefung.html">persona qualificata verificata</a> calcola il suo prelievo in capitale per il suo cantone – con un piano di scaglionatura su più anni fiscali: <a href="kontakt.html">richiedere un preventivo</a>.</div>
<p><strong>Suggerimento pratico:</strong> Il suo carico totale dipende dal cantone di domicilio. Il <a href="bezugsrechner.html">calcolatore d'imposta sulle prestazioni in capitale</a> calcola il federale e il cantonale con un selettore di cantone; per il pilastro 3a conviene il <a href="3a-rechner.html">calcolatore 3a</a>.</p>"""),

("Che cosa sarebbe costata la riforma: i numeri ufficiali",
 """<p>Il messaggio stesso ha quantificato l'aggravio nello scenario di riforma (tabella 59, imposta federale diretta secondo la tariffa 2025, single):</p>
<table><thead><tr><th>Prelievo in capitale</th><th>Diritto vigente (oggi)</th><th>Scenario di riforma (previsto)</th></tr></thead><tbody>
<tr><td>CHF 150'000</td><td>0,944 %</td><td>1,242 %</td></tr>
<tr><td>CHF 200'000</td><td>1,291 %</td><td>1,682 %</td></tr>
<tr><td>CHF 500'000</td><td>2,101 % (≈ CHF 10'505)</td><td>3,473 % (≈ CHF 17'365)</td></tr>
<tr><td>CHF 1'000'000</td><td>2,300 % (CHF 23'000)</td><td>4,236 % (≈ CHF 42'360)</td></tr>
</tbody></table>
<p class="muted">Gli importi in franchi sono calcolati dalle percentuali ufficiali del messaggio (tariffa 2025, single, federale). Su CHF 500'000 la riforma avrebbe significato circa CHF 6'900 di imposta in più; su CHF 1 milione circa CHF 19'400.</p>
<p>Per i <strong>coniugi</strong> ci sarebbe stato anche un sollievo: nello scenario di riforma le prestazioni in capitale dei due coniugi non sarebbero più state addizionate. Esempio del messaggio: ogni persona preleva CHF 50'000 nello stesso anno – oggi gli importi sono addizionati a CHF 100'000 e tassati al 0,363 % (CHF 363); nello scenario di riforma ogni persona avrebbe pagato 0,081 % sui propri CHF 50'000 (CHF 41 ciascuno). I single fino a CHF 100'000 avrebbero avuto la tariffa più favorevole dei coniugi.</p>
<p>Per gli <strong>indipendenti</strong>, la riforma sarebbe stata un avvertimento: gli avere 3a più elevati degli indipendenti senza cassa di pensione sarebbero stati colpiti «in misura molto ridotta» – il pilastro 3a vi adempie la funzione del 2° pilastro mancante e non dovrebbe essere tassato più pesantemente. Il messaggio ha quindi visto la misura come rivolta «unicamente alla decisione tra rendita e prelievo in capitale».</p>
<p><strong>Suggerimento pratico:</strong> La misura è morta, ma la logica resta: il Consiglio federale considera la favorevole tassazione dei grossi prelievi in capitale «troppo generosa». Un concetto simile può tornare nei futuri pacchetti di risparmio – chi già pianifica la scaglionatura è preparato per entrambi i mondi.</p>"""),

("Differenze cantonali: EP27 riguardava solo la Confederazione",
 """<p>EP27 era una misura puramente federale – la tassazione cantonale e comunale dei prelievi in capitale <strong>non è mai stata interessata</strong>. I cantoni attenuano l'imposta sulle prestazioni in capitale della previdenza in modi molto diversi (messaggio, tabella 58): riduzione del reddito determinante dell'aliquota sotto la tariffa ordinaria – tramite un tasso di rendita (TI, VS) o un moltiplicatore fisso (ZH, SZ, GR); riduzione a partire dalla tariffa ordinaria tramite moltiplicatore (LU, OW, NW, SO, SH, AI, AG, VD, NE, GE); una tariffa speciale proporzionale (UR, GL, SG, TG, JU); una tariffa speciale progressiva (BE, ZG, FR, BS, BL, AR). La combinazione con un tasso minimo è frequente.</p>
<p>Ecco quanto alto sarebbe stato il carico fiscale totale su un prelievo in capitale di <strong>CHF 1 milione</strong> (single, età 65, capoluogo cantonale; calcolatore fiscale ESTV, riprodotto nella tabella 58 del messaggio):</p>
<table><thead><tr><th>Entità fiscale</th><th>Carico su un prelievo di CHF 1 milione</th></tr></thead><tbody>
<tr><td>Confederazione (imposta federale diretta)</td><td>2,30 %</td></tr>
<tr><td>Appenzell Rhodes-Interne</td><td>3,04 %</td></tr>
<tr><td>Scozia</td><td>3,39 %</td></tr>
<tr><td>Zugo</td><td>3,98 %</td></tr>
<tr><td>Lucerna</td><td>6,06 %</td></tr>
<tr><td>Vaud</td><td>6,77 %</td></tr>
<tr><td>Basilea-Città</td><td>7,68 %</td></tr>
<tr><td>Svizza</td><td>8,13 %</td></tr>
<tr><td>Zurigo</td><td>8,86 %</td></tr>
</tbody></table>
<p class="muted">Carico totale (Confederazione + cantone + comune) su un prelievo in capitale di CHF 1 milione, single, capoluogo cantonale – fonte: calcolatore fiscale ESTV via messaggio EP27, tabella 58. Il cantone di domicilio può più che triplicare il carico.</p>
<p><strong>Importante – addizionamento:</strong> Molti cantoni addizionano le prestazioni in capitale della stessa fonte entro lo stesso anno fiscale (tra cui Zurigo, Lucerna, Basilea-Città) – chi preleva sia dalla cassa di pensione sia dal pilastro 3a nello stesso anno scivola in scaglioni di tariffa superiori. Dettagli nell'articolo <a href="saeule-3a-bezug-staffeln.html">prelievo pilastro 3a: scaglionato</a>.</p>
<p><strong>Suggerimento pratico:</strong> Inserisca il suo cantone di domicilio nel <a href="bezugsrechner.html">calcolatore d'imposta sulle prestazioni in capitale</a>; le aliquote vincolanti sono fornite dalla sua amministrazione fiscale cantonale.</p>"""),

("Perché la scaglionatura resta sensata – e che cosa fare adesso",
 """<p>La tariffa a un quinto è <strong>progressiva</strong>: un grande anno unico costa proporzionalmente molto di più di più piccoli prelievi distribuiti su più anni. Esempio di calcolo a livello federale (tariffa ESTV 2026, single): un prelievo di <strong>CHF 500'000 in un anno</strong> costa CHF 10'500,67. Distribuisca lo stesso importo su <strong>cinque prelievi da CHF 100'000 su cinque anni</strong>, paga solo CHF 2'684,35 in totale – un risparmio di <strong>CHF 7'816,32</strong>. Con <strong>dieci prelievi da CHF 50'000</strong>, l'imposta federale scende a CHF 801,60 (risparmio CHF 9'699,07). Le tariffe cantonali seguono lo stesso schema.</p>
<p>Due trappole lungo la strada: prima, lo <strong>stesso anno fiscale</strong> è addizionato (vedi la sezione sopra). Secondo, per il pilastro 3a: <strong>un conto = un prelievo</strong> – i prelievi parziali non sono ammessi, e gli avere esistenti non possono essere divisi dopo il fatto in più conti (circolare ESTV n. 18a). Chi vuole scaglionare deve detenere più conti 3a <em>prima</em> dell'anno del prelievo.</p>
<p><strong>I suoi prossimi passi:</strong></p>
<ul>
<li><strong>Pianifichi i prelievi su più anni fiscali</strong> – pensione parziale o risoluzione scaglionata di più conti 3a (dettagli: <a href="saeule-3a-bezug-staffeln.html">scaglionatura</a> e <a href="teilliquidation-pensionskasse-auszahlung.html">liquidazione parziale</a>).</li>
<li><strong>Indipendenti:</strong> i contributi al pilastro 3a sono deducibili dal reddito; anche i contributi volontari sovraobbligatori alla cassa di pensione (2° pilastro). Verifichi se il suo avere permette la scaglionatura.</li>
<li><strong>Coniugi:</strong> coordini l'anno di prelievo – in caso di imposizione comune, i prelievi di entrambi i partner nello stesso anno sono addizionati.</li>
<li><strong>Resti informato:</strong> la Confederazione ha bisogno di correzioni supplementari (UFF); un'idea simile può tornare nei futuri pacchetti di risparmio. Chi già pianifica la scaglionatura è preparato.</li>
</ul>
<p><strong>Calcoli adesso:</strong> <a href="3a-rechner.html">calcolatore 3a</a> (deduzione e supplemento) · <a href="bezugsrechner.html">calcolatore d'imposta sulle prestazioni in capitale</a> (federale + cantonale, con confronto scaglionato) · <a href="rechner.html">calcolatore d'imposta sul reddito</a> per la sua imposizione complessiva · oppure faccia verificare il suo piano di prelievo da una persona qualificata verificata: <a href="kontakt.html">richiedere una consulenza</a>. Fondamentali sul confronto rendita contro capitale: <a href="pensionskasse-kapital-oder-rente-steuern.html">cassa di pensione: capitale invece di rendita</a>.</p>"""),
]

CONTENT = {"de": DE, "en": EN, "fr": FR, "it": IT}
REL = ["pensionskasse-kapital-oder-rente-steuern.html", "saeule-3a-bezug-staffeln.html", "teilliquidation-pensionskasse-auszahlung.html"]

os.chdir(REPO)
for lang in ("de", "en", "fr", "it"):
    at.build(lang, SLUG, TITLE[lang], META[lang], CONTENT[lang], related=REL, sources=SRC[lang])
print("build complete:", SLUG)
