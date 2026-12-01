# Academic data retrieval experiment

Tests what Enrico Longato's academic website can retrieve using free,
unattended GitHub Actions. This repository contains no website and no Pages
deployment. There are no scheduled runs: it runs on a push or a manual request.

## Instructions for a future website maintainer

Read [AGENTS.md](AGENTS.md) and [UPDATE_GUIDE.md](UPDATE_GUIDE.md) for the owner's
manual-update procedure. This repository holds an interim copy of those
instructions; it is still the retrieval experiment, not the website. The guide
identifies the current local website package. Keep the two files at the root of
the final website repository when that repository is established.

Sources tested:

- Google Scholar: complete publication list, per-paper citations, total
  citations and h-index, including pagination and author identity checks.
- Scopus: public author page by HTTP and ordinary Chromium; official Author
  Retrieval and document Search APIs, with optional API key and institutional token.
- SCImago: one representative journal, its historical category/year quartile
  table, and ordinary Chromium if the HTTP request is unsuccessful.
- Teaching: the public STEM profile and the four public course catalogues.

Every result distinguishes success, HTTP failure, access challenge and missing
credentials. An HTTP 200 response is not counted as success unless expected
data was actually parsed. A green experiment means the probe ran; source
availability is shown separately in the report. Nothing updates the live site.

## Run

Requires Python 3.12. Dependencies are pinned to Playwright 1.65.2.

```
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m unittest discover -s tests -v
python scripts/retrieve.py --browser --output results/local
python scripts/test_teaching_live.py --output results/teaching.json
```

An optional Scopus API key can be supplied as `SCOPUS_API_KEY`; an institutional
token can be supplied as `SCOPUS_INST_TOKEN`. Set those as GitHub Actions
secrets. No key is required to run the credential-free experiment, and missing
credentials are reported explicitly. No secrets, cookies or browser storage
are included in the output artifacts.

The probe makes a small, bounded number of requests. It does not solve access
challenges, use paid services/proxies, or import cookies from an interactive
browser. SCImago is sampled using one journal first to avoid unnecessarily
requesting every journal if access is blocked. Parser fixtures are synthetic
and do not count as successful live retrieval.

Use a public repository and standard GitHub-hosted runners for free compute.
Only report files and diagnostic screenshots are uploaded, retained for 7 days.

## First local test (1 December 2026)

- 18 offline checks passed.
- Scholar HTTP: 99 publications, 2,060 citations, h-index 18; complete list parsed.
- STEM HTTP: the profile and all four catalogues succeeded; 7 courses selected.
- Scopus HTTP: author-page shell returned, without usable metrics.
- Scopus Chromium: HTTP 403 access challenge.
- Scopus Author API without a key: author identifier only, without indicators.
- Scopus Search API without a key: HTTP 401.
- SCImago HTTP and Chromium: HTTP 403 access challenges.

These are local observations, not GitHub runner results. The SCImago parser is
tested against synthetic fixtures; its compatibility with live historical
tables remains unverified.

## GitHub test completed

The [first GitHub run](https://github.com/longatoe/academic-retrieval-test/actions/runs/46690659228)
completed in 1 minute 11 seconds; all 18 offline tests passed. Teaching succeeded,
but Scholar, Scopus and SCImago did not yield usable bibliometric data from
GitHub's runner. See [the recorded results](GITHUB-RESULTS.md) for individual
HTTP/browser outcomes and next steps. No website was deployed.
