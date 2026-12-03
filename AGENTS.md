# Working on Crypto 101

Read `STYLE.rst` before authoring or substantively revising book prose.
Read `CONTRIBUTING.rst` for contribution conventions and `TRANSLATING.rst`
when changing translation or release behavior. `ISSUE-TRIAGE.rst` records
the maintenance findings and proposed content queue; verify old reports
against the current source before acting on them.

Keep content changes focused. Preserve reference labels and distinguish
technical corrections from unrelated rewording or paragraph reflow.
Check worked examples against the actual equations and diagram sources.

The supported build uses the Ubuntu image recipe in `containers/Containerfile`.
Use `book-container`, which detects ready runtimes, preferring Podman and
falling back to Apple `container` on macOS. For runs, it checks image availability.
See `README.rst` for build and test commands. Run the publishing regression
suite for changes to build scripts or Sphinx extensions. Build the affected
output formats for content changes, and inspect rendered pages when a
change affects figures, equations, references, or layout.

Generated assets, build directories, and release packages are not source
changes. Do not commit them. English is the default release language;
translated releases must pass `check-translations` and receive technical
and language review. Do not infer translation quality from a passing build.
