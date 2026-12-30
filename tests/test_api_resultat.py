"""Enregistrement anonyme des parties (site/api/resultat.js), exécuté sous Node avec une base simulée."""

import json
import shutil
import subprocess

import pytest

from pipelines.commun import RACINE

LEVIERS = {f"l{i}": {"options": ["a", "b"]} for i in range(12)}


def _envoyer(tmp_path, corps):
    shutil.copy(RACINE / "site" / "api" / "resultat.js", tmp_path / "resultat.mjs")
    source = (tmp_path / "resultat.mjs").read_text(encoding="utf-8").replace("./_leviers.js", "./_leviers.mjs")
    (tmp_path / "resultat.mjs").write_text(source, encoding="utf-8")
    (tmp_path / "_leviers.mjs").write_text(
        f'export const VERSION = "test"; export const LEVIERS = {json.dumps(LEVIERS)}; export const THEMES = ["t"];', encoding="utf-8")
    (tmp_path / "essai.mjs").write_text(f"""
        process.env.DATABASE_URL = "postgres://u:p@base.test/db"; delete process.env.VERCEL_ENV;
        const envois = []; globalThis.fetch = async (u, o) => {{ envois.push(JSON.parse(o.body)); return {{ok: true, json: async () => ({{}})}}; }};
        const {{default: h}} = await import("./resultat.mjs");
        let code; const res = {{setHeader() {{}}, status(c) {{ code = c; return this; }}, json() {{ return this; }}, end() {{ return this; }}}};
        await h({{method: "POST", headers: {{}}, body: {json.dumps(corps)}}}, res);
        console.log(JSON.stringify({{code, params: envois.at(-1)?.params}}));
    """, encoding="utf-8")
    r = subprocess.run(["node", "essai.mjs"], cwd=tmp_path, capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


@pytest.mark.skipif(shutil.which("node") is None, reason="node absent")
def test_questions_passees_enregistrees_et_nettoyees(tmp_path):
    choix = {f"l{i}": "a" for i in range(4)}
    r = _envoyer(tmp_path, {"choix": choix, "themes": {"t": 1}, "decisions": 10,
                            "passes": ["l0", "inconnu", *[f"l{i}" for i in range(4, 10)], "l9"]})
    assert r["code"] == 204
    assert json.loads(r["params"][1]) == choix
    assert json.loads(r["params"][4]) == [f"l{i}" for i in range(4, 10)]  # l0 a une réponse, « inconnu » est écarté


@pytest.mark.skipif(shutil.which("node") is None, reason="node absent")
def test_partie_trop_courte_refusee_et_ancien_format_accepte(tmp_path):
    assert _envoyer(tmp_path, {"choix": {"l0": "a"}, "passes": ["l1"]})["code"] == 400
    ancien = _envoyer(tmp_path, {"choix": {f"l{i}": "b" for i in range(10)}})
    assert ancien["code"] == 204 and json.loads(ancien["params"][4]) == []
