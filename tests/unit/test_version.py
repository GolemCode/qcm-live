"""Version de l'application (INS-04, INS-05) : lue dans pyproject.toml."""

from __future__ import annotations

import pytest

from config import version

PYPROJECT = '[project]\nname = "x"\n\n[tool.qcm]\nincrement = 13\nlettered = ["D"]\n'


def test_label_comes_from_the_increment_of_pyproject():
    assert version.label_from(PYPROJECT) == "inc-13"


def test_label_of_the_working_copy_is_the_declared_increment():
    assert version.label() == version.label_from(version.PYPROJECT.read_text(encoding="utf-8"))
    assert version.label().startswith("inc-")


def test_a_pyproject_without_increment_is_refused():
    with pytest.raises(KeyError):
        version.label_from('[project]\nname = "x"\n')
