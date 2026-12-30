---
title: "GitHub - juanitorduz/amortized-stockout-numpyro-forecast: Amortized Cold-Start Forecasts of Retail Demand Under Stockouts: FreshRetailNet-50K"
date: 2026-12-30
url: "https://click.dataelixir.com/27umm97dgzuohggvvplc3hggk0go0tgh434qk/9qhzhnhzko067es9h3/aHR0cHM6Ly9naXRodWIuY29tL2p1YW5pdG9yZHV6L2Ftb3J0aXplZC1zdG9ja291dC1udW1weXJvLWZvcmVjYXN0P3V0bV9jYW1wYWlnbj1EYXRhX0VsaXhpciZ1dG1fc291cmNlPURhdGFfRWxpeGlyXzYwMyNyZWFkbWU="
canonical_url: "https://github.com/juanitorduz/amortized-stockout-numpyro-forecast#readme"
authors: ["Juan Orduz"]
keywords: ["prévision de la demande", "inférence bayésienne amortie", "ruptures de stock", "démarrage à froid", "séries temporelles", "calibration des intervalles"]
theme: "Data"
tone: "research"
used_in: ["2026-12-30"]
---

## Résumé
Cette preuve de concept, menée sur le jeu de données FreshRetailNet-50K, prévoit à 14 jours les ventes de produits à historique court en tenant compte des ruptures de stock. Elle entraîne un réseau de neurones à reproduire l'inférence d'un modèle bayésien, puis le compare au réajustement de ce modèle, à LightGBM et à Chronos-2, sur quatre dates de 2024 et 200 séries « froides » par date. L'auteur conclut que ce modèle amorti offre le meilleur équilibre entre précision, interprétabilité, couverture des intervalles et séries courtes, sans être le plus précis à chaque date.

## Points clés
- Les ventes attendues sont le produit d'une échelle, d'une demande à disponibilité totale et d'un facteur de disponibilité qui ne peut que croître avec le stock.
- Le réseau fait jeu égal avec le réajustement du modèle et répond en environ une demi-seconde au lieu de 35 pour 200 séries, après 9 à 10 minutes d'entraînement par date.
- Aucune méthode ne domine en précision : le meilleur score change selon la date.
- Les intervalles à 90 % contiennent 88,8 à 94,1 % des ventes pour le réseau, contre 66,6 à 81,5 % pour LightGBM.
- LightGBM et Chronos-2 prédisent parfois une baisse des ventes quand on ajoute du stock.
- L'étude porte sur des best-sellers à l'historique masqué, et non sur de vrais lancements.

## Analyse approfondie
Un rayon vide ne dit rien de l'envie d'acheter : les ventes observées sont une demande tronquée. Un modèle qui apprend directement sur ces ventes risque de prendre une rupture pour un désintérêt. La réponse proposée consiste à écrire ce mécanisme dans le modèle. Les ventes attendues d'un jour sont les ventes d'un jour moyen, multipliées par la demande qu'il y aurait avec un stock complet, puis par la part de cette demande effectivement servie.

### Le sens de l'effet du stock est posé, sa taille reste une hypothèse
Le troisième terme est une courbe qui monte avec la disponibilité puis sature, parce que les premières heures de présence en rayon sont celles qui vendent le plus. À la dernière date testée, une série typique écoule 70,7 % de sa demande à mi-disponibilité et 4,9 % un jour sans stock enregistré. Ces paramètres chiffrent le coût d'une rupture, ce qu'un modèle à base d'arbres ne livre pas sous cette forme.

Pour le mesurer, chaque série est prévue deux fois : avec la disponibilité moyenne des sept derniers jours, puis avec un rayon toujours plein. L'écart relatif, appelé « lift », n'est jamais négatif pour le réseau. LightGBM et Chronos-2 traitent la disponibilité comme une variable parmi d'autres et se trompent de signe sur 12,5 à 45 % et 14,5 à 31,5 % des séries respectivement.

Ce contraste demande deux nuances. Pour LightGBM, les erreurs ne touchent que des séries déjà disponibles à plus de 80 % et ne dépassent pas 3,1 % : le défaut est réel mais petit. Ensuite, l'absence d'erreur du réseau n'est pas un résultat empirique, puisque sa structure l'interdit. LightGBM propose d'ailleurs des contraintes de monotonie, et la synthèse ne mentionne pas d'essai avec elles.

