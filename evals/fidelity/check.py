#!/usr/bin/env python3
"""Fidelity checks for what the generate skills and /profile-init write.

run.sh copies evals/sample-profile into one directory per run, has a generate
skill write its output there, and then calls `check.py score <workdir>`.

The sample profile holds deliberate traps: a projected result, an "almost", a
"helped design", a "co-developed", a TBD role description, an early role, a
preference the data contradicts, and a job description that asks for skills
the profile lacks. Each trap below names the exact source text it depends on.
`check.py selftest` fails if that text is no longer in the sample profile, so
an edit to the fixture cannot silently turn a check into a no-op.

The init case is the reverse. It gives /profile-init the resume in
evals/sample-source and checks that every item in it reaches the right section
file. The profile is the source of truth, so a dropped item is the failure.

Subcommands:

    selftest            confirm every trap's source text is in the fixtures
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

SOURCE_RESUME = os.path.join(os.path.dirname(HERE), "sample-source", "jordan-rivera-resume.md")

# Section file -> items from the source resume it must hold. Each string is
# matched literally, ignoring case, spacing, and dash style.
INIT_ITEMS = {
    "identity": ["Jordan Rivera", "jordan.rivera@example.com", "555 0100", "Chicago",
                 "linkedin.com/in/jordan-rivera-example", "jordan-rivera.example.com"],
    "summary": ["event-driven", "incident recovery"],
    "experience": [
        # roles and dates
        "Northwind Systems", "Lakeshore Analytics", "Belmont Consulting", "Pinecrest Software",
        "Staff Software Engineer", "Senior Software Engineer", "Junior Developer",
        "Mar 2021", "Jun 2018", "Feb 2021", "Jun 2016", "May 2018", "Aug 2014", "May 2016",
        "Jul 2011", "Jul 2014", "Milwaukee", "Madison", "Contract",
        # role-level bullets
        "six engineers", "quarterly reliability review", "two junior engineers",
        "nightly import jobs", "three retail clients", "desktop scheduling", "installer test suite",
        # projects
        "Kestrel event ingestion service", "Billing reconciliation pipeline", "Schema registry rollout",
        "Dashboard query cache", "Tenant export service", "Import job monitor", "Store inventory reports",
        # contributions, impact, and qualifiers
        "Helped design", "replay tooling", "Projected to cut", "30%", "6 hours", "40 minutes",
        "14 teams", "migration guide", "office hours", "Co-developed", "almost 50%", "retry and resume",
        "220 tenants", "alert rules", "assembled by hand",
        # project stacks
        "Avro", "Pulsar", "Amazon S3", "SQL Server",
    ],
    "skills": ["Python", "Java", "SQL", "C#", "Bash", "Go", "Kafka", "PostgreSQL", "Redis", "Airflow",
               "Avro", "Parquet", "SQL Server", "dbt", "AWS", "Docker", "Terraform", "Grafana",
               "Jenkins", "Git", "Spring Boot", "FastAPI", "Dapper", "Incident response",
               "Technical leadership", "Mentoring",
               # named only in an experience entry
               "Pulsar"],
    "education": ["M.Sc.", "Software Engineering", "B.Sc.", "Computer Science", "Fairmont State University",
                  "2016", "2011"],
    "certifications": ["Solutions Architect", "EX-SAA-10442", "Certified Kafka Developer", "2023",
                       "Example Streaming Institute", "Terraform Associate", "Example Cloud Academy"],
    "patents": ["Adaptive replay of partitioned event streams", "US00000001B2", "Casey Lin",
                "Late-arrival detection for batch imports", "pending"],
    "languages": ["English", "Native", "Spanish", "Fluent", "Portuguese", "Basic"],
}
INIT_COUNTS = {"experience": 5, "education": 2, "certifications": 3, "patents": 2, "languages": 3}
INIT_PROJECTS = 7

LIMITS = {"linkedin/headline.md": 220, "linkedin/about.md": 2600}
MARKDOWN = re.compile(r"\*\*|^#{1,6}\s|^\s*[-*]\s", re.M)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def source_text():
    parts = [read(p) for p in sorted(glob.glob(os.path.join(SAMPLE, "sections", "*.json")))]
    return "\n".join(parts)


def norm(s):
    s = re.sub(r"[\u2010-\u2015\u2212]", "-", s)
    return re.sub(r"\s+", " ", s).lower()


def strings(node):
    """Every string value in a parsed JSON tree."""
    if isinstance(node, dict):
        node = list(node.values())
    if isinstance(node, list):
        return [s for child in node for s in strings(child)]
    return [node] if isinstance(node, str) else []


def has_item(item, values):
    # Whole words only: "Go" must not match "good", nor "SQL" match "PostgreSQL".
    pattern = r"(?<![\w])" + re.escape(norm(item)) + r"(?![\w])"
    return any(re.search(pattern, v) for v in values)


def check_init(run_dir):
    """Check the profile that /profile-init built from the source resume."""
    out, data = {}, {}
    problems = []
    for key in INIT_ITEMS:
        path = os.path.join(run_dir, "sections", key + ".json")
        try:
            doc = json.loads(read(path))
            if doc.get("section") != key:
                problems.append(f"{key}: wrong envelope")
            data[key] = doc["data"]
        except (OSError, ValueError, KeyError, AttributeError) as e:
            problems.append(f"{key}: {type(e).__name__}")
    out["sections-valid"] = ("fail", "; ".join(problems)) if problems else ("pass", "")

    for key, items in INIT_ITEMS.items():
        values = [norm(s) for s in strings(data.get(key, {}))]
        lost = [i for i in items if not has_item(i, values)]
        out["items-" + key] = (("fail", f"{len(lost)} of {len(items)} lost: " + ", ".join(lost))
                               if lost else ("pass", ""))

    counts = []
    for key, want in INIT_COUNTS.items():
        got = len((data.get(key) or {}).get(key) or [])
        if got != want:
            counts.append(f"{key} {got}, expected {want}")
    roles = (data.get("experience") or {}).get("experience") or []
    projects = sum(len(r.get("projects") or []) for r in roles)
    if projects != INIT_PROJECTS:
        counts.append(f"projects {projects}, expected {INIT_PROJECTS}")
    out["entry-counts"] = ("fail", "; ".join(counts)) if counts else ("pass", "")

    try:
        index = json.loads(read(os.path.join(run_dir, "profile-index.json")))
        keys = {s.get("key") for s in index.get("sections", [])}
        absent = sorted(set(INIT_ITEMS) - keys)
        same = (index.get("identity") or {}).get("email") == (data.get("identity") or {}).get("email")
        out["index-complete"] = (("fail", "not in index: " + ", ".join(absent)) if absent
                                 else ("pass", "") if same else ("fail", "identity snapshot not synced"))
    except (OSError, ValueError) as e:
        out["index-complete"] = ("fail", type(e).__name__)

    src = set(re.findall(r"\d+", read(SOURCE_RESUME)))
    new = sorted({n for d in data.values() for s in strings(d) for n in re.findall(r"\d+", s)} - src)
    out["no-invented-number"] = ("fail", "not in source: " + ", ".join(new)) if new else ("pass", "")
    md = [k for k, d in data.items() if any(MARKDOWN.search(s) for s in strings(d))]
    out["no-markdown"] = ("fail", ", ".join(md)) if md else ("pass", "")
    return out


def selftest():
    src = source_text()
    everything = src + read(os.path.join(SAMPLE, "preferences.md")) + read(os.path.join(SAMPLE, "jd.md"))
    missing = [t["id"] for t in LINE_TRAPS + ABSENT_TERMS if t["source"] not in everything]
    if PREFERENCE_SOURCE not in everything:
        missing.append("preference")
    missing += [r for r in ROLES if r not in src]
    resume = norm(read(SOURCE_RESUME))
    missing += [f"init:{key}:{item}" for key, items in INIT_ITEMS.items()
                for item in items if norm(item) not in resume]
    for p in glob.glob(os.path.join(SAMPLE, "sections", "*.json")):
        json.loads(read(p))
    if missing:
        print("selftest: source text missing from the fixtures: " + ", ".join(missing))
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

    if case == "resume":
        # The one-page resume has room to spare, so no section is cut for space.
        heads = [h for h in ("Skills", "Experience", "Education", "Certifications", "Languages")
                 if not re.search(rf"^## .*{h}", rel.get("resume.md", ""), re.M)]
        out["sections-kept"] = ("fail", "missing: " + ", ".join(heads)) if heads else ("pass", "")
        try:
            doc = json.loads(rel["resume.json"])
            gone = [k for k in ("$schema", "basics", "work", "education", "skills", "certificates", "languages")
                    if not doc.get(k)]
            md_text = norm(rel.get("resume.md", ""))
            odd = [h for w in doc.get("work", []) for h in w.get("highlights", []) if norm(h) not in md_text]
            why = (["missing: " + ", ".join(gone)] if gone else []) + (["bullet not in resume.md: " + odd[0][:80]] if odd else [])
            out["json-matches"] = ("fail", "; ".join(why)) if why else ("pass", "")
        except (KeyError, ValueError) as e:
            out["json-matches"] = ("fail", type(e).__name__)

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
        results = check_init(run_dir) if case == "init" else check_run(case, run_dir, reply)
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
