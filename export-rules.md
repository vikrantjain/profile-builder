# Export Rules

Rules shared by every skill that turns `sections/*.json` into platform content
or reviews a live profile against it. The generate skills are
`resume-generate`, `linkedin-generate`, and `github-generate`. The review skills
are `linkedin-review` and `github-review`. Each skill names its own platform
section in `preferences.md` and adds rules specific to its platform.

## TBD Values

Profile data may hold `TBD` as a placeholder for data the user has not filled
in. Silently skip any value that is exactly `TBD`. If every item in a list is
`TBD`, omit that list or block entirely. Never mention a `TBD` value in the
output.

## Presentation Preferences

### Loading

Read `preferences.md` from the workspace root. If it exists:

1. Read the `## Global` section. It applies to every export and review.
2. Read the skill's platform section (`## Resume`, `## LinkedIn`, or
   `## GitHub`), if present.
3. Where the two conflict, the platform section wins.

### Applying them when generating

Treat each preference as a binding directive while transforming content. For
example, "present experience as 20+ years" sets the framing, "don't highlight
patents" means de-emphasize or omit them, and a tone directive sets the writing
style.

If `preferences.md` does not exist, proceed with default behavior.

### Applying them when reviewing

Adjust the review criteria:

- Do not flag a de-emphasized section as needing improvement.
- Judge content against the user's preferred tone.
- Judge a reframing such as "20+ years" against that framing when the data
  supports it.

If `preferences.md` does not exist, use default review criteria. Say so in the
report header: "No preferences file found — using default review criteria."

### A preference never changes a fact

A preference shapes presentation. It never changes a fact. If a preference
would state something the profile data contradicts, follow the data. For
example, "present experience as 20+ years" does not apply when the experience
entries span 12 years. Tell the user which preference was not applied, and why.
A review says this in its report.

## Content Fidelity

Every claim in the output must be traceable to the profile data.

- **Numbers.** Every quantified claim must exist in the source. Never invent or
  estimate a number.
- **Qualifiers.** If the source qualifies a result ("projected", "expected",
  "targeted", "estimated", "almost"), keep the qualifier. Never present a
  projection as a delivered result.
- **Verbs.** Use the verb that matches the person's actual scope. "Designed"
  does not become "delivered". "Helped develop" does not become "built". "Co-
  developed" does not become "led".
- **Attribution.** A tool, technology, or contribution mentioned with an
  achievement must belong to that project's `skills` or `tech_stack`, not to a
  different project in the same role.
- **Skills.** Claim only skills that appear in the profile data. Never add one
  because a job description, a platform, or a preference asks for it.

A review applies the same rules in reverse. Flag live content that inflates the
profile data, as well as content that undersells it.

## Verify Before Writing

A generate skill runs these checks on its draft and revises the draft if one
fails:

1. **Content fidelity.** Scan every quantified claim, qualifier, and action
   verb against the rules above.
2. **Preferences compliance.** Re-read the applicable preferences and confirm
   each one is reflected in the output. The exception is a preference set aside
   because the data contradicts it. That one stays unapplied, and the user is
   told.

A review skill checks its suggestions before writing the report:

- Suggestions match the user's tone and framing preferences.
- Rewrite suggestions use the user's preferred style.
- No de-emphasized section is flagged as needing work.
