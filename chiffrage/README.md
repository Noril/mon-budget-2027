# Chiffrage des programmes 2027

Chiffrer les programmes des candidats avec la même méthode, les mêmes barèmes et la même trajectoire de dette,
chaque mesure citée verbatim et chaque montant rejouable.

```bash
uv run python -m outils.chiffrage --valider   # schémas, formules, renvois aux barèmes
uv run python -m outils.chiffrage             # build/chiffrage.md, build/chiffrage.html, data/chiffrage.json
```

## Fichiers

- `baremes.yaml` : coûts unitaires communs (schéma `schemas/bareme.schema.json`) : coût d'un point de TVA, d'un
  an d'âge légal de retraite, de 1 % de revalorisation des pensions, du point d'indice, etc. Chaque barème porte
  ses sources (URL ouvertes), sa dérivation et son millésime. Deux programmes qui promettent la même chose ont
  donc le même coût.
- `programmes/<id>.yaml` : un programme (schéma `schemas/programme.schema.json`) : sources, annonce globale du
  candidat telle quelle, et mesures.

## Choix des candidats

Un candidat entre dans le chiffrage quand il est déclaré **et** qu'il a publié un programme, ou des propositions
chiffrables en nombre suffisant pour que le solde ait un sens. Un candidat déclaré sans programme publié attend son
programme (Teddy Riner, déclaré le 9 novembre 2026, au 20 novembre 2026). La même règle vaut pour tous ; chaque fichier
de programme dit, dans `statut_candidature`, la date et la source de la déclaration.

## Règles de chiffrage

1. **Citation d'abord.** Une mesure n'entre que citée verbatim avec son URL (site du candidat ou du parti,
   programme, discours, entretien publié). Quand la promesse est ambiguë, `interpretation` dit la lecture retenue ;
   `precision` dit si la promesse est précise, partielle ou vague.
2. **Effet sur le solde public primaire**, toutes administrations publiques confondues (État, sécurité sociale,
   collectivités), en Md€ courants par an **en régime de croisière (2032)**, par rapport à la législation en
   vigueur au 1er janvier 2027. Négatif = coût (dépense nouvelle ou recette perdue).
3. **Effets comptés** : effets directs et mécaniques sur les comptes publics, y compris les retours certains à
   l'intérieur des administrations (cotisations et impôts payés sur une hausse de salaire public, par exemple) et,
   pour un impôt, la réaction de l'assiette documentée par une source publique (DG Trésor, CPO, Cour des comptes,
   IPP…). Pour l'âge et la durée de retraite, les prélèvements et prestations des seniors qui restent en emploi ou le
   quittent sont un effet direct, compté (périmètre APU, convention 4 de `REFERENCE.md`). **Effets non comptés** :
   croissance, emploi, inflation, taux d'intérêt. Invoqués par le candidat, ils sont
   décrits dans `effets_retour`, jamais ajoutés au montant.
4. **Fourchette** : `bas` = hypothèse la plus défavorable au solde, `haut` = la plus favorable. Elle traduit
   l'incertitude sur les paramètres et sur la lecture de la promesse.
5. **Formule rejouable** : `calcul.formule` est une expression évaluée sur `calcul.parametres` ; elle doit redonner
   `central`. Un paramètre vient d'un barème (`bareme`, même valeur) ou porte sa `source`.
6. **Économies annoncées sans mesure détaillée.** Deux cas, traités de la même façon dans tous les programmes :
   - **Enveloppe globale** (« 100 Md€ d'économies », sans périmètre) : ce n'est pas une mesure. `central` = la
     part documentée par des mesures identifiables et chiffrées par ailleurs dans le programme (sans double compte,
     donc souvent 0), `haut` = montant annoncé, `bas` = 0. La différence est l'écart d'affichage.
     Un **tableau qui répartit l'enveloppe par poste** ne change rien à lui seul : une ligne ne compte que si elle
     désigne un levier identifiable (une règle de droit, un taux, un nombre de postes, une durée, un organisme ou un
     dispositif supprimé). « Année blanche sur les prestations sociales » ou « suppression de 100 000 postes »
     comptent, avec notre chiffrage ; « améliorer l'efficacité de la dépense de santé, 15 Md€ » nomme un domaine et
     un montant, pas un levier : la ligne reste dans la borne haute de l'enveloppe. Un gel de crédits que la loi
     n'indexe pas (budget de l'État, dotations) vaut zéro par rapport à la référence, sans hausse automatique.
   - **Économie ciblée sur un périmètre nommé** (« −20 % sur les agences », « 50 Md€ d'aides aux entreprises en
     moins ») : c'est une mesure, chiffrée comme si elle était appliquée, symétriquement aux dépenses promises.
     `central` = montant annoncé, **plafonné** par le budget réel du périmètre visé (source à l'appui) et par ce que
     le droit permet (une contribution à l'UE ne se baisse pas unilatéralement) ; `bas` = 0 (économie non
     réalisée) ; `haut` = `central`. Confiance faible sauf détail des postes.
6 bis. **Transferts entre administrations** (État → collectivités, sécurité sociale → État) : neutres sur le solde
   des APU, sauf la dépense nouvelle qu'ils financent. Un transfert fléché vers une dépense promise (« une fraction
   de TVA aux communes qui construisent ») compte comme cette dépense ; `haut` = 0 si la dépense n'est pas certaine.
