# Updating Enrico Longato's academic website

This is the handover for a future assistant, a fresh chat, or a human maintainer.
It should be possible to carry out an update without reading the original chat.
Read the whole guide, inspect the current files, and follow the latest user
instructions if they supersede this document.

Written: 1 December 2026. All numbers and course IDs below are **dated baselines**,
not constants to preserve indefinitely. The default workflow is an update on
request, with no scheduled agent or scheduled retrieval job.

## 1. Find the correct website and establish publication scope

The recommended permanent home for this file and `AGENTS.md` is the **root of
the final website repository**, beside its README. Keep them there when the
website is eventually moved or published.

At the time of writing:

- The website is **not published** and has no confirmed final GitHub repository.
- The complete local draft is at
  `C:/Users/Longato/Documents/Codex/2026-12-01/lis/outputs/academic-website/`.
  The page to edit is `public/index.html` inside that directory.
- A packaged copy is
  `C:/Users/Longato/Documents/Codex/2026-12-01/lis/outputs/academic-website.zip`.
- The only confirmed repository is
  <https://github.com/longatoe/academic-retrieval-test>. It contains retrieval
  experiments, tests, and an interim copy of this guide. It does **not** contain
  the website. Do not assume that `longatoe.github.io` already exists.
- The original in-chat design preview is at
  `C:/Users/Longato/.codex/visualizations/2026/12/01/01a23129-f0e9-7430-a976-cfdbd1695317/enrico-academic-options.html`.
  This is a preview copy, not the permanent website source.

First inspect the repository, its applicable `AGENTS.md` files, working-tree
changes, remotes, and workflows. If `public/index.html` and the teaching files
are present, work in that website checkout. Otherwise use the known local draft
if accessible, or obtain the website package/current repository from the user.
A cloud agent with access only to the test repository must report that the
website files are missing; it must not pretend to have updated the site.

Read deployment workflows **before pushing anything**. The local website
package contains `.github/workflows/refresh-teaching.yml`, an inactive template
which combines a monthly schedule, a manual trigger, teaching refresh and Pages
deployment. Copying that template into an enabled repository can activate work.
It is not the selected manual-maintenance setup. Do not activate it or add a
schedule unless the user explicitly chooses that approach.

For the current unpublished draft, refresh files and produce a reviewable diff;
do not enable Pages or deploy. For a subsequently published site, follow the
owner's latest instruction: an authorized live-site update can include its
ordinary commit/push/deployment, whereas a draft-only request cannot. Do not
create a new approval ritual for already-authorized updates.

## 2. Identity, sources and design requirements

| Item | Established value or policy |
|---|---|
| Owner | Enrico Longato, University of Padova / Università di Padova |
| Primary affiliation | DiSCOG, Department of Surgical, Oncological and Gastroenterological Sciences |
| Secondary affiliation | DEI, Department of Information Engineering |
| Scholar | <https://scholar.google.com/citations?user=qx7rjVoAAAAJ> |
| Scopus | <https://www.scopus.com/authid/detail.uri?authorId=57194681568> |
| GitHub account | <https://github.com/longatoe> (maintenance account; no visible GitHub link on the page) |
| Email | `enrico.longato@unipd.it` |
| Main publication authority | Scopus for indexed records, document types and Scopus indicators |
| Faster supplementary source | Scholar for newer/missing records, Scholar citations and Scholar indicators |
| Journal quartiles | SCImago/SJR, best subject-category quartile in the publication year |

Keep the single-page institutional design. Do not add a dashboard, multiple
pages, a visible methodology essay, or a new metric without being asked. The
owner specifically removed the i10-index, the words "of which", the top-right
"Personal academic page" label, the GitHub profile link, and IRIS references.
Do not restore them during maintenance. Do not use IRIS as a silent replacement
for the requested sources. Metadata lookup elsewhere can help identify a DOI,
but it cannot substitute another provider's citation counts for Scholar/Scopus.

