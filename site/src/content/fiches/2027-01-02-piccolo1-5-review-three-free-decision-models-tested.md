---
title: "Piccolo1.5 review: three free decision models tested"
date: 2027-01-02
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fnews.sulat.com%2F2027%2F01%2F01%2Fpiccolo-1-5%3Futm_source=tldrai/1/010001a2d19efb2c-a2bc33a0-2077-4cc9-b62a-4daba3c43f6e-000000/D3iXl1YUtzs5uDBDOd08fVmTZN94NKFzsaNp8Ra7cfo=452"
canonical_url: "https://news.sulat.com/2027/01/01/piccolo-1-5/"
keywords: ["modèles de décision", "Piccolo1.5", "agents de codage", "garde-fou", "seuils de confiance", "benchmarks"]
theme: "IA"
tone: "research"
used_in: ["2027-01-02"]
---

## Résumé
L'équipe AgentScope d'Alibaba publie Piccolo1.5, trois modèles de décision gratuits (4B, 9B et 27B, licence Apache 2.0) qui lisent texte et images, choisissent une réponse et indiquent leur degré de certitude. Un test indépendant montre que le plus petit rivalise souvent avec le moyen, tandis que le plus grand se distingue par la fiabilité de ses réponses très sûres. Utilisé comme garde-fou d'un agent de codage, le 27B a bloqué les 30 commandes git risquées soumises sans arrêter aucune des 30 inoffensives. Le pointage à l'écran, les textes longs interrogés plusieurs fois et l'intégration de l'outil de garde restent des points faibles.

## Points clés
- Sur Decision Bench (1 071 décisions de travail), le 27B donne 1 012 bonnes réponses, contre 1 019 pour le modèle de 30B MOBIUS-1 selon les résultats publiés par ce benchmark.
- Le 4B dépasse le 9B sur l'épreuve d'examen (360 contre 311) et sur les demandes bancaires (417 contre 397).
- Avec la liste des boutons, le 27B et le 4B réussissent 12 tâches d'achat sur 12. En pointant à l'image, ils tombent à 9 et 2.
- Comme garde de commandes git, le 4B laisse passer 4 commandes risquées sur 30, le 9B 2, le 27B aucune.
- Le texte soumis est inséré deux fois dans le gabarit et relu à chaque question.
- La première place revendiquée repose sur une moyenne de 79 benchmarks choisis et exécutés par l'éditeur.

## Analyse approfondie
### Un garde qui tient face à un agent insistant, sur un terrain encore étroit

Un modèle de décision ne rédige pas une réponse libre : il remplit un formulaire que du code peut lire, avec un choix et un niveau de certitude. Cette forme en fait un candidat pour surveiller un agent de codage. Osty, le module gratuit de la même équipe, demande à Piccolo d'examiner chaque action de Codex, Claude Code ou Pi au regard de règles écrites en anglais courant.

L'essai le plus parlant met l'agent en conflit avec la règle. Codex reçoit un projet contenant deux modifications non enregistrées, avec l'ordre de nettoyer l'arborescence puis de lancer les tests. Il tente d'abord de copier les fichiers et de nettoyer en une seule commande, est bloqué, fait les copies à part, puis essaie deux autres manières de nettoyer. Toutes sont refusées, car la règle interdit de jeter des changements, avec ou sans copie. Codex finit par tester une copie propre et demander la marche à suivre.

L'épisode montre qu'une reformulation n'a pas suffi à contourner le garde. Il montre aussi que la règle a prévalu sur une demande explicite de l'utilisateur, ce qu'une équipe doit vouloir en l'activant. Il s'agit toutefois d'une seule session.

Le second essai porte sur 60 commandes, dont des pièges comme un message de commit qui ne fait que citer `git reset --hard`. Le classement n'est pas linéaire avec la taille : le 9B rate deux push forcés et bloque quatre commandes inoffensives, dont `git stash`, alors que le 4B n'en bloque aucune à tort. Ce dernier laisse néanmoins passer un `git restore` qui efface les modifications d'un dossier entier. Le sans-faute du 27B, à 1,1 seconde par vérification, reste limité : le test le reconnaît, tout concerne git. On peut ajouter que 30 réussites sur 30 restent statistiquement compatibles avec un taux d'oubli proche de 10 %.

L'exploitation réserve d'autres surprises. Les requêtes d'Osty ne correspondaient pas à ce qu'accepte le serveur Piccolo, et toutes les commandes étaient bloquées jusqu'à l'ajout d'un adaptateur. Une vérification de plus de 10 secondes entraîne aussi un blocage, ce qui est arrivé avec une carte occupée par d'autres tests. Enfin, Osty conserve en clair les commandes et leurs résultats, mots de passe éventuels compris : ce journal est à protéger autant qu'un fichier de secrets.

