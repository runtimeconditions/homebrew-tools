"""Tests for update_formula.py. Run: python3 -m unittest scripts/test_update_formula.py"""

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import update_formula as update  # noqa: E402

CLI_TARGETS = ("darwin_arm64", "darwin_amd64", "linux_arm64", "linux_amd64")


def sums(directory, lines):
    path = Path(directory, "SHA256SUMS")
    path.write_text("".join(f"{digest}  {name}\n" for name, digest in lines))
    return path


def cli_sums(directory, version, digest):
    return sums(directory, [(f"rc-cli_{version}_{target}.tar.gz", digest) for target in CLI_TARGETS])


class RcCliTests(unittest.TestCase):
    def test_the_version_and_four_hashes_are_updated_and_nothing_else(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory, "rc-cli.rb")
            original = (ROOT / "Formula/rc-cli.rb").read_text()
            formula.write_text(original)
            update.update_formula("rc-cli", formula, "v9.9.9", cli_sums(directory, "9.9.9", "7" * 64))
            changed = formula.read_text()
        self.assertIn('version "9.9.9"', changed)
        self.assertEqual(changed.count("7" * 64), 4)
        before, after = original.splitlines(), changed.splitlines()
        self.assertEqual(len(before), len(after))
        self.assertEqual(sum(a != b for a, b in zip(before, after)), 5)

    def test_a_missing_archive_hash_is_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory, "rc-cli.rb")
            formula.write_text((ROOT / "Formula/rc-cli.rb").read_text())
            partial = sums(directory, [(f"rc-cli_9.9.9_{target}.tar.gz", "7" * 64) for target in CLI_TARGETS[:3]])
            with self.assertRaises(KeyError):
                update.update_formula("rc-cli", formula, "v9.9.9", partial)


class TypeScriptProfilerTests(unittest.TestCase):
    template = ROOT / "templates/rc-profiler-typescript.rb"

    def test_the_formula_is_created_from_the_template_on_the_first_release(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory, "rc-profiler-typescript.rb")
            checksums = sums(directory, [("rc-profiler-typescript_0.3.0.tar.gz", "a" * 64), ("rc-profiler-typescript_0.3.0-1_amd64.deb", "b" * 64)])
            update.update_formula("rc-profiler-typescript", formula, "v0.3.0", checksums, self.template)
            created = formula.read_text()
        self.assertIn('version "0.3.0"', created)
        self.assertIn('sha256 "' + "a" * 64 + '"', created)
        self.assertNotIn("b" * 64, created)
        self.assertIn('depends_on "node"', created)

    def test_later_releases_change_only_the_version_and_hash_in_place(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory, "rc-profiler-typescript.rb")
            update.update_formula("rc-profiler-typescript", formula, "v0.3.0",
                                  sums(directory, [("rc-profiler-typescript_0.3.0.tar.gz", "a" * 64)]), self.template)
            first = formula.read_text()
            formula.write_text(first.replace("depends_on", "# edited in the tap\n  depends_on"))
            update.update_formula("rc-profiler-typescript", formula, "v0.4.0",
                                  sums(directory, [("rc-profiler-typescript_0.4.0.tar.gz", "c" * 64)]), None)
            second = formula.read_text()
        self.assertIn('version "0.4.0"', second)
        self.assertIn('sha256 "' + "c" * 64 + '"', second)
        self.assertIn("# edited in the tap", second, "install code edited in the tap must be kept")

    def test_a_missing_formula_without_a_template_is_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            checksums = sums(directory, [("rc-profiler-typescript_0.3.0.tar.gz", "a" * 64)])
            with self.assertRaisesRegex(ValueError, "no template"):
                update.update_formula("rc-profiler-typescript", Path(directory, "missing.rb"), "v0.3.0", checksums, Path(directory, "none.rb"))


