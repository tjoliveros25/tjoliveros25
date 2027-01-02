# Profile README setup

This repo powers the README at the top of <https://github.com/tjoliveros25>. GitHub shows it on your profile because the repo name matches your username.

## How the cards work

The banner (`assets/banner.svg`) and the cards in `assets/cards/` (stats, projects, activity and the section headers) are plain SVG images drawn by `scripts/update_readme.py` in the same Mission Briefing style as tjoliveros25.github.io: navy, cyan `//` labels, fact cells and the terminal prompt. The workflow in `.github/workflows/update-readme.yml` runs it:

- every day at 10:23 UTC,
- whenever you push a change to `scripts/` or the workflow,
- and any time you choose **Actions → Update profile cards → Run workflow**.

It reads your public GitHub data with the workflow's own token (no secrets to set up), redraws the cards, and commits only if something changed. Bot commits don't count toward your contribution graph.

| Card | Shows |
|---|---|
| Banner | Name, role, tagline, mission facts, status and current ops from `PROFILE` in the script, plus the terminal line and radar |
| Stats | All-time commits, pull requests, stars on your own repos, best streak, followers and public repos |
| Projects | One card per entry in `PROJECTS`: icon, title, context line, description, stack tags, an optional award pill, and live stars from GitHub |
| Activity | The last 26 weeks of contributions, current streak, best streak and past-year total |

Private contributions count only if **Settings → Public profile → Include private contributions on my profile** is on.

## Editing

- **Banner text, status, project list or descriptions:** edit `PROFILE` and `PROJECTS` at the top of `scripts/update_readme.py` and push. The workflow redraws everything. Keep the status and current ops in step with your website.
- **Adding a project:** add a line to `PROJECTS`, then add its card to the Projects block in `README.md`. The file is `assets/cards/project-<repo-name>.svg`, with dots turned into dashes.
- **Scoreboard, research, toolbox:** edit `README.md` directly.
- **Preview the layout locally:** `python scripts/update_readme.py --sample` draws the cards with made-up numbers. Don't commit those: run the workflow afterwards, or `--placeholder` to reset to "--".

## Keep it public-safe

No phone number, and research descriptions stay at resume level.
