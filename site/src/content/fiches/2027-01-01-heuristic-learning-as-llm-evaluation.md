---
title: "Heuristic Learning as LLM Evaluation"
date: 2027-01-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.wangxisen.com%2Fblogs%2Fhl-for-llm-eval%3Futm_source=tldrai/1/010001a2cc777b4d-4c507a96-9e28-4a5a-aec9-cdc7b64bfb1f-000000/uvf6gKkJ4FOPpz3iwNlUnp1jzG2O_ThBHdRNyezIQGM=452"
canonical_url: "https://www.wangxisen.com/blogs/hl-for-llm-eval"
authors: ["Xisen Wang"]
keywords: ["évaluation des LLM", "apprentissage heuristique", "génération de programmes", "robotique", "benchmarks", "agents de code"]
theme: "IA"
tone: "opinion"
used_in: ["2027-01-01"]
---

## Résumé
Xisen Wang propose d'évaluer les LLM à travers l'« apprentissage heuristique » : un modèle écrit un programme, l'exécute, lit le résultat et le corrige, et c'est le programme obtenu qui est noté. L'idée s'appuie sur les expériences de Jiayi Weng, dont un programme écrit avec GPT-6.3 Astra atteint 66,0 % sur les 1 000 classes d'ImageNet, contre 56,5 % pour AlexNet. Au jeu de Go, à consigne et nombre de tours identiques, le programme de GPT-6.2 Astra gagne 15,6 % des parties et celui de 6.3 en gagne 75,0 %. L'auteur en tire un protocole (tâches, boucle et budget fixes, seul le modèle change) et prédit une bibliothèque publique de programmes servant aussi de classement vivant.

## Points clés
- La note porte sur un artefact exécutable et inspectable, produit par le modèle, plutôt que sur ses réponses.
- Trois axes de mesure : le coût pour obtenir un premier programme utile, son utilité sur des cas inédits sans régression, et sa taille et son coût d'exécution.
- Un programme de 365 octets fait rattraper et tourner un stylo à une main robotique simulée, avec 89,2 % de réussite sur 1 024 lâchers.
- La robotique fournirait un flux continu de tâches neuves, contre la saturation et la fuite des benchmarks figés.
- Le dispositif suppose une vérification automatique, donc un simulateur fidèle.

## Analyse approfondie
### Noter ce que le modèle laisse derrière lui

Le déplacement proposé est simple. Un benchmark classique interroge le modèle et compte les bonnes réponses. Ici, le modèle construit un logiciel qui résout le problème sans lui : des règles visuelles écrites en Python pour classer des images, un joueur de Go, un contrôleur qui pilote une main. La boucle d'écriture, d'exécution et de correction reste la même d'un modèle à l'autre, et l'écart de capacité doit apparaître dans le code livré.

L'exemple du stylo est le plus frappant. Le programme tient en quelques lignes : 48 constantes tassées dans une chaîne de caractères, et une formule qui choisit l'enchaînement des poses à partir de l'état initial. Il regarde le stylo une seule fois, puis répète huit poses à l'aveugle. L'environnement simulé d'Unitree ayant été publié après la sortie du modèle, Wang en conclut que ce code ne pouvait pas figurer dans les données d'entraînement.

Ce même exemple interroge le critère de taille. Une longueur en octets récompense les astuces de compression, et le résultat est presque illisible. Un programme court coûte peu à exécuter, mais n'est pas forcément facile à auditer ou à réparer. Or la réparation est au cœur de la proposition. L'auteur signale qu'une personne de son entourage a rendu le code plus robuste par quelques changements simples, sans les détailler.

### Un taux de réussite unique cache la falaise

L'argument le plus solide vient des limites reconnues. Une équipe extérieure a fait varier le frottement : avec 20 à 30 % de moins, le programme réussit encore 89 % du temps, mais à 40 % de moins il tombe à 50 %. Wang avait rencontré un piège voisin avec dix classes d'images : ajouter des règles faisait passer la précision d'entraînement de 55,4 % à 84,0 %, tandis que la validation reculait de 51,9 % à 50,5 %. Il en déduit que la note doit inclure une physique modifiée et la vitesse à laquelle un modèle répare son programme sans casser ce qui marchait.

