# Profile README setup

This repo powers the README at the top of <https://github.com/tjoliveros25>. GitHub shows it on your profile because the repo name matches your username.

## Publish

1. Create a **public** repo named exactly `tjoliveros25`. GitHub will mention it's a special repository.
2. Push these files to `main`.
3. Open the **Actions** tab, select **Update README activity**, and click **Run workflow** once. After that it runs daily on its own.

## What updates itself

The section between `<!-- ACTIVITY:START -->` and `<!-- ACTIVITY:END -->` is rewritten daily by `scripts/update_readme.py` with your most recently updated public repos (forks, archived and private repos are skipped). It commits only when something changed. Don't hand-edit inside those markers; edit anything else freely.

Bot commits don't count toward your contribution graph, so nothing here inflates your activity.

## Editing

- **Projects table, research, toolbox:** edit `README.md` directly.
- **Banner:** `assets/banner.svg` is a self-contained animated SVG (no outside services). Change the text inside the `<text>` elements.
- **Badges** come from shields.io. Swap colors or labels in the URLs.

## Keep it public-safe

No phone number, and research descriptions stay at resume level.
