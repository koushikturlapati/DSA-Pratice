#!/usr/bin/env python3
"""Run sample cases for the repository's Python solutions."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SAMPLES: dict[str, list[tuple[str, str]]] = {
    "71,A.py,": [("4\nword\nlocalization\ninternationalization\npneumonoultramicroscopicallylongword\n", "word\nl10n\ni18n\np33d\n")],
    "codeforces 4,A.py": [("8\n", "YES\n")],
    "Codeforces/1A/Theatre_Square.py": [("6 6 4\n", "4\n")],
    "Codeforces/4A/Watermelon.py": [("8\n", "YES\n")],
    "Codeforces/59A/Word.py": [("maTRIx\n", "MATRIX\n")],
    "Codeforces/69A/Young_Physicist.py": [("3\n3 1 7\n-5 -1 -3\n2 0 -4\n", "YES\n")],
    "Codeforces/71A/Way_Too_Long_Words.py": [("4\nword\nlocalization\ninternationalization\npneumonoultramicroscopicallylongword\n", "word\nl10n\ni18n\np33d\n")],
    "Codeforces/110A/Nearly_Lucky_Number.py": [("47\n", "YES\n")],
    "Codeforces/116A/Tram.py": [("4\n0 3\n2 5\n4 2\n0 0\n", "6\n")],
    "Codeforces/158A/Next_Round.py": [("8 5\n10 9 8 7 7 7 5 5\n", "6\n")],
    "Codeforces/158B/Taxi.py": [("5\n1 2 4 3 3\n", "4\n")],
    "Codeforces/236A/Boy_or_Girl.py": [("wjmzbmr\n", "CHAT WITH HER\n")],
    "Codeforces/263A/Beautiful_Matrix.py": [("0 0 0 0 0\n0 0 0 0 0\n0 0 1 0 0\n0 0 0 0 0\n0 0 0 0 0\n", "0\n")],
    "Codeforces/266A/Stones_on_the_Table.py": [("3\nRRG\n", "1\n")],
    "Codeforces/266B/Queue_at_the_School.py": [("5 1\nBGGBG\n", "GBGGB\n")],
    "Codeforces/281A/Word_Capitalization.py": [("konjac\n", "Konjac\n")],
    "Codeforces/282A/Bit++.py": [("3\nX++\n++X\n--X\n", "1\n")],
    "230/A - Dragons/solution.py": [
        ("2 2\n1 99\n100 0\n", "YES\n"),
        ("10 1\n100 100\n", "NO\n"),
    ],
}


def discover_solutions() -> set[str]:
    paths = set((ROOT / "Codeforces").glob("*/*.py"))
    paths.update((ROOT / "230").glob("*/solution.py"))
    paths.update(path for path in ROOT.glob("*.py"))
    paths.add(ROOT / "71,A.py,")
    return {path.relative_to(ROOT).as_posix() for path in paths if path.is_file()}


def check_structure() -> list[str]:
    errors: list[str] = []

    for folder in sorted((ROOT / "Codeforces").iterdir()):
        if folder.is_dir() and not any(folder.glob("*.py")):
            errors.append(f"{folder.relative_to(ROOT)} has no Python solution")

    for folder in sorted((ROOT / "230").iterdir()):
        if not folder.is_dir():
            continue
        for required in ("solution.py", "README.md"):
            if not (folder / required).is_file():
                errors.append(f"{folder.relative_to(ROOT)} is missing {required}")

    return errors


def check_samples(solution_paths: set[str]) -> tuple[list[str], int]:
    errors: list[str] = []
    sample_count = 0

    for missing in sorted(solution_paths - SAMPLES.keys()):
        errors.append(f"{missing} has no sample case configured")
    for stale in sorted(SAMPLES.keys() - solution_paths):
        errors.append(f"sample case points to missing solution: {stale}")

    for relative_path in sorted(solution_paths & SAMPLES.keys()):
        for sample_input, expected in SAMPLES[relative_path]:
            sample_count += 1
            try:
                result = subprocess.run(
                    [sys.executable, relative_path],
                    cwd=ROOT,
                    input=sample_input,
                    text=True,
                    capture_output=True,
                    timeout=5,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                errors.append(f"{relative_path} timed out on a sample case")
                break

            if result.returncode != 0:
                detail = result.stderr.strip().splitlines()
                reason = detail[-1] if detail else f"exit status {result.returncode}"
                errors.append(f"{relative_path} failed to run: {reason}")
                break
            if result.stdout.strip() != expected.strip():
                errors.append(
                    f"{relative_path} produced {result.stdout.strip()!r}; "
                    f"expected {expected.strip()!r}"
                )
                break

    return errors, sample_count


def main() -> int:
    errors = check_structure()
    solution_paths = discover_solutions()
    sample_errors, sample_count = check_samples(solution_paths)
    errors.extend(sample_errors)

    if errors:
        print("CI checks failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Checked folder structure and {sample_count} sample case(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
