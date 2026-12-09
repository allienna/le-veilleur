---
title: "Analytics Agent Bench: Lessons from 150+ runs"
date: 2026-12-09
url: "https://click.dataelixir.com/92uoov93pginhx6xxzkf9hzz4lz32swhl6l90/dpheh0h8zo4g49cmh4/aHR0cHM6Ly9jb250ZXh0YW5kY2hhb3Muc3Vic3RhY2suY29tL3AvYW5hbHl0aWNzLWFnZW50LWJlbmNoLWxlc3NvbnMtZnJvbT91dG1fY2FtcGFpZ249RGF0YV9FbGl4aXImdXRtX3NvdXJjZT1EYXRhX0VsaXhpcl82MDA="
authors: ["Himanshu Sikaria"]
keywords: ["agents analytiques", "contexte LLM", "metrics layer", "benchmark IA", "text-to-SQL"]
theme: "Data"
tone: "research"
used_in: ["2026-12-09"]
---

## Résumé
L'équipe d'Himanshu Sikaria a testé un agent analytique sur 107 questions métier réelles, répétées plus de 150 fois en faisant varier un seul type de contexte à chaque run, pour déterminer ce qui améliore réellement la précision des agents IA sur les données d'entreprise. Le constat central : décrire les données (schémas, documentation, vues sémantiques, ontologie) n'améliore que marginalement les résultats (33-44%), tandis que montrer à l'agent des décisions passées via du SQL déjà écrit et validé (requêtes historiques classées par usage, puis une couche de métriques dérivée du log de requêtes) fait bondir la précision jusqu'à 83%. Le SQL surpasse systématiquement l'anglais pour transmettre la même logique métier (84% contre 75%), l'écart se concentrant entièrement sur les questions nécessitant une jointure entre tables. Enfin, améliorer le contexte a plus d'impact que changer de modèle : un modèle open-weight moins performant au départ dépasse un modèle propriétaire plus capable une fois nourri du bon contexte.

