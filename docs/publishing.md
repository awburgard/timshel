# Publishing the static site

**Do not use Timshel in production.** This guide covers sharing the experiment as a static demo. Keep the [safety notes](../SECURITY.md) visible in the release description and the experimental warning in both editions. The preview server is for local development only.

The public source is on [main](https://github.com/awburgard/timshel). [GitHub Pages](https://awburgard.github.io/timshel/) serves a separate `gh-pages` branch. Its root contains only the 27 reviewed website files and an empty `.nojekyll`. It has no server code, deployment credentials or connection to a local preview process.

## Build a release

Start with a clean, reviewed commit. Run from the project root with the tools in [Build locally](build.md). Check each step before publishing any files.

```sh
git status --short
git log -1 --format=fuller
tools/package
(cd output/timshel-web && sha256sum -c SHA256SUMS)
```

[tools/package](../tools/package) creates a source archive from the current commit, unpacks it into a fresh working directory, runs both test suites, checks the web snapshot, builds the static and offline editions and checks the extracted site against its inputs. It also compares every embedded asset in the single-file edition with the site and verifies the inline script and style hashes. It leaves these files in `output/timshel-web/` or the destination supplied as its only argument.

| File | Purpose |
| --- | --- |
| `source.zip` | Complete committed source with licenses and no Git history |
| `site.zip` | Static host contents with relative URLs and notices |
| `Timshel.html` | Single-file edition with embedded modules, models, fonts and films |
| `SHA256SUMS` | Checksums of the three files |

Review every new filename. Scan the source, Git history and extracted site for credentials, private paths, network addresses and personal metadata. Review commit authors and committers separately. A public forge exposes the repository owner and may associate account activity with releases and pushes.

```sh
gitleaks git --config .gitleaks.toml --redact --log-opts="--all" .
gitleaks dir --config .gitleaks.toml --redact --max-archive-depth=2 output/timshel-web
```

The project’s [Gitleaks 8.30.1 configuration](../.gitleaks.toml) keeps default rules and limits false positives to specific generated graphics declarations and a deterministic replay fixture. Verify the origin of any new finding. A clean scan does not certify the absence of sensitive data.

## Update GitHub Pages

For an existing deployment, use a separate worktree and inspect it before pushing. The commands below assume an existing `gh-pages` branch. Use a fresh temporary directory. The copy is additive so an obsolete path must be reviewed and removed explicitly from the Pages worktree.

```sh
git fetch origin gh-pages
stage=$(mktemp -d)
unzip -q output/timshel-web/site.zip -d "$stage/site"
tools/check-site "$stage/site" output/timshel-web/Timshel.html
git worktree add --detach "$stage/pages" origin/gh-pages
cp -R "$stage/site/." "$stage/pages/"
git -C "$stage/pages" status --short
git -C "$stage/pages" add -- .nojekyll index.html press.wasm notices.txt assets
tree=$(git -C "$stage/pages" write-tree)
mkdir "$stage/review"
git -C "$stage/pages" archive "$tree" | tar -xf - -C "$stage/review"
```

Check the staged export against the release. If the site has a custom domain, supply the exact hostname from **Settings → Pages** using `--pages-host`. That check requires a one-line `CNAME` and an empty `.nojekyll` in the deployment. Without a custom domain, omit the option. The generic site archive must always pass without it.

```sh
tools/check-site "$stage/review"
diff -qr --exclude=CNAME "$stage/site" "$stage/review"
git -C "$stage/pages" diff --cached --stat
git -C "$stage/pages" diff --cached --check
```

Inspect any differences and verify the publishing identity before committing. Only push a reviewed export that passed the checks.

```sh
git -C "$stage/pages" commit -m "Publish the reviewed Timshel site"
git -C "$stage/pages" push origin HEAD:gh-pages
git worktree remove "$stage/pages"
```

Keep **Settings → Pages** set to deploy from `gh-pages` at `/ (root)` with HTTPS enforced. For a new fork, first create an independent branch containing only the extracted files. Adjust hard-coded project and documentation links and [the release check](../tools/check-site) for the fork. Never point Pages at the workspace root or forward the local server.

Keep any custom domain in the publishing branch alone. Claim the hostname in Pages before pointing DNS at it. Avoid wildcard records. Check the certificate and both the apex and `www` redirects. When retiring a site, remove the DNS records before releasing the domain in Pages. See [GitHub’s domain setup guide](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

After deployment, open all four demo URLs from the [README](../README.md), seek through each film and save and reopen a garden. Test the published project subpath and a direct refresh. Verify the browser requests assets from the same origin and reports no policy errors. If an update fails, revert the offending Pages commit and push the revert. Keep the original branch history intact.

## Other hosts

Extract `site.zip` into a dedicated HTTPS site. Use `application/wasm` for WebAssembly, `text/javascript` for JavaScript and `video/mp4` for movies. Support byte ranges for efficient seeking. Preserve filenames, relative paths and `notices.txt`. The [security notes](../SECURITY.md) explain optional protection headers.
