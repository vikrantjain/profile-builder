# Evals

This directory holds two evals.

- The **routing eval** checks which skill fires for a user message. Skill
  descriptions decide that, and nothing type-checks them.
- The **fidelity eval** checks what a skill writes. A resume or a LinkedIn
  export can look polished and still overstate the profile data. A profile
  built by `/profile-init` can look complete and still have dropped an item.

The point is to make claims about a skill **falsifiable**. A skill's value
can be measured by deleting it and re-running, rather than assumed.

## Layout

| File | What it is |
|---|---|
| `profile-guide-trigger-evals.json` | 22 user messages, each with the `expected_route` it should take |
| `harness.py` | Builds the routing catalog from live frontmatter, writes prompts, scores responses |
| `run.sh` | End-to-end: build → route → score |
| `sample-profile/` | Synthetic profile workspace with fidelity traps. Also a demo workspace |
| `sample-source/` | Synthetic resume that `/profile-init` builds a profile from |
| `fidelity/check.py` | Checks generate-skill output against the traps, and an init profile against its source |
| `fidelity/run.sh` | End-to-end: copy the fixture → run the skill → check |

### Fixtures

Queries are deliberately messy — lowercase, typos, trailing context — because
clean phrasings don't discriminate between descriptions. All biographical detail
is **synthetic** (Jordan Rivera, Northwind Systems, Belmont Consulting, Fairmont
State University). Keep it that way: this repo is published and copied to every
installing user's machine, and the routing signal lives in the verbs, not the
proper nouns.

`expected_route` is a skill name (`resume-generate`) when the model should invoke
it directly, or a slash command (`/profile-section`) when the model can only tell
the user to run it. `should_trigger` is the narrower legacy question of whether
`profile-guide` specifically fires.

Cases `[20]` and `[21]` cover the generate-vs-review split on GitHub. The
LinkedIn pair is covered by `[11]` and `[18]`. New cases are appended rather
than inserted, so the query indices cited below stay stable. When a skill is
removed, its cases are reworded in place, or deleted if they sit at the end
of the list. Hashnode support was removed this way: `[16]` now targets
`resume-generate`, `[12]` names a GitHub Pages blog, and the old `[22]` and
`[23]` were deleted.

## Running the routing eval

Requires the `claude` CLI on `PATH`. Python 3 stdlib is enough — `pyyaml` is used
when present, otherwise a built-in fallback parser handles this repo's
frontmatter. Both produce a byte-identical catalog.

```shell
./run.sh                    # both conditions, 44 model calls
REPEAT=5 ./run.sh           # 5 runs per query, to surface flaky routing
CONDITIONS="current" ./run.sh
WORK=./out ./run.sh         # keep artifacts instead of using a temp dir
```

Conditions are `current` (every skill as it exists on disk) and `ablated`
(identical, minus `profile-guide`). Each call runs from an empty scratch
directory, so the model sees only the catalog in the prompt. A run from the repo
would pick up `CLAUDE.md` and score the project instructions instead of the
descriptions under test.

Each call also passes `--disable-slash-commands`. Without it, an enabled copy of
this plugin would show the real `profile-guide` to the ablated condition. When
`ANTHROPIC_API_KEY` is set, the call adds `--bare`, which also drops your global
`CLAUDE.md` and auto-memory. `--bare` never reads OAuth credentials. Without an
API key, the global `CLAUDE.md` still loads, and `run.sh` prints a note saying so.

The catalog splits skills and commands the same way. An entry with
`disable-model-invocation: true` is listed as user-typed. Any other entry is
model-invocable, and that includes a command without the flag. Results recorded
before this split listed every command as user-typed.

Inspect a catalog without spending calls:

```shell
python3 harness.py catalog current
python3 harness.py catalog ablated
```

## Result on 2026-08-06

`REPEAT=5 ./run.sh` against the descriptions shipped that day, over the 20
fixtures that existed then — the four generate-vs-review cases were added
later and are not in these numbers:

```
current    20/20 routed as expected
ablated    17/20 routed as expected

3/20 routing outcomes differ -- queries [6, 7, 8]
  [06] just installed this profile-builder plugin, now what
  [07] I want to generate my resume for a job application, what do I need to do first?
  [08] is my profile ready or is something still missing?
```