class JavaProfilerTests(unittest.TestCase):
    template = ROOT / "templates/rc-profiler-java.rb"

    def test_the_formula_is_created_from_the_template_on_the_first_release(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory, "rc-profiler-java.rb")
            checksums = sums(directory, [("rc-profiler-java_0.1.0.tar.gz", "a" * 64), ("rc-profiler-java_0.1.0-1_amd64.deb", "b" * 64),
                                         ("runtimeconditions-java-profiler-0.1.0.jar", "d" * 64)])
            update.update_formula("rc-profiler-java", formula, "v0.1.0", checksums, self.template)
            created = formula.read_text()
        self.assertIn('version "0.1.0"', created)
        self.assertIn('sha256 "' + "a" * 64 + '"', created)
        self.assertNotIn("b" * 64, created)
        self.assertNotIn("d" * 64, created)
        self.assertIn('depends_on "openjdk@21"', created)
        self.assertIn("class RcProfilerJava < Formula", created)

    def test_the_template_names_the_archive_the_java_release_publishes(self):
        text = self.template.read_text()
        self.assertIn("https://github.com/runtimeconditions/java-rc-profiler/releases/download/v#{version}/rc-profiler-java_#{version}.tar.gz", text)
        self.assertIn('libexec.install "rc-profiler-java", "runtimeconditions-java-profiler.jar"', text)

    def test_later_releases_change_only_the_version_and_hash_in_place(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory, "rc-profiler-java.rb")
            update.update_formula("rc-profiler-java", formula, "v0.1.0",
                                  sums(directory, [("rc-profiler-java_0.1.0.tar.gz", "a" * 64)]), self.template)
            first = formula.read_text()
            formula.write_text(first.replace("depends_on", "# edited in the tap\n  depends_on"))
            update.update_formula("rc-profiler-java", formula, "v0.2.0",
                                  sums(directory, [("rc-profiler-java_0.2.0.tar.gz", "c" * 64)]), None)
            second = formula.read_text()
        self.assertIn('version "0.2.0"', second)
        self.assertIn('sha256 "' + "c" * 64 + '"', second)
        self.assertIn("# edited in the tap", second, "install code edited in the tap must be kept")

    def test_a_release_without_the_archive_is_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            checksums = sums(directory, [("rc-profiler-java_0.1.0-1_amd64.deb", "b" * 64)])
            with self.assertRaises(KeyError):
                update.update_formula("rc-profiler-java", Path(directory, "f.rb"), "v0.1.0", checksums, self.template)


class SharedChecksTests(unittest.TestCase):
    def test_only_stable_release_tags_are_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            checksums = sums(directory, [("rc-profiler-typescript_0.3.0.tar.gz", "a" * 64)])
            for tag in ("0.3.0", "v0.3", "v0.3.0-rc1", "main"):
                with self.assertRaisesRegex(ValueError, "stable"):
                    update.update_formula("rc-profiler-typescript", Path(directory, "f.rb"), tag, checksums, TypeScriptProfilerTests.template)

    def test_a_malformed_or_duplicate_checksum_line_is_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory, "SHA256SUMS")
            bad.write_text("not a checksum line\n")
            with self.assertRaisesRegex(ValueError, "malformed"):
                update.read_checksums(bad, "0.3.0", ["rc-profiler-typescript_{version}.tar.gz"])
            twice = sums(directory, [("rc-profiler-typescript_0.3.0.tar.gz", "a" * 64)] * 2)
            with self.assertRaisesRegex(ValueError, "duplicate"):
                update.read_checksums(twice, "0.3.0", ["rc-profiler-typescript_{version}.tar.gz"])

    def test_each_formula_follows_its_own_repository(self):
        self.assertEqual(update.PACKAGES["rc-cli"]["repository"], "runtimeconditions/rc-cli")
        self.assertEqual(update.PACKAGES["rc-profiler-typescript"]["repository"], "runtimeconditions/ts-rc-profiler")
        self.assertEqual(update.PACKAGES["rc-profiler-java"]["repository"], "runtimeconditions/java-rc-profiler")
        self.assertEqual(update.PACKAGES["rc-profiler-rust"]["repository"], "runtimeconditions/rust-rc-profiler")

    def test_the_workflow_listens_for_every_package_and_offers_it_by_hand(self):
        workflow = (ROOT / ".github/workflows/update-formulas.yml").read_text()
        for name in update.PACKAGES:
            self.assertIn(f"{name}-release-published", workflow, name)
            self.assertIn(name, workflow.split("options:")[1].split("\n")[0], name)




