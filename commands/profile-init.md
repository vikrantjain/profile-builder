---
name: profile-init
description: "Initialize a new professional profile by collecting data from user-provided sources and building all profile sections"
disable-model-invocation: true
---

# Profile Init

Set up a new professional profile from scratch. Collect data from the user,
build all profile sections, and generate the profile index.

## Workflow

### 1. Check for Existing Profile

Check if `profile-index.json` or `sections/` already exist in the workspace.

- If they exist, warn the user that re-initializing will overwrite existing
  profile data. Ask for confirmation before proceeding. Record the list of
  existing section files and their `last_updated` dates for step 6.
- If `sections/` contains `.md` files (legacy format), note that
  re-initializing will replace them with `.json` files.
- If they do not exist, proceed.

### 2. Collect Data Sources

Ask the user what data sources they have available. Present these options:

- **Resume file** — path to a resume (PDF, DOCX, or Markdown)
- **GitHub profile URL** — e.g. `https://github.com/username`
- **LinkedIn profile URL** — e.g. `https://linkedin.com/in/username`
- **Blog** — the blog's URL, or a Dev.to handle
- **Profile photo URL** — optional. Consumed only as `basics.image` in
  `resume.json`; `resume.md` and the Markdown layout stay photo-free for ATS
  and readability. Ask for it once, accept a skip, and do not chase it.
- **Additional text** — anything else they want included (patents, projects,
  certifications, etc.)

Accept whatever the user provides. Not all sources are required — the profile
is built from what is available.

### 3. Extract Platform Handles

From the provided URLs, extract handles for the `sources` array:

- GitHub URL `https://github.com/janedoe` → handle: `janedoe`
- Dev.to URL `https://dev.to/janedoe` or handle `janedoe` → platform `devto`,
  handle `janedoe`
- Any other blog URL, e.g. `https://janedoe.github.io` or
  `https://blog.example.com` → platform `rss`, handle: the URL as given. The
  refresh recipe finds the feed from the site URL.

Map each platform to the sections it feeds:

| Platform | Feeds |
|----------|-------|
| github | open_source |
| devto | blogs |
| rss | blogs |


### 4. Generate Profile Index

Generate `profile-index.json` early so it is available throughout the rest of
the workflow. Use the schema defined in
`${CLAUDE_PLUGIN_ROOT}/profile-index-template.md` to construct the JSON object:

- **`identity`** — name, title, email, links from the data collected so far
  (may be partial at this stage). Optional fields with no data use `null`.
- **`sections`** — start with an empty array `[]`. Each section will be added
  as it is built in step 6. The `profile-section` workflow updates the index
  after writing each section file.
- **`sources`** — one entry per configured platform with `handle` and `feeds`
  fields, using the handles extracted in step 3.

Write to `profile-index.json` in the workspace root.

### 5. Read and Parse Data Sources

Read the provided data sources:

- **Resume file:** Read the file and extract structured information for all
  profile fields (identity, experience, education, skills, certifications,
  patents, summary).
- **GitHub URL:** Use the `gh` CLI, or the REST API via `curl`, to get the
  user's profile info and bio for the identity section. Repositories and
  contributions are fetched in step 6 when `open_source` is built.
- **LinkedIn URL:** Note the URL for the identity section. If Playwright MCP
  is available, fetch profile data — follow the auth-wall handling and
  expand-and-capture recipe in
  `${CLAUDE_PLUGIN_ROOT}/skills/linkedin-review/references/scrape-recipe.md`
  (LinkedIn frequently shows a login wall, and unexpanded sections silently
  truncate most of the content). The recipe's first step asks the user
  whether to use the browser at all. If Playwright MCP is unavailable, or the
  user chooses paste, ask the user to provide LinkedIn content as text.
- **Blog:** Note the handle for the `sources` array. Posts are
  fetched in step 6 when `blogs` is built.

### 6. Build All Sections

**Important:** The profile is a comprehensive data source, not a resume. When
building sections, include **every** item from the collected sources — every
job, project, certification, skill, patent, and detail. Do not omit anything
for brevity or perceived relevance. Rewording for clarity and conciseness is
fine, but no information should be lost. Downstream export skills handle
tailoring; this step must capture everything.

Before the first section, read `${CLAUDE_PLUGIN_ROOT}/profile-template.md` and
`${CLAUDE_PLUGIN_ROOT}/skills/profile-section/SKILL.md` once. The template holds
the field definitions and JSON structure conventions. The skill holds the
mapping, JSON building, and index rules referenced below.

