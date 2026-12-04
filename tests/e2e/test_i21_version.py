"""Incrément 21 (ticket #29) : la version installée est visible.

- INS-04 : « QCM Live inc-<n> » en pied de page de l'espace enseignant et de sa page de
  connexion, jamais au tableau ni sur le téléphone ; la version est lue dans pyproject.toml.
- INS-05 : `qcm-live --version` l'affiche sur une ligne, depuis l'application installée par
  install.sh à partir d'une archive sans historique git.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from tests.e2e.classroom_ui import REPO
from tests.e2e.test_i13_install import ACCOUNT, archive, command, install, installed_env

PYPROJECT = (REPO / "pyproject.toml").read_text(encoding="utf-8")
_found = re.search(r"^increment = (\d+)", PYPROJECT, re.M)
assert _found
INCREMENT = _found.group(1)
LABEL = f"inc-{INCREMENT}"
TEXT = f"QCM Live {LABEL}"


@pytest.mark.spec("INS-04")
def test_version_is_in_the_footer_of_the_teacher_space(teacher_page: Page, live_server):
    expect(teacher_page.get_by_role("contentinfo")).to_have_text(TEXT)
    for path in ("/prof/groupes/", "/prof/qcm/", "/prof/questions/"):
        teacher_page.goto(live_server.url + path)
        expect(teacher_page.get_by_role("contentinfo")).to_have_text(TEXT)


@pytest.mark.spec("INS-04")
def test_version_is_on_the_login_page(page: Page, live_server):
    page.goto(f"{live_server.url}/prof/connexion/")
    expect(page.get_by_role("contentinfo")).to_have_text(TEXT)


@pytest.mark.spec("INS-04")
def test_version_is_never_on_the_board_nor_the_phone(page: Page, live_server, new_phone):
    phone = new_phone()
    phone.goto(live_server.url + "/")
    expect(phone.get_by_label("Code de session")).to_be_visible()
    assert LABEL not in phone.content()
    assert phone.get_by_role("contentinfo").count() == 0
    page.goto(live_server.url + "/")
    assert LABEL not in page.content()


@pytest.mark.spec("INS-04")
@pytest.mark.spec("INS-05")
def test_installed_app_tells_the_version_of_its_archive(tmp_path: Path):
    # Archive sans git dont pyproject.toml dit « inc-13 » : l'application installée le dit,
    # et non la version de l'arbre de travail.
    older = PYPROJECT.replace(f"increment = {INCREMENT}", "increment = 13", 1)
    package = archive(tmp_path, "main.tar.gz", extra={"pyproject.toml": older})
    home = tmp_path / "maison"
    home.mkdir()
    install(home, package, **ACCOUNT)

    result = subprocess.run(
        [str(command(home)), "--version"],
        env=installed_env(home, "true"),
        cwd=home,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == "qcm-live inc-13\n"
    assert not (home / ".local" / "share" / "qcm-live" / "app" / ".git").exists()
