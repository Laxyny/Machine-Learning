"""
Test de l'interface Streamlit sans navigateur (streamlit.testing.v1.AppTest) — Jour 4, étape 4.5.f (bonus).

Cas testé : l'API n'est pas joignable -> l'interface affiche un message clair et ne plante pas.
"""
from __future__ import annotations

from pathlib import Path

import pytest

APP = str(Path(__file__).resolve().parents[1] / "webapp" / "app.py")


# 4.5.f — (bonus) API arrêtée : l'interface affiche un message clair et ne plante pas
def test_webapp_api_arretee(monkeypatch):
    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("API_URL", "http://127.0.0.1:9")   # port où rien n'écoute
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert any("injoignable" in e.value for e in at.error)