L'écart d'amplitude est plus frappant : sous 80 % de disponibilité, le lift médian va de 15,1 à 21,6 % pour le réseau, contre 0,3 à 7,4 % pour Chronos-2. Rien ne permet de dire qui a raison, car la demande réelle n'est pas enregistrée, et l'auteur le reconnaît. On peut en outre supposer qu'un stock s'épuise souvent parce que la demande est forte, ce qui brouille la lecture causale. Avant de dimensionner un rayon sur ces chiffres, un test avec une disponibilité réellement modifiée serait nécessaire.

### L'amortissement préserve la qualité, mais son coût se justifie surtout à grand volume
Réajuster un modèle bayésien à chaque arrivée de nouveaux produits relance une inférence, ici variationnelle : on cherche par optimisation une approximation de la loi des paramètres compatibles avec les données. L'amortissement paie ce calcul d'avance. Le modèle est d'abord ajusté sur 800 séries à long historique, ce qui décrit une série typique (la « loi a priori de population »). De nombreuses séries sont ensuite simulées à partir de cette description, et un réseau apprend, avec la bibliothèque BayesFlow, à passer de quelques jours de ventes à la loi des paramètres, en une seule passe.

La comparaison la plus instructive oppose ce réseau au réajustement, puisque le modèle est le même. Les scores sont des CRPS, qui jugent toute la distribution prévue et non une seule valeur (plus bas, mieux c'est). Le réseau obtient 1,519, 1,392, 1,353 et 1,406, contre 1,534, 1,419, 1,367 et 1,415. L'approximation par réseau ne dégrade donc rien ici. La référence est toutefois elle-même approchée : ces chiffres ne disent pas à quelle distance les deux se trouvent de la loi exacte.

Pour la vitesse, le seuil de rentabilité est de 224 à 264 séries traitées une par une, ou de 3 100 à 3 300 par lots de 200. Or chaque date ne compte que 200 séries froides et exige son propre entraînement. Dans la configuration testée, on peut en déduire que le réseau ne rembourse pas son coût, et 35 secondes de réajustement restent anodines pour un traitement nocturne. L'intérêt apparaît pour des prévisions à la demande, ou des milliers de nouveautés par cycle. Entraîner un seul réseau pour plusieurs dates, prévu dans la suite des travaux, changerait ce calcul.

### Avec peu d'historique, l'a priori appris compte plus que l'algorithme
Face aux autres méthodes, la précision ne tranche pas. Chronos-2, modèle pré-entraîné utilisé sans apprentissage, est en tête le 1er mai (1,484), LightGBM le 29 mai (1,317), le réseau aux deux autres dates. L'avantage du réseau sur LightGBM le 1er mai et le 12 juin disparaît quand le rééchantillonnage porte sur les produits plutôt que sur les séries.

Avec trois jours de ventes, le gain le plus net vient de la loi a priori apprise sur les séries anciennes : elle améliore de 17 à 20 % le score du réajustement par rapport à des a priori fixés à la main. Ce bénéfice est acquis sans aucun réseau. Sans la moindre vente, en revanche, la prévision ne fait pas mieux que la distribution des ventes des séries anciennes.

La calibration sépare davantage les candidats. LightGBM annonce des intervalles à 90 % qui ne couvrent parfois que les deux tiers des ventes. Ceux du réseau tiennent mieux en moyenne, mais sont trop larges à trois jours d'historique et ratent les jours de rupture. L'auteur déconseille donc de s'en servir pour fixer un stock de sécurité, soit précisément l'une des décisions visées.

Il s'agit d'une expérience conduite par l'auteur sur un seul jeu de données, avec code et commandes de reproduction. Ses réserves sont explicites : aucune des quatre dates n'est un jeu de test intact, LightGBM n'a pas été optimisé, et les effets des remises et promotions restent fixés à la main. La démonstration établit qu'une structure choisie peut garantir un comportement cohérent sans perte visible de précision. Elle n'établit pas que la réaction au stock ainsi obtenue est la bonne.

## Pourquoi ça compte
L'étude fournit un cas reproductible où l'on compare modèle bayésien amorti, gradient boosting et modèle de fondation sur des critères qui dépassent la précision : sens de l'effet du stock, couverture des intervalles et coût de calcul. Elle rappelle qu'une équipe qui veut simuler des décisions de rayon doit vérifier comment son modèle réagit à la variable qu'elle compte actionner.