7. **Non chiffrable** : réformes institutionnelles, mesures sans effet budgétaire significatif (< 0,1 Md€) ou trop
   vagues pour être lues. `raison_non_chiffrable` le dit, et `sens_probable` (coût, économie, neutre, incertain) dit
   dans quel sens la mesure pèserait. Pour une mesure trop vague mais dont l'objet est clair, `estimation_indicative`
   donne un ordre de grandeur (lecture la plus plausible, fourchette large, sources) : il est affiché à part et
   **n'entre pas dans le solde principal**. Le rapport montre ainsi la couverture de chaque programme et le sens du
   biais qu'introduisent les mesures non chiffrées.
8. **Chiffrages tiers** : Institut Montaigne, IFRAP, OFCE, IPP, Terra Nova, Cour des comptes, COR, presse
   spécialisée. Consignés avec leur montant et leur lien ; un écart important avec notre chiffre est expliqué.
9. **Vérification indépendante** : un second modèle d'IA (agent), qui n'a pas écrit le chiffrage, relit la citation, rejoue la
   formule, contrôle les paramètres dans les sources et renseigne `verification` (ok, corrige, conteste).

## Notes de précision et de confiance

Deux notes sur 100, traduites en lettres (AAA ≥ 85, AA ≥ 75, A ≥ 65, BBB ≥ 55, BB ≥ 45, B ≥ 35, CCC en dessous),
calculées par `outils/chiffrage.py` (`noter`) à partir des champs des fichiers de programme :

| Note | Composante | Poids | Calcul |
| --- | --- | --- | --- |
| Précision du programme | Couverture | 40 % | mesures chiffrées / mesures à effet budgétaire probable (chiffrées + non chiffrées de sens coût, économie ou incertain) |
| | Précision des promesses | 30 % | moyenne sur les mesures budgétaires : précise 1, partielle 0,5, vague 0 |
| | Économies documentées | 20 % | économies et recettes chiffrées / (celles-ci + enveloppes annoncées sans mesure) |
| | Chiffrage publié | 10 % | coût et financement globaux publiés par le candidat : 1, l'un des deux : 0,5, aucun : 0 |
| Confiance du chiffrage | Confiance par mesure | 35 % | haute 1, moyenne 0,6, faible 0,25, pondéré par le montant |
| | Vérification indépendante | 25 % | confirmée ou corrigée 1, contestée 0, non vérifiée 0,5, pondéré par le montant |
| | Étroitesse des fourchettes | 25 % | 1 − largeur cumulée des fourchettes / (2 × mouvements bruts), hors enveloppes |
| | Barèmes communs | 15 % | part des paramètres tirés de `baremes.yaml`, pondérée par le montant de la mesure |

Les poids sont un choix, à discuter : ils sont dans le code, et chaque composante est affichée.

## Production par l'IA

Collecte, chiffrage, vérification et textes sont produits par des modèles d'IA (Claude, d'Anthropic) sous la direction
d'une personne. Aucune relecture par un économiste à ce jour ; le site l'affiche sur chaque page.

## Trajectoire de dette

Les effets annuels (régime de croisière × montée en charge) sont convertis en points de PIB et injectés dans
`plan/trajectoire.py`, contre deux références : solde primaire gelé au dernier niveau observé, et solde primaire
des projections du FMI. Millésime retenu : FMI, Perspectives de l'économie mondiale (WEO) d'octobre 2026 (publié le
13 octobre 2026), qui fixe aussi les facteurs de projection et l'inflation des barèmes (`baremes.yaml`). Le modèle n'a aucun effet en retour (voir `plan/README.md`) : il montre l'arithmétique
des promesses, pas leur effet macroéconomique.

## Limites

- Les programmes évoluent jusqu'au dépôt des candidatures : chaque fichier porte sa date de collecte.
- Un programme non encore publié en entier est chiffré sur ses mesures connues ; le nombre de mesures non
  chiffrables est affiché à côté du solde.
- Le chiffrage ne juge pas l'opportunité des mesures ; il en donne le coût.

## Questions du simulateur et du jeu (`simulateur.yaml`, `cartes.yaml`)

**Règle d'inclusion**, vérifiée par `outils.simulateur --valider` (et donc par la CI) :

1. un levier entre dans le simulateur et le jeu s'il reprend une mesure d'au moins **5 Md€** (2032, valeur absolue)
   dans au moins un programme, **ou** si au moins **3 candidats** s'écartent du droit actuel sur ce sujet ;
2. toute mesure chiffrée d'au moins 5 Md€ est reprise par un levier : aucune grosse promesse n'échappe au jeu ;
3. chaque option reprend le chiffrage d'une mesure de programme (`reprend`), sauf l'option du droit en vigueur.

**Thèmes du jeu** : chaque question de base appartient à un thème (`themes` de `cartes.yaml`), d'au moins deux
questions. Le joueur choisit ses thèmes (au moins 10 questions) et peut en étoiler : un thème étoilé compte double
dans la proximité avec les candidats. Pas de plafond de cartes : couper les cartes « suite » rendrait inaccessibles
les positions qu'elles seules permettent d'atteindre ; la longueur se règle par le choix des thèmes. **Proximité** : moyenne, sur les leviers joués où le candidat a une position, de 1 − écart. Levier à choix (options
rangées d'un extrême à l'autre, effet central monotone, règle du validateur) : écart 0 pour la même option, 0,5 pour
l'option voisine, 1 au-delà (et pour l'autre option d'un levier à deux options). Curseur : distance rapportée à
l'amplitude. Un écart proportionnel au rang a été écarté : sur des réponses tirées au hasard, il faisait sortir premiers
les programmes centraux bien plus souvent (simulation du 8 novembre 2026). La neutralité du calcul est testée (`tests/test_neutralite.py`) : qui joue comme un candidat le
retrouve, sur le jeu complet comme sur une sélection de thèmes.
