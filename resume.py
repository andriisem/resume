#!/usr/bin/env python3
"""Build resume PDF variants from a single LaTeX source."""

from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

LATEX_FILE = "resume.tex"

XELATEX_ARGS = (
    "xelatex",
    "-interaction=nonstopmode",
    "-halt-on-error",
)


@dataclass(frozen=True)
class Variant:
    jobname: str
    hide_contacts: bool = False


VARIANTS: dict[str, Variant] = {
    "full": Variant("AndriiSemko"),
    "no-contacts": Variant("AndriiSemko-no-contacts", hide_contacts=True),
}


def latex_input(*, hide_contacts: bool) -> str:
    if hide_contacts:
        return rf"\PassOptionsToClass{{hidecontacts}}{{resume}}\input{{{LATEX_FILE}}}"
    return LATEX_FILE


def build_variant(variant: Variant) -> None:
    cmd = [
        *XELATEX_ARGS,
        f"-jobname={variant.jobname}",
        latex_input(hide_contacts=variant.hide_contacts),
    ]

    for pass_number in (1, 2):
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(result.stdout)
            print(result.stderr, file=sys.stderr)
            raise subprocess.CalledProcessError(
                result.returncode,
                cmd,
                output=result.stdout,
                stderr=result.stderr,
            )

    print(f"Built {variant.jobname}.pdf")


def clean_artifacts() -> None:
    for suffix in (".aux", ".log", ".out"):
        for path in Path(".").glob(f"*{suffix}"):
            path.unlink(missing_ok=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build resume PDF variants from resume.tex",
    )
    parser.add_argument(
        "--variant",
        choices=["all", *VARIANTS],
        default="all",
        help="which PDF to build (default: all)",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="keep LaTeX auxiliary files after build",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    selected = VARIANTS.values() if args.variant == "all" else [VARIANTS[args.variant]]

    try:
        for variant in selected:
            build_variant(variant)
    except subprocess.CalledProcessError:
        return 1

    if not args.no_clean:
        clean_artifacts()

    return 0


if __name__ == "__main__":
    sys.exit(main())
