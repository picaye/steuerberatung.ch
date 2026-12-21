#!/usr/bin/env python3
"""Backfill 'related' blocks into EN/FR/IT mirrors (DE already has them).

The Oct-2 backfill (backfill_related.py) was DE-only, leaving 57 mirror
pages (19 slugs x en/fr/it) without a related-section. This inserts the
same block, localized via article_template.render_related(lang, ...),
just before </main>. Idempotent: an existing RELATED block is replaced
in place. --check reports without writing.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import article_template as at  # noqa: E402

RELATED_RE = re.compile(
    re.escape(at.RELATED_START) + r".*?" + re.escape(at.RELATED_END), re.S)

MISSING = [
    "13-ahv-rente-dezember-2026", "ahv-beitragsluecken-pruefen-nachzahlen",
    "ahv-mindestbeitrag-selbststaendige", "eigenmietwert-abschaffung-2029",
    "erbschaftssteuer-schenkungssteuer-schweiz",
    "grenzgaenger-de-fr-it-steuern", "hypothek-steuerabzug-schweiz",
    "individualbesteuerung-erklaert", "krankenkassenpramien-steuerabzug",
    "kryptowaehrungen-steuern-schweiz",
    "pensionskassen-einkauf-steuern-sparen",
    "phishing-steuerbescheid-agov-betrug", "praemienverbilligung-2027-anmelden",
    "saeule-3a-bezug-staffeln", "saeule-3a-nachzahlen",
    "steuer-checkliste-2026", "steuern-sparen-tipps",
    "verrechnungssteuer-rueckerstattungsfrist-ablauf",
    "verrechnungssteuer-schweiz-35-prozent",
]

def main():
    check = "--check" in sys.argv
    m = at.load_related_map()
    problems = []
    for s in MISSING:
        key = s + ".html"
        rel = m.get(key)
        if rel is None:
            problems.append(f"{key}: missing from related_map.json"); continue
        if len(rel) != 3:
            problems.append(f"{key}: {len(rel)} related links (want 3)")
        if key in rel:
            problems.append(f"{key}: self-link")
        for lang in ("en", "fr", "it"):
            for r in rel:
                if not os.path.exists(os.path.join(at.BASE, lang, r)):
                    problems.append(f"{lang}/{key}: related target missing: {r}")
    if problems:
        print("MAP PROBLEMS:")
        for p in problems: print(" -", p)
        sys.exit(1)

    changed = 0
    for s in MISSING:
        for lang in ("en", "fr", "it"):
            path = os.path.join(at.BASE, lang, s + ".html")
            doc = open(path, encoding="utf-8").read()
            block = at.render_related(lang, m[s + ".html"])
            if RELATED_RE.search(doc):
                new = RELATED_RE.sub(lambda _: block, doc, count=1)
            elif "</main>" in doc:
                new = doc.replace("</main>", block + "\n</main>", 1)
            else:
                print(f"{lang}/{s}: no </main> — skipped"); continue
            if new != doc:
                changed += 1
                print(("would update: " if check else "updated: ") + f"{lang}/{s}.html")
                if not check:
                    open(path, "w", encoding="utf-8").write(new)
    print(f"{changed} pages {'would change' if check else 'changed'}")

if __name__ == "__main__":
    main()
