#!/usr/bin/env python3
"""Calculator amount-input regression guard (t_30a9d3c7).

The eight 3a/withdrawal calculator pages must use numeric inputs and a strict
whole-franc parser.  The historical `parseInt(value.replace(/[^0-9]/g, ''))`
turned 100000.50 into 10000050 and 1e5 into 15; both are silent miscomputations.
"""
import json
import os
import re
import subprocess
import sys
from html.parser import HTMLParser

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = [
    "3a-rechner.html", "en/3a-rechner.html", "fr/3a-rechner.html", "it/3a-rechner.html",
    "bezugsrechner.html", "en/bezugsrechner.html", "fr/bezugsrechner.html", "it/bezugsrechner.html",
]
FIELDS = {
    "3a": {"income", "fortune", "contrib"},
    "bezug": {"amount"},
}
HELPER = re.compile(r"(function parseWholeAmount\(value\)\s*\{.*?\n\})", re.S)
NODE_RUN = r"""
const fs = require('fs');
const script = fs.readFileSync(process.argv[1], 'utf8');
eval(script.replace(/^<script>|<\/script>$/g, ''));
const accepted = ['100000', '100000.00', '1e5'];
const rejected = ['100000.50', '200000.75', 'abc', '', '-1', 'Infinity'];
for (const value of accepted) {
  if (parseWholeAmount(value) !== Number(value)) throw new Error('accepted ' + value);
}
for (const value of rejected) {
  if (parseWholeAmount(value) !== null) throw new Error('accepted invalid ' + value);
}
console.log('parseWholeAmount: 3 accepted, 6 rejected');
"""


class Inputs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.inputs = {}

    def handle_starttag(self, tag, attrs):
        if tag == "input":
            a = dict(attrs)
            key = a.get("name") or a.get("id")
            if key:
                self.inputs[key] = a


def check_page(rel):
    path = os.path.join(REPO, rel)
    text = open(path, encoding="utf-8").read()
    parser = Inputs()
    parser.feed(text)
    kind = "3a" if "3a-rechner" in rel else "bezug"
    errors = []
    for name in sorted(FIELDS[kind]):
        attrs = parser.inputs.get(name)
        if attrs is None:
            errors.append(f"{rel}: missing amount input {name}")
            continue
        if attrs.get("type") != "number":
            errors.append(f"{rel}: {name} type={attrs.get('type')!r}, want number")
        if attrs.get("step") != "1":
            errors.append(f"{rel}: {name} step={attrs.get('step')!r}, want 1")
        if attrs.get("min") != "0":
            errors.append(f"{rel}: {name} min={attrs.get('min')!r}, want 0")
    if "replace(/[^0-9]" in text:
        errors.append(f"{rel}: strip-non-digits amount parsing remains")
    helper = HELPER.search(text)
    if not helper:
        errors.append(f"{rel}: missing strict whole-franc parser")
        return errors
    return errors


def main():
    failures = []
    for rel in PAGES:
        errors = check_page(rel)
        if errors:
            failures.extend(errors)
            for error in errors:
                print("FAIL", error)
        else:
            print(f"[ok] {rel}: numeric whole-franc inputs")

    # Execute the actual shipped helper, not a parallel implementation: decimals,
    # empty/non-numeric and negative values must be rejected, while integer and
    # scientific notation retain their numeric value.
    helper = HELPER.search(open(os.path.join(REPO, PAGES[0]), encoding="utf-8").read())
    if not helper:
        print("FAIL parser behavior: no helper to execute")
    else:
        tmp = os.path.join(os.getcwd(), ".calc-input-helper.js")
        try:
            with open(tmp, "w", encoding="utf-8") as fh:
                fh.write(helper.group(1))
            run = subprocess.run(
                ["node", "-e", NODE_RUN, tmp], cwd=REPO, text=True,
                capture_output=True, timeout=15,
            )
            if run.returncode:
                failures.append("parser behavior failed")
                print("FAIL", run.stderr.strip())
            else:
                print(run.stdout.strip())
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    print(f"{len(PAGES)} calculator pages checked, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
