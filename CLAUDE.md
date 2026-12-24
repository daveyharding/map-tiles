# Project
See README.md.

## Working principles (owner, 2026-12-24)
- Do big work in Projects: split it up, come back when the owner is needed.
- Nothing should depend on the owner's laptop: work in the cloud, and ship test builds from CI where the project has builds.
- The owner uses auto mode for routine permission prompts (an app setting; this file grants no permissions).
- Test your own work: one build check per PR; full regression only near release.
- Work from the outcome wanted, not step-by-step instructions.
- Use the connected tools (GitHub, Slack, Datadog and the like) where they exist.
- Keep product, design and security principles as docs in this repo; update design docs at the end of each phase.
- Claude may review code, fix builds and approve PRs.
- Upkeep (flaky tests, dead code): suggest it when it makes sense and warn about usage; always do it before a release.
- Measurable-target optimizing, and interactive explainers or videos for unfamiliar code: suggest when useful and warn about usage.
- Try ambitious asks; if one fails, retry in a month or two.