## Points clés
- Les descriptions de données (schéma, documentation, vues sémantiques, ontologie) plafonnent entre 33% et 44% de précision, et chutent sous 20% sur les questions nécessitant une jointure.
- Fournir à l'agent les requêtes SQL passées les plus pertinentes fait passer la précision de 32% à 70%, et une « couche de métriques » (métriques extraites du log de requêtes, dédupliquées et vérifiées contre l'entrepôt de données) atteint 83%.
- Le SQL transmet mieux les règles métier implicites que l'anglais : 84% contre 75%, tout l'écart venant des questions multi-tables (« join blindness » : l'agent trouve une table large et répond sans jointure plutôt que de chercher la bonne jointure).
- Les configurations construites manuellement (vues sémantiques ~60h, ontologie ~100h) sont les plus lentes et les moins précises ; les deux configurations les plus précises sont aussi les deux plus rapides et les moins chères (1,3 à 3,9 cents par bonne réponse).
- Changer de modèle compte moins que changer le contexte : avec du SQL passé en contexte, un modèle open-weight gagne 38 points et dépasse un modèle propriétaire qui ne gagne que 26 points.
- Pour approcher 100% de précision, il faut relire la trace de chaque erreur, identifier l'étape où l'agent a deviné, et écrire la règle manquante une fois pour toutes plutôt que d'ajouter plus de documentation.

## Analyse approfondie
L'article part d'un exemple concret : interrogé sur l'influence d'une conférence sur le pipeline commercial, un agent muni uniquement des définitions de tables produit une réponse 4,4 fois supérieure à la bonne, car il omet trois règles métier non écrites (compter chaque compte une seule fois, ne compter que les deals postérieurs à l'événement, ne compter que les personnes ayant effectivement assisté). Ces règles n'existent dans aucune table ; elles vivent dans la tête des analystes et dans les requêtes qu'ils ont déjà écrites.

La méthodologie repose sur un benchmark de 107 questions réelles (tableaux de bord, revues d'activité, demandes ad hoc), chacune avec une réponse scellée obtenue en exécutant le bon SQL sur une copie figée de l'entrepôt de données. Un script note automatiquement chaque réponse (exactitude stricte pour les comptages, tolérance de 0,5% pour les montants, refus comptabilisé comme erreur). À deux exceptions près (vues sémantiques écrites à la main, ontologie construite avec l'aide d'un modèle), tout le contexte testé est généré automatiquement à partir de ce que l'entrepôt et les tableaux de bord contenaient déjà, notamment le journal des requêtes des analystes.

Les approches basées sur la description des données obtiennent des résultats décevants : la documentation (descriptions de tables/colonnes, README, filtres et jointures fréquents) atteint 44%, les vues sémantiques écrites à la main 38%, l'ontologie (graphe de connaissances) 34% en plus de cinq minutes par question, et le profilage de colonnes 35% - ce dernier réduisant les refus mais générant surtout des réponses erronées émises avec assurance (« confident drift »).

À l'inverse, exposer l'agent à du SQL ayant déjà fait ses preuves change la donne : les cinq requêtes passées les plus pertinentes portent la précision à 70%, et classer les requêtes par fréquence d'utilisation par les analystes atteint 76% pour seulement 1,3 cent par bonne réponse. La couche de métriques - qui mine le journal de requêtes, fusionne les doublons, vérifie chaque métrique contre l'entrepôt et sert les plus pertinentes - atteint 83% sans jamais dégrader les cas déjà résolus par le schéma brut.

L'écart entre description et SQL s'explique presque entièrement par les questions multi-tables : avec le schéma brut, l'agent réussit 64% des questions mono-table mais seulement 11% des questions nécessitant une jointure (avec 50% de refus sur ces dernières). Décrire les jointures (vues sémantiques, ontologie, et trois autres méthodes testées) ne résout rien : toutes restent entre 15% et 18% sur ces questions, l'agent se contentant souvent de répondre depuis une table large sans jointure du tout - un phénomène baptisé « join blindness ». Seules les requêtes passées et la couche de métriques, qui montrent des jointures déjà fonctionnelles, surmontent ce blocage.

Un test direct SQL contre anglais, à logique identique, confirme que c'est bien le SQL lui-même qui porte l'information : 84% contre 75% globalement, égalité parfaite sur les questions mono-table (40/42 chacun), mais 50 contre 40 sur les questions multi-tables. Retirer la description en anglais d'une métrique ne coûte rien ; retirer son SQL coûte 8 points. Un test complémentaire sur une seule table montre que le DDL (le SQL de création de la table) surpasse de 20 points une description de catalogue classique.

Sur le plan coût et vitesse, les configurations les plus précises sont aussi les plus rapides (22 à 29 secondes par question) et les moins chères, tandis que l'ontologie est la plus lente et la plus coûteuse (plus de cinq minutes, 22,6 cents par bonne réponse, soit six fois le coût de la couche de métriques). Les configurations construites à la main (vues sémantiques, ontologie) ont aussi représenté 60 à 100 heures de travail humain pour des résultats médiocres.

Concernant le choix du modèle, remplacer le modèle a moins d'effet que d'enrichir le contexte : avec le seul schéma brut, cinq modèles obtiennent entre 32% et 42%. Avec les requêtes passées en contexte, un modèle open-weight passe de 32% à 70% et dépasse un modèle propriétaire qui passe de 40% à 66% - le modèle initialement en tête finissant derrière.

Pour approcher les 100% (la configuration retenue manque 18 questions sur 107), l'article recommande de lire la trace de chaque erreur pour repérer l'étape où l'agent a deviné, et de corriger la règle manquante une fois pour toutes plutôt que d'empiler de la documentation - une seule règle oubliée (exclusion des contacts internes) explique quatre erreurs à la fois.

Les enseignements méthodologiques incluent : la nécessité de figer l'entrepôt de données pour des runs reproductibles, le risque de fuite de réponses si le SQL des clés de réponse est visible par l'agent, l'importance de noter la valeur produite plutôt que le texte généré, et la variance significative entre runs (105 questions sur 107 ont été résolues correctement au moins une fois, mais le meilleur run isolé n'en a résolu que 90).

L'article conclut sur sept règles pratiques pour construire un agent analytique fiable : commencer par un seul domaine métier, construire le jeu de référence ('golden set') avant tout contexte, corriger le contexte avant de changer de modèle, inscrire chaque règle métier dans le SQL d'une métrique plutôt que dans une phrase, arbitrer les définitions concurrentes par la provenance puis par le propriétaire du chiffre (jamais laisser l'agent choisir), relire les traces brutes de chaque erreur et réinjecter l'usage réel, et ne chercher à expliquer le « pourquoi » qu'une fois le « quoi » fiabilisé.

## Pourquoi ça compte
Ce benchmark apporte une preuve empirique rare et directement actionnable contre une idée reçue en IA appliquée - qu'il suffit de mieux documenter les données pour fiabiliser les agents analytiques - et oriente plutôt les équipes data vers la capitalisation sur les requêtes et métriques déjà validées par les analystes, un signal fort pour toute organisation qui investit dans des agents text-to-SQL ou du self-serve analytics.
