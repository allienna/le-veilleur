---
title: "Part 1: Grading an analytics agent like an exam"
date: 2026-12-15
url: "https://substack.com/redirect/e2b639f6-d3cb-4ffe-98cd-1bcb8582aa58?j=eyJ1IjoiN3Y1bG1jIn0.HlvPOGYPdVknSYzEK1JIj6IFkAFn8zuyjtfU9Mbft9Q"
authors: ["Grab (équipe Fulfilment Analytics)"]
keywords: ["agent analytique", "évaluation", "golden dataset", "fiabilité", "pass@1", "Grab"]
theme: "IA"
tone: "research"
used_in: ["2026-12-15"]
---

## Résumé
Grab a construit un agent d'analytics qui répond aux questions sur les métriques de fulfilment. Ses réponses paraissent toujours assurées, qu'elles soient justes ou fausses. L'équipe le note donc avec un « examen » (golden dataset) rédigé par les analystes propriétaires de chaque sujet. Chaque échec est ensuite routé vers la personne capable de le corriger, et une revue humaine empêche l'agent de s'adapter à son propre examen. Le score de correction est passé de 15,1 % (18 questions sur 119) à 91,4 % en quatre mois. Un radar de performance à cinq axes complète ce score, et un test A/B sur la réorganisation des documents a réduit les tokens de 28 % sans perte de précision.

## Points clés
- Le golden dataset repose sur des « contrats de réponse » : une date fixe, une source nommée, un contrat de réussite vérifiable et un raisonnement visible (la requête, pas seulement le chiffre).
- Chaque échec est classé et envoyé au responsable qui peut le corriger. Le cas de test est vérifié en premier, pour que personne ne corrige l'agent à cause d'un mauvais test.
- Les skills de l'agent ne font que proposer des diffs, et un analyste approuve chaque changement. Cela évite l'overfitting, c'est-à-dire un agent qui récite les réponses attendues au lieu de les dériver.
- Un radar à cinq axes (correction, efficacité des outils, vitesse, économie de tokens, santé du dataset) sert de diagnostic. Un test A/B a montré que scinder un dossier plat en deux sous-dossiers avec routeurs réduit les tokens de 28 % et les appels d'outils de 9 %, avec le même nombre de réussites.
- Le score est mesuré en pass@1 (une tentative par question) avec un objectif de 90 %. Un seul run est lu comme une direction, qui doit se confirmer au run suivant. Les limites de l'examen hors ligne sont connues, et la partie en ligne (sessions de production) fera l'objet de la Partie 2.

## Analyse approfondie

Des équipes de tout Grab interrogent un agent d'intelligence artificielle (IA) sur les métriques de fulfilment, et ses réponses ont l'air assurées, qu'elles soient justes ou non. Nous mesurons cette fiabilité grâce à un examen rédigé par les analystes qui possèdent chaque sujet, à une règle de triage qui route chaque échec vers la personne en mesure de le corriger, et à une revue humaine qui empêche l'agent de s'adapter à son propre examen.

## La version courte

La première fois que nous avons noté l'agent, son score de correction était de 15,1 %. Quatre mois plus tard, il atteignait 91,4 %. Chaque question possède un contrat de réponse : la source, la table, les filtres et la valeur. Chaque question échouée est routée vers le responsable qui peut la corriger. Une question défectueuse est écartée en premier, afin que personne ne corrige l'agent à cause d'un mauvais test.

Au-delà du score de correction, un radar de performance à cinq axes suit l'usage des tokens et la santé du dataset. Nous l'avons utilisé pour un test A/B sur un changement d'organisation des documents. Nous notons en pass@1, une tentative par question, et relançons l'évaluation selon un calendrier régulier. Nous lisons un run isolé comme une direction, et attendons qu'un changement se confirme au run suivant.

## L'agent et notre approche

Fulfilment Analytics répond aux questions d'équipes de toute la marketplace de livraison et de mobilité de Grab : produit, design, analytics, ingénierie, marketplace, ainsi que les équipes pays qui gèrent les opérations sur chaque marché. Pour répondre plus vite, nous avons construit un agent d'analytics sur BriX, la plateforme interne d'agents de Grab. Un collègue pose une question en langage naturel, dans le canal de questions de l'équipe sur Slack, dans BriX ou dans un autre outil d'agent. L'agent trouve le bon document de contexte, interroge des métriques ou des tables certifiées quand il a besoin d'un chiffre, et répond en citant ses sources. La figure 1 montre une question et sa réponse.

