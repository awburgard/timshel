# Security and privacy

> [!WARNING]
> **Do not use Timshel in production.** I built it for fun to see how far I could take Blood. The language is still in early development. Use a test environment where you can afford a crash, a lost file or a broken build.

## What to expect

- **Start in the browser.** The demos require no installation. They use a software renderer and never submit commands through Timshel’s AMD driver. Save a garden before closing its tab or dialog. Changes in memory disappear when the session ends.
- **For desktop play, use the default Vulkan path.** Run as an ordinary user with trusted code, models, fonts, shaders and garden files. Back up anything you want to keep. The native editor can replace the file you opened.
- **Expect changes.** The engine targets a particular pre-release Blood compiler. Code, build tools, APIs and saved scenes can change between snapshots. Check that a copy of a project still opens before switching versions.
- **Use at your own risk.** The [MIT license](LICENSE) provides the software as is, without warranty. Tests cover specific examples and configurations. They cannot establish safety on your hardware. No support schedule, security response time or backwards compatibility is guaranteed.

Security fixes are developed on `main`. Older snapshots and forks have no separate support policy.

## Report a problem privately

[Open a private GitHub security advisory](https://github.com/awburgard/timshel/security/advisories/new). Include the affected component, revision, impact and the smallest safe example that shows the problem. Please remove tokens, home directories, hostnames, account names, device identifiers and private network information from examples and logs. Do not post sensitive reports in public issues.

## The public website

- GitHub Pages serves static assets over HTTPS. No part of the published site needs a connection to the developer’s computer or local network. The project has no application server, database, upload endpoint, account system, telemetry or third-party scripts.
- Visitors run WebAssembly and JavaScript locally. The web build uses a software renderer and does not load the Linux GPU driver. Website resources are self-hosted. A content security policy restricts script execution, workers, network requests and embedded resources. The page requests no referrer on outbound links.
- Opening a garden reads a file selected by the visitor. Saving creates a local download. The project does not send that file to GitHub or put its contents in a shared URL. Treat any file obtained from someone else as untrusted. Validation limits resource use but cannot rule out all parser bugs.
- GitHub operates the web host and may log request data, including visitor IP addresses. See [GitHub Pages data collection](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection) and [GitHub’s privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). Following a link to another site is subject to its own practices.
- GitHub project pages under the same account can share an origin. Avoid hosting untrusted scripts on that origin. For a separate deployment, use a dedicated HTTPS origin. Where server headers are configurable, add `Content-Security-Policy: frame-ancestors 'none'` and `X-Content-Type-Options: nosniff`. A CSP meta tag cannot enforce framing restrictions.

## Local development

Use a trusted checkout and toolchain as an ordinary user. Review proposed changes to launchers, dependencies, exported assets and build scripts before running them. Keep local secrets and custom gardens outside the checkout. The Git ignore list helps with accidental staging and cannot protect a file that is explicitly added.

The [preview server](timshel-web/preview/) binds to IPv4 loopback. It checks the Host header and accepts GET and HEAD for a fixed list of built assets. Use it only for local development in a trusted working directory. Do not forward its port, expose it through a tunnel or use it as production hosting. The [release procedure](docs/publishing.md) builds from committed files in a fresh directory.

## Desktop and driver safety

- The native parsers and experimental GPU command generator have no sandbox. Timshel has not had an independent security audit. Do not assume the compiler, dependencies or input files are safe solely because the examples pass their tests.
- Desktop games default to the portable graphics path. `--native` opts into custom commands for AMD GFX 11.5 on Linux. A matching device check cannot validate every model, firmware or kernel combination. A bad command can hang a GPU, reset a session or lose unsaved work. Never run these programs as root or change device permissions to get past an error.
- Some developer commands use the driver directly. These include native captures, comparisons, timing runs, films, `test-pictures`, `test-pond`, `bare` and low-level GPU examples. The [desktop guide](blood-engine/README.md#checks-and-recording) explains them. `blood-engine/dev test` runs CPU checks without submitting work to the GPU.
- Native garden reads require a regular UTF-8 file of at most 4 MiB and reject a symbolic link at the final component. The editor can replace the selected file on save. Use a copy in a directory you control. The browser has tighter [garden limits](docs/architecture.md#koi-water-and-editing).
- A kernel warning about Sway memory counters has been observed after shutdown of a headless compositor. [Details and limitations](blood-engine/README.md#how-a-native-frame-reaches-the-screen) remain documented while the cause is unresolved.

If a real credential ever reaches a public commit, revoke or rotate it immediately. Removing it from the newest file alone leaves earlier commits and downloaded copies intact.
