#!/usr/bin/env python3
# Build mwst-option-wechsel-frist-31-dezember in de/en/fr/it via article_template.
# CORRECTION (2026-12-21): the queue card's premise ("Die Options-Erklärung
# für 2027 muss vor Silvester bei der ESTV eingetroffen sein") is NOT in the
# law. Art. 22 Abs. 1 MWSTG (current, post-2016 revision) exercises the
# option per Leistung by offener Ausweis or Deklaration in der Abrechnung
# (Art. 39 MWSTV); ESTV FAQ ("Wie erfolgt eine Option?") confirms it. There
# is no ESTV approval, no minimum duration, no retroactive option, and no
# Jan-1 declaration deadline. The real window is the Steuerperiode of the
# liability up to the Finalisierungsfrist (Art. 72 Abs. 1 MWSTG /
# Art. 39 Satz 2 MWSTV). This article corrects the misconception instead of
# publishing the false deadline. Slug kept (queue/URL integrity); title and
# meta rewritten to be accurate.
# Verified against: Art. 22 Abs. 1/2 MWSTG (fedlex SR 641.20, via
# St.Galler Steuerrechtsenzyklopaedie, stand 8.11.2026), Art. 29 Abs. 1
# (Vorsteuerabzug excluded for non-opted exempt services), Art. 39 MWSTV
# (declaration in the liability period; finalisation bar), ESTV FAQ.
# Worked example computed by hand (normal rate 8.1 %, 2026):
#   equipment CHF 80'000 -> input VAT CHF 6'480; rent CHF 30'000 -> CHF 2'430;
#   revenue CHF 300'000 -> output VAT CHF 24'300; net 24'300-6'480-2'430 = 15'390.
# Number style: DE/FR/IT comma decimal + apostrophe thousands; EN dot decimal
# + comma thousands.
import sys, os
REPO = "/Users/pino/Code/steuerberatung.ch"
sys.path.insert(0, os.path.join(REPO, "scripts"))
import article_template as at

SLUG = "mwst-option-wechsel-frist-31-dezember"

FEDLEX = "https://www.fedlex.admin.ch/eli/cc/2010/632/{l}"
ESTV_FAQ = "https://www.estv.admin.ch/{l}/fragen-und-antworten-mwst"
STGALLEN = "https://steuerenzyklopaedie.ch/mwstg/art-22"

SRC = {
 "de": [(FEDLEX.format(l="de"), "MWSTG (SR 641.20) – Art. 22 (Option), Art. 29 (Vorsteuerabzug), Art. 72 (Finalisierungsfrist)"),
        (ESTV_FAQ.format(l="de"), "ESTV: Fragen und Antworten zur MWST – «Kann man für die Versteuerung von ausgenommenen Leistungen optieren?» und «Wie erfolgt eine Option?»"),
        (STGALLEN, "Art. 22 MWSTG – St.Galler Steuerrechtsenzyklopädie (Stand 8.11.2026)")],
 "en": [(FEDLEX.format(l="en"), "VAT Act (MWSTG, SR 641.20) – Art. 22 (option), Art. 29 (input VAT), Art. 72 (finalisation deadline)"),
        (ESTV_FAQ.format(l="en"), "ESTV: VAT questions and answers – opting for taxable treatment of exempt services, and how an option is exercised"),
        (STGALLEN, "Art. 22 MWSTG – St. Gallen tax-law encyclopaedia (8 Nov 2026)")],
 "fr": [(FEDLEX.format(l="fr"), "LTVA (MWSTG, RS 641.20) – art. 22 (option), art. 29 (déduction de la TVA), art. 72 (délai de finalisation)"),
        (ESTV_FAQ.format(l="fr"), "AFC : Questions et réponses sur la TVA – optation pour la taxation des prestations exonérées et modalités d'exercice"),
        (STGALLEN, "Art. 22 LTVA – Encyclopédie fiscale de Saint-Gall (8.11.2026)")],
 "it": [(FEDLEX.format(l="it"), "LIVA (MWSTG, RS 641.20) – art. 22 (opzione), art. 29 (detrazione IVA), art. 72 (termine di finalizzazione)"),
        (ESTV_FAQ.format(l="it"), "UFF : Domande e risposte sull'IVA – opzione per la tassazione delle prestazioni esenti e modalità di esercizio"),
        (STGALLEN, "Art. 22 LIVA – Enciclopedia fiscale di San Gallo (8.11.2026)")],
}

TITLE = {
 "de": "MWST-Option: Kein Silvester-Deadline — so funktioniert der Wechsel wirklich",
 "en": "VAT option: no New Year's Eve deadline — how the switch really works",
 "fr": "Option TVA : pas de deadline de la Saint-Sylvestre — comment fonctionne vraiment le changement",
 "it": "Opzione IVA: nessuna scadenza di San Silvestro — come funziona davvero il passaggio",
}

META = {
 "de": "Viele KMU glauben, die MWST-Option müsse vor dem 1. Januar bei der ESTV erklärt werden. Das ist nicht richtig: Art. 22 MWSTG kennt keine Silvester-Frist. Wie die Option pro Leistung funktioniert, was sie kostet und wann sie sich lohnt.",
 "en": "Many SMEs believe the VAT option must be declared to the ESTV before 1 January. That is not right: Art. 22 of the VAT Act knows no New Year's Eve deadline. How the option works per service, what it costs and when it pays off.",
 "fr": "De nombreux PME pensent que l'option TVA doit être déclarée à l'AFC avant le 1er janvier. C'est inexact : l'art. 22 de la LTVA ne connaît pas de deadline de la Saint-Sylvestre. Comment l'option fonctionne par prestation, ce qu'elle coûte et quand elle en vaut la peine.",
 "it": "Molte PMI credono che l'opzione IVA debba essere dichiarata all'UFF prima del 1° gennaio. Non è così: l'art. 22 della LIVA non prevede alcuna scadenza di San Silvestro. Come funziona l'opzione per prestazione, cosa costa e quando conviene.",
}