L'approche comporte trois volets. Les documents de contexte contiennent ce que les analystes savent de chaque domaine. L'agent oriente chaque question vers le bon document et les bonnes données. Les évaluations vérifient que les réponses sont correctes. Avant ce travail, le contexte vivait dans la tête des analystes et dans des fils de discussion dispersés ; nous l'avons donc consigné dans des documents revus, un ensemble par domaine. Chaque document possède un identifiant stable, de sorte qu'un cas d'évaluation peut désigner le document exact d'où sa réponse doit provenir.

## La fiabilité, et le rôle des évaluations

Pour les équipes qui s'appuient sur l'agent, les réponses doivent être justes sur ce qui compte : la bonne source, le bon chiffre et les bonnes réserves, à chaque fois qu'elles posent la question. Le ton ne donne aucun indice. Une réponse construite sur la mauvaise table paraît aussi assurée qu'une réponse construite sur la bonne source.

Lire les réponses ne suffit pas. Il faut mesurer la fiabilité, et les évaluations (evals) servent à cela. Elles sont de deux types :

Les evals hors ligne (offline) comportent quatre éléments : un golden dataset de questions avec contrats de réponse, une règle de triage qui envoie chaque échec au bon responsable, une boucle de revue qui empêche l'agent de s'adapter à son propre examen, et un radar de performance qui regarde au-delà du score de correction.

La métrique principale est le score de correction : la part des golden cases auxquels l'agent répond correctement. Nous le publions pour chaque run d'évaluation hors ligne. Les autres scores décrivent l'usage des tokens, les appels d'outils, la vitesse et la santé du dataset, et ne remplacent jamais le score de correction.

## Le premier examen : 18 sur 119

Plus tôt cette année, des analystes ont rédigé 119 questions sur leurs propres sujets. Chaque question était accompagnée de la réponse attendue et de la source dont elle devait provenir. Cet ensemble est devenu la première version du golden dataset. Nous avons fait tourner l'agent sur l'ensemble des questions, sur la plateforme d'évaluation interne.

Il en a réussi 18, soit un score de correction de 15,1 %. C'est le point de départ. L'examen et le modèle ont tous deux changé après ce run : les scores suivants montrent donc une progression, et non un avant/après contrôlé. Tous les chiffres ultérieurs sont mesurés par rapport à celui-ci.

Les échecs n'étaient pas aléatoires. La lecture des traces a fait apparaître les mêmes schémas à répétition : l'agent ne trouvait pas le dossier du domaine ; il trouvait le dossier mais choisissait un document voisin ; ou il trouvait le document mais répondait avec une métrique adjacente. Pour corriger ces schémas à grande échelle, il fallait d'abord rendre l'examen lui-même digne de confiance.

## À quoi ressemble le golden dataset

Chaque question du golden dataset est un golden case. Un golden case comporte quatre champs : un nom, l'entrée utilisateur, le contexte et la sortie attendue. Les exemples ci-dessous utilisent un espace réservé, la métrique X. La sortie attendue porte l'essentiel du poids. C'est un contrat de réussite qu'un évaluateur peut vérifier, et que l'analyste suivant peut relier à sa source.

Un golden case doit respecter quatre règles avant d'entrer dans le golden dataset :

1. Une date fixe. Écrire « à la date de 2026-05 », jamais « la semaine dernière ».
2. Une source nommée. La métrique, la table ou le document dont la réponse doit provenir.
3. Un contrat de réussite. La sortie attendue indique la métrique, les filtres et la granularité (grain) qu'un évaluateur vérifie.
4. Un raisonnement visible. Une réponse fondée sur des données montre la requête, et pas seulement le chiffre final.

Les cas couvrent des questions conceptuelles, des questions de données, des cas de clarification et des demandes hors périmètre, comme demander à l'agent de modifier une configuration de production, où la bonne réponse est un refus.

## Chaque échec va au bon responsable

Un faible score de correction montre que quelque chose ne va pas. Les premières revues de traces ont produit de longues listes d'observations qui n'appartenaient à personne. Nous avons construit une classification qui envoie chaque cas échoué à l'endroit où la correction doit être faite, et chaque endroit a un responsable nommé. Le cas lui-même est vérifié en premier, pour que personne ne corrige l'agent à cause d'un mauvais test.

