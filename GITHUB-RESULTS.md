# GitHub retrieval experiment: 1 December 2026

Run: https://github.com/longatoe/academic-retrieval-test/actions/runs/46690659228

Commit tested: `afc5e44eab358cf27808b18deae3737e6a46d656`

Runner: standard GitHub-hosted Ubuntu. Python 3.12, Playwright 1.65.2,
ordinary headless Chromium. No API keys, imported browser sessions, paid
services or proxies. The workflow completed in 1 minute 11 seconds.
All 18 offline parser/teaching tests passed.

## Live source results

| Source | HTTP request | Ordinary Chromium | Outcome |
|---|---|---|---|
| Google Scholar | HTTP 200 access-challenge page | HTTP 429 access challenge | No publications or indicators retrieved on GitHub |
| Scopus author page | HTTP 200 page shell; no complete indicators | HTTP 403 access challenge | No usable author metrics retrieved |
| Scopus Author Retrieval API, no key | HTTP 200, author identifier only | Not applicable | No citation, document-count or h-index indicators |
| Scopus Search API, no key | HTTP 401 | Not applicable | Document retrieval requires credentials |
| SCImago, Diabetologia sample | HTTP 403 access challenge | HTTP 403 access challenge | No historical quartiles retrieved |
| STEM teaching | Profile and all four catalogues succeeded | Not required | Seven courses selected |

STEM catalogue counts: profile 7, statistics 7, signals 7, medical 3,
healthcare 4. Selection used the existing two-academic-year rules.

This report was compiled from the completed GitHub run summary and expanded
teaching logs. The run's downloadable `retrieval-evidence` artifact contains
the generated report, diagnostic screenshots/text, and teaching JSON, with a
7-day retention period. Artifact digest shown by GitHub:
`sha256:05463855e9b1b959c6eb6d37ba1934850f90b35800b6f05c0e2c98bef252a7ae`.

## Comparison with local execution

The same Scholar retrieval succeeded locally: 99 publications, 2,060 citations,
and h-index 18. Teaching also worked locally. Scopus and SCImago did not provide
usable data locally either. A single run does not establish permanent
availability or unavailability, but it does not support relying on the tested
GitHub retrieval methods for unattended bibliometry updates.

## Practical next steps

- Teaching can be updated by GitHub Actions using the implemented script.
- Scholar currently needs execution from a location where retrieval works,
  such as the tested local machine, with validation and a saved-data fallback.
- The next Scopus experiment needs a legitimately obtained API key, then a
  check of which fields and institutional entitlements are available from GitHub.
- SCImago needs a usable permitted data feed/dataset or a manual data-import
  fallback; changing the frequency alone does not solve the observed challenge.

No website was deployed. The repository contains test code and public author/
teaching configuration, no website HTML and no Pages deployment job. No scheduled
workflow was installed. The successful workflow status means the experiment ran,
not that the blocked data sources succeeded.
