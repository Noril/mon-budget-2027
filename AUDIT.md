# Audit avant publication (29 septembre 2026)

La partie « passe sources » (citations, barèmes, glossaire, recalage des programmes) est dans l'historique de `main`
(commits « Passe sources »). L'audit ci-dessous a été fait hors ligne, sans accès réseau sortant : il ne couvre que ce qui
n'a pas pu être rejoué en ligne. Les points marqués « non vérifié » sont à confirmer à la lumière de la passe sources.

## Contrôlé
- Arithmétique des 113 barèmes, des hypothèses et du modèle de dette recalculée ; une douzaine d'écarts corrigés
  (`git log -- chiffrage/baremes.yaml`).
- Glossaire (110 termes), cartes du jeu et simulateur relus et alignés sur les barèmes.
- Schémas, renvois aux barèmes, unicité des identifiants, citation et URL présentes pour chaque mesure : tests
  automatiques.
- Pages générées : échappement du contenu, autonomie (aucune ressource externe), accessibilité de base.
- Quelques chiffres recoupés par recherche (TVA, IS, COR, FMI avril 2026, PFU…), sans lecture des pages sources
  (le millésime FMI est passé à octobre 2026 le 2 novembre 2026 : voir plus bas).

## Vérifié en ligne le 30 septembre 2026
1. **Citations** (`uv run python -m outils.liens`) : les 453 citations écrites des 8 programmes sont retrouvées mot pour
   mot dans leur source (HTML ou PDF, après normalisation des espaces, apostrophes, césures et puces) ; les 2 citations
   orales (vidéos) ont été vérifiées par transcription (voir plus bas).
2. **Liens** (`--catalogue`) : 313 URL de barèmes et du catalogue testées ; 5 échecs, tous des 403 aux robots de liens
   valides (voir plus bas).
3. **Chaîne de données** : ingestion complète (une seule source injoignable depuis un robot, dernière version conservée),
   151 indicateurs calculés et recalculés indépendamment sans écart, trajectoire de référence, rapport, simulateur, jeu
   et site régénérés.

