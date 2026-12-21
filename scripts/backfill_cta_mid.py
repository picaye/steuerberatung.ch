#!/usr/bin/env python3
"""Add a mid-article cta-mid to the 6 published articles that lack one.

These predate the Pino 2026-10-17 quality gate (every article must carry
a mid-article CTA, not only a footer one). Inserts a localized CTA right
after the 2nd content section's </section>. Idempotent: pages that
already carry a cta-mid are left alone. --check reports without writing.
"""
import os, sys

BASE = "/Users/pino/Code/steuerberatung.ch"
LANGS = {"de": "", "en": "en/", "fr": "fr/", "it": "it/"}

CTAS = {
 "erbschaftssteuer-schenkungssteuer-schweiz": {
  "de": '<div class="cta-mid"><strong>Erbschaft oder Schenkung geplant?</strong> Die Freibeträge und Tarife sind kantonal sehr unterschiedlich. Rechnen Sie mit dem <a href="rechner.html">Steuerrechner</a> und lassen Sie die Nachlassplanung von einer <a href="partner-pruefung.html">geprüften Fachperson</a> prüfen: <a href="kontakt.html">Offerte anfragen</a>.</div>',
  "en": '<div class="cta-mid"><strong>Planning an inheritance or gift?</strong> Exemptions and rates vary a lot by canton. Run the numbers with the <a href="rechner.html">tax calculator</a> and have the estate plan checked by a <a href="partner-pruefung.html">verified professional</a>: <a href="kontakt.html">request a quote</a>.</div>',
  "fr": '<div class="cta-mid"><strong>Héritage ou don envisagé ?</strong> Les montants exonérés et les tarifs varient fortement selon le canton. Calculez avec le <a href="rechner.html">calculateur d\'impôt</a> et faites vérifier la planification successorale par une <a href="partner-pruefung.html">personne de confiance vérifiée</a> : <a href="kontakt.html">demander un devis</a>.</div>',
  "it": '<div class="cta-mid"><strong>Eredità o donazione in programma?</strong> Agevolazioni e aliquote variano molto da cantone a cantone. Calcolate con il <a href="rechner.html">calcolatore fiscale</a> e fate verificare la pianificazione successoria da una <a href="partner-pruefung.html">persona di fiducia verificata</a>: <a href="kontakt.html">richiedere un preventivo</a>.</div>'},
 "fairness-initiative-ehepaare-2026": {
  "de": '<div class="cta-mid"><strong>Wie wirkt die gemeinsame Veranlagung bei Ihnen?</strong> Mit dem <a href="rechner.html">Steuerrechner</a> vergleichen Sie in einer Minute, was die gemeinsame Veranlagung in Ihrer Gemeinde kostet. Für die optimale Steuerstrategie lohnt sich eine <a href="partner-pruefung.html">geprüfte Fachperson</a>: <a href="kontakt.html">Offerte anfragen</a>.</div>',
  "en": '<div class="cta-mid"><strong>How does joint assessment affect you?</strong> With the <a href="rechner.html">tax calculator</a> you can see in a minute what joint assessment costs in your municipality. For the optimal tax strategy, a <a href="partner-pruefung.html">verified professional</a> is worthwhile: <a href="kontakt.html">request a quote</a>.</div>',
  "fr": '<div class="cta-mid"><strong>Comment l\'imposition commune vous affecte-t-elle ?</strong> Avec le <a href="rechner.html">calculateur d\'impôt</a>, vous voyez en une minute ce que coûte l\'imposition commune dans votre commune. Pour une stratégie fiscale optimale, une <a href="partner-pruefung.html">personne de confiance vérifiée</a> vaut son pesant d\'or : <a href="kontakt.html">demander un devis</a>.</div>',
  "it": '<div class="cta-mid"><strong>Come vi riguarda l\'imposizione congiunta?</strong> Con il <a href="rechner.html">calcolatore fiscale</a> vedete in un minuto quanto costa l\'imposizione congiunta nel vostro comune. Per una strategia fiscale ottimale, una <a href="partner-pruefung.html">persona di fiducia verificata</a> conviene: <a href="kontakt.html">richiedere un preventivo</a>.</div>'},
 "kryptowaehrungen-steuern-schweiz": {
  "de": '<div class="cta-mid"><strong>Krypto-Veräußerungen richtig versteuern:</strong> Mit dem <a href="rechner.html">Steuerrechner</a> prüfen Sie, wie sich Gewinne und Verluste in Ihrer Gemeinde auswirken. Für die korrekte Deklaration von Krypto-Assets lohnt sich eine <a href="partner-pruefung.html">geprüfte Fachperson</a>: <a href="kontakt.html">Offerte anfragen</a>.</div>',
  "en": '<div class="cta-mid"><strong>Tax crypto disposals correctly:</strong> With the <a href="rechner.html">tax calculator</a> you can see how gains and losses play out in your municipality. For correctly declaring crypto assets, a <a href="partner-pruefung.html">verified professional</a> is worthwhile: <a href="kontakt.html">request a quote</a>.</div>',
  "fr": '<div class="cta-mid"><strong>Déclarez correctement vos cessions de crypto :</strong> Avec le <a href="rechner.html">calculateur d\'impôt</a>, vous voyez comment les gains et pertes se répercutent dans votre commune. Pour déclarer correctement vos actifs crypto, une <a href="partner-pruefung.html">personne de confiance vérifiée</a> vaut son pesant d\'or : <a href="kontakt.html">demander un devis</a>.</div>',
  "it": '<div class="cta-mid"><strong>Tassate correttamente le cessioni di crypto:</strong> Con il <a href="rechner.html">calcolatore fiscale</a> vedete come guadagni e perdite si ripercuotono nel vostro comune. Per dichiarare correttamente gli asset crypto, una <a href="partner-pruefung.html">persona di fiducia verificata</a> conviene: <a href="kontakt.html">richiedere un preventivo</a>.</div>'},
 "mwst-100k-pflicht-schweiz": {
  "de": '<div class="cta-mid"><strong>Überschreiten Sie die CHF-100\'000-Grenze?</strong> Prüfen Sie mit dem <a href="rechner.html">Steuerrechner</a>, ob sich eine freiwillige Registrierung für Sie lohnt. Für die MWST-Registrierung und die erste Abrechnung lohnt sich eine <a href="partner-pruefung.html">geprüfte Fachperson</a>: <a href="kontakt.html">Offerte anfragen</a>.</div>',
  "en": '<div class="cta-mid"><strong>Do you cross the CHF 100,000 threshold?</strong> Check with the <a href="rechner.html">tax calculator</a> whether voluntary registration is worthwhile for you. For VAT registration and your first return, a <a href="partner-pruefung.html">verified professional</a> is worthwhile: <a href="kontakt.html">request a quote</a>.</div>',
  "fr": '<div class="cta-mid"><strong>Dépassez-vous le seuil de CHF 100\'000 ?</strong> Vérifiez avec le <a href="rechner.html">calculateur d\'impôt</a> si l\'assujettissement volontaire vaut le coup pour vous. Pour l\'enregistrement TVA et votre premier décompte, une <a href="partner-pruefung.html">personne de confiance vérifiée</a> vaut son pesant d\'or : <a href="kontakt.html">demander un devis</a>.</div>',
  "it": '<div class="cta-mid"><strong>Superate la soglia di CHF 100\'000?</strong> Controllate con il <a href="rechner.html">calcolatore fiscale</a> se conviene l\'assoggettamento volontario. Per l\'iscrizione IVA e il primo conteggio, una <a href="partner-pruefung.html">persona di fiducia verificata</a> conviene: <a href="kontakt.html">richiedere un preventivo</a>.</div>'},
 "pensionskasse-kapital-oder-rente-steuern": {
  "de": '<div class="cta-mid"><strong>Kapitel oder Rente — was lohnt sich für Sie?</strong> Rechnen Sie mit dem <a href="bezugsrechner.html">Bezugsrechner</a> (Bund + Kanton) statt mit Pauschalen. Für die optimale Vorsorgestrategie lohnt sich eine <a href="partner-pruefung.html">geprüfte Fachperson</a>: <a href="kontakt.html">Offerte anfragen</a>.</div>',
  "en": '<div class="cta-mid"><strong>Lump sum or annuity — which pays off for you?</strong> Run the numbers with the <a href="bezugsrechner.html">payout calculator</a> (federal + canton) instead of flat estimates. For the optimal pension strategy, a <a href="partner-pruefung.html">verified professional</a> is worthwhile: <a href="kontakt.html">request a quote</a>.</div>',
  "fr": '<div class="cta-mid"><strong>Retrait en capital ou rente — qu\'est-ce qui vaut mieux pour vous ?</strong> Calculez avec le <a href="bezugsrechner.html">calculateur de prestations</a> (Confédération + canton) plutôt qu\'avec des valeurs forfaitaires. Pour une stratégie de prévoyance optimale, une <a href="partner-pruefung.html">personne de confiance vérifiée</a> vaut son pesant d\'or : <a href="kontakt.html">demander un devis</a>.</div>',
  "it": '<div class="cta-mid"><strong>Prelevamento in capitale o rendita — che cosa conviene a voi?</strong> Calcolate con il <a href="bezugsrechner.html">calcolatore di prestazioni</a> (Confederazione + cantone) invece di valori forfettari. Per una strategia previdenziale ottimale, una <a href="partner-pruefung.html">persona di fiducia verificata</a> conviene: <a href="kontakt.html">richiedere un preventivo</a>.</div>'},
 "pensionskassen-einkauf-steuern-sparen": {
  "de": '<div class="cta-mid"><strong>Einkauf lohnend — aber nur mit den richtigen Zahlen?</strong> Prüfen Sie mit dem <a href="3a-rechner.html">3a-Rechner</a> und dem <a href="rechner.html">Steuerrechner</a>, wie sich ein Einkauf in Ihrer Gemeinde auswirkt. Für die optimale Vorsorge lohnt sich eine <a href="partner-pruefung.html">geprüfte Fachperson</a>: <a href="kontakt.html">Offerte anfragen</a>.</div>',
  "en": '<div class="cta-mid"><strong>Buy-in worthwhile — but only with the right numbers?</strong> Check with the <a href="3a-rechner.html">pillar 3a calculator</a> and the <a href="rechner.html">tax calculator</a> how a buy-in plays out in your municipality. For optimal pension provision, a <a href="partner-pruefung.html">verified professional</a> is worthwhile: <a href="kontakt.html">request a quote</a>.</div>',
  "fr": '<div class="cta-mid"><strong>Rachat rentable — mais seulement avec les bons chiffres ?</strong> Vérifiez avec le <a href="3a-rechner.html">calculateur 3e pilier</a> et le <a href="rechner.html">calculateur d\'impôt</a> comment un rachat se répercute dans votre commune. Pour une prévoyance optimale, une <a href="partner-pruefung.html">personne de confiance vérifiée</a> vaut son pesant d\'or : <a href="kontakt.html">demander un devis</a>.</div>',
  "it": '<div class="cta-mid"><strong>Acquisto vantaggioso — ma solo con i numeri giusti?</strong> Controllate con il <a href="3a-rechner.html">calcolatore pilastro 3a</a> e il <a href="rechner.html">calcolatore fiscale</a> come un acquisto si ripercuote nel vostro comune. Per una previdenza ottimale, una <a href="partner-pruefung.html">persona di fiducia verificata</a> conviene: <a href="kontakt.html">richiedere un preventivo</a>.</div>'},
}

def insert_after_second_section(doc, cta):
    # locate the 2nd content section heading (h2 id="s2"), then the next </section>
    idx = doc.find('<h2 id="s2"')
    if idx < 0:
        return None
    end = doc.find("</section>", idx)
    if end < 0:
        return None
    return doc[:end + len("</section>")] + "\n" + cta + doc[end + len("</section>"):]

def main():
    check = "--check" in sys.argv
    changed = 0
    for slug, by_lang in CTAS.items():
        for lang, cta in by_lang.items():
            path = os.path.join(BASE, LANGS[lang], slug + ".html")
            doc = open(path, encoding="utf-8").read()
            if 'class="cta-mid"' in doc:
                print("already has cta-mid:", lang, slug); continue
            new = insert_after_second_section(doc, cta)
            if new is None:
                print("NO s2 anchor:", lang, slug); continue
            changed += 1
            print(("would update: " if check else "updated: ") + f"{lang}/{slug}.html")
            if not check:
                open(path, "w", encoding="utf-8").write(new)
    print(f"{changed} pages {'would change' if check else 'changed'}")

if __name__ == "__main__":
    main()
