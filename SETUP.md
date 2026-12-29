# Profile animation setup

Open [the HTML preview](preview/index.html) or play [the 17-second capture](preview/animation.mp4). The desktop and mobile PNGs show the completed transcript. The review files are snapshots. The README references the generated assets directly.

## Regenerate locally

Use Python 3, Node.js 24, npm, Git and an authenticated GitHub CLI session. Run from the repository root.

```sh
python3 scripts/generate-pixels.py
export ENGINE_DIR="$(mktemp -d)"
bash scripts/prepare-engine.sh
node scripts/generate-terminal.cjs
```

The terminal uses the pinned upstream generator and lockfile. Its adapter supplies the display name from config/terminal.json and uses GitHub's REST API for the avatar, public counts and creation date. Stars are summed across owned public repositories. Issues and PRs count publicly searchable items authored by the account. Languages follow the upstream user-profile algorithm. It counts each public repository's primary language, omits repositories without one, rounds to whole percentages and displays up to five. Uptime uses UTC calendar anniversaries. The final transcript has six extra seconds of reading time.

The pixel generator reads config/profile.json. It uses dusk/ghost for the banner and ocean/cat for the status card. Slashes are supported by the upstream pixel font. All six stack badges fit on one row. Reduced motion selects still SVGs. [Source revisions and licenses](THIRD_PARTY_NOTICES.md)

## Automatic updates

The workflow runs daily at 02:17 UTC. It supports manual execution on the default branch. Actions must be enabled and the branch must allow the publish job's ordinary push. The render job has read access and the publish job can write contents. Failed rendering skips publication. Identical output skips the commit. No personal access token is needed.

## Verification

All three images animated in Chromium, Firefox and Linux WebKit. The desktop and mobile layouts were checked for overflow. The avatar and completed transcript were visually inspected. Linux WebKit is an engine test; physical Safari devices were unavailable.

Public counts and language proportions were independently checked with GraphQL. Repeat generation produced byte-identical terminal output. An API error preserved the previous asset. The workflow passed actionlint locally. Its hosted execution requires publication. Contact URLs match the supplied destinations. LinkedIn, LeetCode and Medium restricted automated HTTP checks. Email delivery was not tested.