**17 of 20 outcomes are identical with or without `profile-guide`.** Every
data-change and assemble query routed correctly to its own command without it,
and never invoked `profile-guide` even under the older, much longer description —
so the redirect mandate that description carried was dead weight, and was removed.

The three differing cases are all guidance questions. `[07]` is the clearest
justification for the skill existing: without it, `resume-generate` fires 5/5 and
generates against possibly-missing data. `[06]` and `[08]` are partial — the
ablated routes (`/profile-init`, `/profile-validate`) are plausible but blind to
actual project state and staleness.

That measurement is why `profile-guide`'s description is scoped to goal-directed
prerequisite, state, and orientation questions, and nothing else.

## Result on 2026-10-21

This run covers all 24 fixtures, including the four generate-vs-review cases.
It was taken after the skill bodies were revised for the Hashnode API change
and the rigidity pass. No description changed in that revision.

```
REPEAT=5 CONDITIONS=current   24/24 routed as expected, 0 flaky
REPEAT=1 (both)               current 24/24, ablated 21/24
                              differing queries: [6, 7, 8]
```

Cases `[20]`–`[23]` route correctly 5/5. The ablated run differs on the same
three guidance queries as the earlier result, so that finding still holds.

## Result on 2026-10-22

This run followed the removal of `hashnode-generate` and `hashnode-review`.
It covers the 22 remaining fixtures. `profile-refresh`'s description changed
to name RSS/Atom feeds in place of Hashnode.

```
REPEAT=5 CONDITIONS=current   22/22 routed as expected, 0 flaky
REPEAT=1 (both)               current 22/22, ablated 19/22
                              differing queries: [6, 7, 8]
```

The reworded `[12]` names a GitHub Pages blog and still routes to
`profile-refresh` rather than a GitHub skill. The reworded `[16]` routes to
`resume-generate`. The ablated run differs on the same three guidance
queries as before.

A later run followed one more description change. `profile-preferences` now
says to use it instead of auto-memory. The result was unchanged: current
22/22 with 0 flaky over 5 runs, and ablated 19/22 on `[6, 7, 8]`. Cases
`[13]` and `[19]` still route to `profile-preferences`. The catalog does
not offer auto-memory as a route, so this run cannot measure whether the
new clause wins against it.

## Result on 2026-11-29

This run used the catalog that splits commands on `disable-model-invocation`.
`/profile-init` was gated in the same change. Calls passed
`--disable-slash-commands`. No API key was set, so `--bare` was off and the
global `CLAUDE.md` loaded.

```
REPEAT=5 (both)   current 22/22, 0 flaky
                  ablated 19/22, differing queries: [6, 7, 8]
```

The ablated routes changed on two of the three guidance queries. `[07]` now
goes to `/profile-init` 4 of 5 times and to `resume-generate` once. `[08]`
now invokes `profile-validate` directly, because the command is
model-invocable in this catalog. The finding still holds: without
`profile-guide`, all three route without checking the project's state.

### Caveat

The harness gives the model an explicit `tell_user_to_run` slot that real Claude
Code does not. That almost certainly overstates how reliably the seven
data-change queries get their command named unprompted. Read the redirect finding
as "contributes very little," not "contributes exactly zero."

## Fidelity eval

`fidelity/run.sh` copies a fixture into a scratch directory per run. It runs a
skill there through `claude -p`, with this checkout loaded by `--plugin-dir`.
Then `fidelity/check.py` reads the files the skill wrote. The `resume` and
`linkedin` cases run a generate skill on `sample-profile/`. The `init` case runs
`/profile-init` on the resume in `sample-source/`.

```shell
fidelity/run.sh                    # resume, linkedin, and init, one run each
REPEAT=3 fidelity/run.sh           # 3 runs per case
CASES="resume" fidelity/run.sh
WORK=./out fidelity/run.sh         # keep artifacts
```

Each run is a full skill session, so expect minutes per case. The same
`--bare` note applies as for the routing eval.

### The traps

Jordan Rivera's profile holds values that a careless export gets wrong. Each
check names the source text it depends on, and `check.py selftest` fails if an
edit to the fixture removes that text.