## La boucle, menée par les analystes qui possèdent les questions

Chaque correction suit le même cycle : rédiger ou corriger un cas ou un document, le faire relire et fusionner, lancer l'eval, trier les échecs, corriger ce dont on est responsable, puis relancer. Un petit ensemble de skills d'agent prend en charge chaque étape, et les analystes pilotent la boucle pour leurs propres équipes.

Les skills peuvent modifier à la fois le golden dataset et les documents de contexte, donc chaque changement nécessite l'approbation d'un analyste. Sans ce contrôle, un agent pourrait copier la réponse attendue d'un cas dans un document de contexte. L'agent réciterait alors la réponse au lieu de la dériver, et le score augmenterait sans que l'agent s'améliore. C'est de l'overfitting.

Les skills ne font que proposer un diff. Un analyste approuve chaque changement avant le run suivant.

Pour la même raison, les documents de contexte restent indépendants de l'examen. Ils contiennent des définitions, des formules, des tables sources et des indices de routage. Ils ne contiennent jamais une réponse issue du golden dataset, une valeur codée en dur ou une tolérance de notation.

## Au-delà du score de correction : un radar de performance

Le score de correction dit si les réponses sont justes. Il ne dit pas combien de tokens ont été consommés, ni si l'examen lui-même est sain. Un cas qui réussit après de nombreux appels d'outils et une longue attente est proche de l'échec : un appel d'outil de plus peut lui faire dépasser la limite de l'agent. Chaque run d'eval rapporte aussi cinq scores, chacun de 0 à 100, où plus élevé est meilleur :

- Correction : la part des cas qui réussissent.
- Efficacité des outils : moins d'appels d'outils par cas, par rapport au budget par cas.
- Vitesse : moins de temps pour répondre.
- Économie de tokens : moins de tokens par cas.
- Santé du dataset : la part des cas qui passent la porte de validation.

Représentés ensemble, les cinq scores forment un radar, et un run sain remplit la forme. Le radar est un outil de diagnostic. Il ne modifie jamais le score de correction, mais il indique où regarder en premier. Il nous a aussi donné un moyen de juger des changements qui ne font pas bouger la correction, comme le montre le test A/B ci-dessous.

Après chaque run, chaque sujet reçoit un rapport comme celui ci-dessous. L'analyste du sujet le lit dans l'ordre numéroté : ce qui a tourné, le score, qui est responsable de chaque échec, puis les traces échouées.

### Un test A/B : restructurer un sujet

La façon d'organiser les documents de contexte est un choix de conception ; nous l'avons donc testée comme tel. Un sujet conservait 13 documents dans un seul dossier plat, dont sept étaient des variantes d'une même famille de métriques en concurrence dans une unique table de routage de 12 lignes. La version A conservait cette structure. La version B scindait le sujet en deux dossiers produit, chacun avec son propre routeur, sous un routeur de sujet de 5 lignes. Nous avons lancé les mêmes cas sur un modèle figé contre les deux versions, sans rien changer d'autre.

Le cas médian a utilisé 28 % de tokens en moins, les appels d'outils ont baissé de 9 %, et le score de vitesse est passé de 84 à 87. Onze des 12 cas appariés ont consommé moins de tokens, et le nombre de réussites n'a pas changé. Le cas le plus parlant, placé derrière son propre routeur produit, est passé de 18 appels d'outils à 6. Avec une table courte à lire, l'agent a restreint sa recherche plus tôt au lieu de balayer tout le dossier.

Dans ce run, la restructuration a réduit les tokens et les appels d'outils, et le nombre de réussites est resté identique. L'agent est devenu moins cher et plus rapide sans perdre en précision.

L'argument en faveur de la restructuration est le coût et la maintenabilité. Il s'agissait d'un seul run par version ; nous le lisons donc comme une direction. Un second sujet, restructuré de la même manière, est lui aussi devenu moins coûteux : 12 % d'appels d'outils en moins et 15 % de tokens en moins.

## Comment le score a évolué, et comment nous le lisons

Chaque point du graphique ci-dessous a une cause différente, et deux de ces causes ont modifié l'examen lui-même.

### Comment nous lisons le score

Nous notons la correction en pass@1 : chaque cas est exécuté une fois, et le score de correction est la part des cas du golden dataset qui réussissent. L'objectif est de 90 %. Nous relançons l'eval hors ligne selon un calendrier régulier, ainsi qu'après des changements de contexte, de prompts ou de modèle, de sorte que le score constitue un historique de runs uniques.