C'est sans doute la partie la plus réutilisable, au-delà de la robotique. Pour tout code produit par un agent, la performance sur les cas vus pendant l'itération renseigne mal : il faut des cas tenus à l'écart, des conditions perturbées et des tests de non-régression. Le billet ne précise d'ailleurs pas selon quel protocole les 66,0 % sur ImageNet ont été mesurés, ni ce que la boucle pouvait voir des données d'évaluation. La comparaison avec AlexNet reste donc difficile à interpréter.

### Fixer la boucle ne suffit pas à isoler le modèle

La preuve qu'il s'agit déjà d'une évaluation repose sur l'expérience de Go : 512 parties contre le même moteur, mais une seule génération de programme par modèle, ce que l'auteur reconnaît. Les 512 parties mesurent précisément la force de chaque joueur obtenu, pas la probabilité que le modèle en produise un aussi bon à la tentative suivante. Le 16 décembre, [une keynote sur les évaluations rapportait](https://allienne.fr/le-veilleur/fiches/2026-12-16-neurips-2026-keynote-evals-the-rest-of-the-iceberg-and-horizons-to-explore/) que 23 exécutions identiques d'un benchmark d'agents s'étalaient de 58 à 77 %. Une boucle de 300 tours, où chaque choix conditionne les suivants, demande au moins plusieurs essais avant de classer des modèles proches.

Le point de départ de la comparaison mérite aussi prudence. Le 28 novembre, [une analyse montrait que GPT-6.2 Astra raisonnait nettement moins que son prédécesseur](https://allienne.fr/le-veilleur/fiches/2026-11-28-openai-may-be-in-cost-control-mode/), en tokens par tâche, et l'attribuait par hypothèse à une réduction des coûts. Le bond de 15,6 à 75,0 % peut donc mêler progrès réel et référence inhabituellement faible. Le protocole de Wang aurait un intérêt ici, à condition de publier les tokens consommés à côté du score.

La boucle elle-même n'est pas neutre : une consigne, un format de retour ou un budget peuvent convenir à un modèle plus qu'à un autre. Le classement obtenu vaudrait pour le couple modèle et boucle, sur des tâches vérifiables par programme, et non pour l'intelligence générale du modèle.

### La bibliothèque, promesse encore à démontrer

L'incitation imaginée est habile. Résoudre SWE-bench laisse des correctifs pour des bugs réglés depuis longtemps, alors qu'ici chaque cas résolu laisserait un contrôleur utilisable sans consommer de tokens. Ceux qui apportent leurs problèmes les plus durs repartiraient avec du code. Les tâches se renouvelleraient avec les nouvelles mains, les nouveaux objets et les nouvelles pannes, et un programme proche servirait de base pour le cas suivant.

L'appui offert à cet effet cumulatif est mince. Un script a trouvé en 1,3 seconde une prise adaptée à un stylo 10 % plus épais, faisant passer la réussite de 84,9 à 90,1 %. Cela montre qu'un ajustement local peut être bon marché, pas qu'un modèle sait réutiliser une bibliothèque pour des mains ou des objets différents. Les rangs illustrant le futur tableau sont fictifs, de l'aveu de l'auteur. Restent ouverts le coût de construction des simulateurs, la personne qui transforme une panne réelle en tâche simulée, et l'écart entre simulation et matériel, le programme du stylo n'ayant tourné qu'en simulation. Le premier test suggéré (le même stylo, quelques physiques modifiées, une heure, deux ou trois générations de modèles) est modeste et réalisable : c'est lui qui dirait si l'idée dépasse l'observation.

## Pourquoi ça compte
Évaluer un modèle sur le code autonome qu'il produit offre une piste face aux benchmarks saturés ou contaminés, avec des résultats exécutables et inspectables. Pour une veille, c'est une proposition à suivre plutôt qu'une méthode validée, tant que manquent les essais répétés et un protocole public.
