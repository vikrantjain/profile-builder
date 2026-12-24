---
name: resume-generate
description: >-
  This skill generates an honest, well-organized resume from the user's profile
  data, drawing on all available sections. Use when the user asks to "generate
  a resume", "create a resume", "build a resume for this job", "make a resume
  from my profile", "make an ATS-optimized resume", "generate resume JSON",
  "create a CV", "write my curriculum vitae", "prepare a job application",
  "update my resume", "shorten my resume", "resume for [company]", or wants a
  polished resume document produced from their profile data. Also trigger when
  the user provides a job description or job link and asks to apply, prepare
  application materials, or just says "resume for this". Trigger for any resume
  editing, refinement, or regeneration request — not just first-time generation.
---

# Resume Generate

Generate an honest, well-organized resume from the user's profile data. The
primary output is `resume.md`, a PDF-ready Markdown document. The skill also
writes `resume.json` in the [JSON Resume](https://jsonresume.org/schema) open
standard, for import into Reactive Resume or compatible tools. For LinkedIn
content, use the `linkedin-generate` skill instead.

## Core Philosophy

The profile sections are the source of truth: a comprehensive record of the
candidate's career. The resume is a condensed, well-ordered view of that
record, drawing on **all** relevant sections rather than only experience and
skills.

**A resume is not a cover letter.** A cover letter argues fit in a job
description's (JD's) own language. A resume is a factual record the reader can
trust, and one that reads as written for a single JD loses that trust.

A JD, when provided, is used for two things only:
- **Selection** — which true achievements, projects, and skills to surface
- **Ordering** — which to lead with so the most relevant evidence is easy to find

A JD is **not** used to:
- Reframe contributions in JD-specific language
- Inflate the role of a tool, technology, or domain beyond its real share
  of the candidate's work
- Reshape the candidate's identity or narrative around the role
- Insert keywords that don't reflect genuine experience

**The honesty test.** If the candidate sent the same resume for a different but
plausible role, it should still read as a faithful representation of them. If a
tailoring choice would fail that test, do not make it. When in doubt, prefer
the version that reads as the candidate's own resume. If their real story does
not align with the JD, a thinner match is the right answer.

These rules hold for every step below, including the ATS (applicant tracking
system) pass.

## Workflow

### 1. Gather Inputs

Determine what the user needs:

- **Target role input** — The user may provide any of these (from most to
  least specific):
  - A full **job description** (pasted, URL, or file reference). If the user
    provides a URL, use WebFetch to retrieve the job description content.
  - A **role description** (e.g., "architect role at a big tech like Oracle",
    "senior backend engineer at a startup"). A recruiter message or a short
    brief counts as one too.
  - Nothing — general-purpose resume anchored to their current trajectory

  If the user hasn't provided either, ask if they have a target in mind. A
  targeted resume is dramatically more effective than a generic one.
- **Target length**: default is 1-2 pages unless specified.
- **Sections to include/exclude**: by default, include all relevant sections.
- **ATS priority**: if the user mentions ATS, applicant tracking, or keyword
  optimization, be strict on formatting and run a thorough keyword gap
  analysis.

### 2. Read Profile Data

If `resume.md` already exists, always regenerate from profile sections.
Selection should start from the full data pool, not from a previously narrowed
resume. The existing file will be overwritten.

Read `profile-index.json` to discover available sections and their file paths.
Then **read every section file it lists**. Decide what to include based on
space and relevance, but only after having seen everything. Access fields
directly from each file's `data` object.

The four required sections are identity, summary, experience, and skills.
If any of them is missing, inform the user and suggest running `/profile-init`
or `/profile-section` to generate it.

In the same turn, read this skill's three reference files, listed at the end.
Every resume needs all three.

### 3. Apply Presentation Preferences

Follow the "Presentation Preferences" rules for generating in
`export-rules.md`. This skill's platform section is `## Resume`.

When a preference conflicts with job-description tailoring (steps 4–5), the
preference wins. It reflects the user's deliberate intent.

### 4. Analyze the Target Role

This is the strategic foundation. Do it before writing a single bullet.

**With a job description:**

1. **Decompose the JD** — Extract:
   - Required hard skills and tools (exact terms)
   - Desired experience level and domain
   - Key responsibilities (what the role does day-to-day)
   - Success signals (what "great" looks like in this role)
   - Cultural/soft skill signals (leadership, collaboration, autonomy)

2. **Map profile to requirements honestly** — For each requirement, identify
   the strongest **genuine** matching evidence from the profile. Some
   requirements will have strong matches, some weak, some none. A requirement
   with no honest match stays unmatched, and the gap stays visible.