# ============================ DEUTSCH ============================
DE = [
("Kein Silvester-Deadline: Die MWST-Option funktioniert anders, als viele KMU glauben",
 """<p>Es kursiert eine hartnäckige Behauptung: Wer 2027 in die MWST-Optionssteuerpflicht wechseln oder aus ihr ausscheiden wolle, müsse die Erklärung <strong>vor dem 1. Januar bei der ESTV eingetroffen</strong> sein. Diese Frist steht so im Gesetz <strong>nicht</strong>. Sie stammt aus dem alten Bewilligungsmodell des aMWSTG (Art. 26) und aus der Vermischung mit der subjektiven Option (Verzicht auf die Befreiung von der Steuerpflicht, Art. 11 MWSTG) — nicht aus dem geltenden Art. 22 MWSTG.</p>
<p>Die aktuelle Regelung ist viel einfacher und flexibler: Die Option wird <strong>pro Leistung</strong> ausgeübt — durch <strong>offenen Ausweis der Steuer auf der Rechnung</strong> oder durch <strong>Deklaration in der MWST-Abrechnung</strong> (Art. 22 Abs. 1 MWSTG). Keine Bewilligung der ESTV, keine Mindestdauer, keine Jahresbeginn-Erklärung. Die ESTV formuliert es in ihren Fragen und Antworten zur MWST gleich: <em>«Sobald auf Rechnungen oder Quittungen die MWST offen ausgewiesen … oder in der Mehrwertsteuerabrechnung deklariert wird, wurde für die Versteuerung der von der Steuer ausgenommenen Leistung optiert.»</em></p>
<p><strong>Was es wirklich gibt:</strong> Die Deklarations-Option muss in der <strong>Steuerperiode</strong> ausgeübt werden, in der die Umsatzsteuerschuld entstanden ist (Art. 39 Satz 1 MWSTV). Und nach Ablauf der <strong>Finalisierungsfrist</strong> (Art. 72 Abs. 1 MWSTG; Art. 39 Satz 2 MWSTV) ist weder eine Option noch ein Verzicht auf eine ausgeübte Option mehr möglich. Wer also im Dezember noch nicht optiert hat, kann das im laufenden Jahr noch nachholen — aber nicht mehr nach der Finalisierung.</p>"""),

("Warum optieren? Die 'taxe occulte' vermeiden",
 """<p>Wer überwiegend von der Steuer ausgenommene Leistungen erbringt — u.&nbsp;a. im <strong>Gesundheitswesen, in der Bildung, in der Versicherung und im Finanzwesen sowie bei der Vermietung und dem Verkauf von Grundstücken</strong> (Art. 21 Abs. 2 MWSTG) —, verliert ohne Option den <strong>Vorsteuerabzug</strong>: Art. 29 Abs. 1 MWSTG schliesst ihn für nicht optierte ausgenommene Leistungen ausdrücklich aus. Die auf Investitionen, Mieten und Fremdleistungen gezahlte MWST wird dann zur endgültigen Kostenbelastung — im Fachjargon die <em>taxe occulte</em>.</p>
<p>Mit der Option wird die Leistung steuerbar: Die MWST wird auf der Rechnung ausgewiesen (oder in der Abrechnung deklariert), und die Vorsteuer auf den entsprechenden Einkäufen wird abzugsfähig. Dafür entsteht eine <strong>Ausgangssteuer</strong> auf dem Umsatz. Ob sich das lohnt, hängt von zwei Faktoren ab: (1) wie hoch die Eingangssteuer ist (Geräte, Mieten, Dienstleistungen) und (2) ob die Kunden die MWST weitergeben können — <strong>Geschäftskunden (B2B)</strong> können sie als Vorsteuer abziehen, <strong>Privatkunden (B2C)</strong> nicht und zahlen den vollen Preis.</p>
<p><strong>Praxistipp:</strong> Die Option ist keine Alles-oder-nichts-Entscheidung für das ganze Unternehmen. Sie kann auf eine <strong>einzelne Leistung</strong> beschränkt werden — etwa nur für Vermietungen an steuerpflichtige Firmen, nicht aber für Wohnungen an Private. Genau diese Granularität macht sie für KMU mit gemischtem Kundenspektrum so nützlich.</p>"""),

("So funktioniert die Option: pro Leistung, nicht per Jahresbeginn",
 """<p>Drei Regeln bestimmen die Praxis:</p>
<ul>
<li><strong>Offener Ausweis:</strong> Die MWST wird auf der Rechnung ausgewiesen — mit Bestand und Höhe der Steuer. Der Ausweis muss im Zeitpunkt der Rechnungsstellung auf der Rechnung erscheinen (interne Dokumente und mündliche Abmachungen genügen nicht). Wer die Steuer ausweist, hat optiert — auch wenn er es nicht wollte; massgebend ist die äussere Willenserklärung.</li>
<li><strong>Deklaration in der Abrechnung:</strong> Bei effektiv abrechnenden Personen erfolgt die Option nach ESTV-Praxis durch Deklaration unter den Ziffern 200 und 205 der Abrechnung (kumulativ). In der Steuerperiode der Umsatzsteuerschuld ausüben — nicht früher, nicht später.</li>
<li><strong>Keine Rückwirkung:</strong> Eine nachträglich ausgestellte oder korrigierte Rechnung begründet keine Option für bereits ohne Steuer fakturierte Leistungen. Und nach der Finalisierungsfrist ist die Option endgültig geschlossen.</li>
</ul>
<p>Die Option ist damit kein einmaliger Jahreswechsel, sondern eine <strong>laufende Entscheidung pro Rechnung und pro Abrechnungsperiode</strong>. Wer im Januar neu optieren will, tut das einfach bei der nächsten Rechnung — nicht durch eine Erklärung vor Silvester.</p>"""),

("Rechenbeispiel: Physiotherapiepraxis",
 """<p>Eine Physiotherapiepraxis (Gesundheitswesen, Art. 21 Abs. 2 Ziff. 3 MWSTG) hat CHF 300'000 Jahresumsatz, investiert in Geräte für CHF 80'000 netto und zahlt CHF 30'000 Jahresmiete netto. Normalsteuersatz 2026: <strong>8,1&nbsp;%</strong>.</p>
<table><thead><tr><th></th><th>Ohne Option (ausgenommen)</th><th>Mit Option (steuerbar)</th></tr></thead><tbody>
<tr><td>Geräte CHF 80'000 netto</td><td>Vorsteuer CHF 6'480 <strong>verloren</strong></td><td>Vorsteuer CHF 6'480 <strong>abzugsfähig</strong></td></tr>
<tr><td>Miete CHF 30'000 netto</td><td>Vorsteuer CHF 2'430 <strong>verloren</strong></td><td>Vorsteuer CHF 2'430 <strong>abzugsfähig</strong></td></tr>
<tr><td>Umsatz CHF 300'000 netto</td><td>Keine Ausgangssteuer</td><td>Ausgangssteuer CHF 24'300 (8,1&nbsp;%)</td></tr>
<tr><td><strong>Netto-MWST</strong></td><td><strong>CHF 0</strong> (aber CHF 8'910 Kosten)</td><td><strong>CHF 15'390</strong> (24'300 − 6'480 − 2'430)</td></tr>
</tbody></table>
<p class="muted">Beträge vor weiterer Eingangssteuer (Waren, Dienstleistungen, Personalspesen). Kundenpreis mit Option: CHF 324'300 statt CHF 300'000.</p>
<p>Die Option lohnt sich hier nur, wenn die Kundschaft die MWST abziehen kann (z.&nbsp;B. Firmenprogramme) oder der Preis trotzdem akzeptiert wird. Bei reinen Privatkunden kostet die Option CHF 15'390 netto — dafür aber sind die CHF 8'910 Eingangssteuer nicht mehr verloren. Die Entscheidung ist also eine <strong>Preis- und Kundenstruktur-Frage</strong>, keine Fristfrage.</p>
<div class="cta-mid"><strong>Rechnen Sie Ihren Fall durch:</strong> Mit dem <a href="rechner.html">Steuerrechner</a> prüfen Sie in einer Minute, wie sich ein Preisaufschlag in Ihrer Gemeinde auswirkt. Ob die Option sich für Ihre Praxis lohnt, hängt von der Kundenstruktur ab — eine <a href="partner-pruefung.html">geprüfte Fachperson</a> prüft die Details: <a href="kontakt.html">Offerte anfragen</a>.</div>"""),

("Wo die Option ausgeschlossen ist (Art. 22 Abs. 2)",
 """<p>Nicht jede ausgenommene Leistung kann optiert werden. Art. 22 Abs. 2 MWSTG schliesst die Option aus für:</p>
<ul>
<li><strong>Leistungen nach Art. 21 Abs. 2 Ziff. 18, 19 und 23</strong> (u.&nbsp;a. bestimmte Grundstücks- und Finanzumsätze);</li>
<li><strong>Leistungen nach Art. 21 Abs. 2 Ziff. 20 und 21</strong> (Vermietung und Verkauf von Grundstücken), <strong>wenn der Gegenstand vom Empfänger ausschliesslich für Wohnzwecke</strong> genutzt wird oder genutzt werden soll. Vermietungen an Firmen oder an Private mit gewerblicher Nutzung bleiben optierbar.</li>
</ul>
<p>Wer die Steuer für eine nicht optierbare Leistung ausweist, begeht einen <strong>unberechtigten Steuerausweis</strong> — die Steuer ist nach Art. 27 Abs. 2 MWSTG geschuldet, sofern die Rechnung nicht korrigiert wird. Hier lohnt sich vor dem Ausweis ein Blick in die Ziffern.</p>"""),

("Nicht verwechseln: Methodenwechsel und Satzwechsel",
 """<p>Zwei Themen werden mit der Option oft verwechselt — beide haben echte Fristen, aber andere:</p>
<ul>
<li><strong>Wechsel der Abrechnungsmethode</strong> (effektiv ↔ Saldosteuersatz): Das ist <strong>keine</strong> Option, sondern ein Separatantrag nach Art. 37 Abs. 4 MWSTG / Art. 79 MWSTV, spätestens <strong>60 Tage nach Beginn</strong> der Steuerperiode, ab der er gelten soll. Effektiv → Saldo grundsätzlich frühestens nach drei Steuerperioden effektiv; Saldo → effektiv nach mindestens einer ganzen Saldo-Periode.</li>
<li><strong>Satzwechsel 8,1&nbsp;% → 8,5&nbsp;%</strong>: Die Volksabstimmung vom 29. November 2026 hat die Erhöhung beschlossen; sie gilt frühestens ab 2028 und betrifft alle steuerbaren Leistungen — unabhängig von der Option.</li>
</ul>
<p>Wer im Dezember einen Methodenwechsel für 2027 plant, muss die 60-Tage-Frist ernst nehmen. Wer nur die Option prüft, braucht keine Jahresbeginn-Erklärung — er entscheidet pro Rechnung.</p>"""),

("Checkliste: Lohnt sich die Option für Sie?",
 """<ul>
<li><strong>Eingangssteuer hoch?</strong> Geräte, Mieten, teure Fremdleistungen — je höher, desto stärker der Verlust ohne Option.</li>
<li><strong>Kundschaft B2B?</strong> Firmenkunden ziehen die MWST als Vorsteuer ab; Privatkunden zahlen sie voll. Bei überwiegend B2C ist die Option meist teurer.</li>
<li><strong>Gemischte Nutzung?</strong> Dann optieren Sie nur die betroffenen Leistungen (z.&nbsp;B. Vermietung an Firmen), nicht die Wohnungen.</li>
<li><strong>Frist im Blick:</strong> Keine Silvester-Erklärung nötig — aber die Finalisierungsfrist der laufenden Steuerperiode ist die letzte Chance für diese Periode.</li>
</ul>
<p><strong>Nächste Schritte:</strong> Prüfen Sie die Ziffern Ihrer ausgenommenen Leistungen (Art. 21 Abs. 2 MWSTG) und rechnen Sie Eingangs- gegen Ausgangssteuer. Hilfreiche Grundlagen: <a href="mwst-vorsteuer-eigenverbrauch-jahresende.html">Vorsteuer und Eigenverbrauch</a>, <a href="mwst-abrechnung-fristen.html">Abrechnungsfristen</a> und <a href="mwst-100k-pflicht-schweiz.html">Steuerpflicht ab CHF 100'000</a>. Für die konkrete Entscheidung lohnt sich eine <a href="kontakt.html">geprüfte Fachperson</a>.</p>"""),
]