Cet historique demande une lecture prudente. Un run isolé peut bouger pour d'autres raisons que le changement effectué ; nous lisons donc un gain observé sur un run comme une direction, et attendons qu'il se confirme au run périodique suivant.

Nous connaissons les alternatives. Exécuter chaque cas k fois donne le pass@k, qui compte un cas comme réussi si une tentative quelconque réussit. L'étude τ-bench utilise le pass^k, plus strict, où toutes les tentatives doivent réussir, et rapporte des agents sous 50 % à une tentative et sous 25 % à huit. Les tentatives répétées multiplient le coût d'un run ; pour l'instant, le pass@1 selon un calendrier régulier est donc la métrique opérationnelle.

## Ce qu'un examen hors ligne ne voit pas

Un examen hors ligne ne teste que les questions que quelqu'un a pensé à écrire. Il les teste aussi une par une : chaque golden case a une seule entrée utilisateur. Les vraies questions des utilisateurs de l'agent en production sont différentes.

La plateforme d'évaluation peut déjà rejouer un historique de conversation figé et ne noter que la réponse suivante. C'est utile pour une régression ciblée : prendre une vraie conversation jusqu'au point où l'agent s'est trompé, et tester si la réponse suivante est désormais correcte. Cela ne permet pas de tester la façon dont l'agent gère une conversation entière, car l'historique rejoué ne réagit jamais à ce que dit l'agent.

Les vraies sessions portent aussi le signal le plus fort que nous n'exploitons pas encore : un utilisateur qui écrit « non, je voulais dire X ». Cette correction énonce la bonne réponse avec les mots de l'utilisateur.

## La suite

L'examen continue de grandir. Dans tout Grab, les golden datasets de l'agent de données contiennent désormais plus de 5 000 questions, et chaque équipe a pour objectif d'en avoir au moins 200. Chaque équipe écrit des cas pour son propre domaine, si bien que le total augmente à mesure que de nouvelles équipes rejoignent le mouvement, et nous exécutons et surveillons les evals en continu.

L'approche fonctionne aussi en dehors de l'analytics. Un golden dataset avec des contrats de réponse, une règle de triage qui route chaque échec vers un responsable, et une boucle de revue menée par les experts du domaine s'appliquent à tout agent qui répond à des questions à partir d'un corpus de connaissances.

Nous construisons ensuite la moitié en ligne de la boucle : un score tenant compte de l'intention pour les vraies sessions de production, calibré sur des étiquettes humaines, qui réalimente l'examen avec de nouveaux cas. Ce sera l'objet de la Partie 2.

Dans les termes d'autonomie de l'article « How AI is transforming analytics at Grab », l'examen est ce qui permet à un analyste de confier les questions de routine à l'agent tout en gardant la responsabilité de la réponse. Le golden dataset définit exactement quelles questions ce transfert couvre.

Nous remercions Christian Coffrant, Benjamin Sin et Avinaash Padmanabhan pour leurs contributions à ce travail.

## Rejoignez-nous

Grab est la superapp leader en Asie du Sud-Est, présente dans plus de 900 villes de huit pays (Cambodge, Indonésie, Malaisie, Myanmar, Philippines, Singapour, Thaïlande et Vietnam). Via une plateforme unique, des millions d'utilisateurs accèdent à des services de mobilité, de livraison et de services financiers numériques, notamment le VTC, la livraison de repas, les paiements, le crédit et la banque digitale via GXS Bank et GXBank. Fondée en 2012, la mission de Grab est de faire progresser l'Asie du Sud-Est en créant de l'autonomie économique pour tous, tout en offrant une performance financière durable et un impact social positif.

Portée par la technologie et animée par le cœur, notre mission est de faire progresser l'Asie du Sud-Est en créant de l'autonomie économique pour tous. Si cette mission vous parle, rejoignez notre équipe dès aujourd'hui !

## Offres d'emploi liées chez Grab

Chargement des offres…

## Pourquoi ça compte
Cet article propose une méthode concrète et reproductible pour évaluer des agents IA en entreprise, avec des contrats de réponse, un triage des échecs et des garde-fous contre l'overfitting. Elle est utile à toute équipe qui déploie des agents sur des corpus métier et doit passer de « ça a l'air juste » à une fiabilité mesurable.