3. **Decide selection and ordering** — Use the mapping to choose which real
   experiences to surface, and in what order.

**With a role description:** infer the likely requirements from the role title,
company type, and seniority: technical depth vs breadth, scale of systems,
leadership scope, domain expertise. A "startup architect" values breadth and
speed; an "Oracle architect" values enterprise scale and standards. Then map,
select, and order as above. Do not present an inferred requirement as one the
user stated.

**With no target:** anchor a general-purpose resume to the user's most
recent/senior role. Use the profile's `title` and `summary` to infer the target
identity. Prioritize:
- Recent roles with the most quantifiable impact
- Skills that define their professional identity
- Achievements that demonstrate progression and scope

### 5. Craft the Resume Content

Three principles govern every decision:

**Proportional emphasis.** A tool or skill that appears in a small fraction
of the candidate's foregrounded projects (roughly under a third) belongs in
the skills list and in the bullets where it actually applied. It does not
belong in the summary's identity statement or as the lead of the first skill
group, even if the JD names it.

**Use the candidate's own words.** Bullets, summary lines, and skill names
should sound like the candidate. Light editing for clarity, brevity, or
active voice is fine. Do not substitute JD vocabulary unless the two terms
genuinely mean the same thing in the candidate's domain. "K8s" and
"Kubernetes" are interchangeable; "handled increased load" and "architected
for scalability" are not.

**Fidelity.** Follow the "TBD Values" and "Content Fidelity" rules in
`export-rules.md`. When naming a tool in the summary or a bullet, prefer the
project's `skills` field (what the person personally applied) over its
`tech_stack` (what the whole team used). Fall back to `tech_stack` only if
`skills` is absent.

#### Professional Summary

Construct a 2-3 sentence summary from `summary.json`, `experience.json` (recent
role highlights), and `skills.json`. It should:
- Open with the candidate's real identity: their actual title, years, and
  domain. A backend engineer applying to a platform role is still a backend
  engineer whose work is relevant to platform problems, not a "platform
  engineer."
- Highlight 2-3 genuine differentiators. When a JD is provided, prefer
  differentiators that are JD-relevant *and* truly central to the candidate.
- Close with a real scope/impact signal (team size, system scale, business
  outcome) drawn from the profile.

#### Experience Bullets

The profile nests `contributions` and `impact` under `experience[].projects[]`.
Transforming this nested structure into flat, high-impact resume bullets is the
most important part of resume generation.

For each role to include:

1. **Collect raw material** — Gather all `contributions` and `impact` items
   from the role's `projects[]`, plus any top-level `description` bullets.
   This is the candidate pool, not the final list.

2. **Score for relevance** — Rate each bullet against the target from step 4.
   Bullets that directly address the target score highest. Bullets with
   quantifiable impact score next. Generic responsibility statements score
   lowest.