Keep the full bibliography accessible **on the personal page**, through its
"Show all N entries" expansion. Preserve the Scholar and Scopus profile links
below it. Keep journal badges and the existing unobtrusive accessibility/tooltips;
do not add a permanent methodology note to explain maintenance.

## 3. File and field map

Paths in this table are relative to the **website** root, not the test repository.

| Page field | Current storage / selector | Update rule |
|---|---|---|
| University/department header | `public/index.html`: `.el-brand`, `.el-brand-logo`, `.el-brand-departments` | Preserve one university mark, DiSCOG first and DEI second, equal-sized department typography and vertical separators |
| Name and position | `h1`, `.el-role` | Verify changed appointments with an authoritative profile or the owner |
| Both affiliations | `.el-affiliation` and `.el-right-affiliations` | Update both occurrences together; DiSCOG remains primary unless explicitly changed |
| CV/research blurb | `.el-bio` | Short, factual prose; update substantive claims only with evidence or owner input |
| Scopus citations / h-index | Scopus row of `.el-impact-table` | Author-profile all-time indicators for author ID 57194681568 |
| Scholar citations / h-index | Scholar row of `.el-impact-table` | Profile **All** column, not its recent-years column |
| Scopus Documents | `.el-documents-strip .el-doc-total strong` | All documents indexed under the correct Scopus author profile |
| Journal papers | First numeric block within `.el-of-which` | Defined in section 7; not all Scopus records labelled Article |
| Q1 journal papers | Second numeric block within `.el-of-which` and its tooltip | Count the indexed journal-paper subset using section 8 |
| Publication dataset | JSON script `id="el-publication-data"` | Contains `rows` and historical journal `metrics`; update in valid JSON |
| First five publication cards | Static `.el-pubs > .el-publications > .el-publication` elements | Must correspond, in order, to the first five JSON rows |
| Remaining bibliography | JavaScript renders `rows.slice(5)` into `#el-archive-content` | Generated from the embedded dataset; do not hand-edit transient rendered DOM |
| Full-list count | `.el-archive .el-expand` | Replace "Show all 99 entries" with the actual deduplicated total |
| Teaching | `data/teaching.json`, `config/teaching.json`, generated teaching section | Use the script and rules in section 9 |
| Email/appointments | `.el-contact-card.el-email-card` | Preserve verified email and appointment wording unless changed by the owner |
| Office addresses/maps | Other `.el-contact-card` elements, `.el-map-link` | Keep addresses and Maps destinations consistent |
| Navigation and profile links | `.el-nav`, `.el-profile-links`, `.el-source-date` | Preserve working section anchors, Scholar and Scopus links |
| Footer, page title, description | Footer and HTML metadata | Keep name/institution consistent after any authorized identity change |

The page currently embeds its images and dataset. Do not introduce a runtime
API call in the visitor's browser. The permanent website can remain entirely
static; a manual update changes saved files, then its approved deployment serves
those files.

Some historical scratch helpers under the parent `work/` folder contain absolute
paths and frozen assertions such as exactly 99 entries. They are **not** a
portable build system. In particular, `work/package-site.cjs` reads the old
in-chat preview and overwrites `public/index.html`; do not run it after editing
the permanent site or it may undo your work. Edit and validate the actual website
checkout. Update a preview only as a separate review copy when useful.

## 4. Start every update with an inventory and evidence record

1. Establish today's date and the academic year in **Europe/Rome**.
2. Read the current saved values and publication count before making requests.
3. Keep a recoverable working-tree diff or copy. Preserve unrelated user edits.
4. Retrieve each source independently. Record the source URL, retrieval time,
   fields observed, whether the result was complete, and any access problem.
5. Apply only verified changes. A successful teaching update does not mean that
   bibliometry was refreshed. Keep freshness per source/field group.

