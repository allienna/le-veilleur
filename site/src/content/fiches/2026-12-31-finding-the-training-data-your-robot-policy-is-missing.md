---
title: "Finding the training data your robot policy is missing"
date: 2026-12-31
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Frerun.com%2Fblog%2Fcounterfactual-learning%3Futm_source=tldrai/1/010001a2c75137d2-13613cd9-ca82-4a2b-8f6c-41a732318bcb-000000/AX3cxtP0botv-7N7M2Vd_p_9IDcWw9Z0aMpCmv6Cx08=452"
canonical_url: "https://rerun.com/blog/counterfactual-learning"
keywords: ["apprentissage par imitation", "robotique", "données contrefactuelles", "dérive d'action", "sélection de données", "évaluation des modèles"]
theme: "IA"
tone: "tutorial"
used_in: ["2026-12-31"]
---

## Résumé
Ce billet publié par Rerun reproduit une méthode du CSIRO (D'urso et al., 2026) qui répare une politique robotique fragile sans collecter de nouvelles démonstrations : on modifie des détails visuels sans rapport avec la tâche, on mesure de combien les actions prédites changent, puis on réentraîne sur une petite sélection des pires cas. En simulation, sur la condition la plus dure, le succès passe de 5 % à 58 % avec vingt exemples tirés au hasard, et à 70 % avec vingt exemples choisis selon cette mesure. La reproduction révèle aussi des défauts dans la récompense, dans les images modifiées et dans le critère de succès lui-même. Sur des données réelles, les résultats vont dans le même sens, mais uniquement hors ligne.

## Points clés
- La « dérive d'action » compare les actions prédites sur une image d'origine et sur sa variante, pour repérer les situations où la politique est fragile sans exécuter le robot.
- Vingt exemples contrefactuels suffisent à redresser nettement la politique en simulation, le succès sans perturbation restant à 99 %.
- Le critère de succès d'ACT validait des essais où le cube retombait sur la table après avoir été touché par la seconde pince.
- Une vérification géométrique a montré que des objets distracteurs traversaient la trajectoire dans 34 démonstrations sur 50, au niveau le plus fort.
- Sur 50 épisodes téléopérés réels, la politique réparée reproduit presque aussi bien les actions humaines sur les images modifiées que sur les originales.

## Analyse approfondie

### Un cube tombé compté comme réussite
Le plus instructif dans cette reproduction est ce qu'elle découvre sur ses propres instruments de mesure. La tâche consiste, avec deux bras simulés sous MuJoCo (un moteur physique), à saisir un cube d'une main et à le passer à l'autre. Le code d'évaluation d'origine déclare la réussite dès que la pince receveuse touche le cube soulevé, sans regarder la suite. En triant les essais selon la hauteur finale du cube, le billet trouve des centaines de « succès » où celui-ci finit sur la table, dont 318 après avoir été levé à plus de 20 cm.

L'effet est presque nul sur la scène intacte (2 essais sur 300), mais considérable sous perturbation : avec les distracteurs les plus proches, le succès tombe de 52 % à 28 %. Une métrique qui paraît juste en conditions nominales peut donc se dégrader précisément là où l'on cherche à comparer des méthodes de robustesse. Le billet ne précise pas si les taux de 5 %, 58 % et 70 % exigent que le cube soit encore tenu à la fin. Ces chiffres sont donc à lire avec cette réserve.

Un second défaut touchait la récompense intermédiaire : quand un doigt appuie sur le cube, le contact avec la table disparaît du simulateur pendant un pas, et le code en conclut que le cube est levé. Sur 14 essais ratés, la récompense en créditait 5 d'un soulèvement, contre 1 seul réel.

### Une fragilité mesurée sans faire bouger le robot
L'apprentissage par imitation entraîne un modèle à reproduire des démonstrations, ici 50 trajectoires de 400 pas avec ACT, une architecture qui prédit d'un coup les 100 actions suivantes. La politique réussit à 95 %, mais un éclairage différent ou un objet en plus suffit à la perturber, et collecter des démonstrations par téléopération coûte cher.

La méthode part d'instants déjà enregistrés. Chaque image est rendue à nouveau avec un changement qui ne devrait rien modifier au geste : couleur de table, éclairage, cubes distracteurs, patch gris sous l'objet. La politique prédit sur les deux versions, et l'écart entre les prédictions constitue la dérive. Rien n'est exécuté, ce qui rend la mesure peu coûteuse : 44 000 paires d'images en environ 16 minutes.

Pour donner un sens physique à ce score, le billet superpose dans une scène 3D deux bras « fantômes » correspondant aux deux commandes. Dans le pire cas sous éclairage fort, au moment de la saisie, la commande issue de l'image propre reste à environ 2 cm de la démonstration, celle issue de l'image modifiée à 5 à 7 cm, poignet tourné d'environ 34°, pour un cube de 4 cm. La pince se serait refermée à côté.

La validation d'ensemble est une corrélation de rang de 0,86 entre la dérive moyenne et le taux d'échec réel, proche des 0,88 de l'article d'origine. Elle porte toutefois sur le classement de 11 conditions, pas sur celui des exemples individuels que l'on sélectionne ensuite. Le billet rappelle d'ailleurs, à la suite de l'article, qu'une forte dérive peut n'être qu'une autre façon valable d'agir, et qu'une faible peut cacher un problème ultérieur. D'où l'inspection visuelle avant tout entraînement.

### Un contrefactuel faux devient une étiquette fausse
Le réentraînement associe à chaque image modifiée l'action démontrée d'origine. Toute la méthode suppose donc que le changement n'affecte pas la tâche. Or un distracteur placé sur le chemin du bras invalide cette action, et la caméra de dessus ne distingue pas un cube passant au-dessus d'un objet d'un cube passant au travers. Le contrôle retenu est géométrique : à chaque pas, calculer la distance entre pinces, cube et distracteurs. Il a détecté des pénétrations allant jusqu'à 7,1 mm, corrigées en éloignant les objets.

Sur le réel, sans simulateur, l'image elle-même est retouchée. Comme la caméra haute est fixe, la médiane d'un épisode donne la table vide, et tout le reste reçoit un masque interdit à la retouche. Sur 450 combinaisons, aucun pixel protégé n'a été modifié. Le prix est un réalisme limité : les zones d'ombre des bras restent intactes. Le billet préfère ce procédé vérifiable à une retouche générative plus crédible mais difficile à contrôler, un arbitrage sensé quand une erreur contamine directement les étiquettes.

### L'essentiel du gain vient de l'ajout de variantes, la sélection l'affine
Le budget est de 20 couples démonstration-condition parmi 550, soit 800 images avec un pas sur dix : moins anecdotique que « vingt exemples » ne le suggère. Prendre simplement les plus fortes dérives revient à répéter vingt fois la condition la plus dure. La méthode de l'article y consacre la moitié du budget et répartit le reste sur l'éclairage et la couleur de table.

Les chiffres cités invitent à hiérarchiser. Passer de 5 % à 58 % avec un tirage aléatoire représente 53 points, et la sélection guidée en ajoute 12. L'apport du tri est réel dans cet essai, mais une équipe obtiendrait déjà beaucoup en ajoutant des variantes au hasard. De plus, les conditions d'évaluation sont celles qui ont servi à fabriquer les contrefactuels : la robustesse à un type de changement jamais vu n'est pas démontrée.

Sur les tasses téléopérées, l'erreur de la politique d'origine augmente de 18 % sous les modifications combinées. Vingt exemples aléatoires ramènent le pire cas à 5 %, vingt exemples guidés placent chaque variante à 1 % près de l'original. La mesure porte sur 10 épisodes mis de côté, avec une seule graine et sans robot, ce que le billet reconnaît comme un indice et non une preuve. La dérive y trouve un autre usage plausible : indiquer aux opérateurs quelles scènes enregistrer ensuite.

Le billet est aussi une démonstration commerciale de Rerun, qui sert à chaque étape. La leçon reste transposable : conserver l'état complet du simulateur, aligner métriques et prédictions sur les mêmes pas de temps, et regarder les cas extrêmes depuis un autre angle que celui de la politique. Le code est publié et fonctionne avec la version locale open source.

## Pourquoi ça compte
Réparer une politique robotique en ciblant des variantes de données existantes est une piste peu coûteuse face à la téléopération, même si elle reste à confirmer sur un robot réel. Le cas rappelle surtout qu'un critère de succès ou un jeu de données augmenté se vérifie avant de comparer des modèles.
