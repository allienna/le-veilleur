---
title: "Part 1: Grading an analytics agent like an exam"
date: 2026-12-11
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fengineering.grab.com%2Fpart-1-grading-an-analytics-agent%3Futm_source=tldrdata/1/010001a25fa8afc7-aa8afdb9-50d2-48e8-b9a1-c8a92967fe1b-000000/9B6bk8Vn5IEAVSJz6k4Vx_HNrfnctcI40xZQ2X6ONfM=452"
keywords: ["agent IA", "évaluation", "golden dataset", "fiabilité", "Grab", "LLM"]
theme: "IA"
tone: "research"
used_in: ["2026-12-11"]
---

## Résumé
Grab a mis au point un agent d'analyse (basé sur sa plateforme interne BriX) pour répondre aux questions des équipes sur les métriques de fulfilment, et a construit un système d'évaluation rigoureux pour mesurer sa fiabilité. Le score d'exactitude de l'agent est passé de 15,1 % à 91,4 % en quatre mois grâce à un « golden dataset » de cas de test avec contrats de réponse, une règle de triage qui attribue chaque échec à un propriétaire, et une revue humaine empêchant l'agent de bachoter son propre examen. Un radar de performance à cinq axes (exactitude, efficacité des outils, vitesse, économie de tokens, santé du jeu de données) permet d'optimiser l'agent au-delà de la seule exactitude, comme l'a montré un test A/B sur la réorganisation des documents de contexte. L'équipe prévoit maintenant de construire la moitié « en ligne » du dispositif, pour évaluer les vraies sessions de production.

