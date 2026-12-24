# JSON Resume Schema — Field Mapping

Write `resume.json` to the [JSON Resume](https://jsonresume.org/schema) open
standard (v1.0.0). It carries the content of `resume.md` across. Selection,
combining, and editing already happened in SKILL.md step 5, so take the summary,
bullets, skills, and included entries from `resume.md`. Take the remaining
fields from the profile sections.

## Rules for every section

- Start the file with `"$schema"`, set to the v1.0.0 schema file:
  `https://raw.githubusercontent.com/jsonresume/resume-schema/v1.0.0/schema.json`.
- Omit any field or section with no data. Write no empty strings or arrays.
- Omit schema fields that are not mapped here. The profile has no source for
  them, and inventing one, such as a skill `level`, is fabrication.
- Dates are ISO 8601, parsed from the profile's dates: "Jan 2021" → "2021-01",
  "2018" → "2018".

## Field mapping

### basics (object)

| JSON Resume field | Source |
|---|---|
| `name`, `label`, `email`, `phone` | `identity.full_name`, `title`, `email`, `phone` |
| `image` | `identity.avatar_url`. `resume.json` only. `resume.md` stays photo-free for ATS |
| `url` | `identity.website` |
| `summary` | The summary in `resume.md` |
| `location` | `city`, `region`, and `countryCode` (ISO 3166-1 alpha-2), parsed from `identity.location` where determinable |
| `profiles[]` | One entry per social link in identity: `{"network": "GitHub", "username": "janedoe", "url": "https://github.com/janedoe"}` |

### work (array) — one entry per role

| JSON Resume field | Source |
|---|---|
| `name` | `experience[].company` |
| `position` | `experience[].title` |
| `location` | `experience[].location` |
| `startDate`, `endDate` | `start_date`, `end_date`. Omit `endDate` for the current role |
| `highlights[]` | Exactly the bullets `resume.md` shows for this role. Role detail goes here, not in `summary` |

### education (array)

| JSON Resume field | Source |
|---|---|
| `institution` | `education[].institution` |
| `studyType` | `education[].degree` |
| `area` | `education[].field` |
| `endDate` | `education[].graduation_year` |

### skills (array) — one entry per category

`name` is the category and `keywords[]` its skills. Use the same categories,
items, and ordering as `resume.md`.

### certificates (array)

`name`, `issuer`, and `url` map directly from `certifications[]`. `date` is its
`year`. The credential `id` has no field in the schema, so it is dropped
deliberately.

### languages (array)

`language` maps directly. `fluency` is `languages[].proficiency`.

### projects (array)

Two sources: open source projects (`open_source.projects[]`), and experience
projects (`experience[].projects[]`) significant enough to highlight on their
own. With a JD, include only projects relevant to the role.

| JSON Resume field | Source |
|---|---|
| `name`, `description`, `url` | Same field on the project |
| `highlights[]` | `contributions` + `impact`, skipping `TBD` values |
| `keywords[]` | `tech_stack` |
| `startDate`, `endDate` | Parsed from an experience project's `duration`. Omit for open source projects |
| `roles[]` | `role`, as a one-item list |

### publications (array) — patents and blog posts

The schema has no patents section, and `publications` is the closest fit.
Include exactly the patents and posts that `resume.md` lists.

| JSON Resume field | From a patent | From a blog post |
|---|---|---|
| `name` | `title` | `title` |
| `publisher` | Patent office for `jurisdiction`: `US` → "United States Patent and Trademark Office", `EU` → "European Patent Office", `WO` → "World Intellectual Property Organization". Default to the US office only when `jurisdiction` is absent | `platform` |
| `releaseDate` | `granted`. Omit if pending | `published_on` |
| `url` | `url`, or built from the number: `https://patents.google.com/patent/USXXXXXXXXB2` | `url` |
| `summary` | The patent number, e.g. "US Patent USXXXXXXXXB2" | `excerpt` |
