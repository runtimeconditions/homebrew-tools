# Runtime Conditions Homebrew tap

```sh
brew install runtimeconditions/tools/rc-cli
```

The `rc-cli` formula installs the `rc` command, its binding schemas, and shell completions. The Go
profiler is built into `rc`, so `rc profile go` needs nothing else. The old `rc-profiler-go` formula
was removed; if you installed it, run `brew uninstall rc-profiler-go`. The TypeScript
profiler is its own formula, `brew install runtimeconditions/tools/rc-profiler-typescript`, and `rc profile
typescript` runs it. It is also on npm, for projects that want it in their npm scripts. The Java profiler is
the formula `brew install runtimeconditions/tools/rc-profiler-java`, and `rc profile java` runs it. The Python
profiler is the formula `brew install runtimeconditions/tools/rc-profiler-python`, and `rc profile python` runs
it. It runs in its own Python environment and reads the binding packages from the workload's virtual
environment: the one given with `--python`, the active one (`$VIRTUAL_ENV`), or `.venv` or `venv` in the
project directory. The Rust profiler is the formula `brew install runtimeconditions/tools/rc-profiler-rust`.
It runs `cargo` from your own Rust toolchain, so the formula does not install Rust.

After [`rc-cli`](https://github.com/runtimeconditions/rc-cli), the
[TypeScript profiler](https://github.com/runtimeconditions/ts-rc-profiler), the
[Java profiler](https://github.com/runtimeconditions/java-rc-profiler), the
[Python profiler](https://github.com/runtimeconditions/python-rc-profiler), or the
[Rust profiler](https://github.com/runtimeconditions/rust-rc-profiler) publishes a stable GitHub
release, its release workflow dispatches that exact tag to the `Update formulas` workflow. The tap
downloads that release's `SHA256SUMS` file and updates only the version and archive checksums in the
formula stored here. Formula installation code stays in this repository; the first release of the
TypeScript, Java, Python, and Rust profilers create their formulas from `templates/rc-profiler-typescript.rb`,
`templates/rc-profiler-java.rb`, `templates/rc-profiler-python.rb`, and `templates/rc-profiler-rust.rb`.
The Python formula also lists the profiler's Python dependencies as resources; when they change in the
profiler's `pyproject.toml`, update them in the template and the formula by hand. You can run the workflow manually
from the Actions tab to recover a missed dispatch; choose the formula, and leave the tag blank to use the latest
stable release.
