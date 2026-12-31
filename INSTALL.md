# V3 upgrade

Pull latest main before copying files. Copy generate.py, config.json, assets/room.jpg and .github/workflows/workspace.yml into the existing repository. Do not replace README until the first workflow succeeds. The workflow publishes workspace.svg to workspace-output, not main. Then use the supplied README-FrnMhd.md or change the image URL to https://raw.githubusercontent.com/FrnMhd/FrnMhd/workspace-output/workspace.svg .

Local previews: PowerShell `$env:DEMO='1'; python generate.py` (install tzdata if required). Set DEMO_WEATHER=0 and DEMO_DAY=1 for clear daytime. Demo output is marked. Do not publish demo output. Live API errors fail the workflow and preserve the previous published asset.

Limitations: clear-weather pane is illustrated, not photorealistic; original rainy background remains for rain and outside the replaced pane. Cat remains static. Live API and remote publishing not tested here.
