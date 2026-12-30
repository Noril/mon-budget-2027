"""Jeu de cartes façon « Reigns » : un dilemme par carte, glisser à gauche ou à droite, un programme se forme.

    uv run python -m outils.jeu              # valide chiffrage/cartes.yaml, écrit build/jeu.html
    uv run python -m outils.jeu --valider

Les cartes (chiffrage/cartes.yaml) fixent les leviers du simulateur (chiffrage/simulateur.yaml) ; les montants, la
trajectoire de dette et la proximité avec les candidats sont ceux du simulateur (outils/simulateur.py).
"""

from __future__ import annotations

import argparse
import json
import sys

import yaml

from outils import theme
from pipelines.commun import RACINE

from .simulateur import COMMUN_CSS, COMMUN_JS, ECART_JS, donnees, json_pour_script, lire_leviers, remplir

CARTES = RACINE / "chiffrage" / "cartes.yaml"
MIN_QUESTIONS_THEME = 2
MIN_QUESTIONS_PARTIE = 10  # questions de base au minimum pour lancer une partie
POIDS_FAVORI = 2  # un thème étoilé compte double dans la proximité
MIN_POSITIONS = 3  # un candidat n'est classé que s'il a une position sur au moins 3 questions jouées
SORTIE = RACINE / "build" / "jeu.html"


def lire_cartes() -> dict:
    return yaml.safe_load(CARTES.read_text(encoding="utf-8"))


def valider(doc: dict | None = None) -> list[str]:
    if not CARTES.exists():
        return []
    doc = doc or lire_cartes()
    leviers = {l["id"]: l for l in lire_leviers()["leviers"]}
    persos = {p["id"] for p in doc.get("personnages", [])}
    cartes = doc.get("cartes", [])
    ids = [c.get("id") for c in cartes]
    erreurs = [f"cartes.yaml : carte « {i} » en double" for i in sorted({i for i in ids if ids.count(i) > 1})]
    if cartes and cartes[0].get("suite_seulement"):
        erreurs.append("cartes.yaml : la première carte ne peut pas être une suite")
    for c in cartes:
        ou = f"cartes.yaml:{c.get('id')}"
        for champ in ("id", "personnage", "levier", "texte", "gauche", "droite"):
            if champ not in c:
                erreurs.append(f"{ou} : champ « {champ} » manquant")
        if c.get("personnage") not in persos:
            erreurs.append(f"{ou} : personnage inconnu « {c.get('personnage')} »")
        l = leviers.get(c.get("levier"))
        if l is None:
            erreurs.append(f"{ou} : levier inconnu « {c.get('levier')} »")
            continue
        for cote in ("gauche", "droite"):
            choix = c.get(cote) or {}
            if not choix.get("libelle"):
                erreurs.append(f"{ou} : {cote} sans libellé")
            if l["type"] == "choix":
                if choix.get("option") not in {o["id"] for o in l["options"]}:
                    erreurs.append(f"{ou} : {cote} renvoie à une option inconnue « {choix.get('option')} »")
            elif not isinstance(choix.get("valeur"), (int, float)) or not l["curseur"]["min"] <= choix["valeur"] <= l["curseur"]["max"]:
                erreurs.append(f"{ou} : {cote} demande une valeur dans les bornes du curseur")
            if (s := choix.get("suite")) and s not in ids:
                erreurs.append(f"{ou} : suite inconnue « {s} »")
    erreurs += valider_themes(doc, leviers)
    return erreurs


def valider_themes(doc: dict, leviers: dict) -> list[str]:
    """Chaque carte principale appartient à un et un seul thème ; chaque thème a au moins MIN_QUESTIONS_THEME questions."""
    themes = doc.get("themes", [])
    if not themes:
        return ["cartes.yaml : section « themes » absente"]
    erreurs = []
    dans = [l for t in themes for l in t.get("leviers", [])]
    erreurs += [f"cartes.yaml : levier « {l} » dans plusieurs thèmes" for l in sorted({l for l in dans if dans.count(l) > 1})]
    erreurs += [f"cartes.yaml : thème « {t['id']} » : levier inconnu « {l} »" for t in themes for l in t.get("leviers", []) if l not in leviers]
    racines = {c["levier"] for c in doc.get("cartes", []) if not c.get("suite_seulement")}
    erreurs += [f"cartes.yaml : la carte principale du levier « {l} » n'appartient à aucun thème" for l in sorted(racines - set(dans))]
    erreurs += [f"cartes.yaml : thème « {t['id']} » sans carte principale pour « {l} »" for t in themes for l in t["leviers"] if l not in racines]
    for t in themes:
        if len(t.get("leviers", [])) < MIN_QUESTIONS_THEME:
            erreurs.append(f"cartes.yaml : thème « {t['id']} » : moins de {MIN_QUESTIONS_THEME} questions")
    return erreurs


ACCORD_JS = ECART_JS + r"""
const defaut = l => l.type === "choix" ? l.options.find(o => o.defaut).id : 0;
// Proximité avec un programme : moyenne pondérée, sur les leviers joués, de 1 − écart entre le choix du joueur et celui
// du programme (1 = même choix, 0,5 = option voisine, 0 = plus loin). Seuls comptent les leviers où le programme a une position ET que le joueur a vus (poids[levier] > 0) ;
// un levier non joué n'est jamais compté. Sans poids, tous les leviers du programme comptent (simulateur, partage ancien).
function accord(c, choix, poids) {
  let s = 0, n = 0, k = 0;
  for (const l of D.leviers) {
    if (!(l.id in c.choix)) continue;
    const w = poids ? (poids[l.id] || 0) : 1; if (!w) continue;
    const v = choix[l.id] ?? defaut(l); n++; k += w;
    s += w * (1 - ecart(l, c.choix[l.id], v));
  }
  return {pct: k ? 100 * s / k : 0, n};
}"""