# ============================ ENGLISH ============================
EN = [
("No New Year's Eve deadline: the VAT option works differently than many SMEs believe",
 """<p>A persistent claim circulates: anyone who wants to switch into or out of VAT option liability for 2027 must have the declaration <strong>received by the ESTV before 1 January</strong>. That deadline does <strong>not</strong> appear in the law in that form. It comes from the old approval model of the aMWSTG (Art. 26) and from confusing it with the subjective option (waiving the exemption from liability, Art. 11 MWSTG) — not from the current Art. 22 MWSTG.</p>
<p>The current rule is simpler and more flexible: the option is exercised <strong>per service</strong> — by <strong>openly showing the tax on the invoice</strong> or by <strong>declaration in the VAT return</strong> (Art. 22(1) MWSTG). No ESTV approval, no minimum duration, no New Year declaration. The ESTV puts it the same way in its VAT questions and answers: <em>«As soon as the VAT is shown openly on invoices or receipts … or declared in the VAT return, the option has been exercised for the taxable treatment of the exempt service.»</em></p>
<p><strong>What does exist:</strong> the declaration option must be exercised in the <strong>tax period</strong> in which the VAT liability arose (Art. 39(1) MWSTV). And after the <strong>finalisation deadline</strong> (Art. 72(1) MWSTG; Art. 39(2) MWSTV), neither an option nor a withdrawal from an exercised option is possible any more. So someone who has not opted in December can still do so this year — but not after finalisation.</p>"""),

("Why opt? Avoiding the 'taxe occulte'",
 """<p>Anyone who predominantly makes exempt services — among others in <strong>healthcare, education, insurance and financial services, and in letting and selling real estate</strong> (Art. 21(2) MWSTG) — loses the <strong>input VAT deduction</strong> without opting: Art. 29(1) MWSTG expressly excludes it for non-opted exempt services. The VAT paid on investments, rent and purchased services then becomes a final cost burden — the so-called <em>taxe occulte</em>.</p>
<p>With the option, the service becomes taxable: VAT is shown on the invoice (or declared in the return), and input VAT on the related purchases becomes deductible. In return, <strong>output tax</strong> arises on the turnover. Whether it pays off depends on two factors: (1) how high the input VAT is (equipment, rent, services) and (2) whether customers can pass the VAT on — <strong>business customers (B2B)</strong> can deduct it as input VAT, <strong>private customers (B2C)</strong> cannot and pay the full price.</p>
<p><strong>Practical tip:</strong> the option is not an all-or-nothing decision for the whole company. It can be limited to a <strong>single service</strong> — for example only lettings to taxable companies, not flats to private persons. That granularity is exactly what makes it useful for SMEs with a mixed customer base.</p>"""),

("How the option works: per service, not at the start of the year",
 """<p>Three rules govern practice:</p>
<ul>
<li><strong>Open showing:</strong> VAT is shown on the invoice — as to both the existence and the amount of the tax. The showing must appear on the invoice at the time of invoicing (internal documents and oral agreements do not suffice). Whoever shows the tax has opted — even if unintentionally; the external declaration is decisive.</li>
<li><strong>Declaration in the return:</strong> for persons filing effectively, the option is made under ESTV practice by declaration under items 200 and 205 of the return (cumulatively). In the tax period of the VAT liability — not earlier, not later.</li>
<li><strong>No retroactive option:</strong> a subsequently issued or corrected invoice does not create an option for services already invoiced without tax. And after the finalisation deadline the option is closed for good.</li>
</ul>
<p>The option is therefore not a one-off year-end switch, but an <strong>ongoing decision per invoice and per return period</strong>. Someone who wants to opt from January simply does so on the next invoice — not by a declaration before New Year's Eve.</p>"""),

("Worked example: physiotherapy practice",
 """<p>A physiotherapy practice (healthcare, Art. 21(2) no. 3 MWSTG) has annual revenue of CHF 300,000, invests CHF 80,000 net in equipment and pays CHF 30,000 annual rent net. Normal rate 2026: <strong>8.1%</strong>.</p>
<table><thead><tr><th></th><th>Without option (exempt)</th><th>With option (taxable)</th></tr></thead><tbody>
<tr><td>Equipment CHF 80,000 net</td><td>Input VAT CHF 6,480 <strong>lost</strong></td><td>Input VAT CHF 6,480 <strong>deductible</strong></td></tr>
<tr><td>Rent CHF 30,000 net</td><td>Input VAT CHF 2,430 <strong>lost</strong></td><td>Input VAT CHF 2,430 <strong>deductible</strong></td></tr>
<tr><td>Revenue CHF 300,000 net</td><td>No output tax</td><td>Output tax CHF 24,300 (8.1%)</td></tr>
<tr><td><strong>Net VAT</strong></td><td><strong>CHF 0</strong> (but CHF 8,910 of cost)</td><td><strong>CHF 15,390</strong> (24,300 − 6,480 − 2,430)</td></tr>
</tbody></table>
<p class="muted">Amounts before further input VAT (goods, services, staff expenses). Customer price with the option: CHF 324,300 instead of CHF 300,000.</p>
<p>The option only pays off here if customers can deduct the VAT (e.g. corporate programmes) or accept the price anyway. With purely private customers the option costs CHF 15,390 net — but the CHF 8,910 of input VAT is no longer lost. The decision is therefore a <strong>pricing and customer-structure question</strong>, not a deadline question.</p>
<div class="cta-mid"><strong>Run your own case:</strong> With the <a href="rechner.html">tax calculator</a> you can see in a minute how a price increase plays out in your municipality. Whether the option pays off for your practice depends on the customer structure — a <a href="partner-pruefung.html">verified professional</a> checks the details: <a href="kontakt.html">request a quote</a>.</div>"""),

("Where the option is excluded (Art. 22(2))",
 """<p>Not every exempt service can be opted for. Art. 22(2) MWSTG excludes the option for:</p>
<ul>
<li><strong>Services under Art. 21(2) nos. 18, 19 and 23</strong> (among others certain real-estate and financial services);</li>
<li><strong>Services under Art. 21(2) nos. 20 and 21</strong> (letting and selling real estate), <strong>when the property is used or to be used exclusively for residential purposes</strong> by the recipient. Lettings to companies or to private persons with commercial use remain optable.</li>
</ul>
<p>Showing the tax on a non-optable service is an <strong>unauthorised showing</strong> — the tax is due under Art. 27(2) MWSTG unless the invoice is corrected. Check the numbers before showing.</p>"""),

("Do not confuse: method switch and rate change",
 """<p>Two topics are often confused with the option — both have real deadlines, but different ones:</p>
<ul>
<li><strong>Switching the filing method</strong> (effective ↔ flat-rate): this is <strong>not</strong> an option, but a separate application under Art. 37(4) MWSTG / Art. 79 MWSTV, at the latest <strong>60 days after the start</strong> of the tax period from which it should apply. Effective → flat-rate generally only after three effective tax periods; flat-rate → effective after at least one full flat-rate period.</li>
<li><strong>Rate change 8.1% → 8.5%:</strong> the referendum of 29 November 2026 adopted the increase; it applies at the earliest from 2028 and affects all taxable services — regardless of the option.</li>
</ul>
<p>Anyone planning a method switch for 2027 in December must take the 60-day deadline seriously. Anyone only checking the option needs no New Year declaration — they decide per invoice.</p>"""),

("Checklist: does the option pay off for you?",
 """<ul>
<li><strong>High input VAT?</strong> Equipment, rent, expensive purchased services — the higher it is, the stronger the loss without the option.</li>
<li><strong>B2B customer base?</strong> Companies deduct the VAT as input VAT; private customers pay it in full. With predominantly B2C the option is usually dearer.</li>
<li><strong>Mixed use?</strong> Then opt only for the affected services (e.g. lettings to companies), not the flats.</li>
<li><strong>Deadline in view:</strong> no New Year declaration needed — but the finalisation deadline of the current tax period is the last chance for this period.</li>
</ul>
<p><strong>Next steps:</strong> check the numbers of your exempt services (Art. 21(2) MWSTG) and weigh input VAT against output tax. Helpful basics: <a href="mwst-vorsteuer-eigenverbrauch-jahresende.html">input VAT and own consumption</a>, <a href="mwst-abrechnung-fristen.html">filing deadlines</a> and <a href="mwst-100k-pflicht-schweiz.html">liability from CHF 100,000</a>. For the concrete decision, a <a href="kontakt.html">verified professional</a> is worthwhile.</p>"""),
]