## Réglé le 30 septembre 2026 (en ligne)
- **2026 contre 2032** : `ir_baisse_1pct` (le `haut` 1,26 mêlait une projection 2032, avec le facteur 2025→2032, à des
  montants 2025-2026 : retiré, projection en dérivation) ; `hs_exoneration_cout` (`bas` 5,2 = exécution 2024 retiré ;
  réaction à une suppression sourcée : −7,1 % d'heures supplémentaires, OFCE 2012) et `melenchon-lfi/heures-sup-fiscalisation`
  (bas 5,2 → 5,94) ; simulateur `impot-revenu/baisse-10-pct` (10,4 en euros 2026 → 12,3 en 2032) et
  `point-indice/hausse-3-pct` (effet brut 5,6 → net 4,0, comme le reste du levier) ; `csg/baisse-salaires`
  (Glucksmann : enveloppe de 15 Md€ projetée en 2032 au central, −12,6 → −14,9) ; même enveloppe côté Retailleau
  (`restitution-pouvoir-achat-salaries`, retour d'IR de la convention 5 appliqué : −17,8 → −14,9) ; aides du simulateur
  (CSG, IR, heures supplémentaires) datées 2026 et 2032.
- **`apd_part_rnb`** : 0,42 % en 2025 confirmé (OCDE, API DAC1) ; aucune prévision officielle 2026 (le DPT du PLF 2026
  s'arrête à 2025) ; le 0,38 % vient de Focus 2030 (projection d'ONG), inscrit en `bas` avec sa source ; les trois
  programmes qui promettent 0,7 % ont la même borne défavorable (Glucksmann : bas −11,06 → −11,79).
- **`cnracl_taux_employeur`** : 37,65 % en 2026, décret n° 2025-86 modifiant l'article 5 du décret n° 91-613 (Légifrance).
- **CVAE** : calendrier de la LFI 2025 (loi n° 2025-127, art. 62 : 0,28 % en 2026-2027, 0,19 % en 2028, 0,09 % en 2029,
  suppression en 2030), non modifié par la LFI 2026 (loi n° 2026-103) ; REFERENCE.md, `cvae_restante` (haut 4,04 Md€,
  état A 2026) et cinq programmes corrigés (« LFI 2026 » → « LFI 2025 »).
- **Sources secondaires** : `retailleau-lr/ame-reduction` a sa source primaire (entretien au Parisien reproduit sur
  republicains.fr) ; `aide-publique-developpement-baisse` passe en non chiffrable (seule trace : l'IFRAP ; estimation
  indicative 1,2) ; les « 80 Md€ » d'économies (source unique indirecte) sont écartés ; justice des mineurs déjà sourcée
  en primaire. Attal : sources primaires introuvables pour les trois apports IFRAP, notées dans `interpretation`,
  montants inchangés (mesures non chiffrables ou indicatives).
- **Montants de programmes écrits en dur** dans `cartes.yaml` et `simulateur.yaml` alignés sur les chiffrages actuels
  (santé 33, conscription 23, plan d'investissement 40, garantie d'autonomie 54, école 27,5, écarts cités dans `calcul`).
  Cartes : baisse de cotisations patronales confiée à l'économiste, zéro cotisation sur les heures supplémentaires à la
  patronne de PME.
- **Contraste** : couleurs des candidats et des personnages ≥ 4,5:1 avec le blanc (jaune #7d6608, turquoise #117864,
  orange #a04000, vert #196f3d) ; test `test_couleurs_contraste_aa`.
- **`fraicheur_max_jours`** renseigné pour 81 sources (annuel 400, semestriel 200, trimestriel 120, bimestriel 70,
  mensuel 45, quotidien 7, scrutins 1 900, enquêtes triennales 1 200) ; `sies-insertion-master` laissé vide (enquête
  arrêtée à la promotion 2020).
- **Liens** (`outils.liens --catalogue`) : `pe-participation-europeennes` (page déplacée), `ce-budget-ue-depenses-recettes`
  (fichier 2000-2023 retiré, remplacé par 2000-2025 ; la ligne des contributions nationales n'y figure plus pour 2021 et
  après : reconstituée dans les trois SQL, identique au centime près), `aspa_depense` et `aah_au_smic_cout` (copies
  Wayback de l'Institut Montaigne), `defense_*` (texte adopté n° 325 de l'Assemblée en seconde source). Restent 5 échecs,
  tous des 403 aux robots de liens valides pour un lecteur : Légifrance (4 : `cvae_restante`, `cnracl_taux_employeur` ×2,
  `defense_0_1_point_pib_2032`, chacun doublé d'une source accessible : BOFiP, CNRACL, Assemblée nationale) et
  imf.org (`fmi-weo`, page d'accueil du WEO, archivée en 200 le 6 juillet 2026 ; les données passent par api.imf.org).

- **Curseurs du simulateur** : chaque position de candidat est désormais la somme de mesures nommées
  (`curseur.reprend`), recalculée par `--synchroniser` et contrôlée par la validation (LFI : santé 38,8, défense 22,8,
  éducation 33,8, transition 40,4) ; cartes du jeu ajustées pour que chaque programme reste rejouable à 1 Md€ près.
- **Attributions sans source primaire** retirées du simulateur (Attal, baisse d'impôt « classes moyennes » ; Retailleau,
  baisse de l'aide au développement) ; la validation refuse désormais d'attribuer une option à un candidat sur la foi
  d'une mesure non chiffrée.

- **Citations orales** (Zemmour) : verbatim établi par transcription automatique (Whisper large-v3-turbo) des extraits
  vidéo, les sous-titres YouTube étant fermés aux robots. `retraite-64-voire-65` : le titre BFMTV reformulait ; citation
  remplacée par « Je dis 64 voire 65. […] Je pense qu’il faut travailler plus » (Face à BFM, 0:46-0:54).
  `ia-nucleaire-priorite` : le titre YouTube (« L’IA est… ») reformulait ; citation remplacée par la phrase prononcée
  (« C’est la troisième grande révolution industrielle de l’histoire de l’Occident, après la machine à vapeur, après
  l’électricité »), transcrite depuis le même extrait publié par CNews sur X et recoupée par le compte rendu écrit de CNews.
- **`insee-comptes-apu`** : anomalie confirmée sur les données (OTE consolidé 1 550 Md€ en 2022, 2 138 Md€ en 2023 ;
  D41 consolidé = non consolidé dès 2023). `finances.depenses_publiques` et `recettes_publiques` lisaient déjà Eurostat
  (gov_10a_main, TE/TR, 2025 compris) : valeurs justes, inchangées. Seul `finances.solde_public` lit ce jeu (B9, invariant
  par consolidation) : garde-fou ajouté dans le SQL et dans `verifications/finances_solde_public.py` (échec si B9
  consolidé ≠ non consolidé) ; sortie inchangée, version 1.0.0 conservée ; 151 indicateurs recalculés sans écart.
- **Dates de source** : dates de collecte (2026-09-29, « 2026-09 ») remplacées par la date de publication quand la page ou
  le PDF la donne (3 : profession de foi Glucksmann, deux articles irdeme.org), par « mis à jour le … » pour les pages
  qui évoluent (`dateModified` : choisir2027.fr, LFI, republicains.fr, votons-2027 ×3), sinon écrites « consulté le
  2026-09-29 » (33 : comparateur IFRAP, budget2026.fr, combienjegagne.fr, Wikipédia, glucks2027.fr). `baremes.yaml` :
  aucune date de collecte.
- **Licences non ouvertes** (conditions lues le 30/09, citées dans `notes` du catalogue, `LICENSES.md` aligné) : aucune
  n'interdit de publier des tables dérivées ; publication maintenue avec mention de la source. OTAN : crédit obligatoire,
  ni vente ni publicité. FMI (conditions du 11/10/2024) : données réutilisables avec attribution, transformation signalée,
  usage commercial sur autorisation. Parlement européen (mentions légales d'elections.europa.eu) : réutilisation avec
  source et URL. TOP500 : aucune licence publiée ; seules des parts agrégées par pays sont publiées, jamais la liste.
  Le tableau de bord se termine désormais par une section « Sources et licences » ; les pages mentionnent le WEO du FMI
  comme données transformées.

- **Paramètres hors barèmes** (harmonisation du 30/09) : les 381 paramètres sans barème des huit programmes ont été
  extraits et regroupés par grandeur. 84 barèmes créés dans `baremes.yaml` (section « Paramètres communs
  harmonisés ») pour chaque grandeur utilisée par au moins deux programmes ou pesant plus de 3 Md€ dans une mesure ;
  153 paramètres y renvoient désormais (240 restent sourcés dans leur mesure). Source primaire relue en ligne pour
  les valeurs nouvelles ou contestées (Service-public, INSEE, SDES, Sénat, Cour des comptes, DGFiP, Unédic, MESRE,
  guide de fiscalité des énergies 2026). Valeurs divergentes alignées sur la valeur sourcée : retour d'IS des impôts
  de production 0,20 (Retailleau et Tondelier retenaient 25 %) ; CFE 8,031 Md€ (DGFiP, au lieu de 7,7) ; règles
  chômage de juin 2024 4,7 Md€ (Unédic, Attal et Retailleau) ; réformes chômage 2019-2021 et 2023 (2,2 et 4,5 Md€
  projetés, Tondelier) ; taxe Zucman (Tondelier sur la méthode de Mélenchon : 20 × 0,26 projeté, 10 → 6,3) ; pacte
  Dutreil 3,6 Md€ (Mélenchon, Tondelier) ; CIR 8,041 Md€ et part des grandes entreprises 0,38 (Tondelier) ; accise
  sur l'électricité 0,3 Md€ par €/MWh (Glucksmann, comme Mélenchon) ; tarifs d'accise carburants du 1er août 2025
  (Zemmour) ; condition de cinq ans 2,6 Md€ (Retailleau) ; ratio net/brut des fonctionnaires 0,81 (INSEE) ; classe
  d'âge 2032 pour la conscription (Mélenchon, comme le service civique de Glucksmann). Chaque mesure touchée porte
  « Harmonisation des paramètres (30/09/2026) : … aligné sur le barème … » dans `verification.commentaire`.
  Soldes centraux 2032 : Attal −42,38 → −41,36 ; Glucksmann −68,77 → −70,77 ; Le Pen −39,63 → −39,92 ; Mélenchon
  −304,65 → −305,44 ; Philippe inchangé ; Retailleau −18,25 → −18,73 ; Tondelier −19,55 → −25,11 ; Zemmour −99,61 →
  −100,15. Simulateur resynchronisé ; aucun curseur ne bouge de plus de 1 Md€ (cartes inchangées, libellé « Durcir »
  mis à jour).

- **Cohérence finale (30/09)** : explications et interprétations réécrites sur les montants actuels (82 textes) ;
  sommes documentées des enveloppes d'Attal, du RN et de Reconquête recalculées ; avance de la CVAE en 2028-2029
  nette du retour d'IS de 20 % pour les trois programmes qui la proposent ; notes de paramètres alignées sur les
  barèmes qu'elles citent.

- **Millésime FMI (2 novembre 2026)** : `plan/hypotheses.yaml` passe du WEO d'avril 2026 à celui d'octobre 2026
  (publié le 13 octobre). Barèmes dérivés recalculés depuis `plan/trajectoire.py` (`_series_fmi`) et le PIB observé
  (`finances.pib_nominal`) : PIB 2032 3 621 → 3 642 Md€, point de PIB 36,2 → 36,4, RNB 2032 3 685 → 3 706,
  facteur_pib_2025_2032 1,2106 → 1,2177 (et les autres années de départ), inflation cumulée 2027-2032 11,03 → 11,88 %
  (bornes 9,59 et 12,09), indexation du point 20,6 → 22,1 Md€ brut (montée 0,18 / 0,34 / 0,50 / 0,67 / 0,83 / 1),
  IPCH 2027 1,721 → 2,243 %, déflateur 2027 1,46 → 2,09 % ; déflateur FMI 2032/2024 des barèmes de retraite 1,1386 →
  1,1506 (barèmes `_apu` et système relevés de 0,1 à 0,2 Md€). 150 mesures recalées (formule rejouée, bornes selon leur
  calcul écrit) et 5 bornes sans paramètre de barème ; chaque mesure porte « Recalé sur le FMI WEO d'octobre 2026 : … »
  dans `verification.commentaire`. Soldes centraux 2032 : Attal −41,36 → −39,65 ; Glucksmann −85,97 → −86,49 ; Le Pen
  −43,90 → −44,01 ; Mélenchon −347,84 → −350,19 ; Philippe +1,09 → +1,11 ; Retailleau −14,16 → −14,46 ; Tondelier
  −40,31 → −40,85 ; Zemmour −97,10 → −97,77. Dette 2032 de référence (solde primaire gelé) 133,1 → 134,8 % du PIB.
  Simulateur resynchronisé.

## Points ouverts
- Bornes à justifier : `retailleau-lr/seuil-zero-cotisation` (haut −4,2 contre ≈ −4,36 par la méthode décrite),
  `tondelier-ecologistes/cir-recentrage` (haut = central alors que les hauts des barèmes donneraient ≈ 3,9), écarts
  d'arrondi ≤ 0,1 sur quelques bornes (Attal droit au brut, Mélenchon minimum vieillesse, Philippe enseignants).
- Relecture humaine par des économistes des finances publiques et droit de réponse des équipes de campagne avant toute
  promotion du site.
- TOP500 : absence de licence ; la publication de parts agrégées repose sur une lecture des conditions (« create
  additional sublists and statistics »), pas sur une autorisation écrite ; à confirmer auprès de Prometeus GmbH.
- Dates : date de mise en ligne du plan Knafo (budget2026.fr) inconnue ; livret École LR laissé à « 2026-09 » (daté
  ainsi par le document).
- Paramètres encore hors barèmes (240, listés dans `chiffrage/besoins/`) : montants et cibles annoncés par les
  candidats, conventions de lecture propres à une mesure et chiffrages tiers d'une mesure précise (Institut Montaigne
  2022, contre-budgets), qui ne sont pas des grandeurs communes. Une exception au-delà de 3 Md€ : la part salariale de
  la cotisation vieillesse du régime général (Attal, 40 Md€, chiffre du candidat) ; aucune source primaire ne la
  publie (la CCSS donne 110,2 Md€ de cotisations des actifs à la CNAV en 2024, sans ventilation) : reconstitution
  6,9 % × assiette plafonnée + 0,4 % × assiette totale ≈ 40 à 43 Md€, à confirmer (Urssaf, assiette plafonnée).
- Recette de la CVAE : 3,7 Md€ prélevés (FIPECO, 2025) contre 4,0 à 4,3 Md€ de recette budgétaire ; le rythme de
  recouvrement 2028-2029 et le PLF 2027 (non déposé) peuvent déplacer les coûts d'avance.

## Veille du 11 octobre 2026 : à intégrer

Repérée par recherche web seulement (pages non ouvertes : ni citation verbatim, ni chiffre relu). Rien n'est encore
intégré aux programmes ; chaque point demande de lire la source primaire.

- **Le Pen (RN), priorité haute.** Contre-budget 2027 et trajectoire 2027-2032 présentés le 6 octobre 2026
  (M. Le Pen, J. Bardella, J.-P. Tanguy) : 125 mesures, 140 Md€ d'économies nettes en 2032 selon la plupart des
  comptes rendus (125 Md€ selon d'autres), déficit sous 3 % en 2030. `le-pen-rn.yaml` repose encore sur le
  contre-budget 2026 : à refaire sur le dossier de presse du 6 octobre (non trouvé en ligne à cette date). Mesures
  citées par la presse : TVA à 5,5 % sur l'énergie (12,2 Md€ selon le RN), suppression CFE, CVAE et C3S (17,1 Md€),
  remplacement de l'IFI par un impôt sur la fortune financière, fin des subventions aux renouvelables (plus de 5 Md€),
  suppression de la plupart des agences (OFB, Anses, Ademe ; 3,4 Md€), contribution à l'UE plafonnée à 5 Md€,
  retour à 62 ans (60 ans carrières longues), priorité nationale, prélèvement à la source de la TVA (fraude). La baisse
  des cotisations salariales n'y figure pas : réexamen annoncé au congrès des 24-25 octobre. Sources :
  [Public Sénat](https://www.publicsenat.fr/actualites/politique/140-milliards-deuros-deconomies-dici-2032-leffort-radical-propose-par-marine-le-pen-pour-redresser-les-f),
  [CNews](https://www.cnews.fr/france/2026-10-06/125-milliards-deuros-deconomies-marine-le-pen-et-jordan-bardella-devoilent-ce),
  [Institut de l'Entreprise](https://www.institut-entreprise.fr/wp-content/uploads/2026/10/Analyse-primaire-contre-budget-RN-Note-de-contexte-IDEP.pdf),
  [Vert](https://vert.eco/chaleurs-actuelles/marine-le-pen-presente-le-contre-budget-du-rn-pour-2027-une-attaque-contre-les-renouvelables-et-les-agences-environnementales/).
- **Philippe (Horizons).** France 2, 8 octobre 2026 : non-remplacement d'un fonctionnaire sur trois (le fichier n'a que
  « 7 000 recrutements de moins en 2027 »), exonération de cotisations pour les salariés qui travaillent davantage,
  refonte des allocations familiales ; 65 ans et chômage à 12 mois déjà intégrés. Source :
  [Euronews](https://fr.euronews.com/2026/10/09/presidentielle-2027-edouard-philippe-mise-sur-le-travail-et-la-reduction-des-depenses-publ).
- **Glucksmann (Place publique).** Primaire « Choisir 2027 » : 1er tour les 9-10 octobre, 2e tour les 16-17 octobre ;
  résultat à reporter dans `statut_candidature`.
- **Tondelier (Écologistes).** Primaire de la gauche unitaire tenue le 11 octobre 2026 (Tondelier, Ruffin, Autain) :
  résultat à reporter.
- **Zemmour (Reconquête).** Pas de déclaration formelle trouvée en octobre ; pas de programme publié.
- **Droit de référence.** PLF et PLFSS 2027 présentés en Conseil des ministres le 1er octobre 2026 (54 Md€ d'effort,
  déficit visé 5,0 %) : non votés, ils ne changent pas la référence (droit voté au 29 septembre 2026). À suivre :
  vote de l'Assemblée prévu le 17 novembre.

## Passe Attal du 30 décembre 2026

- Programme publié le 2 décembre 2026 (PDF de 72 pages, 224 fiches du site) lu en entier ; citations remplacées, formules rejouées, relecture
  indépendante faite. Solde central 2032 : −39,65 → −73,68 Md€.
- **Droit au brut** : la suppression de la CSG sur les 3 000 premiers euros de chaque salaire remplace la baisse de cotisation vieillesse de
  juillet (−40,91 → −70,92). Le candidat annonce 40 Md€ ; son programme rattache ce montant tantôt à tous les salaires (fiche), tantôt aux
  seuls salaires inférieurs à 3 000 € (PDF, p. 17 : −29,4 dans notre calcul, borne haute). À revoir si le candidat précise.
- **150 Md€ d'économies** : règle 6 précisée pour les tableaux par poste (seules les lignes à levier identifiable comptent, 15,99 Md€).
- Mesures ajoutées : défense à 3 % du PIB, crèches, rétention, assistants médicaux, service civique obligatoire ; plan IA étalé jusqu'en 2040.
- Limites : la distribution des salaires est en équivalent temps plein ; la baisse induite de la prime d'activité n'est pas comptée.
