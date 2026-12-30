# Contributing to Timshel

Start with the [playable examples](https://timshel.build/#examples) and [architecture tour](docs/architecture.md). For a first change, pick a visible behavior, such as the arc of a thrown crate or the way the koi change speed. Describe what you observed and what you expect to happen. For security issues use [private reporting](SECURITY.md#report-a-problem-privately).

## Make a change

1. Fork the repository, create a branch and follow [Build locally](docs/build.md). The normal build needs no credentials.
2. Edit the desktop source first for a shared engine or game feature. Run `timshel-web/tools/import` to update the browser snapshot. Additions to shared code should also go in the script’s file list. Inspect the diff after importing. Browser presentation changes usually belong in `timshel-web/press/` or `timshel-web/live/`.
3. Add a focused test. A useful rules test runs without graphics, and a useful editor test checks both the new state and what undo restores.
4. Run the relevant checks below. Include the commands and their outcomes in your pull request. State which platforms and browsers you actually tested.
5. Keep the diff focused. Include any required attribution for new assets and dependencies. Check `git diff --cached --stat` and `git diff --cached --check` before committing. Remove personal paths and identifiers from logs and captures.

## Checks

```sh
blood-engine/dev test
timshel-web/tools/import --check
timshel-web/dev test
timshel-web/dev build
tools/check-site timshel-web/dist
tools/test-publishing timshel-web/dist
```

Set `BLOOD_NO_VERDICT_CACHE=1` to bypass cached Blood test verdicts. The publishing tests use a temporary copy of the site and never contact a host. For changes to the page, run `timshel-web/dev serve` and check the [browser checklist](timshel-web/README.md#motion-and-fallback-checks). Try a narrow screen, keyboard navigation, reduced motion and a saved garden. For offline changes repeat with `timshel-web/dev offline`, opening `timshel-web/Timshel.html` with networking disabled.

Driver changes should include an offline test and a comparison against LLVM or recorded Mesa state where applicable. Read [driver safety](SECURITY.md#desktop-and-driver-safety) before considering a hardware run. You can contribute without owning the target GPU.

## What belongs in Git

Track reviewed sources, assets, examples and dependency licenses. Keep machine-specific configuration, executables, build directories, full-resolution recordings, private keys and local garden exports out of commits. The four short films and posters checked into `timshel-web/assets/films/` are intentional.

The MIT license covers original contributions. Third-party code retains its original terms. Include source URLs, versions and license texts when adding or updating dependencies. See [Third-party credits](THIRD_PARTY.md).
