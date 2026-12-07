#!/usr/bin/env python3
"""test_gitignore_artifacts.py — regression guard for the agent-artifact ignore rules.

Guards the t_0117ae03 + t_8965e490 class: untracked agent scaffolding in the repo
root (.hermes-patches/, .hermes-patches-qa/, journal/) slipping past .gitignore.
The original .hermes-patches/ rule did NOT match the newer sibling artifacts, and
the repo class has burned us twice (t_f9b66292 1495-line uncommitted port,
t_c5c5d088 tree staging a revert): many agents run ad-hoc `git add -A` in this
checkout, so a missing rule means a stray blanket commit deploys agent scaffolding
to the live Pages site.

Also guards the QA 2026-12-04 class (journal note 1, no filing): cron runtime
state under data/cron_state/ (content_research.json) is written into the tree
between commits — one `git add -A` sweep would commit it. Same defect shape as
the scaffolding rules above, so it rides the same guard.

Also guards the t_f0c43e8c class: an ad-hoc step left a full EN index snapshot
(`en_idx.html`, 14 KB) at the repo root — no script references it and it has no
git history, so it was a leftover manual/build artifact. Root-level `*_idx.html`
snapshots are never published (the live pages are `index.html` plus the `en/ fr/
it/` mirrors), so the root-anchored pattern `/*_idx.html` keeps the next stray
out of `git status` and out of any `git add -A` sweep.

Checks (task t_8965e490 acceptance class, extended by t_f0c43e8c):
  G1  .gitignore contains all four exact directory rules —
      .hermes-patches/, .hermes-patches-qa/, journal/, data/cron_state/
      — plus the root-anchored file pattern /*_idx.html (t_f0c43e8c)
  G2  `git check-ignore -v` resolves each probe path to a rule sourced from the
      repo .gitignore (trailing-slash paths and the pattern probe so the
      assertion also holds in CI checkouts where the files do not exist on disk)
  G3  no tracked files exist under any of the four prefixes and no tracked file
      sits at the repo root matching the pattern (the rules must stay the only
      mechanism keeping these out of the tree — a tracked file under a pattern
      would silently defeat it via `git add -f` history)
  G4  negative self-test: the synthetic .gitignore missing one sibling rule
      (the exact t_8965e490 defect, i.e. the state before 719f36c0) MUST be
      flagged by the G1 detector — proves the guard is alive

Wiring (t_8965e490): standalone stdlib-only runner with exit-code semantics,
mirroring scripts/test_calc_dom.py; invoked as a named gate step in
.github/workflows/queue-guard.yml (every PR) and .github/workflows/pages.yml
(post-merge main tip).

Usage:
  python3 scripts/test_gitignore_artifacts.py            # guards over the repo
  python3 scripts/test_gitignore_artifacts.py --root DIR  # run against DIR

Exit 0 when all guards pass, 1 otherwise.
"""
import fnmatch
import os
import subprocess
import sys

# Directory rules that must exist verbatim in .gitignore (t_0117ae03 +
# t_8965e490 + QA 2026-12-04 data/cron_state runtime state).
REQUIRED_RULES = [".hermes-patches/", ".hermes-patches-qa/", "journal/", "data/cron_state/"]

# (pattern, probe path) pairs for FILE patterns rather than directory prefixes —
# t_f0c43e8c: root-level index snapshots written by ad-hoc fetch/build steps.
REQUIRED_PATTERNS = [("/*_idx.html", "en_idx.html")]

# Directory rules + file patterns, in one list for count/message purposes.
ALL_ENTRIES = REQUIRED_RULES + [pattern for pattern, _ in REQUIRED_PATTERNS]


def missing_rules(gitignore_text):
    """Pure detector shared by G1 (real file) and G4 (negative fixture)."""
    lines = {ln.strip() for ln in gitignore_text.splitlines()}
    return [entry for entry in ALL_ENTRIES if entry not in lines]


def main():
    root = "."
    args = sys.argv[1:]
    if args[:2] == ["--root", ] or (len(args) >= 2 and args[0] == "--root"):
        root = args[1]

    failed = 0

    def report(ok, name, detail=""):
        nonlocal failed
        print(("[ok] " if ok else "FAIL ") + name + (("\n     " + detail) if (detail and not ok) else ""))
        if not ok:
            failed += 1

    # G1 — .gitignore carries all required directory rules and file patterns
    gi_path = os.path.join(root, ".gitignore")
    try:
        with open(gi_path, encoding="utf-8") as fh:
            gi_text = fh.read()
    except OSError as exc:
        report(False, f"G1 .gitignore has all {len(ALL_ENTRIES)} artifact rules", f"cannot read {gi_path}: {exc}")
        print("4 guards run, 1 failed")
        return 1
    missing = missing_rules(gi_text)
    report(not missing, f"G1 .gitignore has all {len(ALL_ENTRIES)} artifact rules",
           "missing exact rules: " + ", ".join(missing))

    # G2 — git check-ignore resolves each probe path to a repo .gitignore rule
    g2_problems = []
    probes = [(rule, rule) for rule in REQUIRED_RULES] + list(REQUIRED_PATTERNS)
    for probe_rule, probe_path in probes:
        proc = subprocess.run(
            ["git", "-C", root, "check-ignore", "-v", "--", probe_path],
            capture_output=True, text=True,
        )
        out = proc.stdout.strip()
        if proc.returncode != 0 or not out:
            g2_problems.append(f"{probe_path}: not ignored (check-ignore rc={proc.returncode})")
        else:
            # <source>:<line>:<pattern>\t<pathname> — source must be the repo .gitignore
            src = out.split(":", 1)[0]
            if os.path.basename(src) != ".gitignore":
                g2_problems.append(f"{probe_path}: matched by {src!r}, not repo .gitignore: {out}")
    report(not g2_problems, f"G2 git check-ignore matches all {len(probes)} probe paths via .gitignore",
           "\n     ".join(g2_problems))

    # G3 — nothing tracked under any prefix, nothing tracked at root matching a pattern
    proc = subprocess.run(
        ["git", "-C", root, "ls-files"],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        report(False, f"G3 no tracked files under the {len(ALL_ENTRIES)} rules", f"git ls-files rc={proc.returncode}")
    else:
        tracked = proc.stdout.splitlines()
        tracked_bad = [
            f for f in tracked
            for rule in REQUIRED_RULES
            if f == rule.rstrip("/") or f.startswith(rule)
        ]
        pattern_bad = [
            f for f in tracked
            if "/" not in f
            for pattern, _ in REQUIRED_PATTERNS
            if fnmatch.fnmatch(f, pattern.lstrip("/"))
        ]
        bad = tracked_bad + pattern_bad
        report(not bad, f"G3 no tracked files under the {len(ALL_ENTRIES)} rules",
               "tracked: " + ", ".join(bad[:10]))

    # G4 — negative self-test: the pre-719f36c0 .gitignore (missing the sibling
    # rules added by t_8965e490 and the pattern added by t_f0c43e8c) must be
    # flagged by the detector
    synthetic = "# pre-fix state (t_0117ae03 era): only the original rule present\n.hermes-patches/\n"
    caught = set(missing_rules(synthetic)) == set(ALL_ENTRIES) - {".hermes-patches/"}
    report(caught, "G4 negative fixture rejected (detector alive for the defect class)")

    total = 4
    print(f"{total} guards run, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())