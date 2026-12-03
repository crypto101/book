"""Publishing regressions; run inside the documented build container."""

import os
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProjectTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="crypto101-test-")
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name) / "project with spaces"
        self.project.mkdir()

    def copy_script(self, name):
        shutil.copy2(ROOT / name, self.project / name)

    def run_script(self, name, *args, env=None):
        return subprocess.run(
            ["sh", str(self.project / name), *args],
            cwd=self.temporary.name,
            env=env,
            capture_output=True,
            text=True,
        )


class ReleaseTests(ProjectTest):
    def setUp(self):
        super().setUp()
        self.copy_script("build_release")
        self.copy_script("check-translations")
        (self.project / "make-lang").write_text(
            '#!/bin/sh\nset -eu\n'
            'mkdir -p "_build_$1/html" "_build_$1/latex" "_build_$1/epub"\n'
            'printf html > "_build_$1/html/index.html"\n'
            'printf pdf > "_build_$1/latex/crypto101.pdf"\n'
            'printf epub > "_build_$1/epub/crypto101.epub"\n'
        )
        (self.project / "make-lang").chmod(0o755)

    def test_default_release_only_packages_english(self):
        release = self.project / "release"
        result = self.run_script("build_release", str(release))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            {path.name for path in release.iterdir()},
            {"crypto101-en.pdf", "crypto101-en.epub", "crypto101-en_html.tar.gz"},
        )
        self.assertEqual((release / "crypto101-en.pdf").read_text(), "pdf")

    def test_missing_translation_prevents_packaging_any_language(self):
        release = self.project / "release"
        result = self.run_script("build_release", str(release), "en", "fr")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No translation catalogs for fr", result.stderr)
        self.assertFalse(release.exists())
        self.assertFalse((self.project / "_build_en").exists())

    def test_invalid_language_is_rejected(self):
        result = self.run_script("build_release", "release", "../fr")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid language code", result.stderr)


class LanguageTests(ProjectTest):
    def test_language_and_build_options_survive_make_defaults(self):
        self.copy_script("make-lang")
        (self.project / "Makefile").write_text(
            'SPHINXOPTS =\nBUILDDIR = _build_en\n'
            'html:\n\t@printf "%s\\n" "$(BUILDDIR)" "$(SPHINXOPTS)"\n'
        )
        env = dict(os.environ, SPHINXOPTS="-W")
        for language in ("en", "fr"):
            with self.subTest(language=language):
                result = self.run_script("make-lang", language, "html", env=env)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"_build_{language}", result.stdout)
                self.assertIn(f"-W -D language={language}", result.stdout)


