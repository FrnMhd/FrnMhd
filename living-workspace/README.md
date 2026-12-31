# Living Workspace

![Farhan's animated workspace](assets/workspace.svg)

A procedural SVG developer room with Kerala-inspired scenery, weather, local lighting, public GitHub activity, a contribution calendar, animated rain, coffee steam, fans and a sleeping cat.

## Installation

1. Create or open the public profile repository `FrnMhd/FrnMhd` on GitHub.
2. Copy `generate.py`, `config.json`, `assets/`, and `.github/workflows/workspace.yml` into its root. Preserve your existing README if desired and add `![Living Workspace](assets/workspace.svg)` to it.
3. In Settings → Actions → General, ensure workflow write permissions are permitted. Open Actions → Refresh living workspace → Run workflow.
4. The first successful run replaces the clearly labeled demo image. The schedule runs twice hourly, subject to GitHub delays and caching. Scheduled workflows in inactive public repositories may be disabled by GitHub.

No additional packages or secrets are required for the default public-data setup. The workflow uses its automatic GitHub token. If GraphQL access is restricted by your repository settings, use a minimally scoped token stored as an Actions secret and change the GH_TOKEN expression accordingly. Never put tokens in config.json. Only public push activity is requested; contribution counts are whatever the API exposes to the token. Recent push events may omit individual commits, so the script falls back to the push head commit. No private commit messages are requested.

## Local preview

Python 3.9+ (Windows may need `pip install tzdata`). On PowerShell: `$env:DEMO='1'; python generate.py`. On Linux/macOS: `DEMO=1 python generate.py`. Open assets/workspace.svg in a browser. To fetch real data, unset DEMO and supply GH_TOKEN in your environment. The generator preserves the previous image on API failures. All artwork is editable vector geometry in generate.py; no external image assets are needed. The room is a stylized vector illustration rather than a photorealistic render. Weather location is configurable in config.json. The clock is a snapshot, not a live clock.