# ============================ FRANÇAIS ============================
FR = [
("Pas de deadline de la Saint-Sylvestre : l'option TVA fonctionne autrement que beaucoup de PME ne le croient",
 """<p>Une affirmation tenace circule : quiconque veut entrer dans ou sortir de l'option TVA pour 2027 devrait faire parvenir sa déclaration à l'AFC <strong>avant le 1er janvier</strong>. Ce délai <strong>n'existe pas</strong> sous cette forme dans la loi. Il vient de l'ancien modèle d'autorisation de l'aLTVA (art. 26) et de la confusion avec l'option subjective (renonciation à l'exonération de l'obligation de taxer, art. 11 LTVA) — pas de l'art. 22 LTVA en vigueur.</p>
<p>La réglementation actuelle est plus simple et plus souple : l'option s'exerce <strong>par prestation</strong> — par <strong>mention ouverte de l'impôt sur la facture</strong> ou par <strong>déclaration dans le décompte de la TVA</strong> (art. 22 al. 1 LTVA). Aucune autorisation de l'AFC, aucune durée minimale, aucune déclaration au début de l'année. L'AFC le dit elle-même dans ses questions et réponses sur la TVA : <em>«Dès que la TVA est mentionnée ouvertement sur les factures ou les reçus … ou déclarée dans le décompte de la TVA, l'option pour la taxation de la prestation exonérée a été exercée.»</em></p>
<p><strong>Ce qui existe vraiment :</strong> la déclaration d'option doit être exercée dans la <strong>période fiscale</strong> où la dette de TVA est née (art. 39 let. a OTVA). Et après l'expiration du <strong>délai de finalisation</strong> (art. 72 al. 1 LTVA ; art. 39 let. b OTVA), ni l'option ni le renoncement à une option exercée ne sont plus possibles. Qui n'a pas opté en décembre peut encore le faire cette année — mais plus après la finalisation.</p>"""),

("Pourquoi opter ? Éviter la « taxe occulte »",
 """<p>Qui fournit principalement des prestations exonérées — notamment dans les <strong>soins de santé, l'enseignement, l'assurance et les services financiers ainsi que dans la location et la vente d'immeubles</strong> (art. 21 al. 2 LTVA) — perd sans option la <strong>déduction de la TVA</strong> : l'art. 29 al. 1 LTVA l'exclut expressément pour les prestations exonérées non optées. La TVA payée sur les investissements, les loyers et les prestations externes devient alors une charge définitive — la <em>taxe occulte</em>.</p>
<p>Avec l'option, la prestation devient taxable : la TVA est mentionnée sur la facture (ou déclarée dans le décompte), et la TVA sur les achats correspondants devient déductible. En contrepartie, une <strong>TVA à la sortie</strong> naît sur le chiffre d'affaires. L'option en vaut la peine selon deux facteurs : (1) le montant de la TVA en entrée (appareils, loyers, prestations) et (2) si les clients peuvent reporter la TVA — les <strong>clients professionnels (B2B)</strong> la déduisent, les <strong>clients privés (B2C)</strong> non et paient le prix plein.</p>
<p><strong>Conseil pratique :</strong> l'option n'est pas une décision tout-ou-rien pour toute l'entreprise. Elle peut être limitée à une <strong>prestation unique</strong> — par exemple uniquement les locations à des entreprises assujetties, pas les appartements à des privés. Cette granularité rend l'option particulièrement utile aux PME à clientèle mixte.</p>"""),

("Comment fonctionne l'option : par prestation, pas au début de l'année",
 """<p>Trois règles régissent la pratique :</p>
<ul>
<li><strong>Mention ouverte :</strong> la TVA est mentionnée sur la facture — existence et montant de l'impôt. La mention doit figurer sur la facture au moment de la facturation (documents internes et accords oraux ne suffisent pas). Qui mentionne l'impôt a opté — même involontairement ; l'expression de volonté externe est décisive.</li>
<li><strong>Déclaration dans le décompte :</strong> pour les personnes qui décomptent selon la méthode effective, l'option se fait selon la pratique de l'AFC par déclaration aux positions 200 et 205 du décompte (cumulatives). Dans la période fiscale de la dette de TVA — ni plus tôt, ni plus tard.</li>
<li><strong>Pas d'option rétroactive :</strong> une facture émise ou corrigée après coup ne fonde pas d'option pour des prestations déjà facturées sans impôt. Et après le délai de finalisation, l'option est définitivement fermée.</li>
</ul>
<p>L'option n'est donc pas un changement unique au début de l'année, mais une <strong>décision permanente par facture et par période de décompte</strong>. Qui veut opter en janvier le fait simplement sur la prochaine facture — pas par une déclaration avant la Saint-Sylvestre.</p>"""),

("Exemple chiffré : cabinet de physiothérapie",
 """<p>Un cabinet de physiothérapie (soins de santé, art. 21 al. 2 ch. 3 LTVA) réalise CHF 300'000 de chiffre d'affaires, investit CHF 80'000 net dans des appareils et paie CHF 30'000 de loyer annuel net. Taux normal 2026 : <strong>8,1&nbsp;%</strong>.</p>
<table><thead><tr><th></th><th>Sans option (exonéré)</th><th>Avec option (taxable)</th></tr></thead><tbody>
<tr><td>Appareils CHF 80'000 net</td><td>TVA CHF 6'480 <strong>perdue</strong></td><td>TVA CHF 6'480 <strong>déductible</strong></td></tr>
<tr><td>Loyer CHF 30'000 net</td><td>TVA CHF 2'430 <strong>perdue</strong></td><td>TVA CHF 2'430 <strong>déductible</strong></td></tr>
<tr><td>Chiffre d'affaires CHF 300'000 net</td><td>Aucune TVA à la sortie</td><td>TVA à la sortie CHF 24'300 (8,1&nbsp;%)</td></tr>
<tr><td><strong>TVA nette</strong></td><td><strong>CHF 0</strong> (mais CHF 8'910 de coûts)</td><td><strong>CHF 15'390</strong> (24'300 − 6'480 − 2'430)</td></tr>
</tbody></table>
<p class="muted">Montants avant TVA en entrée supplémentaire (marchandises, prestations, frais de personnel). Prix client avec l'option : CHF 324'300 au lieu de CHF 300'000.</p>
<p>L'option n'en vaut la peine ici que si la clientèle peut déduire la TVA (p. ex. programmes d'entreprises) ou accepte le prix de toute façon. Avec des clients purement privés, l'option coûte CHF 15'390 nets — mais les CHF 8'910 de TVA en entrée ne sont plus perdus. La décision est donc une question de <strong>prix et de structure de clientèle</strong>, pas de délai.</p>
<div class="cta-mid"><strong>Calculez votre cas :</strong> Avec le <a href="rechner.html">calculateur d'impôt</a>, vous voyez en une minute comment une hausse de prix se répercute dans votre commune. Si l'option en vaut la peine pour votre cabinet dépend de la clientèle — une <a href="partner-pruefung.html">personne de confiance vérifiée</a> examine les détails : <a href="kontakt.html">demander un devis</a>.</div>"""),

("Où l'option est exclue (art. 22 al. 2)",
 """<p>Toute prestation exonérée ne peut pas être optée. L'art. 22 al. 2 LTVA exclut l'option pour :</p>
<ul>
<li><strong>Les prestations visées à l'art. 21 al. 2 ch. 18, 19 et 23</strong> (notamment certains immeubles et services financiers) ;</li>
<li><strong>Les prestations visées à l'art. 21 al. 2 ch. 20 et 21</strong> (location et vente d'immeubles), <strong>si le bien est utilisé ou doit être utilisé exclusivement à des fins d'habitation</strong> par le destinataire. Les locations à des entreprises ou à des privés à usage commercial restent optables.</li>
</ul>
<p>Mentionner l'impôt sur une prestation non optable est une <strong>mention non autorisée</strong> — l'impôt est dû selon l'art. 27 al. 2 LTVA, sauf correction de la facture. Vérifiez les chiffres avant de mentionner.</p>"""),

("À ne pas confondre : changement de méthode et changement de taux",
 """<p>Deux thèmes sont souvent confondus avec l'option — tous deux ont de vrais délais, mais d'autres :</p>
<ul>
<li><strong>Changement de méthode de décompte</strong> (effective ↔ taux forfaitaire) : ce n'est <strong>pas</strong> une option, mais une demande séparée selon l'art. 37 al. 4 LTVA / art. 79 OTVA, au plus tard <strong>60 jours après le début</strong> de la période fiscale à compter du changement. Effective → forfaitaire en principe seulement après trois périodes effectives ; forfaitaire → effective après au moins une période forfaitaire complète.</li>
<li><strong>Changement de taux 8,1&nbsp;% → 8,5&nbsp;%</strong> : la votation populaire du 29 novembre 2026 a adopté l'augmentation ; elle s'appliquera au plus tôt dès 2028 et touchera toutes les prestations taxables — indépendamment de l'option.</li>
</ul>
<p>Qui planifie en décembre un changement de méthode pour 2027 doit prendre le délai de 60 jours au sérieux. Qui ne vérifie que l'option n'a pas besoin de déclaration au début de l'année — il décide par facture.</p>"""),

("Check-list : l'option en vaut-elle la peine pour vous ?",
 """<ul>
<li><strong>TVA en entrée élevée ?</strong> Appareils, loyers, prestations externes coûteuses — plus elle est élevée, plus la perte sans option est forte.</li>
<li><strong>Clientèle B2B ?</strong> Les entreprises déduisent la TVA ; les clients privés la paient intégralement. Avec une clientèle majoritairement B2C, l'option coûte généralement plus cher.</li>
<li><strong>Utilisation mixte ?</strong> Alors optez uniquement pour les prestations concernées (p. ex. locations à des entreprises), pas pour les appartements.</li>
<li><strong>Délai en vue :</strong> aucune déclaration au début de l'année n'est nécessaire — mais le délai de finalisation de la période fiscale en cours est la dernière chance pour cette période.</li>
</ul>
<p><strong>Prochaines étapes :</strong> vérifiez les chiffres de vos prestations exonérées (art. 21 al. 2 LTVA) et opposez TVA en entrée et TVA à la sortie. Bases utiles : <a href="mwst-vorsteuer-eigenverbrauch-jahresende.html">TVA en entrée et consommation propre</a>, <a href="mwst-abrechnung-fristen.html">délais de décompte</a> et <a href="mwst-100k-pflicht-schweiz.html">assujettissement dès CHF 100'000</a>. Pour la décision concrète, une <a href="kontakt.html">personne de confiance vérifiée</a> vaut son pesant d'or.</p>"""),
]