class ContainerRuntimeTests(ProjectTest):
    def setUp(self):
        super().setUp()
        self.copy_script("book-container")
        self.bin_dir = self.project / "bin"
        self.bin_dir.mkdir()
        self.arguments = self.project / "runtime-arguments.json"
        for runtime in ("container", "podman"):
            stub = self.bin_dir / runtime
            stub.write_text(
                f'#!{sys.executable}\n'
                'import json, os, sys\n'
                'from pathlib import Path\n'
                'runtime = Path(sys.argv[0]).name.upper()\n'
                'if sys.argv[1:] in (["info"], ["list"]):\n'
                '    sys.exit(0 if os.environ.get("BOOK_TEST_" + runtime + "_READY", "1") == "1" else 1)\n'
                'if sys.argv[1:3] in (["image", "exists"], ["image", "inspect"]):\n'
                '    sys.exit(0 if os.environ.get("BOOK_TEST_" + runtime + "_IMAGE", "1") == "1" else 1)\n'
                'Path(os.environ["BOOK_TEST_ARGS"]).write_text(json.dumps(sys.argv))\n'
                'Path(os.environ["BOOK_TEST_ARGS"] + ".auth").write_text(os.environ.get("REGISTRY_AUTH_FILE", ""))\n'
                'sys.exit(int(os.environ.get("BOOK_TEST_EXIT", "0")))\n'
            )
            stub.chmod(0o755)
        uname = self.bin_dir / "uname"
        uname.write_text('#!/bin/sh\nprintf "%s\\n" "$BOOK_TEST_OS"\n')
        uname.chmod(0o755)
        self.env = dict(os.environ)
        self.env.pop("BOOK_CONTAINER_RUNTIME", None)
        self.env.pop("BOOK_CONTAINER_IMAGE", None)
        self.env.pop("REGISTRY_AUTH_FILE", None)
        self.env.update(
            PATH=str(self.bin_dir) + os.pathsep + os.environ["PATH"],
            BOOK_TEST_ARGS=str(self.arguments), BOOK_TEST_OS="Darwin",
        )

    def invoke(self, *args):
        result = self.run_script("book-container", *args, env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(self.arguments.read_text())

    def test_prefers_ready_podman_and_preserves_arguments(self):
        args = self.invoke("run", "printf", "%s", "a value with spaces")
        self.assertEqual(Path(args[0]).name, "podman")
        self.assertIn(f"{self.project}:/repo", args)
        self.assertIn("1001:1001", args)
        self.assertEqual(args[-4:], [
            "localhost/crypto101-book:latest", "printf", "%s", "a value with spaces",
        ])

    def test_linux_defaults_to_podman_with_user_mapping(self):
        self.env["BOOK_TEST_OS"] = "Linux"
        args = self.invoke("run", "id")
        self.assertEqual(Path(args[0]).name, "podman")
        self.assertIn("--userns=keep-id:uid=1001,gid=1001", args)
        self.assertIn(f"{self.project}:/repo:Z", args)

    def test_stopped_podman_falls_back_to_ready_apple(self):
        self.env["BOOK_TEST_PODMAN_READY"] = "0"
        args = self.invoke("run", "id")
        self.assertEqual(Path(args[0]).name, "container")
        self.assertIn(f"{os.getuid()}:{os.getgid()}", args)

    def test_run_prefers_runtime_with_existing_image(self):
        self.env["BOOK_TEST_PODMAN_IMAGE"] = "0"
        args = self.invoke("run", "id")
        self.assertEqual(Path(args[0]).name, "container")

    def test_build_does_not_require_an_existing_image(self):
        self.env["BOOK_TEST_PODMAN_IMAGE"] = "0"
        args = self.invoke("build")
        self.assertEqual(Path(args[0]).name, "podman")

    def test_no_ready_runtime_gives_setup_instructions(self):
        self.env["BOOK_TEST_PODMAN_READY"] = "0"
        self.env["BOOK_TEST_CONTAINER_READY"] = "0"
        result = self.run_script("book-container", "build", env=self.env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Start Podman or Apple container", result.stderr)
        self.assertFalse(self.arguments.exists())

    def test_missing_image_gives_build_instructions(self):
        self.env["BOOK_TEST_PODMAN_IMAGE"] = "0"
        self.env["BOOK_TEST_CONTAINER_IMAGE"] = "0"
        result = self.run_script("book-container", "run", "id", env=self.env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("with image localhost/crypto101-book:latest", result.stderr)
        self.assertIn("build", result.stderr)
        self.assertFalse(self.arguments.exists())

    def test_explicit_runtime_bypasses_detection(self):
        self.env["BOOK_CONTAINER_RUNTIME"] = "podman"
        self.env["BOOK_TEST_PODMAN_READY"] = "0"
        self.env["BOOK_TEST_PODMAN_IMAGE"] = "0"
        args = self.invoke("run", "id")
        self.assertEqual(Path(args[0]).name, "podman")

    def test_podman_can_be_selected_on_macos(self):
        self.env["BOOK_CONTAINER_RUNTIME"] = "podman"
        args = self.invoke("run", "id")
        self.assertEqual(Path(args[0]).name, "podman")
        self.assertIn(f"{self.project}:/repo", args)
        self.assertNotIn(f"{self.project}:/repo:Z", args)
        self.assertEqual(
            Path(str(self.arguments) + ".auth").read_text(),
            str(self.project / "containers/public-registry-auth.json"),
        )

    def test_explicit_registry_auth_is_preserved(self):
        self.env["BOOK_CONTAINER_RUNTIME"] = "podman"
        self.env["REGISTRY_AUTH_FILE"] = "/custom/private-registry-auth.json"
        self.invoke("build")
        self.assertEqual(
            Path(str(self.arguments) + ".auth").read_text(),
            "/custom/private-registry-auth.json",
        )

    def test_build_uses_shared_recipe_and_selected_image(self):
        self.env["BOOK_CONTAINER_IMAGE"] = "localhost/crypto101-test:custom"
        args = self.invoke("build")
        self.assertEqual(args[1:], [
            "build", "--tag", "localhost/crypto101-test:custom", "--file",
            str(self.project / "containers/Containerfile"),
            str(self.project / "containers"),
        ])

    def test_runtime_failure_is_propagated_without_fallback(self):
        self.env["BOOK_TEST_EXIT"] = "42"
        result = self.run_script("book-container", "run", "id", env=self.env)
        self.assertEqual(result.returncode, 42)
        self.assertEqual(Path(json.loads(self.arguments.read_text())[0]).name, "podman")

    def test_invalid_invocations_do_not_start_runtime(self):
        for args in ((), ("run",), ("build", "unexpected"), ("unknown",)):
            with self.subTest(args=args):
                result = self.run_script("book-container", *args, env=self.env)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.arguments.exists())


@unittest.skipUnless(shutil.which("msgcmp") and shutil.which("msgfmt"),
                     "GNU gettext is required")
class TranslationTests(ProjectTest):
    HEADER = (
        'msgid ""\nmsgstr ""\n'
        '"Project-Id-Version: Crypto101 test\\n"\n'
        '"PO-Revision-Date: 2026-10-27 00:00+0000\\n"\n'
        '"Last-Translator: Test\\n"\n'
        '"Language-Team: French\\n"\n'
        '"Language: fr\\n"\n'
        '"MIME-Version: 1.0\\n"\n'
        '"Content-Type: text/plain; charset=UTF-8\\n"\n'
        '"Content-Transfer-Encoding: 8bit\\n"\n'
        '"Plural-Forms: nplurals=2; plural=(n > 1);\\n"\n\n'
    )

    def setUp(self):
        super().setUp()
        self.copy_script("check-translations")
        self.catalog_dir = self.project / "src/locale/fr/LC_MESSAGES"
        self.catalog_dir.mkdir(parents=True)
        (self.project / "chapter.pot").write_text(
            self.HEADER + 'msgid "Hello"\nmsgstr ""\n'
        )
        (self.project / "Makefile").write_text(
            'gettext:\n\tmkdir -p "$(BUILDDIR)/gettext"\n'
            '\tcp chapter.pot "$(BUILDDIR)/gettext/chapter.pot"\n'
        )

    def test_complete_catalog_passes(self):
        (self.catalog_dir / "chapter.po").write_text(
            self.HEADER + 'msgid "Hello"\nmsgstr "Bonjour"\n'
        )
        result = self.run_script("check-translations", "fr")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_incomplete_or_stale_catalogs_fail(self):
        for entry in (
            'msgid "Hello"\nmsgstr ""\n',
            '#, fuzzy\nmsgid "Hello"\nmsgstr "Bonjour"\n',
            'msgid "Previous text"\nmsgstr "Ancien texte"\n',
        ):
            with self.subTest(entry=entry):
                (self.catalog_dir / "chapter.po").write_text(self.HEADER + entry)
                result = self.run_script("check-translations", "fr")
                self.assertNotEqual(result.returncode, 0, result.stdout)

    def test_missing_chapter_catalog_fails(self):
        result = self.run_script("check-translations", "fr")
        self.assertNotEqual(result.returncode, 0)

    def test_no_extracted_templates_fails(self):
        (self.project / "Makefile").write_text('gettext:\n\t@true\n')
        result = self.run_script("check-translations", "fr")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No source message templates", result.stderr)


@unittest.skipUnless(shutil.which("sphinx-build") and shutil.which("rsvg-convert"),
                     "Sphinx and librsvg are required")
class FigureConversionTests(ProjectTest):
    def test_same_basename_figures_remain_distinct_in_latex(self):
        (self.project / "conf.py").write_text(
            f'import sys\nsys.path.insert(0, {str(ROOT / "src")!r})\n'
            'extensions = ["unique_rsvgconverter"]\n'
            'master_doc = "index"\nproject = "Figure regression"\n'
        )
        (self.project / "index.rst").write_text(
            'Figures\n=======\n\n'
            '.. image:: OAEP/Diagram.svg\n\n'
            '.. image:: Dual_EC_DRBG/Diagram.svg\n'
        )
        for directory, color in (("OAEP", "red"), ("Dual_EC_DRBG", "blue")):
            (self.project / directory).mkdir()
            (self.project / directory / "Diagram.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="30" height="30">'
                f'<rect width="30" height="30" fill="{color}"/></svg>'
            )
        output = self.project / "output"
        # Check a clean parallel build and an incremental rebuild. The old
        # converter overwrites one figure and only copies a single PDF.
        for attempt in range(2):
            with self.subTest(attempt=attempt):
                result = subprocess.run(
                    ["sphinx-build", "-W", "-a", "-j", "2", "-b", "latex",
                     str(self.project), str(output)],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                pdfs = list(output.glob("Diagram*.pdf"))
                self.assertEqual(len(pdfs), 2)
                self.assertNotEqual(pdfs[0].read_bytes(), pdfs[1].read_bytes())


if __name__ == "__main__":
    unittest.main()