Build every section from the sources as read in step 5. Do not re-read a source
for each section: every read stays in the conversation, so repeats only add to
it. Re-read a source only if its text is no longer in context, for example
after the conversation was compacted. Never build a section from memory of a
source you can no longer see.

For each section defined in the template's `sections` mapping:

1. Extract all the data relevant to this section from every source, including
   data that sits under another heading, such as a certification mentioned
   only in the summary.
2. Map input data to all template fields — follow the field mapping rules in
   the `profile-section` skill (Step 5), including duration extraction for
   projects and populating required `contributions` (default `["TBD"]` if no
   work items can be extracted). Populate `impact` when quantifiable outcomes
   exist in the source data.
3. Build the JSON object with the mapped data — follow the JSON building rules
   in the `profile-section` skill (Step 6).
4. Write to the output path (e.g., `sections/experience.json`).
5. Update `profile-index.json` — add or update the section's entry in the
   `sections` array with `name`, `key`, `file`, and `last_updated`. Take
   `name` verbatim from the `name` field of the section's entry in the
   `sections` mapping of `profile-template.md`. If the
   section is `identity`, also sync the top-level `identity` object with the
   section data. Follow the index update rules in the `profile-section` skill
   (Step 8). When you build several sections in a row, one index write that
   covers all of them is enough.

Process sections in the order of the template's `sections` mapping.

**Dynamic sections (`blogs`, `open_source`):** if a configured source feeds
the section, build it by following the `profile-refresh` workflow. A missing
section file counts as initial population, and the recipes cap first-run
fetches. Then merge in anything the user supplied directly, such as a resume's
"Projects" list. If a fetch fails, build the section from user-provided data
alone, or skip it if there is none, and report the failure in step 8.

Skip any **optional** section for which no data was collected — do not create
empty section files. The four **required** sections (identity, summary,
experience, skills) should always be generated: fill what data you have and use
the `TBD` convention (per the `profile-section` rules) for required fields with
no extractable data, rather than skipping the section. This keeps the output
consistent with `/profile-validate`, which treats these four as required and
flags them as errors when absent.

**Carry over sections this run did not rebuild.** On a re-initialization, an
existing section file may have no data in the new sources, for example
`patents.json` when the new resume lists no patents. Leave that file
unchanged, and add its entry to the index with its recorded `last_updated`.
Dropping the entry would hide the file from every export, because exports
find sections through the index.

### 7. Verify Source Coverage

After building all sections, check them against the original sources, so that
nothing is lost in extraction. Do this in one pass over all sections.

#### 7a. Compare Sources Against Sections

1. Re-read each source file from disk, once. This fresh read is deliberate: it
   checks the sections against the source itself, not against your earlier
   reading of it.
2. Read the generated JSON section files from disk, in the same turn.
3. **Count check** — for each section, compare item counts between source and
   JSON arrays (e.g., number of jobs, degrees, certifications, skill categories,
   patents, languages). A count mismatch is an immediate signal that
   something was dropped.
4. **Item-level check** — go through the source from top to bottom. For each
   item, verify it appears in the JSON data of the section it belongs to.
   Flag any item that is missing or incomplete.

Common gaps to watch for:

- A job, degree, or certification present in the resume but absent from the
  section file
- Skills mentioned across experience entries or elsewhere in the resume but not
  captured in the skills section
- Contact info or profile links present in the source but missing from identity
- Patent details partially captured (e.g., title present but number missing)

#### 7b. Fix Gaps

For each flagged gap, update the section JSON file to include the missing
information. Follow the same JSON building rules as step 6.

#### 7c. Re-check

After fixes, re-read each changed section file and verify the gaps are resolved.
If gaps persist after two iterations, present the remaining items to the user
and ask whether they should be included or are intentional omissions. Accept
the user's decision.

### 8. Report Results

Summarize what was created:

- Number of sections generated.
- Which data sources were used.
- Any sections that were skipped due to missing data.
- Any sections carried over unchanged from the previous profile. The user
  can update them with `/profile-section`.
- Which dynamic sources (blogs, open_source) are configured, what each fetch
  returned, and anything that a first-run cap left out (e.g. READMEs not yet
  scanned). Tell the user that `profile-refresh` pulls new entries later.

### 9. Validate Profile

Run the `/profile-validate` workflow (defined in
`${CLAUDE_PLUGIN_ROOT}/commands/profile-validate.md`) to check all generated
documents against the template schema. Present any errors or warnings found and offer interactive
fixes before finishing.

## Scope Boundary

This command ends after validation. Do NOT invoke `profile-assemble`
or any export/review skill. The user will assemble or export when ready.
