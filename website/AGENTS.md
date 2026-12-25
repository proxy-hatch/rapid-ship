# Documentation website

The Docusaurus site reads the repository's Markdown; edit content at its source in [docs](../docs/AGENTS.md), [ARCHITECTURE.md](../ARCHITECTURE.md) or [GLOSSARY.md](../GLOSSARY.md). Home is [src/pages/index.md](src/pages/index.md); the README is a GitHub front page and the site does not read it.

- [docusaurus.config.js](docusaurus.config.js) controls included documents, routes, metadata, the navbar and strict link checks. It runs [page-rules.js](page-rules.js) on every document and keeps the Markdown pages under `src/pages` out of the docs loader.
- [page-rules.js](page-rules.js) lists what the build rejects on a page: a missing or invalid `status`, a blank `status_detail` and the banned words that [docs](../docs/AGENTS.md) lists. [page-rules.test.js](page-rules.test.js) and [docusaurus.config.test.js](docusaurus.config.test.js) test the rules and the configuration.
- [sidebars.js](sidebars.js) controls public navigation.
- [src/theme/DocItem/Content/index.js](src/theme/DocItem/Content/index.js) shows each page's status badge.
- [src/css/custom.css](src/css/custom.css) contains presentation changes.
- [asset/public](../asset/public/) supplies served static files; generated output belongs in `build/`.

Keep `AGENTS.md` excluded from published documents and sidebar generation.
Preserve repository-relative links and the configured deployment base path when changing routes or assets.
For site or public Markdown changes, run `npm ci` then `npm run build` from this directory; the build runs the two test files before Docusaurus.
The build enforces broken-link and anchor checks; styling still needs visual inspection when changed.
Dependency versions and scripts live in [package.json](package.json); keep the lockfile consistent with dependency edits.