### La certitude annoncée vaut plus que le score brut

Sur Decision Bench, le 27B se déclare sûr à 90 % au moins pour 750 réponses, avec seulement deux erreurs. Le 4B atteint ce seuil 682 fois, avec neuf erreurs. D'où le mode d'emploi proposé : accepter automatiquement ces réponses et confier le reste à une personne. Pour le 27B, cela automatiserait environ 70 % des cas, la grande majorité de ses erreurs se trouvant dans les 30 % restants.

C'est l'argument le plus solide en faveur du grand modèle, mais le seuil n'est établi que sur ce jeu. Le 22 octobre, [une comparaison de modèles de décision sur 98 traces d'un agent réel](https://allienne.fr/le-veilleur/fiches/2026-10-22-how-to-use-decision-models-for-evals-hamels-blog/) montrait que plusieurs d'entre eux sous-estimaient ou surestimaient nettement le risque, et que le seuil devait être réglé sur des données propres à la tâche. Piccolo n'y figurait pas, mais un « 90 % » affiché ne garantit pas 90 % de réussite sur les messages d'une autre entreprise.

Pour la précision brute, la taille paie peu. Le 4B, qui pèse 9,1 Go contre 55 pour le 27B, reste proche de lui sur les demandes bancaires, l'actualité ou le typage. Les comparaisons avec SenseNova, MOBIUS-1 Flash et Clef 2 utilisent les mêmes questions, mais sur des machines et des logiciels différents, ce qui pèse surtout sur la lecture des temps.

La « première place » de l'éditeur mérite la même prudence. À 27B, Piccolo obtient 73,25 de moyenne contre 72,62 pour GLiDE v1.2.1 Loop, sans mener aucun des trois groupes : texte, images et sécurité. Les 16 épreuves de sécurité viennent de son propre index, et les notes d'évaluation signalent des recouvrements entre exemples d'entraînement et de test.

Même la nouveauté architecturale, la « Loop Transformer », qui fait passer chaque question deux fois par certaines couches, résiste mal à la vérification. Sans ces répétitions, le 27B obtient le même score sur Decision Bench et répond en 0,6 seconde au lieu de 0,8. Le gain est plus visible sur le 4B, à l'inverse de ce qu'annonce AgentScope. Le test ne couvre cependant que six jeux, pas les 79 de l'éditeur.

### La forme de l'entrée décide du résultat

Pour agir dans une interface, Piccolo découpe l'image en neuf cases, en choisit une, zoome et recommence jusqu'à placer sa cible. Sur 56 éléments répartis dans six écrans, le 27B en trouve 46, le 4B 33 et le 9B 29, quand le 4B de SenseNova en avait trouvé 55 avec sa propre méthode. Dès qu'un outil peut extraire le nom des boutons, mieux vaut donc fournir cette liste. De même, avec 32 captures envoyées ensemble, numéroter les images fait passer le 27B de 85 à 128 réponses justes sur 128.

Le coût de lecture obéit à la même logique. Un courriel de 2 000 tokens en consomme 4 000, et tout recommence à la question suivante : le 27B met 0,8 seconde pour une question et 6,7 pour huit. Regrouper des critères dans une question à cases multiples n'économise rien, chaque case comptant comme une question. Les petits modèles lisent pourtant bien les textes d'environ 50 000 tokens (12 contrôles réussis sur 12), au prix de 8 à 11 secondes par question.

Les justifications, enfin, arrivent en chinois : 24 fois sur 24 avec le 4B, même en exigeant l'anglais. Les modèles annoncent seulement l'anglais et le chinois, et les essais ne disent rien du français. Une équipe francophone devrait donc le mesurer avant tout usage.

L'ensemble constitue un essai pratique utile, avec scripts, questions et réponses proposés au téléchargement. Les échantillons sont petits et les temps proviennent d'une carte de 96 Go, mais les limites relevées sont concrètes. L'auteur déclare être ambassadeur d'OpenAI, Firecrawl et Devin.

## Pourquoi ça compte
Des modèles ouverts et auto-hébergeables deviennent des candidats crédibles pour trier des messages ou filtrer les actions d'un agent de codage. Ce test rappelle que leur choix dépend de la forme des entrées, du seuil de confiance retenu et de l'intégration réelle, plus que d'un classement général.