# ============================ ITALIANO ============================
IT = [
("Nessuna scadenza di San Silvestro: l'opzione IVA funziona diversamente da come credono molte PMI",
 """<p>Circola un'affermazione tenace: chi volesse entrare o uscire dall'opzione IVA per il 2027 dovrebbe far pervenire la dichiarazione all'UFF <strong>prima del 1° gennaio</strong>. Tale termine <strong>non</strong> figura così nella legge. Viene dal vecchio modello di autorizzazione della LIVA a. (art. 26) e dalla confusione con l'opzione soggettiva (rinuncia all'esenzione dall'obbligo di tassazione, art. 11 LIVA) — non dall'art. 22 LIVA vigente.</p>
<p>La disciplina attuale è più semplice e flessibile: l'opzione si esercita <strong>per singola prestazione</strong> — mediante <strong>esplicita indicazione dell'imposta in fattura</strong> o mediante <strong>dichiarazione nel conteggio IVA</strong> (art. 22 cpv. 1 LIVA). Nessuna autorizzazione dell'UFF, nessuna durata minima, nessuna dichiarazione all'inizio dell'anno. L'UFF lo dice allo stesso modo nelle sue domande e risposte sull'IVA: <em>«Appena l'IVA è indicata apertamente in fatture o ricevute … o dichiarata nel conteggio IVA, l'opzione per la tassazione della prestazione esente è stata esercitata.»</em></p>
<p><strong>Ciò che esiste davvero:</strong> la dichiarazione d'opzione deve essere esercitata nel <strong>periodo fiscale</strong> in cui è nata l'obbligazione d'IVA (art. 39 cpv. 1 OLIVA). E dopo la scadenza del <strong>termine di finalizzazione</strong> (art. 72 cpv. 1 LIVA; art. 39 cpv. 2 OLIVA) né l'opzione né la rinuncia a un'opzione esercitata sono più possibili. Chi non ha ancora optato a dicembre può farlo ancora quest'anno — ma non dopo la finalizzazione.</p>"""),

("Perché optare? Evitare la « taxe occulte »",
 """<p>Chi fornisce prevalentemente prestazioni esenti — tra l'altro nel <strong>settore sanitario, nell'istruzione, nell'assicurazione e nei servizi finanziari, nonché nella locazione e nella vendita di immobili</strong> (art. 21 cpv. 2 LIVA) — perde senza opzione la <strong>detrazione dell'IVA</strong>: l'art. 29 cpv. 1 LIVA la esclude espressamente per le prestazioni esenti non optate. L'IVA pagata su investimenti, affitti e prestazioni di terzi diventa così un onere definitivo — la cosiddetta <em>taxe occulte</em>.</p>
<p>Con l'opzione la prestazione diventa imponibile: l'IVA è indicata in fattura (o dichiarata nel conteggio), e l'IVA sugli acquisti corrispondenti diventa detraibile. In cambio nasce un'<strong>IVA d'uscita</strong> sul fatturato. Conviene secondo due fattori: (1) quanto è alta l'IVA in entrata (apparecchi, affitti, prestazioni) e (2) se i clienti possono ripercorrere l'IVA — i <strong>clienti aziendali (B2B)</strong> la detraggono, i <strong>clienti privati (B2C)</strong> non e pagano il prezzo pieno.</p>
<p><strong>Consiglio pratico:</strong> l'opzione non è una decisione tutto-o-nulla per l'intera azienda. Può essere limitata a una <strong>singola prestazione</strong> — per esempio solo le locazioni a ditte assoggettate, non gli appartamenti a privati. Proprio questa granularità rende l'opzione particolarmente utile alle PMI con clientela mista.</p>"""),

("Come funziona l'opzione: per prestazione, non all'inizio dell'anno",
 """<p>Tre regole governano la prassi:</p>
<ul>
<li><strong>Indicazione aperta:</strong> l'IVA è indicata in fattura — quanto all'esistenza e all'importo dell'imposta. L'indicazione deve figurare in fattura al momento della fatturazione (documenti interni e accordi orali non bastano). Chi indica l'imposta ha optato — anche se involontariamente; decisiva è la manifestazione di volontà esterna.</li>
<li><strong>Dichiarazione nel conteggio:</strong> per chi conteggia con il metodo effettivo, l'opzione avviene secondo la prassi dell'UFF mediante dichiarazione alle voci 200 e 205 del conteggio (cumulative). Nel periodo fiscale dell'obbligazione d'IVA — non prima, non dopo.</li>
<li><strong>Nessuna opzione retroattiva:</strong> una fattura emessa o corretta successivamente non fonda un'opzione per prestazioni già fatturate senza imposta. E dopo il termine di finalizzazione l'opzione è definitivamente chiusa.</li>
</ul>
<p>L'opzione non è dunque un passaggio unico all'inizio dell'anno, ma una <strong>decisione continua per fattura e per periodo di conteggio</strong>. Chi vuole optare da gennaio lo fa semplicemente con la prossima fattura — non con una dichiarazione prima di San Silvestro.</p>"""),

("Esempio pratico: studio di fisioterapia",
 """<p>Uno studio di fisioterapia (sanità, art. 21 cpv. 2 cifra 3 LIVA) fattura CHF 300'000 all'anno, investe CHF 80'000 netti in apparecchi e paga CHF 30'000 di affitto annuo netto. Aliquota normale 2026: <strong>8,1&nbsp;%</strong>.</p>
<table><thead><tr><th></th><th>Senza opzione (esente)</th><th>Con opzione (imponibile)</th></tr></thead><tbody>
<tr><td>Apparecchi CHF 80'000 netti</td><td>IVA CHF 6'480 <strong>persa</strong></td><td>IVA CHF 6'480 <strong>detraibile</strong></td></tr>
<tr><td>Affitto CHF 30'000 netti</td><td>IVA CHF 2'430 <strong>persa</strong></td><td>IVA CHF 2'430 <strong>detraibile</strong></td></tr>
<tr><td>Fatturato CHF 300'000 netti</td><td>Nessuna IVA d'uscita</td><td>IVA d'uscita CHF 24'300 (8,1&nbsp;%)</td></tr>
<tr><td><strong>IVA netta</strong></td><td><strong>CHF 0</strong> (ma CHF 8'910 di costi)</td><td><strong>CHF 15'390</strong> (24'300 − 6'480 − 2'430)</td></tr>
</tbody></table>
<p class="muted">Importi al netto di ulteriore IVA in entrata (beni, prestazioni, spese del personale). Prezzo cliente con opzione: CHF 324'300 invece di CHF 300'000.</p>
<p>L'opzione conviene qui solo se la clientela può detrarre l'IVA (p. es. programmi aziendali) o accetta comunque il prezzo. Con clienti puramente privati l'opzione costa CHF 15'390 netti — ma gli CHF 8'910 di IVA in entrata non sono più persi. La decisione è quindi una questione di <strong>prezzi e struttura della clientela</strong>, non di scadenze.</p>
<div class="cta-mid"><strong>Calcoli il vostro caso:</strong> Con il <a href="rechner.html">calcolatore fiscale</a> vedete in un minuto come un aumento di prezzo si ripercute nel vostro comune. Se l'opzione conviene per il vostro studio dipende dalla clientela — una <a href="partner-pruefung.html">persona di fiducia verificata</a> esamina i dettagli: <a href="kontakt.html">richiedere un preventivo</a>.</div>"""),

("Dove l'opzione è esclusa (art. 22 cpv. 2)",
 """<p>Non ogni prestazione esente può essere optata. L'art. 22 cpv. 2 LIVA esclude l'opzione per:</p>
<ul>
<li><strong>Le prestazioni di cui all'art. 21 cpv. 2 cifre 18, 19 e 23</strong> (tra l'altro alcuni immobili e servizi finanziari);</li>
<li><strong>Le prestazioni di cui all'art. 21 cpv. 2 cifre 20 e 21</strong> (locazione e vendita di immobili), <strong>se l'immobile è utilizzato o deve essere utilizzato esclusivamente a scopo abitativo</strong> dal destinatario. Le locazioni a ditte o a privati con utilizzo commerciale restano optabili.</li>
</ul>
<p>Indicare l'imposta su una prestazione non optabile è un'<strong>indicazione non autorizzata</strong> — l'imposta è dovuta secondo l'art. 27 cpv. 2 LIVA, salvo correzione della fattura. Controllate le cifre prima di indicare.</p>"""),

("Non confondere: passaggio di metodo e passaggio di aliquota",
 """<p>Due temi vengono spesso confusi con l'opzione — entrambi hanno scadenze reali, ma diverse:</p>
<ul>
<li><strong>Passaggio del metodo di conteggio</strong> (effettivo ↔ aliquote forfettarie): non è <strong>un'opzione</strong>, ma una domanda separata ai sensi dell'art. 37 cpv. 4 LIVA / art. 79 OLIVA, al più tardi <strong>60 giorni dopo l'inizio</strong> del periodo fiscale da cui deve valere. Effettivo → forfettario in linea di principio solo dopo tre periodi effettivi; forfettario → effettivo dopo almeno un intero periodo forfettario.</li>
<li><strong>Passaggio di aliquota 8,1&nbsp;% → 8,5&nbsp;%</strong>: la votazione popolare del 29 novembre 2026 ha approvato l'aumento; varrà al più presto dal 2028 e riguarda tutte le prestazioni imponibili — indipendentemente dall'opzione.</li>
</ul>
<p>Chi pianifica a dicembre un passaggio di metodo per il 2027 deve prendere sul serio il termine di 60 giorni. Chi verifica solo l'opzione non ha bisogno di una dichiarazione all'inizio dell'anno — decide per fattura.</p>"""),

("Checklist: conviene l'opzione per voi?",
 """<ul>
<li><strong>IVA in entrata alta?</strong> Apparecchi, affitti, costose prestazioni di terzi — più è alta, più forte è la perdita senza opzione.</li>
<li><strong>Clientela B2B?</strong> Le aziende detraggono l'IVA; i clienti privati la pagano per intero. Con clientela prevalentemente B2C l'opzione costa solitamente di più.</li>
<li><strong>Utilizzo misto?</strong> Allora optate solo per le prestazioni interessate (p. es. locazioni a ditte), non per gli appartamenti.</li>
<li><strong>Scadenza da tenere presente:</strong> nessuna dichiarazione all'inizio dell'anno è necessaria — ma il termine di finalizzazione del periodo fiscale in corso è l'ultima chance per questo periodo.</li>
</ul>
<p><strong>Prossimi passi:</strong> controllate le cifre delle vostre prestazioni esenti (art. 21 cpv. 2 LIVA) e contrapposte IVA in entrata e IVA d'uscita. Fondamenti utili: <a href="mwst-vorsteuer-eigenverbrauch-jahresende.html">IVA in entrata e consumo proprio</a>, <a href="mwst-abrechnung-fristen.html">scadenze di conteggio</a> e <a href="mwst-100k-pflicht-schweiz.html">assoggettamento da CHF 100'000</a>. Per la decisione concreta conviene una <a href="kontakt.html">persona di fiducia verificata</a>.</p>"""),
]

CONTENT = {"de": DE, "en": EN, "fr": FR, "it": IT}
REL = ["mwst-vorsteuer-eigenverbrauch-jahresende.html", "mwst-abrechnung-fristen.html", "mwst-100k-pflicht-schweiz.html"]

os.chdir(REPO)
for lang in ("de", "en", "fr", "it"):
    at.build(lang, SLUG, TITLE[lang], META[lang], CONTENT[lang], related=REL, sources=SRC[lang])
print("build complete:", SLUG)
