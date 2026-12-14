# AEO Visualizer

Interactive web visualizer for [AEO Protocol](https://github.com/mizcausevic-dev/aeo-protocol-spec) declarations. Paste any `/.well-known/aeo.json` document — or write one in the JSON editor — and see entity, authority, claims, and citation preferences rendered as a clean card layout.

**Live:** https://aeo.kineticgain.com

## What it does

- **Explore view** — entity card on the left, authority + verifications on a dark slate panel, claims grid on the right with expandable cards showing evidence and confidence
- **JSON Editor** — paste any AEO document and re-visualize in real time
- **About** — Three Pillars of AEO (Declare, Discover, Audit) with a one-page explainer

## Direct-link URLs

Append `?view=visualizer | editor | about` to deep-link any view:

- `https://aeo.kineticgain.com?view=editor`
- `https://aeo.kineticgain.com?view=about`

## Run locally

```bash
npm install
npm run dev
```

Visits to `http://localhost:3000` open the visualizer with the reference Person example pre-loaded.

## Stack

- React 19 + TypeScript
- Vite 6
- Tailwind CSS 4
- Motion (Framer)
- Lucide icons

Zero runtime dependencies beyond the above — no API keys, no external services.

## Deploy

GitHub Actions validates the site on pull requests. A successful push build on `main` produces a revisioned artifact for aeo.kineticgain.com. Merging never syncs the repository or overwrites Hostinger configuration. Only the operator step below writes to production. The workflow needs no production secrets.

1. Check the release and security jobs on the current main commit. Review the public file list and hashes. Use a clean download directory and a trusted OpenSSH alias named `kg-production` with an independently verified host key and an existing deploy identity.
2. Download the artifact from that commit's successful push run. Obtain the old digest from the trusted production inventory. Pass `missing` only for a new asset. Verify the new digest against `SHA256SUMS` and the reviewed change.
3. Run the publisher once per approved file. It checks the current main revision, file allowlist and digests, locks and backs up the old bytes outside the web root, replaces the file atomically and checks its public HTTPS response. Publish new hashed assets before HTML. Keep previous hashed assets for rollback. A guide-only release touches only `llms.txt`.
4. Run the independent public comparison on main after publishing. `guides` checks `llms.txt`. Select `site` only after a complete site release. A package build alone does not confirm publication.

```sh
gh run download "$RUN_ID" -n "site-$MAIN_SHA" -D release
python .github/promote.py llms.txt "$OLD_SHA256" "$NEW_SHA256" --artifact release
gh workflow run deploy.yml --ref main -f verify=guides
```

The manual comparison uses a standard macOS runner for the public HTTPS request. It checks the Linux package from the same run by artifact ID, digest, commit and file hashes. A timeout, non-200 response or byte difference fails verification. The comparison cannot publish. For a complete release, run `gh workflow run deploy.yml --ref main -f verify=site` and check the **Verify published AEO files** job.

If a public check fails, compare the origin with the CDN before retrying. To restore an existing file, pass the deployed digest first and the saved digest second, for example `python .github/promote.py llms.txt "$NEW_SHA256" "$OLD_SHA256" --restore`. Verify the public response against the saved digest. This tool never deletes files.

## Kinetic Gain Protocol Suite

| Spec | Implementation |
|---|---|
| [AEO Protocol](https://github.com/mizcausevic-dev/aeo-protocol-spec) | [aeo-sdk-python](https://github.com/mizcausevic-dev/aeo-sdk-python) · [aeo-sdk-typescript](https://github.com/mizcausevic-dev/aeo-sdk-typescript) · [aeo-sdk-rust](https://github.com/mizcausevic-dev/aeo-sdk-rust) · [aeo-sdk-go](https://github.com/mizcausevic-dev/aeo-sdk-go) · [aeo-sdk-swift](https://github.com/mizcausevic-dev/aeo-sdk-swift) · [aeo-cli](https://github.com/mizcausevic-dev/aeo-cli) · [aeo-crawler](https://github.com/mizcausevic-dev/aeo-crawler) · [mcp-aeo-server](https://github.com/mizcausevic-dev/mcp-aeo-server) · **aeo-visualizer** (this) |
| [Prompt Provenance](https://github.com/mizcausevic-dev/prompt-provenance-spec) | — |
| [Agent Cards](https://github.com/mizcausevic-dev/agent-cards-spec) | — |
| [AI Evidence Format](https://github.com/mizcausevic-dev/ai-evidence-format-spec) | — |
| [MCP Tool Cards](https://github.com/mizcausevic-dev/mcp-tool-card-spec) | — |

## License

AGPL-3.0. Adapted from the Google AI Studio applet of the same concept.

---

**Connect:** [LinkedIn](https://www.linkedin.com/in/mirzacausevic/) · [Kinetic Gain](https://kineticgain.com) · [Medium](https://medium.com/@mizcausevic/) · [Skills](https://mizcausevic.com/skills/)
