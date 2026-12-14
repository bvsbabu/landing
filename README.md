# Personal portfolio and leadership job search

[Personal homepage](https://bvsbabu.github.io/landing/) · [Find jobs](https://bvsbabu.github.io/landing/jobs/) · [Job sync history](https://github.com/bvsbabu/landing/actions/workflows/sync-jobs.yml)

**Maintain both pages in `landing`.** GitHub Pages publishes the root of the `main` branch. The homepage presents the professional profile and technical expertise. Its **Find jobs** link opens the searchable `/landing/jobs/` subpage. The matching code and scheduled workflow live here too.

## Repository audit

| Repository | Current purpose | Recommendation |
| --- | --- | --- |
| `landing` | Portfolio, job search, matching scripts and automation | Make all website changes here. |
| [landinghost](https://github.com/bvsbabu/landinghost) | Former portfolio source. Its Pages site redirects to the homepage. | Keep for old bookmarks and history. Retire the old publishing script. |
| [job-matcher](https://github.com/bvsbabu/job-matcher) | Former standalone search. Its Pages site redirects to the jobs subpage. Its duplicate schedule is disabled. | Keep for old bookmarks and history. Leave the workflow disabled. |
| [bvsbabu](https://github.com/bvsbabu/bvsbabu) | GitHub profile README | Maintain separately from the website. |

The audit also identified an unrelated private repository. It has no role in this website.

Neither legacy repository is required to build or update `landing`. Consider archiving them after checking whether old bookmarks still matter. If you archive either repository, verify its redirect afterward. Do not run the old `landinghost` publishing script because it can overwrite the consolidated site.

## Where to make changes

```text
landing/
├── index.html                    Homepage and navigation
├── site.css                      Shared styling
├── jobs/
│   ├── index.html                Search page and filters
│   └── jobs.json                 Generated matches
├── config/
│   └── profile.yaml              Salary target, skills and sources
├── scripts/
│   ├── fetch_jobs.py             Collect employer postings
│   ├── match_and_rank.py         Filter, score and rank jobs
│   └── test_match.py             Matching tests
├── .github/workflows/
│   └── sync-jobs.yml             Scheduled and manual refresh
├── .nojekyll                     Serve static files directly
├── .gitignore                    Exclude raw data and local files
└── README.md                     Maintenance guide
```

This repository is public. Keep private documents, credentials and personal contact details out of the repository.

## How job matching works

The matcher looks for leadership roles in platform engineering, shared services, cloud, DevOps and related fields. Each posting needs a relevant title, a Dallas–Fort Worth or explicit US remote location, at least two matching skills and a published salary range reaching the configured target.

The current target is **$200,000 per year**. A role offering $170,000–$230,000 qualifies because its maximum reaches the target. Select **Minimum salary of $200K+** to show only roles starting at or above $200,000. You can also search by company, role or skill and filter by location and match score.

Scores reflect title and skill overlap. The matcher uses the first dollar range it detects, which may vary by location. Employer feeds provide partial coverage. The Citi integration also checks Irving search results and selected posting URLs. Confirm salary, eligibility and closing dates with the employer.

Edit [profile.yaml](config/profile.yaml) to change the salary target, skills or sources. Edit [match_and_rank.py](scripts/match_and_rank.py) for title and location rules. If the target changes, update the salary filter and wording in [jobs/index.html](jobs/index.html) as well.

## Refresh and publish

[Sync and Rank Jobs](https://github.com/bvsbabu/landing/actions/workflows/sync-jobs.yml) runs every six hours at 00:00, 06:00, 12:00 and 18:00 UTC. To refresh immediately, open that workflow, select **Run workflow** and choose `main`.

The workflow runs tests, fetches postings, ranks matches and commits the generated `jobs/jobs.json` to `main` when it changes. Raw postings remain in the local workspace or workflow runner. The jobs page reads the feed from GitHub and falls back to the copy served by Pages. Check the feed timestamp after a refresh.

For website changes, commit and push to `main` in this repository. Verify the homepage, the **Find jobs** link and the **Portfolio** return link after deployment.

## Run locally

From the repository root with Python 3.13, run the following commands.

```sh
python -m pip install pyyaml feedparser requests beautifulsoup4
python -m unittest discover -s scripts
python scripts/fetch_jobs.py
python scripts/match_and_rank.py
python -m http.server 8000 --bind 127.0.0.1
```

Open [the local homepage](http://127.0.0.1:8000/) or [local job search](http://127.0.0.1:8000/jobs/). The search page prefers the published feed even during local previews. Inspect [the local JSON](http://127.0.0.1:8000/jobs/jobs.json) directly to verify newly generated results.
