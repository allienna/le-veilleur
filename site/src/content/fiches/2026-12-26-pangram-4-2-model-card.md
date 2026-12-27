---
title: "Pangram 4.2 model card"
date: 2026-12-26
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.pangram.com%2Fresearch%2Fmodel-card%2Fpangram-4-2%3Futm_source=tldrai/1/010001a2ad9eed92-81220597-cd28-4dcf-a0b0-39f235a7a0c0-000000/a-f0Z_dHKPnNOtqOw-yThZWzmA0DDcB_KP0GwaoauRI=452"
canonical_url: "https://www.pangram.com/research/model-card/pangram-4-2"
authors: ["Ben Glickenhaus", "Katherine Thai", "Max Spero", "Bradley Emi", "Annamieka Aerts"]
keywords: ["détection de texte IA", "Pangram", "faux positifs", "modèles frontière", "évaluation de modèles", "fiche de modèle"]
theme: "IA"
tone: "research"
used_in: ["2026-12-26"]
---

## Résumé
Pangram Labs publie la fiche de Pangram 4.2, son détecteur de texte généré par IA, un réentraînement à architecture inchangée enrichi de productions des modèles les plus récents. L'éditeur annonce 0,0107 % de faux positifs sur un million de documents humains en anglais et 1,77 % de faux négatifs sur 126 846 textes issus de 12 modèles. Le gain le plus net porte sur un jeu difficile de fiction longue, où les faux négatifs passent de 48 % à 0,3 %. La fiche laisse aussi voir un point faible : 23 % de faux négatifs sur des avis juridiques générés par IA.

## Points clés
- Sur les textes de GPT-6.3 Astra, le taux de faux négatifs tombe de 7,1 % (version 4.1) à 2,2 %.
- Sur 11 domaines d'écriture humaine, le taux global de faux positifs passe de 0,014 % à 0,009 %.
- La détection par modèle va de 97,1 % (Gemini 4 Carbon) à 99,2 % (Claude Opus 5.6).
- L'outil vise la prose d'au moins 50 mots. Code, traductions automatiques, transcriptions, poésie et notation mathématique sont hors périmètre.
- Chaque segment est classé « humain », « assisté par IA » ou « généré par IA », avec un niveau de confiance et un score signalant l'usage probable d'un « humanizer » (outil qui réécrit un texte pour tromper les détecteurs).

## Analyse approfondie
### Ce que mesure la fiche
Un détecteur peut se tromper dans deux sens. Le faux positif accuse un texte humain, le faux négatif laisse passer un texte produit par une machine. Pangram retient des définitions strictes : un document entièrement humain compte comme faux positif dès qu'il n'est pas jugé 100 % humain, et un document entièrement généré compte comme faux négatif dès qu'il n'est pas jugé 100 % IA.

Côté humain, le test principal porte sur des textes du corpus web FineWeb antérieurs à 2022, donc écrits avant la diffusion massive des assistants. Le taux reste bas à toutes les longueurs, avec un maximum de 0,019 % entre 50 et 249 mots. Concrètement, 0,0107 % représente environ 107 documents humains mal classés sur un million. En multilingue, le taux est de 0,007 % sur 104 langues. Le turc ressort à 0,03 % et concentre 20 % des erreurs parmi les 23 langues prises en charge.

Côté machine, l'éditeur a tiré 12 000 requêtes d'un corpus de conversations réelles (LMSYS-Chat-1M) et les a soumises à 12 modèles réglés sur un raisonnement très poussé. Après retrait des refus et des réponses de moins de 50 mots, il reste 126 846 textes.

La méthode de fond consiste à entraîner le modèle sur des textes humains sous licence et sur leurs « miroirs synthétiques », c'est-à-dire des équivalents générés par IA, complétés par des cas pièges (« hard negatives »). La version 4.2 rafraîchit surtout cette matière avec les modèles de fin 2026.