class PythonProfilerTests(unittest.TestCase):
    template = ROOT / "templates/rc-profiler-python.rb"

    def test_the_formula_is_created_from_the_template_and_keeps_its_resources(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory, "rc-profiler-python.rb")
            checksums = sums(directory, [("runtimeconditions_profiler-0.6.0.tar.gz", "a" * 64),
                                         ("runtimeconditions_profiler-0.6.0-py3-none-any.whl", "b" * 64)])
            update.update_formula("rc-profiler-python", formula, "v0.6.0", checksums, self.template)
            created = formula.read_text()
        self.assertIn('version "0.6.0"', created)
        self.assertIn('  sha256 "' + "a" * 64 + '"', created)
        self.assertNotIn("b" * 64, created)
        self.assertIn("class RcProfilerPython < Formula", created)
        template = self.template.read_text()
        resource_hashes = [line for line in template.splitlines() if line.startswith("    sha256 ")]
        self.assertEqual(len(resource_hashes), 7)
        for line in resource_hashes:
            self.assertIn(line, created.splitlines(), "resource hashes must not change")

    def test_the_template_names_the_sdist_the_python_release_publishes(self):
        text = self.template.read_text()
        self.assertIn("https://github.com/runtimeconditions/python-rc-profiler/releases/download/v#{version}/runtimeconditions_profiler-#{version}.tar.gz", text)
        self.assertIn("virtualenv_install_with_resources", text)


def rust_sums(directory, version, digests):
    """The SHA256SUMS of a stable Rust profiler release: one archive per platform, the deb and rpm
    packages, and the formula the release builds for itself."""
    lines = [(f"rc-profiler-rust_{version}_{target}.tar.gz", digests[target]) for target in CLI_TARGETS]
    lines += [(f"rc-profiler-rust_{version}-1_amd64.deb", "b" * 64), (f"rc-profiler-rust_{version}-1_arm64.deb", "b" * 64),
              (f"rc-profiler-rust-{version}-1.x86_64.rpm", "b" * 64), (f"rc-profiler-rust-{version}-1.aarch64.rpm", "b" * 64),
              ("rc-profiler-rust.rb", "b" * 64)]
    return sums(directory, lines)


class RustProfilerTests(unittest.TestCase):
    template = ROOT / "templates/rc-profiler-rust.rb"
    digests = {target: str(index + 1) * 64 for index, target in enumerate(CLI_TARGETS)}

    def test_the_formula_is_created_from_the_template_with_one_hash_per_platform(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory, "rc-profiler-rust.rb")
            update.update_formula("rc-profiler-rust", formula, "v0.1.0", rust_sums(directory, "0.1.0", self.digests), self.template)
            lines = formula.read_text().splitlines()
        self.assertIn('  version "0.1.0"', lines)
        self.assertIn("class RcProfilerRust < Formula", lines)
        self.assertNotIn("b" * 64, "\n".join(lines))
        self.assertNotIn("0" * 64, "\n".join(lines))
        self.assertNotIn("depends_on", "\n".join(lines), "the profiler uses the user's own cargo")
        for target, digest in self.digests.items():
            url = next(index for index, line in enumerate(lines) if line.endswith(f"_{target}.tar.gz\""))
            self.assertEqual(lines[url + 1].strip(), f'sha256 "{digest}"', target)

    def test_the_template_names_the_archives_the_rust_release_publishes(self):
        text = self.template.read_text()
        for target in CLI_TARGETS:
            self.assertIn("https://github.com/runtimeconditions/rust-rc-profiler/releases/download/v#{version}/"
                          f"rc-profiler-rust_#{{version}}_{target}.tar.gz", text)
        self.assertIn('bin.install "rc-profiler-rust"', text)
        self.assertIn('shell_output("#{bin}/rc-profiler-rust --version")', text)

    def test_later_releases_change_only_the_version_and_four_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            formula = Path(directory, "rc-profiler-rust.rb")
            update.update_formula("rc-profiler-rust", formula, "v0.1.0", rust_sums(directory, "0.1.0", self.digests), self.template)
            first = formula.read_text()
            formula.write_text(first.replace("  def install", "  # edited in the tap\n  def install"))
            edited = formula.read_text()
            update.update_formula("rc-profiler-rust", formula, "v0.2.0",
                                  rust_sums(directory, "0.2.0", dict.fromkeys(CLI_TARGETS, "c" * 64)), None)
            second = formula.read_text()
        self.assertIn('version "0.2.0"', second)
        self.assertEqual(second.count("c" * 64), 4)
        self.assertIn("# edited in the tap", second, "install code edited in the tap must be kept")
        before, after = edited.splitlines(), second.splitlines()
        self.assertEqual(len(before), len(after))
        self.assertEqual(sum(a != b for a, b in zip(before, after)), 5)

    def test_a_release_without_every_archive_is_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            linux_only = sums(directory, [(f"rc-profiler-rust_0.1.0_{target}.tar.gz", "a" * 64) for target in CLI_TARGETS[2:]])
            with self.assertRaises(KeyError):
                update.update_formula("rc-profiler-rust", Path(directory, "f.rb"), "v0.1.0", linux_only, self.template)

if __name__ == "__main__":
    unittest.main()