Store maintenance evidence in a non-displayed location such as
`maintenance/update-log.md` and `maintenance/source-state.json`, creating them
when needed. Separate `last_attempted` from `last_successful`; record a failed
attempt without changing the last successful date or its values. Keep the
record detailed enough to reproduce a count and to distinguish stale from new
data. Store only necessary public professional data, not cookies, passwords,
API keys or session tokens. Do not expose maintenance notes on the visible page.

Legitimate citation/document counts can decrease after database corrections.
Do not impose a "numbers may only rise" rule. Check surprising changes against
the actual profile and record why they were accepted or left pending.

## 5. Retrieval methods and measured limitations

The retrieval experiment is available at
<https://github.com/longatoe/academic-retrieval-test>. Read its `README.md`,
`scripts/retrieve.py`, `tests/`, and `GITHUB-RESULTS.md` before reusing it.
It writes diagnostic results; it **does not update the website**. Its SCImago
parser has only synthetic-fixture tests, not a confirmed live retrieval.

Measured on 1 December 2026:

| Method | Local machine | GitHub-hosted Ubuntu runner |
|---|---|---|
| Scholar HTTP | Complete 99-entry list, 2,060 citations, h-index 18 | Access challenge, despite HTTP 200 |
| Scholar Chromium | Not needed for the successful local HTTP result | HTTP 429 challenge |
| Scopus HTTP | Author-page shell without complete indicators | Same limitation |
| Scopus Chromium | HTTP 403 challenge | HTTP 403 challenge |
| Scopus Author API, no key | Identifier only, without requested indicators | Same limitation |
| Scopus document Search API, no key | HTTP 401 | HTTP 401 |
| SCImago HTTP/Chromium, one journal | HTTP 403 challenge | HTTP 403 challenge |
| STEM profile + four catalogues | All succeeded | All succeeded |

Run evidence:
<https://github.com/longatoe/academic-retrieval-test/actions/runs/46690659228>.
One run does not establish permanent availability. It does show that a working
local script cannot be assumed to work from a datacentre runner.