### Le chiffre le plus instructif est celui de l'ancienne version
Le passage de 48 % à 0,3 % sur la fiction longue est présenté comme un progrès. Il indique aussi, par déduction, que la version 4.1 manquait près d'un texte sur deux dans ce registre, alors que les modèles récents avaient changé de style créatif. La performance d'un détecteur est donc datée : elle vaut pour les générateurs et les genres connus au moment de l'entraînement. Rien dans la fiche ne permet de prévoir le comportement face au prochain modèle.

Les 23 % de faux négatifs sur les avis juridiques vont dans le même sens. Ce résultat figure dans un tableau sans être commenté dans le texte, et aucune explication n'est proposée. Le taux global de 1,77 % ne dit donc pas ce qui se passe dans un domaine particulier. Le 16 décembre, [une keynote sur les évaluations soutenait qu'un score agrégé unique ne suffit pas pour juger un modèle](https://allienne.fr/le-veilleur/fiches/2026-12-16-neurips-2026-keynote-evals-the-rest-of-the-iceberg-and-horizons-to-explore/) et recommandait de publier des intervalles de confiance. La fiche ventile bien ses résultats par modèle, longueur et domaine, mais ne donne aucun intervalle.

### Ce que valent les preuves
Il s'agit d'une auto-évaluation d'éditeur. Elle est plus détaillée qu'un argumentaire commercial : effectifs indiqués, définitions explicites, jeux tiers, et engagement de ne pas entraîner ni calibrer sur les données d'évaluation. Les jeux externes restent toutefois exécutés et rapportés par le vendeur, sans reproduction indépendante mentionnée.

Les 0 % sur les essais d'apprenants non natifs répondent à une inquiétude connue sur les fausses accusations. Leur solidité dépend de l'effectif. Selon la « règle de trois » statistique, zéro erreur sur 5 795 textes reste compatible avec un taux d'environ 0,05 %, et zéro sur les 91 essais TOEFL avec un taux d'environ 3 %.

Plusieurs angles manquent dans les évaluations publiées :

- Les textes mixtes et la catégorie « assisté par IA » ne font l'objet d'aucun taux d'erreur, alors que c'est sans doute l'usage le plus ambigu.
- La fiche annonce des tests de robustesse aux guillemets, aux fautes de frappe ou aux changements de noms, sans en donner les résultats.
- La confiance par segment est dite calibrée, sans mesure montrant la qualité de cette calibration.
- Le seul résultat visiblement lié au contournement est le jeu StealthGPT (2,7 % de faux négatifs). Le score d'« humanizer » n'est pas évalué.
- Les faux négatifs ne sont pas ventilés par langue. Le taux de faux positifs très bas sur les langues non prises en charge (0,002 %) ne prouve donc pas que la détection y fonctionne.

### Pour une équipe qui envisage de l'utiliser
Un faible taux de faux positifs ne supprime pas le problème à grande échelle : une organisation qui analyse des dizaines de milliers de documents humains peut s'attendre à quelques accusations erronées, si ses textes ressemblent à ceux du test. L'éditeur reconnaît que ces erreurs peuvent nuire gravement et invite à replacer les résultats dans leur contexte. La déduction pratique est qu'un verdict doit ouvrir une vérification, pas la clore. Il faut aussi tester l'outil sur ses propres genres de documents, nettoyer en-têtes et annexes, préférer le texte brut ou le .docx au PDF, et recommencer à chaque nouvelle génération de modèles.

Le périmètre limite enfin certains usages. Le code en est exclu. Pour les contributions logicielles, la détection de prose n'aide donc pas à juger un correctif. Le 17 décembre, [le projet Go misait sur la responsabilité humaine](https://allienne.fr/le-veilleur/fiches/2026-12-17-go-contributions-in-the-llm-era/) : avoir relu son travail et pouvoir expliquer chaque ligne modifiée, une exigence qui ne dépend d'aucun détecteur.

## Pourquoi ça compte
La fiche donne des repères chiffrés sur la détection de texte IA face aux modèles de fin 2026, utiles à l'édition, à l'enseignement ou à la modération. Elle rappelle aussi que ces chiffres, produits par l'éditeur, varient fortement selon le domaine et vieillissent avec les modèles.