PAGE = r"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Élysée 2027 : le jeu du budget</title><style>
__THEME__
*{box-sizing:border-box}html,body{height:100%;overscroll-behavior:none}body{font-size:16px;line-height:1.45}
#app{max-width:440px;margin:0 auto;min-height:100%;display:flex;flex-direction:column;padding:14px 16px 20px}
.jauges{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.jauge{text-align:center;font-size:.75rem;color:var(--muted)}.jauge .ic{font-size:1.4rem;display:block}
.jauge .val{font-weight:700;color:var(--fg);font-variant-numeric:tabular-nums;font-size:.95rem}
.piste{position:relative;height:10px;border-radius:4px;background:var(--line);margin:4px 0;overflow:hidden}
.piste i{position:absolute;top:0;bottom:0;border-radius:4px;transition:all .35s}
.piste b{position:absolute;top:-2px;bottom:-2px;width:2px;background:var(--muted)}
.apercu{height:14px;font-size:.72rem;font-weight:700}
#table{flex:1 0 auto;display:flex;align-items:center;justify-content:center;position:relative;min-height:400px;margin-top:10px;touch-action:none}
.carte{position:relative;width:100%;max-width:380px;background:var(--card);border:1px solid var(--line);border-radius:4px;
  box-shadow:0 8px 30px #0002;padding:18px 18px 22px;user-select:none;cursor:grab;will-change:transform}
.passer{touch-action:manipulation}
.carte.anim{transition:transform .3s ease,opacity .3s}
.choix-haut{display:flex;justify-content:space-between;gap:8px;min-height:44px;font-weight:700;font-size:.95rem}
.choix-haut span{opacity:0;transition:opacity .1s;max-width:48%}.choix-haut .d{text-align:right}
.perso{font-size:4.2rem;text-align:center;line-height:1;margin:6px 0}
.nom{text-align:center;font-weight:700;margin-bottom:10px}
.texte{font-size:1.1rem;text-align:center;min-height:5.5em}
.boutons,.impacts{display:grid;grid-template-columns:1fr 1fr;gap:10px}.boutons{margin-top:14px}
.impacts{margin-top:8px;padding-top:8px;border-top:1px dashed var(--line);text-align:center}
.boutons button{font:inherit;font-weight:700;font-size:.85rem;padding:10px;border-radius:4px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
__COMMUN_CSS__
.impact{display:block;font-size:.8rem;color:var(--muted);font-variant-numeric:tabular-nums}
.passer{display:block;width:100%;font:inherit;font-size:.85rem;margin-top:10px;padding:9px;border:1px dashed var(--line);border-radius:4px;background:none;color:var(--muted);cursor:pointer}
.passer:hover{color:var(--fg);border-color:var(--muted)}.passer small{display:block;font-size:.75rem}
.bas{display:flex;justify-content:space-between;color:var(--muted);font-size:.8rem;margin-top:10px}
.bas a{color:var(--acc)}
.fin h1{font-size:clamp(2.4rem,9vw,3.4rem);margin:.5em 0 .1em;display:inline-block}.fin .kpi{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:10px 0}
.fin .gros{font-family:var(--titre);font-size:2.4rem;font-weight:800;line-height:1;font-variant-numeric:tabular-nums}.petit{color:var(--muted);font-size:.8rem}
.fin ul{padding-left:18px;margin:.3em 0}.fin li{margin:3px 0}.neg{color:var(--neg)}.pos{color:var(--pos)}
.contrib{display:block;margin:16px 0 0;font-size:.9rem;color:var(--muted)}.contrib input{margin-right:6px;transform:scale(1.2)}
.partager{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:14px 0 4px}
.fin button.principal{background:var(--acc);color:#fff;border-color:var(--acc)}
.partage-recu{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--acc);padding:10px 12px;margin:14px 0 0}
.fin button,.fin a.bt{display:inline-block;font:inherit;padding:10px 14px;border-radius:4px;border:1px solid var(--line);background:var(--card);color:var(--fg);font-weight:700;text-decoration:none;cursor:pointer;margin:4px 6px 4px 0}
.accueil{text-align:center;padding-top:6vh}.accueil h1{font-size:clamp(2.8rem,11vw,4.4rem);line-height:.92;margin:.3em 0 .35em}
.accueil p{color:var(--muted);max-width:30rem;margin-left:auto;margin-right:auto}
.accueil button{font:inherit;font-weight:700;font-size:1.05rem;padding:12px 26px;border-radius:4px;border:0;background:var(--acc);color:#fff;cursor:pointer;margin-top:14px}
.accueil button:disabled{opacity:.45;cursor:not-allowed}
.t-themes{font-size:1.3rem;margin:1.4em 0 .2em}
.themes{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px;text-align:left;margin:12px 0}
.accueil .themes .theme{display:grid;grid-template-columns:auto 1fr auto;grid-template-rows:auto auto;column-gap:10px;align-items:center;margin:0;
  padding:10px 12px;border-radius:6px;border:2px solid var(--line);background:var(--card);color:var(--fg);font-weight:400;font-size:.95rem}
.theme .em{grid-row:1/3;font-size:1.5rem}.theme .nm{font-weight:700}.theme .nb{grid-column:2;color:var(--muted);font-size:.78rem}
.theme .et{grid-row:1/3;grid-column:3;font-size:1.3rem;color:var(--acc);min-width:1.2em;text-align:center}
.accueil .themes .theme.e0{opacity:.55;border-style:dashed}.accueil .themes .theme.e1{border-color:var(--acc)}
.accueil .themes .theme.e2{border-color:var(--acc);background:color-mix(in srgb,var(--acc) 12%,var(--card))}
.resume{font-weight:700;color:var(--fg)!important}
.progression{height:6px;border-radius:3px;background:var(--line);overflow:hidden;margin:4px 0 10px}
.progression i{display:block;height:100%;width:0;background:var(--acc);transition:width .3s}
.pile{position:relative;width:120px;height:92px;margin:0 auto}
.pile span{position:absolute;inset:0;background:var(--card);border:1px solid var(--line);box-shadow:var(--ombre)}
.pile span:nth-child(1){transform:rotate(-7deg)}.pile span:nth-child(2){transform:rotate(4deg)}
.pile span:nth-child(3){transform:rotate(-1deg);border-top:6px solid var(--acc)}
.tampon{display:inline-block;font-family:var(--titre);font-weight:800;font-size:1.5rem;color:var(--acc);border:3px solid var(--acc);
  border-radius:6px;padding:.05em .45em;transform:rotate(-8deg);margin:.6rem 0 0 .2rem;opacity:.9}
@media (prefers-reduced-motion:no-preference){.tampon{animation:tamponne .45s cubic-bezier(.3,1.6,.5,1) .25s both}
  @keyframes tamponne{from{transform:rotate(-8deg) scale(1.9);opacity:0}to{transform:rotate(-8deg) scale(1);opacity:.9}}}
svg{width:100%;height:auto;display:block}.grille{stroke:var(--line)}.axe{fill:var(--muted);font-size:10px}
.barre-acc{height:6px;border-radius:3px;background:var(--acc);display:inline-block;vertical-align:middle;margin:0 6px}
</style></head><body>__ENTETE__<main id="app"></main>__PIED__
<script>
const D = __DONNEES__;
const C = __CARTES__;
const fmt = (x, s = true) => (s && x > 0 ? "+" : "") + x.toFixed(1).replace(".", ",").replace("-", "−");
const levier = id => D.leviers.find(l => l.id === id);
const perso = id => C.personnages.find(p => p.id === id);
const court = c => esc(c.nom.split(" ").slice(1).join(" "));  // déjà échappé : uniquement pour du HTML
function placer(occupees, x, y) {  // décale verticalement une étiquette qui en chevauche une autre
  let yy = y;
  while (occupees.some(o => Math.abs(o.x - x) < 70 && Math.abs(o.y - yy) < 11)) yy += 11;
  occupees.push({x, y: yy}); return yy;
}
function effet(l, v) {
  if (l.type === "choix") { const o = l.options.find(o => o.id === v); return {...o.effet, montee: o.montee}; }
  const k = (l.curseur.md_par_unite ?? 1) * v * (l.axe === "depenses" ? -1 : 1); return {central: k, bas: k, haut: k};
}
function bilan(choix) {
  let dep = 0, prel = 0, solde = 0, bas = 0, haut = 0; const par_annee = {};
  for (const l of D.leviers) {
    const e = effet(l, choix[l.id] ?? defaut(l)), m = e.montee || D.montee;
    solde += e.central; bas += e.bas; haut += e.haut;
    if (l.axe === "depenses") dep -= e.central; else prel += e.central;
    for (const a of D.annees) par_annee[a] = (par_annee[a] || 0) + e.central * (m[a] ?? 1);
  }
  let dette = D.depart.dette;
  for (const [a, h] of Object.entries(D.hypotheses)) {
    const g = (1 + h.croissance / 100) * (1 + h.inflation / 100) - 1, t = h.taux / 100, pib = D.reference.find(r => r.annee == a).pib;
    dette = dette * (1 + t) / (1 + g) - (h.solde_primaire + 100 * (par_annee[a] || 0) / pib);
  }
  return {dep, prel, solde, bas, haut, dette};
}
__ACCORD_JS__

__COMMUN_JS__
const JAUGES = [
  {id: "dette", ic: "📈", nom: "Dette 2032", min: 115, max: 175, ref: D.reference.at(-1).dette, f: b => b.dette, u: " %", mauvais: +1},
  {id: "dep", ic: "🏛️", nom: "Dépenses", min: -120, max: 120, ref: 0, f: b => b.dep, u: " Md€"},
  {id: "prel", ic: "🧾", nom: "Impôts", min: -120, max: 120, ref: 0, f: b => b.prel, u: " Md€"},
];
let envoye = false, choix = {}, file = [], vues = 0, total = 0, historique = [], bases = 0, basesVues = 0;
let passes = [];  // leviers des questions passées (« je ne sais pas ») : droit actuel dans le budget, hors proximité
// état des thèmes : 0 exclu, 1 inclus, 2 favori (★, compte double) ; tous inclus par défaut
let etatThemes = Object.fromEntries(C.themes.map(t => [t.id, 1]));
const P = __PARAMS__;
const themeDe = Object.fromEntries(C.themes.flatMap(t => t.leviers.map(l => [l, t.id])));
const racines = () => C.cartes.filter(c => !c.suite_seulement && etatThemes[themeDe[c.levier]] > 0);
// tous les leviers des thèmes choisis comptent, y compris ceux où le joueur a gardé le droit actuel, sauf les questions passées
const poidsJoues = () => Object.fromEntries(C.themes.filter(t => etatThemes[t.id] > 0)
  .flatMap(t => t.leviers.filter(l => !passes.includes(l)).map(l => [l, etatThemes[t.id] === 2 ? P.favori : 1])));
const melanger = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const SUITES_PAR_BASE = __SUITES_PAR_BASE__;
const app = document.getElementById("app");

function htmlJauges() {
  return `<div class="jauges">${JAUGES.map(j => `<div class="jauge"><span class="ic" aria-hidden="true">${j.ic}</span>${j.nom}
    <div class="piste"><b style="left:${pos(j, j.ref)}%"></b><i id="bar-${j.id}"></i></div>
    <div class="val" id="val-${j.id}"></div><div class="apercu" id="ap-${j.id}"></div></div>`).join("")}</div>`;
}
const pos = (j, v) => Math.max(0, Math.min(100, 100 * (v - j.min) / (j.max - j.min)));
function majJauges(apres) {
  const b = bilan(choix);
  for (const j of JAUGES) {
    const v = j.f(b), bar = document.getElementById("bar-" + j.id), x0 = pos(j, j.ref), x1 = pos(j, v);
    bar.style.left = Math.min(x0, x1) + "%"; bar.style.width = (Math.abs(v - j.ref) < 0.05 ? 0 : Math.max(3, Math.abs(x1 - x0))) + "%";
    bar.style.background = j.id === "dette" ? (v > j.ref + 0.05 ? "var(--neg)" : "var(--pos)") : "var(--acc)";
    document.getElementById("val-" + j.id).textContent = j.id === "dette" ? fmt(v, false) + j.u : fmt(v) + j.u;
    const ap = document.getElementById("ap-" + j.id);
    if (apres) {
      const d = j.f(bilan(apres)) - v;
      ap.textContent = Math.abs(d) < 0.05 ? "" : (d > 0 ? "▲ " : "▼ ") + fmt(Math.abs(d), false);
      ap.style.color = j.id === "dette" ? (d > 0 ? "var(--neg)" : "var(--pos)") : "var(--muted)";
    } else ap.textContent = "";
  }
}
function impact(carte, cote) {
  // effet du choix par rapport à la situation actuelle : solde 2032 et dette 2032
  const avant = bilan(choix), apres = bilan(avec(carte, cote)), ds = apres.solde - avant.solde, dd = apres.dette - avant.dette;
  const cls = x => x < -0.05 ? "neg" : x > 0.05 ? "pos" : "";
  const solde = Math.abs(ds) < 0.05 ? "sans effet" : `${fmt(ds)} Md€/an`;
  return `<span class="impact"><b class="${cls(ds)}">${solde}</b><br>${Math.abs(dd) < 0.05 ? "&nbsp;" : `dette <b class="${cls(-dd)}">${dd > 0 ? "+" : "−"}${fmt(Math.abs(dd), false)} pt</b>`}</span>`;
}
function valeur(carte, cote) { const c = carte[cote]; return "option" in c ? c.option : c.valeur; }
function avec(carte, cote) { return {...choix, [carte.levier]: valeur(carte, cote)}; }

function accueil() {
  app.innerHTML = `<div class="accueil"><div class="pile" aria-hidden="true"><span></span><span></span><span></span></div><h1>Le jeu du budget</h1>
    <p>Vous venez d'être élu·e. Chaque carte pose une question débattue par les candidats. Glissez-la à gauche ou à droite,
    ou répondez « Je ne sais pas ».
    Votre programme se construit au fil des cartes, et sa facture avec lui.</p>
    <h2 class="t-themes">Vos thèmes</h2>
    <p class="petit">Touchez un thème pour l'inclure ou l'exclure. Touchez-le une deuxième fois pour l'étoiler ★ : il comptera double pour trouver les candidats qui vous ressemblent.</p>
    <div class="themes" id="themes"></div>
    <p class="resume" id="resume" aria-live="polite"></p>
    <button id="go">Commencer</button>
    <p class="petit">Montants chiffrés avec la même méthode que les programmes des candidats (effet sur le solde public en 2032, sans
    effet de second tour). Personnages fictifs.</p></div>`;
  majThemes();
  document.getElementById("go").onclick = demarrer;
}
function majThemes() {
  const lib = ["exclu", "inclus", "favori ★"];
  document.getElementById("themes").innerHTML = C.themes.map(t => {
    const e = etatThemes[t.id], n = t.leviers.length;
    return `<button class="theme e${e}" data-id="${esc(t.id)}" aria-pressed="${e > 0}" aria-label="${esc(t.nom)} : ${lib[e]}, ${n} questions">
      <span class="em" aria-hidden="true">${esc(t.emoji)}</span><span class="nm">${esc(t.nom)}</span>
      <span class="nb">${n} questions · env. ${Math.round(n * SUITES_PAR_BASE)} cartes</span><span class="et" aria-hidden="true">${e === 2 ? "★" : e === 1 ? "✓" : ""}</span></button>`;
  }).join("");
  for (const b of document.querySelectorAll(".theme")) b.onclick = () => { etatThemes[b.dataset.id] = (etatThemes[b.dataset.id] + 1) % 3; majThemes(); };
  const n = racines().length, ok = n >= P.min, go = document.getElementById("go");
  // estimation moyenne : chaque question de base peut amener des cartes de précision selon les réponses
  const cartes = Math.round(n * SUITES_PAR_BASE);
  const minutes = Math.max(1, Math.round(cartes * 8 / 60));
  document.getElementById("resume").textContent = ok ? `${n} questions, environ ${cartes} cartes (${minutes} min environ).`
    : `${n} question${n > 1 ? "s" : ""} : choisissez encore un thème (au moins ${P.min} questions pour un résultat fiable).`;
  go.disabled = !ok;
}
function demarrer() {
  choix = {}; passes = []; historique = []; vues = 0; envoye = false; basesVues = 0;
  file = melanger(racines().map(c => c.id));
  total = bases = file.length;
  app.innerHTML = htmlTable();
  document.getElementById("annuler").onclick = e => { e.preventDefault(); annuler(); };
  suivante();
  window.scrollTo(0, 0);
}
function htmlTable() {
  return `<div class="progression" role="progressbar" aria-label="Avancement" aria-valuemin="0" aria-valuemax="100" id="progression"><i id="prog-barre"></i></div>`
    + htmlJauges() + `<div id="table"></div><div class="bas"><span id="compteur"></span><a href="#" id="annuler">↶ Carte précédente</a></div>`;
}
function annuler() {
  const h = historique.pop(); if (!h) return;
  if (!document.getElementById("table")) {  // depuis l'écran final : on retrouve la table de jeu
    app.innerHTML = htmlTable();
    document.getElementById("annuler").onclick = e => { e.preventDefault(); annuler(); };
  }
  choix = h.choix; passes = h.passes; file = h.file; vues = h.vues; total = h.total; basesVues = h.basesVues; suivante();
}
function suivante() {
  reinitGlossaire();
  majJauges();
  if (!file.length) return fin();
  const carte = C.cartes.find(c => c.id === file[0]), p = perso(carte.personnage);
  // la progression suit les questions de base : elle n'avance qu'en passant à une nouvelle question, jamais en arrière
  const pct = Math.round(100 * basesVues / bases);
  document.getElementById("prog-barre").style.width = pct + "%";
  document.getElementById("progression").setAttribute("aria-valuenow", pct);
  document.getElementById("compteur").textContent = `Question ${Math.min(basesVues + (carte.suite_seulement ? 0 : 1), bases)} / ${bases}${carte.suite_seulement ? " · précision" : ""}`;
  const t = document.getElementById("table");
  t.innerHTML = `<div class="carte" id="carte" style="border-top:6px solid ${esc(p.couleur)}">
    <div class="choix-haut"><span class="g">← ${esc(carte.gauche.libelle)}</span><span class="d">${esc(carte.droite.libelle)} →</span></div>
    <div class="perso" aria-hidden="true">${esc(p.emoji)}</div><div class="nom" style="color:${esc(p.couleur)}">${esc(p.nom)}</div>
    <div class="texte">${annoter(carte.texte)}</div>
    <div class="boutons"><button id="bg">← ${esc(carte.gauche.libelle)}</button><button id="bd">${esc(carte.droite.libelle)} →</button></div>
    <div class="impacts"><div>${impact(carte, "gauche")}</div><div>${impact(carte, "droite")}</div></div>
    <button class="passer" id="bp">Je ne sais pas${carte.suite_seulement ? "<small>garder ma réponse précédente</small>" : ""}</button></div>`;
  const el = document.getElementById("carte"), g = el.querySelector(".g"), d = el.querySelector(".d");
  let x0 = null, dx = 0;
  const montrer = () => {
    g.style.opacity = dx < -20 ? Math.min(1, -dx / 90) : 0; d.style.opacity = dx > 20 ? Math.min(1, dx / 90) : 0;
    majJauges(dx < -20 ? avec(carte, "gauche") : dx > 20 ? avec(carte, "droite") : null);
  };
  el.addEventListener("pointerdown", e => { if (e.target.closest("button, .gl")) return; x0 = e.clientX; el.setPointerCapture(e.pointerId); el.classList.remove("anim"); });
  el.addEventListener("pointermove", e => { if (x0 === null) return; dx = e.clientX - x0; el.style.transform = `translateX(${dx}px) rotate(${dx / 18}deg)`; montrer(); });
  const lacher = () => { if (x0 === null) return; x0 = null;
    if (Math.abs(dx) > 90) decider(carte, dx < 0 ? "gauche" : "droite");
    else { el.classList.add("anim"); el.style.transform = ""; dx = 0; montrer(); } };
  el.addEventListener("pointerup", lacher); el.addEventListener("pointercancel", lacher);
  document.getElementById("bg").onclick = () => decider(carte, "gauche");
  document.getElementById("bd").onclick = () => decider(carte, "droite");
  document.getElementById("bp").onclick = () => passer(carte);
  const bg = document.getElementById("bg"), bd = document.getElementById("bd");
  for (const [b, c] of [[bg, "gauche"], [bd, "droite"]]) { b.onmouseenter = () => majJauges(avec(carte, c)); b.onmouseleave = () => majJauges(); }
}
function memoriser() { historique.push({choix: {...choix}, passes: [...passes], file: [...file], vues, total, basesVues}); }
function avancer() {
  if (!file.length || !C.cartes.find(c => c.id === file[0]).suite_seulement) basesVues++;
  setTimeout(suivante, 260);
}
function passer(carte) {
  if (document.getElementById("carte").dataset.jouee) return;
  memoriser();
  const el = document.getElementById("carte"); el.dataset.jouee = 1;
  el.classList.add("anim"); el.style.transform = "translateY(60px)"; el.style.opacity = 0;
  // carte de précision : la réponse déjà donnée sur ce levier est gardée ; question de base : levier laissé au droit actuel
  if (!carte.suite_seulement) passes.push(carte.levier);
  file.shift(); vues++;
  avancer();
}
function decider(carte, cote) {
  if (document.getElementById("carte").dataset.jouee) return;  // double clic pendant l'animation
  memoriser();
  const el = document.getElementById("carte"); el.dataset.jouee = 1;
  el.classList.add("anim"); el.style.transform = `translateX(${cote === "gauche" ? -600 : 600}px) rotate(${cote === "gauche" ? -30 : 30}deg)`; el.style.opacity = 0;
  choix[carte.levier] = valeur(carte, cote);
  file.shift(); vues++;
  // pas de plafond : couper les cartes de précision ferait disparaître les positions qu'elles seules permettent
  // d'atteindre ; la longueur se règle par le choix des thèmes
  const s = carte[cote].suite; if (s) { file.unshift(s); total++; }
  avancer();
}
document.addEventListener("keydown", e => {
  const el = document.getElementById("carte"); if (!el) return;
  if (e.key === "Backspace") { e.preventDefault(); annuler(); return; }
  if (e.key === "ArrowLeft") document.getElementById("bg").click(); if (e.key === "ArrowRight") document.getElementById("bd").click();
});

function carte(b) {
  const W = 380, H = 260, m = 26, pts = D.candidats.map(c => ({...bilan(c.choix), c})); pts.push({...b, moi: true});
  const lim = Math.max(20, ...pts.flatMap(p => [Math.abs(p.dep), Math.abs(p.prel)])) * 1.1;
  const x = v => W / 2 + v / lim * (W / 2 - m), y = v => H / 2 - v / lim * (H / 2 - m);
  let s = `<line x1="${m}" x2="${W - m}" y1="${H / 2}" y2="${H / 2}" class="grille"/><line y1="8" y2="${H - 8}" x1="${W / 2}" x2="${W / 2}" class="grille"/>
    <text x="${W - m}" y="${H / 2 - 5}" text-anchor="end" class="axe">plus de dépenses →</text><text x="${m}" y="${H / 2 - 5}" class="axe">← moins</text>
    <text x="${W / 2 + 5}" y="16" class="axe">↑ plus d'impôts</text><text x="${W / 2 + 5}" y="${H - 8}" class="axe">↓ moins d'impôts</text>`;
  const occ = [];
  for (const p of [...pts].sort((a, b) => (b.moi ? 1 : 0) - (a.moi ? 1 : 0))) {
    const X = x(p.dep), Y = y(p.prel), fin = X > W - 90, ly = placer(occ, X, Y);
    s += p.moi ? `<circle cx="${X}" cy="${Y}" r="8" fill="var(--acc)" stroke="var(--card)" stroke-width="2"/><text x="${X + 11}" y="${ly + 4}" font-size="11" font-weight="700" fill="var(--acc)">Vous</text>`
      : `<circle cx="${X}" cy="${Y}" r="5" fill="${esc(p.c.couleur)}"/><text x="${X + (fin ? -7 : 7)}" y="${ly + 3}" text-anchor="${fin ? "end" : "start"}" font-size="10" fill="${esc(p.c.couleur)}">${court(p.c)}</text>`;
  }
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Carte des dépenses et des impôts : vous et les candidats">${s}</svg>`;
}
function deficit(s) {
  if (s < -0.05) return [fmt(-s, false), "Md€ de déficit en plus chaque année (2032)"];
  if (s > 0.05) return [fmt(s, false), "Md€ de déficit en moins chaque année (2032)"];
  return ["0", "sans effet net sur le déficit (2032)"];
}
function themesJoues() {
  // thèmes choisis pour la partie (inclus ou étoilés), qu'une réponse y change le droit actuel ou non
  return Object.fromEntries(C.themes.filter(t => etatThemes[t.id] > 0).map(t => [t.id, etatThemes[t.id]]));
}
function lienResultat() {
  return location.origin + location.pathname + "#r=" + encodeURIComponent(JSON.stringify(choix)) + "&t=" + encodeURIComponent(JSON.stringify(themesJoues()))
    + (passes.length ? "&p=" + encodeURIComponent(JSON.stringify(passes)) : "");
}
async function imageResultat(b, proches) {
  try { await Promise.all(['800 80px "Big Shoulders Display"', '700 30px Luciole', '400 30px Luciole'].map(f => document.fonts.load(f))); } catch (e) {}
  const c = document.createElement("canvas"); c.width = 1200; c.height = 630;
  const x = c.getContext("2d"), T = '"Big Shoulders Display", sans-serif', L = 'Luciole, sans-serif';
  x.fillStyle = "#eef0f3"; x.fillRect(0, 0, 1200, 630);
  x.fillStyle = "#1c2230"; x.font = `800 44px ${T}`; x.fillText("Mon budget 2027", 64, 92);
  x.fillStyle = "#aab3be"; x.fillRect(64, 106, 1072, 4);
  x.fillStyle = "#1c2230"; x.font = `800 84px ${T}`; x.fillText("Mon programme", 64, 208);
  x.save(); x.translate(930, 190); x.rotate(-0.14); x.strokeStyle = "#5a3e9b"; x.lineWidth = 5; x.strokeRect(0, -44, 170, 60);
  x.fillStyle = "#5a3e9b"; x.font = `800 40px ${T}`; x.fillText("A voté", 26, 2); x.restore();
  const [n, lib] = deficit(b.solde);
  x.fillStyle = "#d5dae1"; x.fillRect(70, 258, 580, 250); x.fillStyle = "#fff"; x.fillRect(64, 250, 580, 250);
  x.strokeStyle = "#d3d8df"; x.lineWidth = 2; x.strokeRect(64, 250, 580, 250);
  x.fillStyle = "#1c2230"; x.font = `800 140px ${T}`; x.fillText(n, 96, 400);
  x.fillStyle = "#505a69"; x.font = `400 24px ${L}`; x.fillText(lib, 96, 448);
  x.fillText(`Dette publique en 2032 : ${fmt(b.dette, false)} % du PIB`, 96, 482);
  x.fillStyle = "#1c2230"; x.font = `700 30px ${L}`; if (proches.length) x.fillText("Candidats les plus proches", 700, 280);
  proches.slice(0, 3).forEach((r, i) => {
    x.fillStyle = r.c.couleur; x.font = `700 30px ${L}`; x.fillText(r.c.nom, 700, 332 + i * 74);
    x.fillStyle = "#505a69"; x.font = `400 24px ${L}`; x.fillText(`${Math.round(r.pct)} % d'accord`, 700, 362 + i * 74);
  });
  x.fillStyle = "#5a3e9b"; x.font = `700 28px ${L}`; x.fillText("Et vous ? mon-budget-2027.fr/jeu", 64, 574);
  return new Promise(ok => c.toBlob(ok, "image/png"));
}
function fin(partage = false) {
  const b = bilan(choix), ref = D.reference.at(-1).dette, [n, lib] = deficit(b.solde);
  const faits = D.leviers.filter(l => (choix[l.id] ?? defaut(l)) !== defaut(l)).map(l => {
    const v = choix[l.id], e = effet(l, v).central;
    const lib = l.type === "choix" ? esc(l.options.find(o => o.id === v).libelle) : esc(`${l.question.replace(/ \?$/, "")} : ${v > 0 ? "+" : ""}${v} ${l.curseur.unite}`);
    return {lib, e};
  }).sort((a, b) => a.e - b.e);
  const poids = poidsJoues();
  const proches = D.candidats.map(c => ({c, ...accord(c, choix, poids)})).filter(r => r.n >= P.minPositions).sort((a, b) => b.pct - a.pct);
  const tj = themesJoues(), tous = Object.keys(tj).length === C.themes.length;
  const libThemes = C.themes.filter(t => t.id in tj).map(t => esc(t.nom) + (tj[t.id] === 2 ? " ★" : "")).join(", ");
  const nbQ = C.themes.filter(t => t.id in tj).reduce((s, t) => s + t.leviers.length, 0), nbP = passes.length, nbR = nbQ - nbP;
  const infoPasses = nbP ? `<p class="petit">${nbP} question${nbP > 1 ? "s" : ""} sur ${nbQ} sans réponse (« Je ne sais pas ») : le droit actuel y est conservé, sans compter dans la proximité avec les candidats.${proches.length && nbR < P.min ? " Avec si peu de réponses, cette proximité est fragile." : ""}</p>` : "";
  const lien = "simulateur.html#b=" + encodeURIComponent(JSON.stringify(choix));
  app.innerHTML = `<div class="fin">${partage ? `<p class="partage-recu">Voici le programme de quelqu'un qui a joué. <button class="principal" id="mien">Faire le mien</button></p>` : ""}
    <h1>${partage ? "Son programme" : "Votre programme"}</h1> <span class="tampon" aria-hidden="true">A voté</span>
    <div class="kpi"><div><div class="gros">${n}</div><div class="petit">${lib}<br>fourchette du solde : ${fmt(b.bas)} à ${fmt(b.haut)} Md€</div></div>
      <div><div class="gros">${fmt(b.dette, false)} %</div><div class="petit">dette publique en 2032<br>droit actuel : ${fmt(ref, false)} %</div></div></div>
    ${partage ? "" : `<p class="contrib">Vos choix sont enregistrés de façon anonyme pour les statistiques du jeu : ni adresse IP, ni cookie,
      ni identifiant (<a href="mentions-legales.html#donnees">détails</a>).</p>`}
    ${partage ? "" : `<div class="partager"><button class="principal" id="partager">Partager mon résultat</button><button id="copier">Copier le lien</button><button id="image">Télécharger l'image</button><span class="petit" id="msg-partage" role="status"></span></div>`}
    <h3>${partage ? "Ses mesures" : "Vos mesures"}</h3>${faits.length ? `<ul>${faits.map(f => `<li>${f.lib} <b class="${f.e < 0 ? "neg" : f.e > 0 ? "pos" : ""}">${fmt(f.e)} Md€</b></li>`).join("")}</ul>` : `<p class="petit">Aucun changement : le droit actuel est conservé.</p>`}
    ${infoPasses}
    <h3>Les candidats les plus proches</h3>
    <p class="petit">${tous ? "Tous les thèmes" : "Thèmes joués : " + libThemes}${Object.values(tj).includes(2) ? " (★ compte double)" : ""}.</p>${proches.length ? "" : `<p>Pas assez de réponses pour vous comparer aux candidats.</p>`}<ol>${proches.slice(0, 5).map(r => `<li><b style="color:${esc(r.c.couleur)}">${esc(r.c.nom)}</b><span class="barre-acc" style="width:${r.pct * .6}px"></span><span class="petit">${Math.round(r.pct)} % d'accord (${r.n} décisions)</span></li>`).join("")}</ol><p class="petit">Proximité sur les seules décisions budgétaires du jeu, pas sur l'ensemble des programmes : un programme se juge aussi sur ce qu'il change pour les gens, ses effets et sa faisabilité. <a href="methode.html#proximite">Comment est calculé ce pourcentage ?</a> · <a href="methode.html#criteres">Le coût n'est pas le seul critère</a>.</p>
    <h3>Positions par thème</h3>${htmlAxes(choix)}
    <h3>Dépenses et impôts</h3>${carte(b)}
    <p>${partage ? "" : `<button id="retour">↶ Revenir à la dernière carte</button>`}<button id="rejouer">${partage ? "Faire le mien" : "Rejouer"}</button><a class="bt" href="${lien}">Ajuster dans le simulateur détaillé</a></p>
    <p class="petit">Les montants donnent l'effet sur le solde public en 2032 par rapport au droit en vigueur, sans effet de second tour. La trajectoire de la dette repose sur des hypothèses tirées du World Economic Outlook du FMI (données transformées). Données du ${esc(D.genere)}.</p></div>`;
  document.getElementById("rejouer").onclick = demarrer;
  if (partage) { document.getElementById("mien").onclick = demarrer; window.scrollTo(0, 0); return; }
  document.getElementById("retour").onclick = annuler;
  if (!envoye) {  // enregistrement anonyme de la partie, une seule fois
    envoye = true;
    fetch("/api/resultat", {method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({choix, themes: themesJoues(), passes, decisions: vues})}).catch(() => {});
  }
  const msg = t => { document.getElementById("msg-partage").textContent = t; };
  const telecharger = blob => { const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "mon-budget-2027.png"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); };
  const texte = `Mon programme 2027 : ${n} ${lib.replace(" (2032)", " en 2032")}. Et vous ?`;
  document.getElementById("copier").onclick = async () => { try { await navigator.clipboard.writeText(lienResultat()); msg("Lien copié."); } catch (e) { msg(lienResultat()); } };
  document.getElementById("image").onclick = async () => { telecharger(await imageResultat(b, proches)); msg("Image téléchargée."); };
  document.getElementById("partager").onclick = async () => {
    const blob = await imageResultat(b, proches);
    const fichier = new File([blob], "mon-budget-2027.png", {type: "image/png"});
    try {
      if (navigator.canShare && navigator.canShare({files: [fichier]})) { await navigator.share({files: [fichier], title: "Mon budget 2027", text: texte + " " + lienResultat()}); return; }
      if (navigator.share) { await navigator.share({title: "Mon budget 2027", text: texte, url: lienResultat()}); return; }
    } catch (e) { if (e && e.name === "AbortError") return; }
    telecharger(blob);
    try { await navigator.clipboard.writeText(texte + " " + lienResultat()); msg("Image téléchargée et texte copié : collez-le avec l'image sur le réseau de votre choix."); }
    catch (e) { msg("Image téléchargée."); }
  };
  window.scrollTo(0, 0);
}
function resultatPartage() {
  if (!location.hash.startsWith("#r=")) return false;
  try {
    const [rc, ...reste] = location.hash.slice(3).split("&");
    const param = k => reste.find(x => x.startsWith(k + "="))?.slice(k.length + 1), rt = param("t"), rp = param("p");
    const c = JSON.parse(decodeURIComponent(rc));
    let t = {}; try { t = rt ? JSON.parse(decodeURIComponent(rt)) : {}; } catch (e) { t = {}; }
    // thèmes absents d'un lien ancien : tous inclus ; valeurs inconnues ignorées
    etatThemes = Object.fromEntries(C.themes.map(x => [x.id, rt ? ([1, 2].includes(t[x.id]) ? t[x.id] : 0) : 1]));
    let p = []; try { p = rp ? JSON.parse(decodeURIComponent(rp)) : []; } catch (e) { p = []; }
    passes = Array.isArray(p) ? D.leviers.map(l => l.id).filter(i => p.includes(i) && !(i in c) && etatThemes[themeDe[i]] > 0) : [];
    choix = {};
    for (const l of D.leviers) {
      if (!(l.id in c)) continue;
      const v = c[l.id];
      if (l.type === "choix" ? l.options.some(o => o.id === v) : typeof v === "number" && v >= l.curseur.min && v <= l.curseur.max) choix[l.id] = v;
    }
    fin(true);
    return true;
  } catch (e) { return false; }
}
if (!resultatPartage()) accueil();
</script></body></html>"""


def suites_par_base(cartes: dict) -> float:
    """Nombre moyen de cartes par question de base, si l'on répond au hasard (estimation exacte sur l'arbre des suites)."""
    par_id = {c["id"]: c for c in cartes["cartes"]}

    def attendu(i: str) -> float:
        c = par_id[i]
        return 1 + sum(attendu(c[s]["suite"]) for s in ("gauche", "droite") if c[s].get("suite")) / 2

    racines = [c["id"] for c in cartes["cartes"] if not c.get("suite_seulement")]
    return round(sum(attendu(i) for i in racines) / len(racines), 2)


def rendre(d: dict, cartes: dict) -> str:
    params = {"min": MIN_QUESTIONS_PARTIE, "favori": POIDS_FAVORI, "minPositions": MIN_POSITIONS}
    return remplir(PAGE, THEME=theme.style(), ENTETE=theme.entete("jeu.html"), PIED=theme.pied(d["genere"]), COMMUN_JS=COMMUN_JS,
                   ACCORD_JS=ACCORD_JS, COMMUN_CSS=COMMUN_CSS, DONNEES=json_pour_script(d), CARTES=json_pour_script(cartes),
                   PARAMS=json.dumps(params), SUITES_PAR_BASE=str(suites_par_base(cartes)))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--valider", action="store_true")
    args = parser.parse_args(argv)
    if not CARTES.exists():
        print("chiffrage/cartes.yaml absent : jeu non généré")
        return 0
    erreurs = valider()
    for e in erreurs:
        print(f"ÉCHEC {e}", file=sys.stderr)
    if erreurs or args.valider:
        print(f"{len(erreurs)} erreur(s).")
        return 1 if erreurs else 0
    page = rendre(donnees(), lire_cartes())
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(page, encoding="utf-8")
    print(f"-> {SORTIE.relative_to(RACINE)} ({len(lire_cartes()['cartes'])} cartes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