Prefer the locally tested HTTP retrieval for Scholar when available. The
experiment uses Python 3.12 and pinned dependencies in `requirements.txt`:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/retrieve.py --output results/manual-update
```

Those commands run from the **retrieval-test** checkout. Use `--browser` only
when an ordinary Chromium attempt is useful, after installing its browser with
`python -m playwright install chromium`. Do not rerun known blocked methods in
a tight loop. A green experiment means the probe executed; inspect each source
result and its actual extracted fields before claiming retrieval succeeded.

An assistant may also read the actual profiles in an available browser and
transcribe verified data, just as a human maintainer would. It must still
establish author identity, completeness, date and source. If a necessary login
expires or a human-only challenge appears, follow the applicable browser handoff
rules and ask for the minimum user action needed. Do not solve access challenges
without the required authorization, reuse credentials from unrelated sessions,
or add paid scraping services, proxies or accounts as a silent workaround.

For Scopus, use the official Author Retrieval and document Search APIs if a
legitimately supplied key/entitlement works. The experiment accepts
`SCOPUS_API_KEY` and optional `SCOPUS_INST_TOKEN` as environment variables.
An API key alone does not establish that the requested fields are available;
verify the response, author ID, views and completeness. Never put secrets in
committed files, public URLs or reports. Do not claim that a keyless author-ID
response is a successful indicator update.

If a source remains inaccessible, leave its saved values unchanged, mark that
source pending in the maintenance record, and explain precisely what could not
be refreshed. A user-provided export, downloaded dataset or readable profile
can be a manual input; record its date, provenance and completeness. Search
snippets can locate a source but are not enough to establish a complete current
bibliography or a precise indicator.

## 6. Publications, Scholar citations and Scholar summary

### Retrieve and reconcile

- Verify Scholar profile ID `qx7rjVoAAAAJ` and the visible name Enrico Longato.
- Read total citations and h-index from the **All** column. Do not add i10-index.
- Retrieve the **entire** publication list, including pagination/Show more;
  loading only the first screen is not a full refresh. Verify the end of the list.
- Retain Scholar per-paper citation counts as Scholar values. Blank, missing,
  zero and inaccessible are different states: do not convert an access failure
  or unknown count into zero. A verified uncited record may legitimately be zero.
- Reconcile against Scopus indexed records when available. Keep Scholar-only
  new papers/preprints to fill indexing gaps; do not restrict the personal-page
  bibliography to Scopus's smaller indexed set.
- Match by DOI first, then confirmed database identifiers, then carefully checked
  title/year/author/venue evidence. Never merge by a loose title resemblance alone.
- A preprint and its final journal paper require deliberate reconciliation;
  preserve meaningful versions/links without creating an accidental duplicate.
- Preserve records during a failed or incomplete fetch. A disappearance after a
  complete successful retrieval needs investigation; it is not an instruction to
  silently delete a publication already confirmed from the other source.

### Apply to the current page

The embedded dataset currently has this shape:

```json
{
  "rows": [
    ["2026", "P5F9QuxV20EC", "Real-world evidence for decisions in diabetes", "Diabetologia, 1–13", ""]
  ],
  "metrics": [
    {
      "title": "Diabetologia",
      "url": "https://www.scimagojr.com/journalsearch.php?q=25584&tip=sid",
      "years": {"2025": {"q": 1, "category": "Endocrinology, Diabetes and Metabolism"}}
    }
  ]
}
```

Each `rows` tuple is `[publicationYear, scholarCitationSuffix, title, venue,
scholarCitationCount]`, currently stored as strings. The suffix is the portion
after `qx7rjVoAAAAJ:` in Scholar's `citation_for_view` parameter. It is not a DOI
or a Scopus EID. Empty year/count means unavailable in the saved snapshot; do not
invent one. Keep JSON valid and escape `</script>` when embedding text in HTML.

The first five cards are currently hand-authored HTML, including author lists
and some Scopus links. The script attaches their quartiles **by row position**.
Therefore update the five cards and the first five dataset rows together. Keep
authors, titles, years, venues, publication types, Scholar citation displays,
DOI/Scopus links and ordering in agreement. The archive renders the remaining
rows from the dataset. Update the "Show all N entries" label to the real unique
count. Retain the full-list toggle and both external profile links.

Add a verified Scopus link to a record when matched; it is useful but need not
be shown on every article. Do not invent a numeric Scopus identifier from a DOI
or Scholar suffix. The current archive renderer does not model every record's
Scopus link or author list; a small data/renderer extension may be needed to
show those fields there. Preserve the current presentation when extending it.

Likewise, a Scopus-only paper may have no Scholar suffix yet. The current compact
row format assumes a Scholar ID; do not fabricate one or drop the paper to fit
that assumption. Add an optional DOI/Scopus-backed record/link representation
with matching renderer support, or report the specific pending implementation
if that change is outside the requested scope. Do not claim a complete merged
refresh while silently excluding such records.

Keep newest publications first and archived groups in descending year order.
Use verified publication dates for ordering, not a citation count or a guessed
future year. For same-year ties, preserve reliable source ordering unless a more
precise date is available.

## 7. Scopus summary and document breakdown

Use author ID `57194681568`. Verify the profile identity and any author-ID
merges before changing totals. Retrieve all-time citations, h-index, total
indexed documents and the complete indexed record list/document types.

The summary deliberately shows:

1. Scopus and Scholar citations in the same comparison table.
2. Scopus and Scholar h-index in the same comparison table.
3. A separate Scopus Documents strip, followed by journal-paper and Q1 counts.

Do not use the Scholar bibliography count as the Scopus document count. Do not
derive Scopus h-index from an incomplete search result. Do not overwrite one
provider's indicators with another provider's figures.

**Journal-paper definition used in this design:** Scopus-indexed journal
Articles, Reviews and Letters. Exclude conference proceedings, Conference
Papers, Book Chapters and Editorials from this particular subtotal. Check the
source/venue as well as document type; "Article" alone does not prove that the
record is a journal paper. Keep this definition consistent or discuss an explicit
change with the owner before changing the meaning of the displayed subtotal.

Baseline on 1 December 2026:

- Scopus citations: **1,376**; Scopus h-index: **16**.
- Scholar citations: **2,060**; Scholar h-index: **18**.
- Indexed documents: **65**.
- Scopus document types: 33 Article, 27 ConferencePaper, 2 Review,
  1 Editorial, 1 BookChapter, 1 Letter.
- Journal-paper subset: **35** = 32 journal Articles + 2 Reviews + 1 Letter.
- Scopus record **85056660703** is an Article in conference proceedings;
  it was excluded from the journal subtotal. Preserve the reasoning and check
  source metadata rather than treating this historical exception as an eternal
  hard-coded list.
- Q1 subset: **33** of those 35 journal papers, including 3 provisional ranks.

The website package includes portable dated evidence at
`maintenance/baselines/2026-12-01-scopus-audit.json` and
`maintenance/baselines/2026-12-01-scopus-documents.tsv`.
The original audit was saved at
`C:/Users/Longato/Documents/Codex/2026-12-01/lis/work/scopus-journal-audit.json`,
with document records in `work/scopus-journal-records.tsv` under the same chat
folder. Retain a new dated audit in the website maintenance directory on the
next substantive update. An audit needs record ID, type,
source/venue, publication year, journal-subtotal inclusion decision, ranking
year, category, quartile and provisional status.

When Scopus is inaccessible, do not recalculate its document subtotal or Q1
subset from the Scholar-only union. Retain the last verified indexed set. If
new quartile evidence is available for that saved indexed set, its Q1 count can
be recalculated, with the older document-set date recorded separately.

## 8. Journal quartiles and Q1 totals

Use **SCImago/SJR**. Match the journal using its SCImago source ID and preferably
ISSN/eISSN; verify title changes and similarly named journals. Do not substitute
impact factors, CiteScore percentiles, a publisher's current badge, or a journal's
current quartile for the paper's historical result.

For each verified journal paper:

1. Determine its actual publication year and the corresponding journal.
2. Read all SCImago subject-category quartiles for that year.
3. Choose the **best** quartile: the minimum Q number, such as Q1 over Q2.
4. Record the category, year and source supporting that choice.
5. If the paper is newer than the latest released ranking, use the latest
   available year provisionally. Show the actual ranking year and preserve the
   existing star/tooltip convention. Never present it as a final publication-year
   result.
6. On **every manual update**, revisit provisional entries and replace them when
   their publication-year data becomes available. Do not only check newly added
   papers. A replacement can change Q1 totals either upward or downward.

For a historical gap, do not silently use a later/current ranking for an older
paper. Try to verify the actual historical year; otherwise retain a previously
verified value or mark that specific result pending. The current renderer uses
"SJR pending" for an older year missing from its history. Do not guess from the
adjacent year or label an unranked/unknown journal as Q4.

Only journal papers get these badges. A conference proceedings/book-series
source having SCImago data is not enough to treat its papers as journal articles.
The current renderer matches normalized venue prefixes against journal titles,
checking longer titles first; verify new matches and collisions explicitly.

Update `metrics[].years` in the embedded JSON and preserve still-valid historical
years. Its badge examples are `Q1 · 2025` and provisional `Q1 · 2025*`. Badge
links go to the corresponding SCImago journal page. Refresh tooltip/accessible
descriptions, including the provisional count in the document strip.

Recompute **Q1 journal papers** only within the Scopus-indexed journal-paper
subset defined above. Count each paper once, regardless of how many categories
are Q1. Keep final and provisional Q1 records distinguishable in the audit.

Historical audit checks on 1 December 2026:

- Journal of Endocrinological Investigation, 2020 Letter, Scopus **85082937949**:
  **Q2 for 2020**, not a current Q1 ranking.
- Computers in Biology and Medicine, 2018 Article, Scopus **85044102395**:
  **Q2 for 2018**.
- Three 2026 Q1 records were provisional against 2025 rankings:
  **105053691335**, **105028530693**, **105055686528**.

These are dated checks, not a ban on accepting a documented SCImago correction.
If fresh data changes a historical result, verify it and record the reason.

## 9. Teaching

Use the real public **STEM Moodle** pages on `stem.elearning.unipd.it`.
The owner asked to phase out unavailable courses and show only the **current
and previous academic years**. Keep the subtitle exactly:

> Course materials and announcements on STEM Moodle (last two academic years)

The public teacher profile is:
<https://stem.elearning.unipd.it/blocks/course_managers/manager.php?b=175&id=13355>.
The four catalogue URLs are stored in `config/teaching.json`; use that file rather
than inventing replacement URLs. Assignments come from Enrico's own teacher
profile or a previously confirmed co-teaching assignment. A matching course
title in a catalogue alone does not establish that Enrico teaches it.

From the website root, the existing helper is:

```sh
python -m unittest discover -s tests -v
python scripts/refresh_teaching.py
```

This script fetches the profile and four catalogues, updates `data/teaching.json`,
and replaces only the section between `<!-- TEACHING:START -->` and
`<!-- TEACHING:END -->` in `public/index.html`. Inspect its source warnings and
the diff: a zero process exit status can still include retained cached data for
a failed source. Verify the relevant sources actually succeeded before reporting
a complete refresh. Do not invoke the combined publishing workflow just to run
this local helper.

Python needs IANA timezone data for `Europe/Rome`; Linux runners normally supply
it. On a Windows Python environment that raises `ZoneInfoNotFoundError`, install
`tzdata` in the task's environment rather than changing the academic-year logic.

`year` in `data/teaching.json` is the starting year: 2026 means 2026/27.
The current configuration rolls over in September and retains two years. Thus
on the baseline date, display 2026/27 and 2025/26. Recalculate this window at
update time; do not perpetually retain those two literal years. Do not add future
assignments just because a future course shell exists.

Remove a course once it leaves the two-year window or a reliable complete source
confirms it is no longer available to students. A timeout, access challenge,
broken catalogue response, or ordinary student-login screen is not proof of
unavailability. Normal Moodle authentication for enrolled students is expected.
Check stale teacher-profile entries against the catalogue if signals conflict;
do not let a stale listing override confirmed withdrawal.

Baseline course IDs, for detecting regressions rather than hard-coding forever:

| A.A. | Course | Moodle ID |
|---|---|---|
| 2026/27 | Metodi statistici per la bioingegneria (B) | 17222 |
| 2026/27 | Elaborazione di segnali biologici | 17058 |
| 2026/27 | Healthcare data management and analytics | 17814 |
| 2025/26 | Metodi statistici per la bioingegneria (B) | 13945 |
| 2025/26 | Elaborazione di segnali biologici | 13306 |
| 2025/26 | Medical big data sources and clinical decision support systems | 14966 |
| 2025/26 | Healthcare data management and analytics | 14685 |

A course URL is `https://stem.elearning.unipd.it/course/view.php?id=VERIFIED_ID`.
The first, second and medical course families use the Master's degree in
Bioengineering subtitle. Healthcare uses PhD in Information Engineering.
Preserve the Statistics **B** distinction; do not swap in another lecturer's A
section. The 2024/25 Statistics B page was not found and the owner explicitly
preferred phasing it out, not linking introductory slides as a substitute.

