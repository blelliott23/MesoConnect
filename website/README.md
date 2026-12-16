# MesoConnect Atlas Tutorial

This directory contains the Docusaurus source that Vercel builds for the MesoConnect Atlas Tutorial.

- Primary website: https://mesoconnect.vercel.app/
- GitHub Pages copy: https://diffusiontensorimaging-repos.github.io/MesoConnect-Tutorial/
- Upstream source: https://github.com/DiffusionTensorImaging-Repos/MesoConnect-Tutorial
- Imported source commit: [`.github/mesoconnect-upstream`](../.github/mesoconnect-upstream)

Vercel uses `website/` as its project root and deploys each synchronized update on `main`. Edit the tutorial upstream so changes reach both sites.

## Site contents

The tutorial documents corridor-constrained participant-level tractography with the MesoConnect atlas. It covers registration, corridor construction, tractography, pyAFQ cleaning, visual quality control, whole-tract and nodewise microstructure, statistical analysis, and an interactive nodewise-results explorer.

```text
docs/                Tutorial and reference pages
src/                 Landing page and custom styling
static/atlas/        Seed and target regions used in the example
static/downloads/    Atlas-package mirror served by the tutorial
static/explorer/     Node-wise Tract Explorer and sample data
static/img/          De-identified example figures
static/scripts/      Reusable workflow scripts
static/supplement/   Supplementary Methods in PDF and DOCX formats
tools/               Documentation build helpers
```

The canonical atlas files remain in [`../data/MesoConnect_Atlas/`](../data/MesoConnect_Atlas/). The ZIP under `static/downloads/` is the tutorial's download mirror.

## Local development

Node.js 20 or later is required.

```bash
npm ci
npm run start
```

Build and validate the static site with:

```bash
npm run build
```

The build uses Vercel's root path and writes the site to `build/`, which is ignored by Git.

## Synchronizing from upstream

The [sync workflow](../.github/workflows/sync-tutorial.yml) checks upstream `main` every Monday at 9:23 a.m. Eastern time. It can also be run manually from GitHub Actions. It verifies the upstream atlas ZIP checksum, builds the Vercel site, and commits the website, ZIPs, and extracted atlas files together. It preserves this README and `vercel.json`, and adapts the upstream site URL and static links for the Vercel domain.

After 35 days without a commit on `main`, the workflow makes an empty commit to keep the schedule active through GitHub's 60-day public-repository inactivity limit.
