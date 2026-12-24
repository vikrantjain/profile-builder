# Resume Conventions & Constraints

Layout, length, style, and ATS rules. What to say, and how far a job description
may shape it, is SKILL.md's domain.

## General Rules

- **Length**: 1-2 pages for most professionals, up to 3 for senior/executive roles.
  1 page ≈ 400 words, 2 pages ≈ 700-900 words. When the user requests a specific
  page count, use the full budget — a "2 page resume" should not produce a thin
  1.5 page document.
- **Format**: Reverse chronological is the default unless the user requests
  functional or hybrid.

## Section Order (Standard)

1. Name and contact info (header)
2. Professional summary (2-3 sentences anchored to the candidate's real identity)
3. Skills (relevant to the target role, grouped)
4. Experience (reverse chronological, most recent first)
5. Education
6. Certifications (if relevant)
7. Open Source / Projects (if relevant and space permits)
8. Selected Writing / Publications (if blog posts or articles demonstrate relevant domain expertise)
9. Patents (if relevant)
10. Languages (if international relevance, JD mentions, or space permits)

This order front-loads the most keyword-rich sections for ATS scoring.

## Content Guidelines

- **Action verbs**: Start each bullet with a strong action verb (Led, Designed,
  Implemented, Reduced, Increased, Architected, Migrated, Optimized, etc.)
- **Quantify**: Include metrics wherever possible (%, $, time saved, team size,
  users served, throughput, latency reduction)
- **No personal pronouns**: Never use "I", "my", "we"
- **Tense**: Past tense for previous roles, present tense for current role
- **No decorative elements**: No emoji, no Unicode symbols, no ASCII art.
  Plain Markdown that renders cleanly in any converter.

## Markdown Layout (resume.md)

### Layout Structure

```
# Full Name

email | location

[domain.com/path](https://domain.com/path) | [other.com/path](https://other.com/path)

---

## Professional Summary

2-3 sentence constructed summary.

## Skills

Grouped skill lines: **Category:** Skill1, Skill2, Skill3

## Experience

### Job Title
**Company** | Location | Mon YYYY - Mon YYYY

- Achievement bullet
- Achievement bullet

### Job Title
**Company** | Location | Mon YYYY - Present

- Achievement bullet

## Education

**Degree**, Field — Institution, YYYY

## Certifications

Name — Issuer, YYYY
```

### Formatting Rules

- **Header**: Three-line block followed by a horizontal rule `---`:
  1. `# Full Name` as the document title.
  2. Contact line: `email | location` (include phone before location only if the
     user has provided one in their identity section; omit otherwise).
  3. Profile links line: every profile URL the user has in their identity
     section, rendered as Markdown links and separated by ` | `. Use the bare
     domain+path as the link text (no `https://` prefix) so the rendered resume
     stays scannable while the link remains clickable. Example shape (the
     specific platforms vary per user — include whatever they have, omit what
     they don't, and don't restrict to a fixed set):
     `[domain.com/path](https://domain.com/path) | [other.com/path](https://other.com/path)`.
     Separate the contact line and the profile links line with a blank line so
     they render as distinct lines.
- **Section headings**: `## Section Name` for main sections, using the standard
  ATS headings listed under "Formatting for ATS" below.
- **Experience entries**: `### Job Title` as sub-heading, with company, location,
  and dates on the line below in bold/pipe format. Bullets beneath as `-` items.
- **Skill groups**: Bold category name followed by colon and comma-separated
  skills on a single line. One line per category. No nested bullets. End each
  category line with a backslash (`\`) continuation — do NOT use blank lines
  between categories. Backslash continuations render as `<br>` within a single
  `<p>` element, producing a tight gapless block in PDF output. Blank lines
  would create separate `<p>` elements with visible gaps even under compact CSS.
  Example:
  ```
  **Languages:** Java, Python, TypeScript\
  **Frameworks:** Spring Boot, Dropwizard\
  **Databases:** Oracle DB, MySQL
  ```
  (No trailing `\` on the last category line.)
- **Education**: Compact — degree, field, institution, and year on one or two
  lines. No bullets unless there are notable achievements to list.
- **White space**: One blank line between sections. No extra blank lines within
  sections. Dense but readable.

## ATS Optimization

Applicant Tracking Systems parse resumes as plain text before scoring content.
Formatting issues cause parsing failures (resume gets dropped entirely).
Content issues cause low ranking (resume gets parsed but scored poorly).

### Formatting for ATS

- Use standard section headings that ATS parsers recognize: "Professional Summary",
  "Experience", "Skills", "Education", "Certifications". Avoid creative alternatives
  like "What I Do" or "My Journey."
- No tables, multi-column layouts, text boxes, or images
- No headers/footers (ATS often ignores them)
- Simple bullet lists with `-` prefix
- Standard date format: "Mon YYYY" (e.g., "Jan 2021 - Present") — consistent
  throughout for reliable ATS date parsing
- No Unicode decorators (arrows, checkmarks, etc.) — use plain text equivalents
- Spell out acronyms on first use: include both the full term and abbreviation,
  e.g., "Continuous Integration / Continuous Deployment (CI/CD)",
  "Amazon Web Services (AWS)"

### Keyword Strategy

Keywords follow the evidence. They never lead it. A keyword the candidate
cannot defend in an interview is a liability.

- Put a keyword where the candidate's real evidence for it lives: the bullet
  for the project that used it, and the Skills section. A keyword earns a
  place in the Summary only if it is genuinely central to the candidate's
  work (see "Proportional emphasis" in SKILL.md).
- Do not chase an occurrence count. A keyword repeated to raise its score
  reads as stuffing to the human who reads the resume after the ATS.

### Keyword Gap Analysis

After drafting the resume, compare it against the JD:

1. Extract hard skills, tools, certifications, and role-specific terms from the JD
2. Compare against the resume content
3. For each missing keyword that the user genuinely possesses (per the master
   profile), add it to the bullet or skills line where that evidence belongs.
   When the JD names the same thing differently, add the JD's form in
   parentheses after the canonical term
4. Leave out keywords the profile does not support. Report them to the user as
   unmatched requirements

## Edge Cases

### Career Gaps

Real gaps in the candidate's history (sabbatical, education, freelance,
caregiving) are recorded in the profile and should be included as the user
has framed them. Do not invent context. **Do not create artificial gaps** by
silently omitting roles for the sake of trimming — keep the role line and
reduce its bullets instead.

### Contract / Freelance Work

Group short engagements under a single "Independent Consultant" or "Freelance"
heading when they're with different clients. List the most impactful engagements
as sub-entries. If a single long-term contract looks like a regular role, format
it as one.

### Overlapping Roles

If the profile shows overlapping dates (e.g., part-time consulting while
full-time employed), keep both with accurate dates. The format handles this
cleanly.

### Very Long Careers (15+ years)

Early-career roles (10+ years ago) should be condensed to 1-2 bullets or a
single line with title, company, and dates. The detail budget goes to recent
roles. Keep the role line even when the entry adds no relevant signal —
condensing is the lever, not omission. See "Career Gaps" above.
