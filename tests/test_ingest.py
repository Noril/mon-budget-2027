from datetime import datetime, timedelta, timezone

import pytest

from pipelines import ingest
from pipelines.commun import ControleEchoue, ecrire_json

SOURCE = {"id": "s", "controles": {"colonnes": ["a", "b"], "lignes_min": 10}, "fraicheur_max_jours": 30}
MANIFESTE = {"producteur": {}}


def test_controle_nominal():
    assert ingest.controler(SOURCE, 100, {"a", "b", "c"}, MANIFESTE, 100) == []


def test_colonne_manquante_bloque():
    with pytest.raises(ControleEchoue, match="colonnes manquantes"):
        ingest.controler(SOURCE, 100, {"a"}, MANIFESTE, None)


def test_trop_peu_de_lignes_bloque():
    with pytest.raises(ControleEchoue, match="minimum attendu"):
        ingest.controler(SOURCE, 5, {"a", "b"}, MANIFESTE, None)


def test_variation_de_plus_de_20_pct_bloque():
    with pytest.raises(ControleEchoue, match="écart"):
        ingest.controler(SOURCE, 70, {"a", "b"}, MANIFESTE, 100)
    assert ingest.controler(SOURCE, 85, {"a", "b"}, MANIFESTE, 100) == []


def test_nouveau_millesime_alerte_sans_bloquer():
    # cas réel : isoc_ai_iaiu, 74 lignes pour 2025 puis 68 de plus pour 2026
    millesimes = ingest.nouveau_millesime({"2025": 74}, {"2025": 74, "2026": 68})
    assert millesimes == ["2026"]
    alertes = ingest.controler(SOURCE, 142, {"a", "b"}, MANIFESTE, 74, millesimes)
    assert len(alertes) == 1 and "2026" in alertes[0]


@pytest.mark.parametrize("apres", [
    {"2024": 100, "2025": 200},  # lignes en double sur une période connue
    {"2024": 100, "2026": 100},  # une période connue a disparu
    {"2023": 100, "2024": 100, "2025": 100},  # période ajoutée dans le passé
    {"2024": 100, "2025": 100, "2026": 300},  # nouvelle période anormalement fournie
    {"2024": 100, "2025": 100},  # aucune période nouvelle
])
def test_variation_non_expliquee_par_un_millesime(apres):
    assert ingest.nouveau_millesime({"2024": 100, "2025": 100}, apres) == []


def test_sans_colonne_de_periode_la_variation_bloque():
    assert ingest.nouveau_millesime({}, {}) == []


def test_alerte_de_fraicheur():
    vieux = (datetime.now(timezone.utc) - timedelta(days=90)).isoformat()
    alertes = ingest.controler(SOURCE, 100, {"a", "b"}, {"producteur": {"modifie_le": vieux}}, None)
    assert alertes and "90 jours" in alertes[0]


def test_date_producteur_sans_fuseau_ne_plante_pas():
    naive = (datetime.now(timezone.utc) - timedelta(days=2)).replace(tzinfo=None).isoformat()
    assert ingest.controler(SOURCE, 100, {"a", "b"}, {"producteur": {"modifie_le": naive}}, None) == []


def test_dernier_manifeste_ignore_l_ancien_format(tmp_path, monkeypatch):
    monkeypatch.setattr(ingest, "BRUT", tmp_path)
    ecrire_json(tmp_path / "s" / "20240101T000000Z" / "manifeste.json", {"fichiers": [], "recupere_le": "vieux"})
    ecrire_json(tmp_path / "s" / "20250101T000000Z" / "manifeste.json", {"ancien": True})
    assert ingest.dernier_manifeste("s")["recupere_le"] == "vieux"
    assert ingest.dernier_manifeste("inconnue") is None


def test_main_source_absente_du_catalogue(monkeypatch, capsys):
    monkeypatch.setattr(ingest, "charger_catalogue", lambda: {})
    assert ingest.main(["fantome"]) == 1
    assert "absente du catalogue" in capsys.readouterr().err
