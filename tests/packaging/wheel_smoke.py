"""Smoke-test an installed wheel from outside the source checkout."""

from __future__ import annotations

import importlib.metadata
import os
from pathlib import Path
import shutil
import subprocess
import sys

import khmermorph
from khmermorph.api import default_lexicon_path


def is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
    except ValueError:
        return False
    return True


def main() -> None:
    project_root = Path(os.environ["PROJECT_ROOT"]).resolve()
    working_directory = Path.cwd().resolve()
    environment_root = Path(sys.prefix).resolve()
    module_path = Path(khmermorph.__file__).resolve()

    if is_relative_to(working_directory, project_root):
        raise AssertionError("Wheel smoke tests must run outside the source checkout")
    if not is_relative_to(module_path, environment_root):
        raise AssertionError(
            f"Imported package is outside the clean virtual environment: {module_path}"
        )
    if is_relative_to(module_path, project_root):
        raise AssertionError(
            f"Imported package came from the source checkout: {module_path}"
        )

    distribution = importlib.metadata.distribution("khmermorph")
    installed_version = distribution.version
    if khmermorph.__version__ != installed_version:
        raise AssertionError(
            f"Package version {khmermorph.__version__} does not match installed metadata {installed_version}"
        )

    distribution_files = {
        Path(str(path)).as_posix() for path in distribution.files or ()
    }
    expected_modules = {
        "khmermorph/__init__.py",
        "khmermorph/api.py",
        "khmermorph/cli.py",
        "khmermorph/core.py",
        "khmermorph/exports.py",
    }
    missing_modules = expected_modules - distribution_files
    if missing_modules:
        raise AssertionError(
            f"Wheel is missing package modules: {sorted(missing_modules)}"
        )

    bundled_lexicon = any(
        path.endswith("lexicon/lexicon_v0.1.jsonl") for path in distribution_files
    )
    if bundled_lexicon:
        raise AssertionError(
            "The wheel must not bundle the lexicon while redistribution rights are unresolved"
        )

    entry_points = {
        (entry_point.group, entry_point.name, entry_point.value)
        for entry_point in distribution.entry_points
    }
    expected_entry_point = ("console_scripts", "khmermorph", "khmermorph.cli:main")
    if expected_entry_point not in entry_points:
        raise AssertionError("Wheel is missing the khmermorph console entry point")

    command = shutil.which("khmermorph")
    if command is None or not is_relative_to(Path(command).resolve(), environment_root):
        raise AssertionError(
            "Installed khmermorph console command is not on the venv PATH"
        )
    help_result = subprocess.run(
        [command, "--help"],
        cwd=working_directory,
        check=False,
        capture_output=True,
        text=True,
    )
    if help_result.returncode != 0 or "usage: khmermorph" not in help_result.stdout:
        raise AssertionError(
            "Installed khmermorph --help failed:\n"
            f"stdout:\n{help_result.stdout}\nstderr:\n{help_result.stderr}"
        )

    print(f"Imported khmermorph {installed_version} from {module_path}")
    print("Installed CLI entry point and --help passed")
    print(
        "Default lexicon is excluded from the wheel (redistribution rights unresolved)"
    )

    lexicon_path = default_lexicon_path()
    if lexicon_path.is_file():
        validation = subprocess.run(
            [command, "validate"],
            cwd=working_directory,
            check=False,
            capture_output=True,
            text=True,
        )
        if validation.returncode != 0:
            raise AssertionError(
                "Installed khmermorph validate failed with the available default lexicon:\n"
                f"stdout:\n{validation.stdout}\nstderr:\n{validation.stderr}"
            )
        print("Installed khmermorph validate passed using the bundled default lexicon")
    else:
        print(
            "Skipped default lexicon validation: lexicon data is not included in the wheel. "
            "Source-tree validation uses lexicon/lexicon_v0.1.jsonl; installed users must "
            "provide data separately when rights permit."
        )


if __name__ == "__main__":
    main()