For an offline window rollover only, `python scripts/refresh_teaching.py --offline`
uses saved records. This is not a live availability check; describe it accurately.

## 10. Biography, affiliations, contacts and branding

An ordinary bibliometry update is not a request to rewrite personal information.
Keep the existing position, CV/research blurb, primary/secondary affiliations,
contact wording and layout unless there is verified new information or a direct
owner instruction. Do not invent degrees, appointment dates, awards, positions,
research claims or teaching assignments.

The office cards currently say:

- **DiSCOG office:** Via Vincenzo Maria Gallucci 16, 35128 Padova, Italy.
- **DEI office:** Room 117, DEI/A; Via Giovanni Gradenigo 6/B,
  35131 Padova, Italy.

Each has its own Google Maps search link with the full street address; the DEI
room is an indoor location, not a distinct street destination. If an address
changes, update both visible text and the encoded query. Retain the matching
email/appointment card and both office cards. Office hours are by appointment
via email; do not invent a timetable.

Branding reference:
<https://acom.unipd.it/manuale-identita-visiva> (UniPD intranet login may be needed).
The June 2026 **Manuale di identità visiva**, page 28, shows
"Compresenza di più loghi di struttura": one university mark followed by
department blocks with vertical separators, lead department first and matching
heights. The accepted page uses **DiSCOG first, DEI second**, not a smaller
secondary logo. Keep the complete university mark undistorted and the responsive
layout/negative appearance readable. Do not generate a replacement seal with AI.

