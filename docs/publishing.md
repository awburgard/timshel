# Publishing the static site

**Do not use Timshel in production.** This guide covers sharing the experiment as a static demo. Keep the [safety notes](../SECURITY.md) visible in the release description and the experimental warning in both editions. The preview server is for local development only.

Cloudflare Pages serves [timshel.build](https://timshel.build/). GitHub hosts the [source](https://github.com/awburgard/timshel), [release downloads](https://github.com/awburgard/timshel/releases) and a [static mirror](https://awburgard.github.io/timshel/) for existing links. Both hosts receive a separate copy of the same reviewed website files. Pushing to `main` does not deploy either copy.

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
| `site.zip` | Static site with relative asset paths, public sharing tags and notices |
| `Timshel.html` | Single-file edition with embedded modules, models, fonts and films |
| `SHA256SUMS` | Checksums of the three files |

Review every new filename. Scan the source, Git history and extracted site for credentials, private paths, network addresses and personal metadata. Review commit authors and committers separately. A public forge exposes the repository owner and may associate account activity with releases and pushes.

```sh
gitleaks git --config .gitleaks.toml --redact --log-opts="--all" .
gitleaks dir --config .gitleaks.toml --redact --max-archive-depth=2 output/timshel-web
```

The project’s [Gitleaks 8.30.1 configuration](../.gitleaks.toml) keeps default rules and limits false positives to specific generated graphics declarations and a deterministic replay fixture. Verify the origin of any new finding. A clean scan does not certify the absence of sensitive data.

## Update Cloudflare Pages

Use the current tools from `main` with a verified `site.zip`. Run this from the repository root. The upload is a separate artifact. Keep the portable release files unchanged.

```sh
stage=$(mktemp -d)
(cd output/timshel-web && sha256sum -c SHA256SUMS)
unzip -q output/timshel-web/site.zip -d "$stage/site"
tools/test-publishing "$stage/site"
tools/check-site "$stage/site" output/timshel-web/Timshel.html --cloudflare-zip "$stage/timshel-build.zip"
unzip -l "$stage/timshel-build.zip"
gitleaks dir --config .gitleaks.toml --redact --max-archive-depth=2 "$stage/timshel-build.zip"
```

The checker copies the 30 approved files, adds a [404 page](../tools/cloudflare/404.html) and writes `_headers` using the verified script hash from the site. It reads back the ZIP and compares each entry. The extra page makes a missing module return HTTP 404 instead of the homepage. The [header rules](https://developers.cloudflare.com/pages/configuration/headers/) prevent framing, limit access to browser features and request that search engines skip the Pages preview addresses. Only the [social PNG](https://timshel.build/assets/timshel-social.png) allows embedding as a cross-origin image.

1. In **Workers & Pages**, open the existing **timshel-build** Pages project and select **Create deployment**. Choose **Preview** to test a change or **Production** to publish it.
2. Upload only `timshel-build.zip`. Confirm the project and the file count before selecting **Save and deploy**. Keep the checkout, offline HTML, local settings, source ZIP and toolchain off the host.
3. Check the [published examples](https://timshel.build/#examples) and the [safety note](https://timshel.build/#experiment). Open each game directly, edit and reopen a garden, and seek through the four films. Check that an unknown path returns 404 and links back to the demos. Inspect the browser console for policy errors and the Network panel for injected scripts or unexpected requests. In particular, a plain HTTP client can miss a script injected only for browsers.
4. If the new build fails, use **Deployments** to [roll back to a previous successful deployment](https://developers.cloudflare.com/pages/configuration/rollbacks/). The GitHub mirror is managed independently.

[Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/) requires a new upload for each release. There is no GitHub integration, build service or deployment key in this project. Switching to Cloudflare’s Git integration would require a new Pages project.

### Domain and privacy settings

- Add the primary domain from the Pages project’s **Custom domains** tab. Let [Pages create its DNS record](https://developers.cloudflare.com/pages/configuration/custom-domains/) and check for **Active** and **SSL enabled**. A normal content update needs no DNS changes. Remove a retired hostname’s DNS record before releasing the binding.
- Only `www.timshel.build` uses a [redirect rule](https://developers.cloudflare.com/rules/url-forwarding/single-redirects/). The proxied record is a [redirect-only placeholder](https://developers.cloudflare.com/fundamentals/manage-domains/manage-subdomains/). The rule matches `http.host eq "www.timshel.build"`, uses the dynamic target `concat("https://timshel.build", http.request.uri.path)`, returns 301 and preserves the query string. Avoid wildcard DNS. Never forward requests to a local preview.
- In the domain dashboard, turn off **Speed → Real user monitoring** and **Network → Network Error Logging**. Leave Pages Web Analytics off. Check both the custom domain and the preview with a browser. Preserve the site’s content security policy.
- Pages can supply its own reporting headers even after the zone setting is off. A [response header rule](https://developers.cloudflare.com/rules/transform/response-header-modification/) matching only `http.host eq "timshel.build"` removes `NEL` and `Report-To`. Verify their absence on both the homepage and a static asset. The rule has no effect on Cloudflare’s `pages.dev` addresses. See [Security and privacy](../SECURITY.md#the-public-website).

Check the actual certificate, redirect destination, media response and module type. The first request should return a single 301 to `https://timshel.build/assets/site.css?v=25`. Also try [a www link with a fragment](https://www.timshel.build/#play-guard) in a browser. The game should open on the primary domain.

```sh
curl -sSI 'https://www.timshel.build/assets/site.css?v=25'
curl -fsSI https://timshel.build/
curl -fsSI 'https://timshel.build/press.wasm?v=3'
curl -fsSI https://timshel.build/assets/timshel-social.png
curl -fsSI https://timshel.build/assets/live.wasm
curl -fsS -D - -o /dev/null -r 0-0 https://timshel.build/assets/films/guard-web.mp4
```

The player accepts either a partial response (206) or a full movie (200). In the latter case it reuses the complete download for seeking.

### Check the link preview

Inspect the initial HTML without JavaScript. Both the site and mirror identify `https://timshel.build/` as canonical. Open Graph and X use the same absolute HTTPS image URL. Check for HTTP 200, `Content-Type: image/png` and the [1200 × 630 print](../timshel-web/README.md#rebuild-the-link-preview). Chat apps can cache the old preview. The single-file edition omits the public metadata and image.

For a fork, change the public site and image addresses in [delivery/sharing.blood](../timshel-web/delivery/sharing.blood), the expected URLs in [check-site](../tools/check-site) and the corresponding [publishing tests](../tools/test-publishing). Keep the canonical URL and sharing image on a host you control.

## Update the GitHub Pages mirror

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

Check the staged export against the release. This mirror uses its original `github.io` URL. Keep the Cloudflare domain out of **Settings → Pages**. Both the generic site and the mirror should pass without a `CNAME` file.

```sh
tools/check-site "$stage/review"
diff -qr "$stage/site" "$stage/review"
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

For a fork using its own [GitHub Pages custom domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site), keep the one-line `CNAME` in the publishing branch alone. Pass the exact hostname to `tools/check-site --pages-host` when checking that branch and exclude `CNAME` from the comparison with the generic ZIP. Claim the hostname before pointing DNS at it. Remove its DNS records before releasing it.

After deployment, open the [mirror’s examples](https://awburgard.github.io/timshel/#examples), launch all four games, seek through each film and save and reopen a garden. Test the published project subpath and a direct refresh. Verify the browser requests assets from the same origin and reports no policy errors. If an update fails, revert the offending Pages commit and push the revert. Keep the original branch history intact.

## Other hosts

Extract `site.zip` into a dedicated HTTPS site. Use `application/wasm` for WebAssembly, `text/javascript` for JavaScript and `video/mp4` for movies. Support byte ranges for efficient seeking. Preserve filenames, relative paths and `notices.txt`. The [security notes](../SECURITY.md) explain optional protection headers.
