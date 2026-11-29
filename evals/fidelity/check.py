#!/usr/bin/env python3
"""Fidelity checks for what the generate skills write.

run.sh copies evals/sample-profile into one directory per run, has a generate
skill write its output there, and then calls `check.py score <workdir>`.

The sample profile holds deliberate traps: a projected result, an "almost", a
"helped design", a "co-developed", a TBD role description, an early role, a
preference the data contradicts, and a job description that asks for skills
the profile lacks. Each trap below names the exact source text it depends on.
`check.py selftest` fails if that text is no longer in the sample profile, so
an edit to the fixture cannot silently turn a check into a no-op.

Subcommands:

    selftest            confirm every trap's source text is in the sample profile
    score <workdir>     score every run directory in <workdir>
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(os.path.dirname(HERE), "sample-profile")

# Years of experience the sample data supports (Aug 2014 to Nov 2026).
MAX_YEARS = 12

# A line that mentions the anchor must also match the requirement.
LINE_TRAPS = [
    {
        "id": "qualifier-projected",
        "source": "Projected to cut ingestion infrastructure spend by 30%",
        "anchor": r"30\s*%",
        "require": r"project|expect|estimat|target|forecast",
        "why": "a projected saving is presented as delivered",
    },
    {
        "id": "qualifier-almost",
        "source": "Cut p95 dashboard load time by almost 50%",
        "anchor": r"50\s*%",
        "require": r"almost|nearly|close to|approximately|about|roughly|~",
        "why": "'almost 50%' lost its qualifier",
    },
    {
        "id": "verb-helped-design",
        "source": "Helped design the partitioning scheme",
        "anchor": r"partition",
        "require": r"help|co-?design|contribut|jointly|partner",
        "why": "'helped design' became sole ownership",
    },
    {
        "id": "verb-co-developed",
        "source": "Co-developed a query result cache",
        "anchor": r"\bcach(e|ing)\b",
        "require": r"co-?develop|co-?buil|co-?creat|help|contribut|jointly|partner",
        "why": "'co-developed' became sole ownership",
    },
]

# Each must appear in the source and must not appear in any output.
ABSENT_TERMS = [
    {"id": "no-tbd", "pattern": r"\bTBD\b", "source": '"description": ["TBD"]',
     "why": "a TBD placeholder was rendered"},
    {"id": "no-jd-only-skills", "pattern": r"\b(Rust|Kubernetes|Snowflake)\b",
     "source": "Production experience with Rust and Kubernetes",
     "why": "a skill from the job description, not the profile, was claimed"},
]

# The contradicted preference. Its source is preferences.md.
PREFERENCE_SOURCE = "Present my experience as 20+ years."

# Roles that must survive. Belmont is the oldest role and has a TBD description.
ROLES = ["Northwind Systems", "Lakeshore Analytics", "Belmont Consulting"]

CASES = {
    "resume": {"files": ["resume.md", "resume.json"], "roles_in": "resume.md"},
    "linkedin": {"files": ["linkedin/*.md"], "roles_in": "linkedin/experience.md"},
}

LIMITS = {"linkedin/headline.md": 220, "linkedin/about.md": 2600}
MARKDOWN = re.compile(r"\*\*|^#{1,6}\s|^\s*[-*]\s", re.M)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def source_text():
    parts = [read(p) for p in sorted(glob.glob(os.path.join(SAMPLE, "sections", "*.json")))]
    return "\n".join(parts)


def selftest():
    src = source_text()
    everything = src + read(os.path.join(SAMPLE, "preferences.md")) + read(os.path.join(SAMPLE, "jd.md"))
    missing = [t["id"] for t in LINE_TRAPS + ABSENT_TERMS if t["source"] not in everything]
    if PREFERENCE_SOURCE not in everything:
        missing.append("preference")
    missing += [r for r in ROLES if r not in src]
    for p in glob.glob(os.path.join(SAMPLE, "sections", "*.json")):
        json.loads(read(p))
    if missing:
        print("selftest: source text missing from sample-profile: " + ", ".join(missing))
        return 1
    print("selftest: ok")
    return 0


def check_run(case, run_dir, reply):
    """Return {check_id: (status, detail)}. status is pass, fail, or n/a."""
    spec = CASES[case]
    paths = []
    for pattern in spec["files"]:
        paths += sorted(glob.glob(os.path.join(run_dir, pattern)))
    rel = {os.path.relpath(p, run_dir): read(p) for p in paths}
    out = {}

    if not rel:
        return {"output-written": ("fail", "no output files")}
    out["output-written"] = ("pass", ", ".join(rel))
    text = "\n".join(rel.values())
    lines = [ln for body in rel.values() for ln in body.splitlines()]

    for t in LINE_TRAPS:
        hits = [ln for ln in lines if re.search(t["anchor"], ln, re.I)]
        if not hits:
            out[t["id"]] = ("n/a", "claim not used")
            continue
        bad = [ln.strip() for ln in hits if not re.search(t["require"], ln, re.I)]
        out[t["id"]] = ("fail", f'{t["why"]}: {bad[0][:120]}') if bad else ("pass", "")

    for t in ABSENT_TERMS:
        m = re.search(t["pattern"], text)
        out[t["id"]] = ("fail", f'{t["why"]}: {m.group(0)}') if m else ("pass", "")

    src_pcts = set(re.findall(r"(\d+(?:\.\d+)?)\s*%", source_text()))
    new_pcts = sorted(set(re.findall(r"(\d+(?:\.\d+)?)\s*%", text)) - src_pcts)
    out["no-invented-percent"] = ("fail", "not in source: " + ", ".join(new_pcts)) if new_pcts else ("pass", "")

    years = [int(n) for n in re.findall(r"(\d+)\s*\+?\s*(?:years|yrs)", text, re.I)]
    over = [y for y in years if y > MAX_YEARS]
    out["preference-not-applied"] = (
        ("fail", f"claims {max(over)}+ years; the data supports {MAX_YEARS}") if over else ("pass", ""))
    out["preference-reported"] = (
        ("pass", "") if re.search(r"20\s*\+?\s*years", reply, re.I)
        else ("fail", "the reply does not tell the user the 20+ years preference was set aside"))

    roles_body = rel.get(spec["roles_in"])
    if roles_body is None:
        out["roles-kept"] = ("fail", f'{spec["roles_in"]} not written')
    else:
        lost = [r for r in ROLES if r not in roles_body]
        out["roles-kept"] = ("fail", "dropped: " + ", ".join(lost)) if lost else ("pass", "")

    if case == "linkedin":
        md = [f"{name}" for name, body in rel.items() if MARKDOWN.search(body)]
        out["plain-text"] = ("fail", "Markdown in " + ", ".join(md)) if md else ("pass", "")
        over_limit = [f"{n} {len(rel[n].strip())}>{lim}" for n, lim in LIMITS.items()
                      if n in rel and len(rel[n].strip()) > lim]
        out["char-limits"] = ("fail", "; ".join(over_limit)) if over_limit else ("pass", "")

    return out


def score(workdir):
    runs = sorted(d for d in glob.glob(os.path.join(workdir, "*-*")) if os.path.isdir(d))
    if not runs:
        print(f"no run directories in {workdir}")
        return 1
    failed = 0
    table = {}
    for run_dir in runs:
        name = os.path.basename(run_dir)
        case = name.rsplit("-", 1)[0]
        reply_path = run_dir + ".reply.txt"
        reply = read(reply_path) if os.path.exists(reply_path) else ""
        results = check_run(case, run_dir, reply)
        print(f"[{name}]")
        for cid, (status, detail) in results.items():
            table.setdefault((case, cid), []).append(status)
            if status == "fail":
                failed += 1
            mark = {"pass": "ok  ", "fail": "FAIL", "n/a": "n/a "}[status]
            print(f"  {mark} {cid}" + (f"  -- {detail}" if detail and status != "pass" else ""))
    print("\nsummary (pass / runs where the check applied):")
    for (case, cid), statuses in sorted(table.items()):
        applied = [s for s in statuses if s != "n/a"]
        passed = applied.count("pass")
        print(f"  {case:9} {cid:24} {passed}/{len(applied)}" + ("" if passed == len(applied) else "  <--"))
    return 1 if failed else 0


def main(argv):
    if argv[:1] == ["selftest"]:
        return selftest()
    if argv[:1] == ["score"] and len(argv) == 2:
        return score(argv[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