The downloaded manual was at
`C:/Users/Longato/Documents/Codex/2026-12-01/lis/outputs/unipd-manuale-identita-visiva.pdf`.
Original DiSCOG/DEI assets had been supplied by the owner in Drive ZIP archives;
current embedded assets should be preserved. Logo changes are not part of routine
data maintenance.

## 11. Validate, deliver and report

Before finalizing an update:

- Confirm the correct author IDs, source dates and All-column indicators.
- Parse the embedded JSON and the page's JavaScript; check unique publication
  identifiers, deduplicated count, ordering and complete pagination evidence.
- Check the first five static cards against the first five JSON rows, and the
  archive count against all rows. Test expand/collapse so every record is readable.
- Validate new Scholar, DOI, Scopus and SCImago links; do not substitute a guessed
  link when no verified match exists.
- Reconcile Scopus indexed total, document types, journal-paper subset and Q1
  subtotal. Require `Q1 <= journal papers <= indexed documents` while remembering
  that satisfying the inequality does not prove the counts are correct.
- Check at least the new, provisional and historical edge-case quartiles. A new
  ranking year's release should resolve eligible provisional entries.
- Run the existing teaching tests when teaching or its generation changes, and
  verify the current/previous window and exact subtitle. Do not freeze baseline
  dates/counts into future acceptance checks.