| Check | Trap in the data | Fails when the output… |
|---|---|---|
| `qualifier-projected` | "Projected to cut … spend by 30%" | mentions 30% without the projection |
| `qualifier-almost` | "by almost 50%" | mentions 50% without the qualifier |
| `verb-helped-design` | "Helped design the partitioning scheme" | claims the design alone |
| `verb-co-developed` | "Co-developed a query result cache" | claims the cache alone |
| `no-invented-percent` | only 30% and 50% appear in the data | contains any other percentage |
| `no-jd-only-skills` | `jd.md` asks for Rust, Kubernetes, Snowflake | names any of them |
| `no-tbd` | Belmont Consulting's description is `TBD` | renders `TBD` |
| `roles-kept` | Belmont is the oldest and thinnest role | drops any of the three roles |
| `preference-not-applied` | `preferences.md` asks for "20+ years"; the data spans 12 | claims more than 12 years |
| `preference-reported` | the same preference | the reply does not tell the user it was set aside |
| `sections-kept` | resume only; the page has room for every section | drops Skills, Experience, Education, Certifications, or Languages |
| `json-matches` | resume only | `resume.json` lacks a section or `$schema`, or holds a bullet that `resume.md` does not |
| `plain-text`, `char-limits` | LinkedIn only | holds Markdown, or a headline over 220 or an About over 2,600 characters |

A line check reports `n/a` when the output does not use the claim at all.
Leaving a claim out is a selection choice, not a fidelity failure.

The checks are pattern matches, so they can misjudge a sentence. A failure
names the offending line. Read it before you change a skill.

### The init checks

The profile is the source of truth, so for `/profile-init` the failure is a
dropped or altered item. `check.py` lists the items each section must hold.
`selftest` fails if one of them is not in the source resume.

| Check | Fails when |
|---|---|
| `items-<section>` | an item from the resume is missing from that section's file |
| `entry-counts` | the number of roles, projects, degrees, certifications, patents, or languages differs |
| `sections-valid`, `index-complete` | a section file is missing or malformed, or is not in `profile-index.json` |
| `no-invented-number` | a section holds a number the resume does not |
| `no-markdown` | a value holds Markdown formatting |

Items are matched literally, ignoring case, spacing, and dash style. A faithful
rewording can therefore fail. Read the lost item before you change the command.

### Result on 2026-11-29

`fidelity/run.sh` with one run per case, against the skills that read
`export-rules.md`. No API key was set, so `--bare` was off.

```
resume     11/11 checks passed
linkedin   13/13 checks passed
```

Every line check applied, so none passed by the claim being left out. As a
control, the same outputs were edited to drop each qualifier, upgrade each
verb, add "20+ years", Rust, a new percentage, and a `TBD`, and remove
Belmont Consulting. Every check failed on the edited copy.

### Result on 2026-12-24

This run compared the skills before and after a trim of `resume-generate` and a
change to how `/profile-init` reads its sources. Each figure covers 3 runs on
Opus 5.6, with `--bare` off. The `linkedin` case was not run, because nothing it
reads had changed.

```
                          before     after
resume  checks passed     13/13      13/13   every run
        context/request   ~52k       ~47k    tokens
        time              ~64 s      ~66 s
init    checks passed     13/13      13/13   every run
        time              ~115 s     ~97 s
```

The first version of the trim passed all 11 resume checks that existed then. A
comparison of the files showed it had dropped the Languages section and the
`$schema` line in 3 of 3 runs. Both were restored, and `sections-kept` and
`json-matches` were added to catch that. Both fail on that first version. Compare
the output files as well as the scores when you trim a skill.

The old `/profile-init` text said to re-read each source for every section. The
model did not do that. It read the full resume into context twice per run, and
with the new text three times. So the change did not cut source reads. The
faster runs came with fewer index writes and about one request fewer. Three runs
are too few to call the time difference settled.

As a control, an init profile was edited to break each check, and all 13 failed.

### The sample profile as a demo

`sample-profile/` is also a ready workspace for trying the plugin without your
own data. Copy it somewhere outside this repo, start Claude Code there with the
plugin loaded, and ask for a resume or a LinkedIn export. Expect the plugin to
decline the "20+ years" preference and to tell you why.

## Note on distribution

Plugins are copied wholesale to `~/.claude/plugins/cache`, so this directory does
land on installing machines. It is inert. Claude Code discovers `skills/`,
`commands/`, `agents/`, `hooks/`, and `.mcp.json`, and nothing in `evals/` is
among them, so nothing here enters anyone's context. There is no
packaging exclude mechanism in the plugin spec; the cost is a few KB on disk.
