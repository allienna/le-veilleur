---
title: "Outcomes and Budgets | Devin"
date: 2026-12-17
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fdevin.ai%2Fblog%2Foutcomes-and-budgets%3Futm_source=tldrit/1/010001a27f0339d7-66f5ee5c-faa5-46e4-bebc-4c32b1a187bd-000000/ZJk4dWFdYzTyCnz9AB_-k2IpDL_siSawYRM0G8wVuGQ=452"
authors: ["Cognition (équipe Devin)"]
keywords: ["agents autonomes", "Devin", "budgets ACU", "optimisation CI", "réduction des coûts cloud", "Outcomes"]
theme: "IA"
tone: "news"
used_in: ["2026-12-17"]
---

## Résumé
Cognition présente « Outcomes and Budgets » pour les Devin Bots. On confie à un Bot un objectif mesurable à tenir (l'Outcome) et un budget, et il décide seul par où commencer, lance des sessions Devin, puis mesure l'effet de chaque changement. Cognition cite plusieurs cas internes. Les coûts Datadog auraient baissé de plusieurs millions de dollars, Devin Review coûterait 50 % de moins, le temps de CI médian serait passé de 13 à 4 minutes, et les tâches de Devin consommeraient 28 % de compute en moins. Selon l'article, le rôle de l'ingénieur passe du prompt tâche par tâche au choix des métriques à optimiser.

## Points clés
- Un Bot reçoit un Outcome (par exemple « passer sous 5 minutes de temps de CI médian ») et un budget en ACU. Il explore, expérimente et mesure l'impact de chaque changement pour choisir la suite.
- Coûts cloud : avec un budget de 450 ACU, un Bot a identifié en une journée environ 8 M$ d'économies annuelles potentielles sur Datadog (métriques inutilisées, logs debug, lignes de log redondantes).
- Devin Review : avec 250 ACU, un Bot a trouvé un réglage qui rend la revue en moyenne 50 % moins chère sans perte de qualité. Il a écarté une seconde passe de filtrage, qui dégradait le score sur le benchmark.
- CI : avec 800 ACU par semaine, le Bot CI a fusionné des centaines de PR. Le temps de build médian est passé de 13 à 4 minutes, et le taux de réussite sur `main` de 80 % à 96 %.
- Le budget sert d'arbitrage. Il évite de s'arrêter après la première PR comme de s'acharner sur des gains marginaux. Les Bots apparaissent dans un organigramme (dépenses, métrique suivie, tendance) accessible depuis Slack ou le webapp Devin.

## Analyse approfondie
Aujourd'hui, nous introduisons **Outcomes and Budgets pour les Devin Bots**. Vous pouvez désormais confier à un Bot un Outcome à prendre en charge, comme « faire passer notre temps de CI médian sous cinq minutes », ainsi qu'un budget pour y parvenir. Le Bot détermine par où commencer, lance des sessions Devin pour essayer différentes approches, et mesure l'impact de chaque changement pour décider de la suite.

Chez Cognition, nous avons demandé à l'un de nos Bots de prendre en charge la réduction de notre dépense cloud. Il a repéré du gaspillage dans la façon dont nous suivions nos métriques dans Datadog et a travaillé avec notre équipe infrastructure pour faire baisser la facture **de plusieurs millions de dollars**. Un autre Bot avait pour Outcome de réduire l'utilisation de compute de Devin à chaque session. Il a mené un test A/B sur Devin lui-même et livré des changements aboutissant à **28 % de compute en moins par tâche**.

Dans *Entering Level 7*, nous avons décrit des organisations autonomes où humains et Bots travaillent côte à côte, chacun responsable d'objectifs et de ressources clairs. Les Outcomes et les budgets en sont la première brique : au lieu de solliciter des agents ticket par ticket, vous confiez à un Devin Bot une cible mesurable et un budget, et vous le laissez porter le résultat.

### Réduire les coûts cloud
Walden a assigné à son Bot l'Outcome de réduire nos coûts cloud, avec **un budget de 450 ACU**. Le jour même, le Bot avait identifié environ **8 millions de dollars d'économies annuelles potentielles** sur notre facture Datadog et commençait à ouvrir des PR avec notre équipe infrastructure :

- Le Bot a examiné nos dashboards, alertes et notre code d'infrastructure Datadog pour trouver des métriques que personne n'utilisait. Une métrique inutilisée avait des milliers de combinaisons de tags sur nos serveurs, chacune facturée séparément. Le Bot a ouvert une PR pour nettoyer toutes les métriques inutilisées.
- Notre logger de production était en mode debug par défaut. Résultat : le service qui écrit les transcriptions de session envoyait un événement Datadog à chaque écriture, soit des milliards de logs redondants. Le Bot a supprimé ces instructions de debug en conservant les warnings et les erreurs.
- Chaque appel d'inférence de modèle écrivait six lignes de log distinctes dans Datadog, alors que cinq d'entre elles répétaient des informations déjà présentes dans la sixième. Le Bot a vérifié qu'aucun dashboard ni aucune alerte ne dépendait des cinq lignes superflues et les a supprimées, éliminant plus d'un milliard de logs par jour.

### Réduire le coût de Devin Review
Slava a assigné à son Bot l'Outcome de réduire le coût moyen de Devin Review sans sacrifier la qualité de détection des bugs. Il lui a alloué un budget de **250 ACU**.

- Le Bot a testé différentes modifications du harness de Devin Review sur notre benchmark de test interne. Il a trouvé un réglage qui produisait des économies significatives sur sa propre machine tout en préservant les performances de notre version de production de Devin Review.
- Pour estimer ce que ce changement coûterait sur du trafic réel, le Bot a pondéré les résultats selon la répartition entre petites et grandes pull requests que nous observons en production. Avec le nouveau réglage, la revue moyenne était **50 % moins chère**.
- Disposant encore de budget, le Bot a tenté d'ajouter une seconde passe à Devin Review pour filtrer les commentaires bruyants. Cela augmentait légèrement le coût, mais faisait baisser le score sur notre benchmark ; le Bot a donc recommandé de livrer uniquement le premier correctif.

### Accélérer la CI
Notre Bot CI a pour Outcome de rendre notre CI plus rapide, avec un budget de 800 ACU par semaine. En quelques semaines, il a fusionné des centaines de PR, faisant passer le temps de build médian de **13 minutes à 4** et le taux de réussite sur `main` de **80 % à 96 %** :

- La publication de notre image de staging sur `main` prenait **6 minutes** en médiane. Dans près de 90 % des builds, cette étape ne faisait que promouvoir une image déjà construite par la merge queue, et pourtant elle attendait un job Rust distinct qui téléchargeait un cache de 4,8 Go, exécutait un build no-op d'une seconde, puis ré-uploadait le cache avant de jeter le résultat. La suppression de ces dépendances inutiles a ramené le temps de publication **de 6 minutes à 3,6**.
- Sur près de 8 000 builds de la merge queue, chaque fois qu'un seul test était flaky, la CI relançait depuis zéro tout le shard de tests — **deux à trois minutes** par relance — juste pour revérifier un ou deux tests. Le Bot a modifié les jobs de test pour ne relancer sur place que les tests en échec, tout en corrigeant les tests flaky sous-jacents dans l'ensemble du dépôt.

Tout ce travail a été réalisé par les Devin Bots sans autre sollicitation que l'Outcome initial. Ils sont restés dans leurs budgets, nous ont alertés lorsqu'ils étaient bloqués ou avaient besoin d'une validation, et ont mesuré chaque changement fusionné par rapport à la métrique dont ils avaient la charge pour décider de la suite. Nos ingénieurs ont relu les PR et pris les décisions de jugement, au lieu de passer des semaines à fouiller dans les logs Datadog, les runs d'évaluation et les timelines de build.

### Pourquoi des budgets
Les Outcomes donnent une direction à un Devin Bot, et les budgets rendent la mission praticable et mesurable, aussi bien pour les humains que pour les Bots. Sans budget, un Devin Bot n'a aucun moyen de juger si une idée vaut la peine d'être poursuivie : soit il s'arrête après sa première PR, soit il continue à brûler des ressources pour des gains de plus en plus faibles. Un budget introduit un arbitrage concret à prendre en compte.

Les équipes d'ingénierie utilisent déjà les budgets pour arbitrer entre des priorités concurrentes : à partir de quand préférerions-nous dépenser le prochain dollar pour réduire les coûts cloud plutôt que pour gagner une seconde de CI ? Un Devin Bot adopte le même raisonnement. Avant de commencer, le Bot cartographie les opportunités, estime ce que coûtera chaque approche et dans quelle mesure elle devrait améliorer la métrique dont il a la charge. Le Bot propose un budget en fonction de ses constats, et l'équipe décide du financement.

Une fois le budget approuvé, le Bot et chaque session Devin qu'il lance puisent dans la même enveloppe partagée. Cela change son fonctionnement : il s'attaque d'abord aux correctifs à plus fort levier, utilise des modèles plus légers pour les vérifications de routine et réserve le mode Ultra aux investigations plus difficiles. Quand le solde devient faible, il se concentre sur la livraison des PR les plus prometteuses déjà en cours plutôt que de lancer de nouvelles expériences. S'il n'a plus de fonds mais voit encore un gain intéressant, il revient avec une estimation et demande un complément.

Un budget résout aussi le problème inverse. Dans une session de code ordinaire, ouvrir une PR et attendre la CI est un point d'arrêt naturel. Quand un Bot dispose encore de budget et n'a pas atteint sa cible, il continue d'avancer, et ne s'arrête que lorsqu'il atteint l'objectif, à court de pistes utiles, ou lorsqu'il a besoin d'une décision humaine.

### L'organigramme des Bots
Dès qu'une équipe gère plus d'un Outcome à la fois, le travail ne vit plus dans des conversations individuelles. Les Bots partagés de votre équipe apparaissent ensemble dans un organigramme, qui indique avec qui chaque Bot travaille, quel Outcome il porte, ce qu'il a dépensé et comment évolue sa métrique. Chacun dans l'équipe peut travailler directement avec ces Bots dans Slack ou dans le webapp Devin, d'autres surfaces arrivant bientôt.

C'est la boucle centrale décrite dans *Entering Level 7*. Au sein d'un Outcome, un Bot répartit son budget entre investigations et expériences. Un niveau plus haut, votre équipe observe l'organigramme, redouble d'efforts sur les objectifs qui paient et abandonne les chantiers qui ne mènent nulle part.

### Ce que cela change pour les ingénieurs
Travailler ainsi transforme le métier d'ingénieur : on passe du prompt de tâches à la décision de ce qu'il faut mesurer. Même des objectifs qui semblent subjectifs, comme l'UX produit ou l'onboarding, peuvent désormais être décomposés en chiffres qu'un Bot peut optimiser : temps de chargement des pages, décalages de mise en page, ou nombre de clics pour terminer un parcours. À mesure que les Bots deviennent plus rapides et moins chers, la ressource rare devient votre jugement sur les Outcomes qui valent la peine d'être fixés.

Choisissez une métrique que votre équipe suit déjà chaque semaine, connectez-y un Devin Bot, et assignez-lui un Outcome et un budget.

Commencez sur app.devin.ai/bots/outcomes et créez votre premier Outcome. Consultez la documentation pour en savoir plus.

## Pourquoi ça compte
Cet article illustre le passage des agents de codage « pilotés par prompt » à des agents pilotés par objectif mesurable et budget, une évolution à suivre pour la gouvernance et le coût des agents en entreprise. Il s'agit d'un billet produit de l'éditeur : les chiffres sont auto-déclarés et non vérifiés de manière indépendante.