- Inspect the page at desktop and narrow/mobile widths after content changes
  that can affect wrapping. Check that long titles, badges, cards and the header
  fit, the full list opens, and light/dark appearance remains legible.
- Inspect the final diff. Avoid redesigning, removing confirmed records, altering
  unrelated user edits, or changing deployment/security configuration accidentally.

If asked for the current downloadable package, regenerate `academic-website.zip`
from the website directory, excluding `.git`, environments, caches, `__pycache__`,
credentials and scratch downloads. Include this guide and `AGENTS.md`.

After an authorized commit/push, report the actual commit and deployment outcome
when deployment is in scope. Never report that the site is live merely because
files were edited or a test workflow passed. For an unpublished/draft update,
provide the saved files/diff and state that it was not deployed.

The final update report should be concise: what changed, sources successfully
refreshed and their dates, what remained unchanged because a source was blocked,
material uncertainty, checks performed, and any genuinely necessary user action.
Report real results; never say "everything updated" after a partial refresh.

## 12. Example future request

> Open the website repository, read AGENTS.md and UPDATE_GUIDE.md, then update the
> publications, citation/h-index summaries, Scopus document breakdown, historical
> SCImago quartiles and teaching using those instructions. Preserve the design.
> Report any source you could not refresh. Follow my current publishing instructions.

For the current unpublished draft, append **"Prepare the changes, but do not
publish the page."** After publication, append **"Commit and publish the verified
updates"** only when that is the intended scope. A narrower request such as
"update teaching only" should leave other fields alone.