3. **Combine contribution + impact** — Where a contribution and its
   corresponding impact naturally pair, fuse them into a single bullet
   (e.g., "Architected event-driven pipeline processing 2M events/day,
   reducing end-to-end latency by 40%"). A combined bullet is stronger than
   two separate ones. When the source has a quantifiable impact, lead with it.

4. **Select and order** — Recent or directly relevant roles get 3-5 of their
   strongest bullets, leading with the most impressive. Older or less
   relevant roles get 1-2. For a 1-2 page resume, total experience bullets
   across all roles should be roughly 12-20.

5. **Keep employment continuity; trim the bullets, not the role** — If a role
   adds little to the target position, keep the role line (title, company,
   dates) and reduce it to one or two bullets rather than dropping it.
   Silently omitting a role creates an apparent employment gap, which on an
   honest resume looks worse than a thin entry. A very early or very short
   role can sometimes go when space is tight, for example a three-month
   internship twenty years back. Make that call deliberately and name the
   dropped role in your summary to the user, so it is never silent.

#### Skills Section

`skills.json` is the source of truth. It is the candidate's curated record
of what they have actually worked on. Project `tech_stack` lists may include
technologies the candidate did not personally use, so do **not** pull from
them into the Skills section.

1. **Start from `skills.json`** — Use its categories and items as the
   complete pool.

2. **Curate within categories, don't drop categories** — Within each
   category, drop only items that are genuinely obsolete and would not be
   claimed today (e.g., Active Server Pages from 20 years ago) or items
   irrelevant to any plausible reading of the candidate's current
   profession.

   Do **not** drop entire categories just because a JD doesn't emphasize
   them. For an architect or engineer, categories like Databases, Messaging,
   Monitoring, Build & Testing, and Application Servers are part of the
   professional baseline. Omitting them under-represents the candidate. A
   category is dropped only when it is genuinely outside the candidate's
   domain (rare).

3. **Use canonical terminology** — Use the canonical industry term
   (e.g., "Kubernetes" rather than "K8s"). Where the JD names the same skill
   differently, add the JD's form in parentheses on first use, e.g.
   "Kubernetes (K8s)". ATS matching is often literal, so the JD's form must
   appear once.

4. **Order within and across groups** — Within each group, list the
   strongest or most relevant items first. When a JD is provided, the most
   JD-relevant group can lead; otherwise default to the candidate's
   `skills.json` order.

#### Other Sections

- **Education**: Include degrees. Keep minimal unless education is a JD
  requirement (e.g., "PhD required").
- **Certifications**: Include those relevant to the target role; prioritize
  ones the JD mentions or implies. Drop certifications that have nothing to
  do with the role.
- **Open Source**: Default to including when the target role values hands-on
  building — startups, IC architect roles, platform engineering, developer
  tools. Omit only when space is tight and the projects add no relevant
  signal. When included, add a brief "Open Source" or "Projects" section
  after Experience with project name, one-line description, and tech stack.
- **Patents**: Include if relevant to the role or domain.
- **Selected Writing** (from blogs): Include a short section when blog posts or
  technical articles demonstrate domain expertise relevant to the role
  (e.g., a backend candidate's distributed-systems writing). List 2-4 of
  the most relevant pieces with title and venue. Omit when nothing matches.
- **Languages**: Always include if the role involves international work or the
  JD mentions language requirements. Otherwise include them when space permits.

#### ATS Optimization

Apply the "ATS Optimization" section of `resume-conventions.md`. Its formatting
rules apply to every resume. Its keyword gap analysis applies when there is a
JD.

### 6. Verify the Draft

Before writing either file, check the draft and revise it if any check fails.
Run the two checks in "Verify Before Writing" in `export-rules.md` first, then
these:

- **Honesty test** — Re-read the draft as if it were sent for a *different but
  plausible* role. Signs that tailoring went too far: a reshaped identity, JD
  vocabulary woven throughout, a single tool dominating the summary, claims
  that strain credibility. Restore the candidate's natural framing.
- **Proportional emphasis** — For each tool in the summary's identity statement
  or leading the first skill group, count the foregrounded projects where it
  actually appears. If under roughly a third, move it out of that position.
  Keep it in the skills list and in the bullets where it applied.
- **Coverage** — Every available section was considered, and included where it
  adds real signal. No role was dropped silently.
- **Format** — Length matches the page count, and the layout, date, and heading
  rules in `resume-conventions.md` are met.
- **Coherence** — Read it top to bottom. Fix jarring jumps, redundant bullets,
  and inconsistencies.

### 7. Write the Markdown Resume

Write `resume.md` following the "Markdown Layout (resume.md)" section of
`resume-conventions.md`. It defines the exact header block, headings,
experience entry format, and skill-group formatting. Formatting quality matters
as much as content quality, because the user may convert this file to PDF and
submit it within minutes.

### 8. Write the JSON Resume (always — unless user explicitly declines)

Also write `resume.json`, using the field mapping in `json-resume-schema.md`.
It is the same resume in a second format: the same summary, bullets, and skill
ordering as `resume.md`, with nothing added or missing.

### 9. Present to User

Confirm files written and summarize what was generated:
- `resume.md` — PDF-ready, convert with any Markdown-to-PDF tool
- `resume.json` — importable into [Reactive Resume](https://rxresu.me/) or
  other JSON Resume compatible tools for visual formatting

Provide a brief summary: roles included, word count, and (if a JD was
provided) which profile strengths were foregrounded and which JD
requirements have no matching profile evidence. Do not dump the full resume
into the conversation. Show content inline only if the user asks to see it.

## Reference Files

- **`${CLAUDE_PLUGIN_ROOT}/export-rules.md`** — TBD handling, presentation preferences, content fidelity, and pre-write checks shared by every export and review skill
- **`${CLAUDE_PLUGIN_ROOT}/skills/resume-generate/references/resume-conventions.md`** — Length, section order, writing style, Markdown layout, ATS rules, and edge cases
- **`${CLAUDE_PLUGIN_ROOT}/skills/resume-generate/references/json-resume-schema.md`** — JSON Resume field mapping
