# Scripts

This directory contains maintenance, audit, and deployment scripts for the joshuapsteele.com Hugo website.

## Structure

- **Root scripts** (`.py` and `.sh` files) - Executable maintenance and utility scripts
- **`data/`** - Canonical taxonomy configuration plus separate audit, suggestion, and input subdirectories

## Main Scripts

### Deployment
- `deploy.sh` - Verify and publish explicitly staged changes on main
- `fetch_popular_posts.py` - Fetch popular posts from Tinylytics API (used in CI/CD)
- `fetch_syndication_links.py` - Fetch Micro.blog syndication URLs (including Mastodon, Threads, and Bluesky) for Hugo response links
- `send_webmentions.py` - Discover and send outgoing Webmentions for recently built reply posts
- `check_conversation_sources.py` - Check Webmention.io and Micro.blog conversation data for a post URL

### Content Maintenance
- `cleanup_frontmatter.py` - Clean up and standardize YAML front matter
- `fix_malformed_yaml.py` - Fix malformed YAML in post front matter
- `generate_descriptions.py` - Auto-generate descriptions for posts
- `manage-notes.py` - List or move Hugo notes by date/time, tag, draft status, or syndication flag
- `migrate-microblog-archive.py` - Import an exported Micro.blog archive into `content/notes/`

### Auditing & Analysis
- `audit-frontmatter.py` - Analyze front matter for issues (outputs to `data/audits/`)
- `audit-static-wp-content.py` - Non-destructively audit legacy WordPress media references
- `check-internal-links.py` - Check for broken internal links; validates against the built `public/` site (run `npm run build` first). Outputs to `data/audits/`
- `check-external-links.py` - Check non-Amazon, non-self external links. Sends browser headers, throttles per-domain, retries, and classifies results as dead vs. blocked/manual. Skips Amazon and joshuapsteele.com (handled below). Outputs to `data/audits/`
  - After `npm run build`, run `python3 scripts/check-external-links.py --affiliate-retailers` to check Bookshop and Walmart links in rendered HTML, including links from shortcodes. The retailer run writes its own Markdown and JSON reports.
- `check-amazon-links.py` - Check Amazon links (amazon.com/amzn.to/a.co) with anti-block best effort (browser headers, cookie jar, sequential jittered delays, redirect-following). Flags `--delay`/`--jitter`/`--limit`. Outputs `docs/AUDIT-amazon-links-YYYY-MM-DD.md` + `data/audits/`
- `check-amazon-disclosures.py` - Check disclosures and affiliate click event tags in the built `public/` site. Amazon affiliate links require the Associate statement and an adjacent `(paid link)` disclosure. Other recognized or declared affiliate links require their program statement and `rel="sponsored"`. Every affiliate link requires its matching `affiliate.<program>` event tag. Runs automatically in `npm run build` and CI.
- `convert-internal-links.py` - Rewrite absolute self-links (joshuapsteele.com) in post bodies to root-relative internal links, validating against `public/` and flagging any that don't resolve. Dry-run by default; `--apply` to write
- `lookup-wayback.py` - For the dead URLs in `data/audits/audit-external-links.json`, query the Internet Archive for the closest usable (2xx) snapshot; writes `data/audits/wayback-map.json`
- `fix-dead-links.py` - Apply dead-link fixes from the audit + Wayback map: rewrite to the snapshot where one exists, else unlink and mark "(old, broken link)" / "(old, broken image)". Body-only; dry-run by default, `--apply` to write
- `analyze_website_stats.py` - Analyze website traffic statistics
- `categorize_page_changes.py` - Categorize and analyze page changes

### Taxonomy Management
- `apply-taxonomy.py` - Apply taxonomy consolidation rules from `data/taxonomy_map.yaml`
- `suggest-tags.py` - Generate tag suggestions for posts
- `categorize-uncategorized.py` - Suggest categories for uncategorized posts
- `convert-taxonomy-to-kebab-case.py` - Convert taxonomy terms to kebab-case
- `taxonomy_tools.py` - Shared taxonomy utilities

### Utilities
- `rename_blog_files.sh` - Rename dated blog posts to remove date prefixes
- `review_changes.sh` - Review staged git changes before committing
- `show_posts_batch.py` - Display posts in batches for review

### Amazon Data Helpers
- `amazon/` - Scripts for building public/private Amazon purchase data views

## Usage

All scripts should be run from the repository root directory:

```bash
# Example: Run front matter audit
python3 scripts/audit-frontmatter.py

# Example: Deploy site
./scripts/deploy.sh "Commit message"

# Example: Fetch popular posts (requires TINYLYTICS_API_KEY)
export TINYLYTICS_API_KEY='your_key_here'
python3 scripts/fetch_popular_posts.py

# Example: Fetch Micro.blog cross-post URLs for response links
python3 scripts/fetch_syndication_links.py

# Example: Check whether Join the Conversation has anything to load
python3 scripts/check_conversation_sources.py https://joshuapsteele.com/notes/2026-04-17-1204/

# Example: Preview outgoing Webmentions after a local build
hugo --gc --destination /tmp/jps-public
python3 scripts/send_webmentions.py --public-dir /tmp/jps-public --feed /tmp/jps-public/notes/feed.json --dry-run
```

## Data Directory

The `data/` subdirectory contains:
- **Canonical configuration** - `taxonomy_map.yaml` stays at its existing path; it is the reviewed map consumed by `apply-taxonomy.py`.
- **`audits/`** - Audit JSON, the Wayback map, and the historical post inventory. External-link checking, Wayback lookup, and dead-link fixing share these paths.
- **`suggestions/`** - Unreviewed taxonomy maps and tag suggestions. These are proposals, not active configuration. `taxonomy_tools.py` accepts an explicit output path; write new proposals here.
- **`inputs/`** - Historical traffic CSV, high-traffic post selection, and an old popular-post export. These are retained inputs; the website reads its current `data/popular.json` at the repository root.

Moved files retain their original contents and dates. Rerunning an audit replaces its machine-readable JSON; dated Markdown reports remain immutable. Run scripts from the repository root as above. Tag suggestions now read the retained high-traffic input and write into `suggestions/`; traffic analysis reads the CSV from `inputs/`.

## Retired One-Off Scripts

One-off bulk scripts should not stay here after the migration or cleanup pass they supported is complete. Recently retired examples:

- `apply-high-traffic-tags.sh` - Hardcoded an already-completed high-traffic tagging pass and old tag forms.
- `update_descriptions.py` - Hardcoded a prior description rewrite batch and could overwrite later curation.

See the main repository [CLAUDE.md](../CLAUDE.md) for detailed documentation.

## Verification and optional Python dependencies

`npm run verify` runs regression tests and a clean production build, including disclosure and rendered-site checks. These use Python's standard library and Node's built-in test runner. See [maintenance](../docs/MAINTENANCE.md) for deployment and archival conventions.

Optional legacy tools require extra packages: `python-frontmatter` for tagging/category suggestions, `PyYAML` for YAML cleanup/batch display, and `pandas` for traffic analysis. Use Python 3.10+ for the optional tools (the current python-frontmatter package uses `typing.TypeGuard`). Install them in a virtual environment with `python3 -m pip install -r scripts/requirements-optional.txt`; they are not production-build dependencies.

Report generators accept `--report PATH` and default to dated Markdown filenames, refusing to overwrite an existing report. The media auditor also accepts `--output PATH` for its JSON. Use `--help` before running network crawls. Historical reports now live in `docs/archive/`.
