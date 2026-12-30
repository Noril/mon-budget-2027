-- Surface en agriculture biologique (certifiée et en conversion), hectares, Agence Bio, par département.
-- Décimal exact : en flottant, l'arrondi des demi-centimes (23204,155) dépend de la version de DuckDB.
-- « NC » (secret statistique) compté comme absent. France = somme de toutes les lignes, Saint-Martin (978) compris.
WITH v AS (
    SELECT annee AS periode, codedepartement AS dep, TRY_CAST(surfbio AS DECIMAL(38, 14)) AS surface
    FROM {{source:agencebio-surfaces-departement}}
    WHERE TRY_CAST(surfbio AS DECIMAL(38, 14)) IS NOT NULL
)
SELECT 'departement' AS maille, v.dep AS code, d.LIBELLE AS libelle, v.periode, CAST(round(v.surface, 2) AS DOUBLE) AS valeur
FROM v JOIN {{source:insee-cog-departements}} AS d ON v.dep = d.DEP
UNION ALL
SELECT 'france', 'FR', 'France', periode, CAST(round(sum(surface), 2) AS DOUBLE) FROM v GROUP BY periode