## Points clés
- Score d'exactitude passé de 15,1 % à 91,4 % en quatre mois grâce à une démarche d'évaluation rigoureuse (evals).
- Golden dataset : chaque cas comporte un contrat de réponse précis (source, table, filtres, valeur, date fixe).
- Triage systématique : chaque échec est attribué à un propriétaire identifié, après avoir écarté les cas de test défectueux.
- Risque d'overfitting maîtrisé : les documents de contexte restent indépendants de l'examen, et toute modification passe par l'approbation d'un analyste.
- Radar de performance à cinq axes (au-delà de l'exactitude) utilisé pour un test A/B ayant réduit les tokens de 28 % sans perdre en exactitude.
- Les golden datasets de Grab dépassent désormais 5 000 questions, et une « Partie 2 » prévoit d'intégrer les signaux issus des sessions réelles de production.

## Analyse approfondie
Dans toute l'entreprise, les équipes de Grab interrogent un agent d'intelligence artificielle (IA) sur les métriques de fulfilment, et ses réponses paraissent confiantes qu'elles soient justes ou non. Nous mesurons cette fiabilité à l'aide d'un examen rédigé par les analystes propriétaires de chaque sujet, d'une règle de triage qui oriente chaque échec vers la personne capable de le corriger, et d'une revue humaine qui empêche l'agent de « bachoter » son propre examen.

### La version courte
La première fois que nous avons noté l'agent, son score d'exactitude (correctness score) était de 15,1 %. Quatre mois plus tard, ce score atteignait 91,4 %. Chaque question dispose d'un « contrat de réponse » : la source, la table, les filtres et la valeur. Chaque question en échec est orientée vers le propriétaire capable de la corriger. Une question défectueuse est écartée en priorité, afin que personne ne corrige l'agent pour un mauvais test.

Au-delà du score d'exactitude, un radar de performance à cinq axes suit l'usage des tokens et la santé du jeu de données. Nous l'avons utilisé pour tester en A/B un changement dans l'organisation des documents. Nous notons avec le pass@1, une seule tentative par question, et nous relançons l'évaluation selon un calendrier régulier. Nous lisons un run comme une direction, et nous vérifions qu'un changement se maintient lors du run suivant.

### L'agent et notre approche
Fulfilment Analytics répond aux questions des équipes de la marketplace de livraison et de mobilité de Grab : produit, design, analytics, engineering, marketplace, ainsi que les équipes pays qui gèrent les opérations sur chaque marché. Pour répondre plus vite, nous avons construit un agent analytique sur BriX, la plateforme d'agents interne de Grab. Un collègue pose une question en langage naturel, dans le canal de demandes (« ask-channel ») de l'équipe sur Slack, dans BriX, ou dans un autre outil d'agent. L'agent trouve le bon document de contexte, interroge des métriques ou tables certifiées lorsqu'il a besoin d'un chiffre, et répond en citant ses sources. La figure 1 montre une question et sa réponse.

L'approche comporte trois volets. Les documents de contexte contiennent ce que les analystes savent de chaque domaine. L'agent oriente chaque question vers le bon document et les bonnes données. Les évaluations vérifient que les réponses sont correctes. Avant ce travail, le contexte vivait dans la tête des analystes et dans des fils de discussion dispersés ; nous l'avons donc consigné sous forme de documents revus pour chaque domaine. Chaque document possède un identifiant stable, de sorte qu'un cas d'évaluation peut désigner le document exact dont sa réponse doit provenir.

### Fiabilité, et le rôle des évaluations
Pour les équipes qui s'appuient sur l'agent, les réponses doivent être justes sur les points qui comptent : la bonne source, le bon chiffre, et les bonnes réserves, à chaque fois qu'elles interrogent l'agent. Le ton ne donne aucun indice. Une réponse construite sur la mauvaise table paraît tout aussi confiante qu'une réponse construite sur la bonne source.

Lire les réponses ne suffit pas. Il faut mesurer la fiabilité. Les évaluations (« evals ») sont notre instrument de mesure. Elles se déclinent en deux types :

Les évaluations hors ligne (offline evals) comportent quatre éléments : un jeu de données de référence (golden dataset) composé de questions avec contrats de réponse, une règle de triage qui envoie chaque échec au bon propriétaire, une boucle de revue qui empêche l'agent de bachoter son propre examen, et un radar de performance qui regarde au-delà du score d'exactitude.

La métrique phare est le score d'exactitude : la part des cas de référence auxquels l'agent répond correctement. Nous le rapportons pour chaque run d'évaluation hors ligne. Les autres scores décrivent l'usage des tokens, les appels d'outils, la vitesse et la santé du jeu de données, et ne remplacent jamais le score d'exactitude.

### Le premier examen : 18 sur 119
Plus tôt cette année, les analystes ont rédigé 119 questions sur leurs propres sujets. Chaque question était accompagnée de la réponse attendue et de la source dont elle devait provenir. Cet ensemble est devenu la première version du golden dataset. Nous avons fait tourner l'agent sur l'ensemble de ces questions sur la plateforme d'évaluation interne.

Il en a réussi 18, soit un score d'exactitude de 15,1 %. C'est notre point de départ. L'examen comme le modèle ont ensuite évolué, si bien que les scores ultérieurs montrent une progression sans constituer un « avant/après » contrôlé. Chaque chiffre suivant est mesuré par rapport à celui-ci.

Les échecs n'étaient pas aléatoires. La lecture des traces a révélé les mêmes schémas, encore et encore : l'agent ne trouvait pas le dossier du domaine, trouvait le dossier mais choisissait un document voisin, ou trouvait le document mais répondait avec une métrique adjacente. Pour corriger ces schémas à grande échelle, il a d'abord fallu rendre l'examen lui-même fiable.

### À quoi ressemble le golden dataset
Chaque question du golden dataset est un « golden case ». Un golden case comporte quatre champs : un nom, l'entrée utilisateur, le contexte, et la sortie attendue. Les exemples ci-dessous utilisent un espace réservé, la métrique X. La sortie attendue porte l'essentiel du poids. C'est un contrat de réussite qu'un correcteur peut vérifier, et que le prochain analyste peut retracer jusqu'à sa source.

Un golden case doit respecter quatre règles avant d'entrer dans le golden dataset :

1. Une date fixe. Écrire « au 2026-05 », jamais « la semaine dernière ».
2. Une source nommée. La métrique, la table ou le document dont la réponse doit provenir.
3. Un contrat de réussite. La sortie attendue précise la métrique, les filtres et la granularité (grain) qu'un correcteur vérifie.
4. Un raisonnement visible. Une réponse de type données montre la requête ainsi que le chiffre final.

Les cas couvrent des questions conceptuelles, des questions sur des données, des cas de clarification, et des demandes hors périmètre, comme demander à l'agent de modifier une configuration de production, où la bonne réponse est un refus.

### Chaque échec part vers le bon propriétaire
Un faible score d'exactitude montre que quelque chose ne va pas. Les premières revues de traces produisaient de longues listes d'observations qui n'appartenaient à personne. Nous avons construit une classification qui envoie chaque cas en échec à l'endroit où la correction doit avoir lieu, et chaque endroit a un propriétaire nommé. Le cas lui-même est vérifié en premier, afin que personne ne corrige l'agent pour un mauvais test.

### La boucle, pilotée par les analystes propriétaires des questions
Chaque correction suit le même cycle : rédiger ou corriger un cas ou un document, le faire revoir et merger, lancer l'évaluation, trier les échecs, corriger ce qui vous appartient, puis relancer. Un petit ensemble de « skills » d'agent porte chaque étape, et les analystes font tourner la boucle pour leurs propres équipes.

Les skills peuvent modifier à la fois le golden dataset et les documents de contexte, donc chaque changement nécessite l'approbation d'un analyste. Sans ce contrôle, un agent pourrait copier la réponse attendue d'un cas dans un document de contexte. L'agent réciterait alors la réponse plutôt que de la déduire, et le score grimperait sans que l'agent ne s'améliore réellement. C'est de l'overfitting (surapprentissage).

Les skills ne font que proposer un diff. Un analyste approuve chaque changement avant le run suivant.

Pour la même raison, les documents de contexte restent indépendants de l'examen. Ils contiennent des définitions, des formules, des tables sources et des indices de routage. Ils ne contiennent jamais une réponse issue du golden dataset, une valeur codée en dur, ou une tolérance de notation.

### Au-delà du score d'exactitude : un radar de performance
Le score d'exactitude indique si les réponses sont justes. Il ne dit pas combien de tokens ont été utilisés, ni si l'examen lui-même est sain. Un cas qui réussit après de nombreux appels d'outils et une longue attente est proche de l'échec : un appel d'outil supplémentaire peut le faire dépasser la limite de l'agent. Chaque run d'évaluation rapporte aussi cinq scores, chacun de 0 à 100, où plus est mieux :

- Exactitude (Correctness) : la part des cas qui réussissent.
- Efficacité des outils (Tool efficiency) : moins d'appels d'outils par cas, par rapport au budget alloué par cas.
- Vitesse (Speed) : moins de temps pour répondre.
- Économie de tokens (Token economy) : moins de tokens par cas.
- Santé du jeu de données (Dataset health) : la part des cas qui passent le portail de validation.

Réunis, ces cinq scores forment un radar, et un run sain remplit la forme. Le radar est diagnostique. Il ne modifie jamais le score d'exactitude, mais il indique où regarder en premier. Il nous a aussi donné un moyen de juger des changements qui ne font pas bouger l'exactitude, comme le montre le test A/B ci-dessous.

Après chaque run, chaque sujet reçoit un rapport comme celui ci-dessous. L'analyste du sujet le lit dans l'ordre numéroté : ce qui a tourné, le score, qui est propriétaire de chaque échec, puis les traces en échec.

#### Un test A/B : restructurer un sujet
La façon dont nous organisons les documents de contexte est un choix de conception, nous l'avons donc testé comme tel. Un sujet conservait 13 documents dans un seul dossier plat, dont sept étaient des variantes de la même famille de métriques, en concurrence dans une unique table de routage de 12 lignes. La version A conservait cette structure. La version B divisait le sujet en deux dossiers produit, chacun avec son propre routeur, sous un routeur de sujet de 5 lignes. Nous avons fait tourner les mêmes cas sur un modèle figé (pinned) sur les deux versions, sans rien changer d'autre.

Le cas médian a utilisé 28 % de tokens en moins, les appels d'outils ont chuté de 9 %, et le score de vitesse est passé de 84 à 87. Onze des 12 cas appariés ont utilisé moins de tokens, et le nombre de réussites n'a pas changé. Le cas le plus net s'est retrouvé derrière son propre routeur produit et est passé de 18 appels d'outils à 6. Avec une table courte à lire, l'agent a restreint sa recherche plus tôt au lieu de balayer tout le dossier.

Dans ce run, la restructuration a réduit les tokens et les appels d'outils, et le nombre de réussites est resté le même. L'agent est devenu moins coûteux et plus rapide sans perdre en exactitude.

L'argument en faveur de la restructuration est le coût et la maintenabilité. Il s'agissait d'un seul run pour chaque version, nous le lisons donc comme une direction. Un second sujet, restructuré de la même manière, est lui aussi devenu moins coûteux : 12 % d'appels d'outils en moins et 15 % de tokens en moins.

### Comment le score a évolué, et comment nous l'interprétons
Chaque point du graphique ci-dessous a une cause différente, et deux de ces causes ont changé l'examen lui-même.

#### Comment nous lisons le score
Nous notons l'exactitude avec le pass@1 : chaque cas tourne une fois, et le score d'exactitude est la part des cas du golden dataset qui réussissent. L'objectif est de 90 %. Nous relançons l'évaluation hors ligne selon un calendrier régulier, et après tout changement de contexte, de prompts, ou de modèle, si bien que le score constitue un historique de runs individuels.

Cet historique doit être lu avec prudence. Un run isolé peut évoluer pour des raisons autres que le changement que nous avons effectué ; nous lisons donc un gain sur un run comme une direction, et nous vérifions qu'il se maintient lors du run périodique suivant.

Nous connaissons les alternatives. Faire tourner chaque cas k fois donne le pass@k, qui considère un cas comme réussi si au moins une tentative réussit. L'étude τ-bench utilise le pass^k, plus strict, où chaque tentative doit réussir, et rapporte des agents sous les 50 % à une tentative et sous les 25 % à huit tentatives. Les tentatives répétées multiplient le coût d'un run, donc pour l'instant le pass@1 selon un calendrier régulier est la métrique opérationnelle.

### Ce qu'un examen hors ligne ne peut pas voir
Un examen hors ligne ne teste que les questions que quelqu'un a pensé à écrire. Il les teste aussi une par une : chaque golden case a une seule entrée utilisateur. Les questions réelles posées par les personnes qui utilisent l'agent en production sont différentes.

La plateforme d'évaluation peut déjà rejouer un historique de conversation fixe et noter uniquement la réponse suivante. C'est utile pour une régression ciblée : prendre une conversation réelle jusqu'au point où l'agent s'est trompé, et tester si la réponse suivante est désormais correcte. Elle ne peut pas tester la façon dont l'agent gère une conversation entière, car l'historique rejoué ne réagit jamais à ce que dit l'agent.

Les sessions réelles portent aussi le signal le plus fort que nous n'utilisons pas encore : un utilisateur qui écrit « non, je voulais dire X ». Cette correction énonce la bonne réponse dans les mots mêmes de l'utilisateur.

### Et ensuite ?
L'examen continue de grandir. Dans toute l'entreprise Grab, les golden datasets de l'agent de données comptent désormais plus de 5 000 questions, et chaque équipe a un objectif d'au moins 200. Chaque équipe rédige des cas pour son propre domaine, si bien que le total croît à mesure que de nouvelles équipes rejoignent l'initiative, et nous faisons tourner et surveillons les évaluations en continu.

L'approche fonctionne aussi hors de l'analytics. Un golden dataset avec des contrats de réponse, une règle de triage qui oriente chaque échec vers un propriétaire, et une boucle de revue pilotée par les experts du domaine s'appliquent à tout agent qui répond à des questions à partir d'un corpus de connaissances.

Ensuite, nous construisons la moitié « en ligne » de la boucle : un score sensible à l'intention (intent-aware) pour les sessions réelles de production, calibré sur des étiquettes humaines, qui réinjecte de nouveaux cas dans l'examen. Ce sera la Partie 2.

Dans les termes d'autonomie de l'article « How AI is transforming analytics at Grab », l'examen est ce qui permet à un analyste de confier des questions routinières à l'agent tout en conservant la responsabilité de la réponse. Le golden dataset définit précisément quelles questions cette délégation couvre.

Nous remercions Christian Coffrant, Benjamin Sin, et Avinaash Padmanabhan pour leur contribution à ce travail.

## Pourquoi ça compte
Cet article propose une méthodologie concrète et reproductible pour évaluer la fiabilité d'agents IA en production au-delà des benchmarks classiques, un sujet central pour toute équipe qui déploie des agents LLM sur des données d'entreprise. Il illustre aussi comment éviter le piège de l'overfitting humain-assisté lorsqu'un agent peut modifier son propre jeu de test.
