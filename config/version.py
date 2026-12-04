"""Version de l'application (INS-04, INS-05) : l'incrément livré, `[tool.qcm] increment` de
`pyproject.toml`. Ce fichier est dans l'archive de l'installation comme dans une copie de
travail : aucun git, aucun réseau, aucun fichier de plus."""

from __future__ import annotations

import tomllib
from functools import cache
from pathlib import Path

PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


def label_from(text: str) -> str:
    """`inc-<n>`, d'après le texte d'un pyproject.toml."""
    return f"inc-{tomllib.loads(text)['tool']['qcm']['increment']}"


@cache
def label() -> str:
    return label_from(PYPROJECT.read_text(encoding="utf-8"))
