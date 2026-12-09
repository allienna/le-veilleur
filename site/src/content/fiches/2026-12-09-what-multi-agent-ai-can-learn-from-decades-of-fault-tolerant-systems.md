---
title: "What multi-agent AI can learn from decades of fault-tolerant systems"
date: 2026-12-09
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.infoworld.com%2Farticle%2F4255910%2Fwhat-multi-agent-ai-can-learn-from-decades-of-fault-tolerant-systems.html%3Futm_source=tldrit/1/010001a255d14088-d4773c84-90cd-4616-b8cd-e4bdcf9147d8-000000/Yhb0wDy132o_wlYpVCWln0LZm_PAStTkbfqohqOMujw=452"
keywords: ["agents IA", "tolérance aux pannes", "Erlang", "exécution durable", "supervision", "architecture multi-agents"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-09"]
---

## Résumé
L'article soutient que les architectures multi-agents actuelles détaillent soigneusement ce que fait chaque agent, mais négligent presque toujours la question de ce qui se passe quand un agent échoue. L'auteur, qui a travaillé sur des systèmes distribués tolérants aux pannes (Azure Service Fabric, Dapr) avant l'arrivée des LLM, propose de réutiliser le modèle de « l'arbre de supervision » né dans les commutateurs téléphoniques Erlang des années 1980. Il en tire quatre règles de conception et montre comment les transposer concrètement via des moteurs de workflow durables (Dapr Workflow, Temporal, Restate), en soulignant une différence clé : contrairement à un processus Erlang, un agent relancé ne doit pas repartir de zéro sous peine de répéter des actions à effet réel (emails, remboursements, écritures en base).

## Points clés
- La plupart des frameworks multi-agents gèrent l'échec en renvoyant simplement l'erreur dans le contexte de l'agent pour qu'il retente seul, sans autorité externe pour l'arrêter si besoin.
- Le modèle du « supervisor tree » d'Erlang (« let it crash ») sépare les workers, qui échouent vite sans gestion défensive d'erreurs, des superviseurs, qui décident seuls de la reprise.
- Quatre règles à emprunter : la gestion de l'échec doit vivre hors du worker ; la reprise a une portée définie à l'avance (one-for-one, one-for-all, rest-for-one) ; les redémarrages ont un budget (tentatives, temps, tokens) ; l'escalade finit toujours par atteindre un humain.
- Le superviseur doit rester du code déterministe et « ennuyeux » — jamais un autre LLM, pour ne pas réintroduire l'imprévisibilité qu'on cherche justement à contenir.
- Contrairement à un processus Erlang relancé à vide, un agent doit reprendre exactement où il s'est arrêté, ce qui impose de conserver un historique durable du travail déjà accompli, hors du processus qui l'a exécuté.
- Cette logique correspond bien aux moteurs de workflow durable : workflow parent = superviseur déterministe, workflows enfants = agents dont chaque appel modèle/outil est enregistré comme activité, politiques de retry = budget de redémarrage, événement externe = canal d'escalade vers un humain.

## Analyse approfondie

### Le constat de départ
L'auteur observe que les diagrammes d'architecture multi-agents montrent en détail le rôle de chaque agent, mais presque jamais ce qui arrive lorsqu'un agent tombe en panne — et c'est précisément ce que révèle la mise en production. Les agents échouent constamment, et la réponse la plus courante consiste à renvoyer le message d'erreur dans le contexte de l'agent pour qu'il retente. Cela fonctionne parfois, mais il arrive aussi qu'une équipe découvre, au matin, qu'un agent a passé la nuit à consommer des tokens sur un plan brisé, simplement parce que rien dans le système n'avait l'autorité de l'arrêter.

L'auteur a passé des années sur des systèmes distribués tolérants aux pannes avant l'arrivée des grands modèles de langage — d'abord sur Azure Service Fabric chez Microsoft, puis sur Dapr, le runtime d'applications distribuées open source. Le modèle qu'il juge le plus utile pour la fiabilité des systèmes multi-agents est plus ancien que ces deux projets : l'arbre de supervision, hérité des commutateurs téléphoniques.

### Le modèle popularisé par Erlang
Les ingénieurs d'Ericsson ont conçu Erlang dans les années 1980 pour faire fonctionner des commutateurs téléphoniques censés rester opérationnels pendant des années. Ils partaient du principe que des processus individuels allaient échouer, et ont conçu le système pour qu'une panne localisée ne se propage pas.

Un arbre de supervision organise cette idée en hiérarchie. Les workers exécutent le travail ; chacun relève d'un superviseur ; et le superviseur a pour seul rôle de décider quoi faire quand un worker échoue. Il peut redémarrer uniquement le worker défaillant, redémarrer aussi ses « frères », ou renoncer et transmettre l'échec à son propre superviseur. Les superviseurs relèvent eux-mêmes d'autres superviseurs, d'où la structure en arbre.

Les développeurs Erlang appellent cette approche « let it crash » (laisser planter). Les workers n'enveloppent pas chaque opération dans une gestion défensive d'erreurs : ils échouent vite et laissent la reprise à un composant qui a une vue plus large du système.

Les systèmes multi-agents ressemblent déjà à la première moitié de ce schéma : un coordinateur distribue des tâches à des agents spécialisés, qui appellent des outils et des modèles que l'équipe ne maîtrise pas entièrement. C'est la seconde moitié — la décision de ce qu'il faut faire quand quelque chose casse — qui manque généralement.

### Quatre règles à emprunter

**1. La gestion de l'échec doit vivre hors du worker.** Un agent qui reçoit une mauvaise réponse d'un outil n'est pas bien placé pour décider de la suite, puisque cette mauvaise sortie se trouve désormais dans son propre contexte. Il risque de la traiter comme une information utile ou de tenter une approche que personne n'a demandée. C'est à quelqu'un d'autre de posséder la reprise. Dès la phase de conception, il faut déterminer qui est responsable des échecs de chaque agent.

**2. La reprise a une portée.** Les superviseurs Erlang définissent à l'avance une stratégie de redémarrage : « one-for-one » ne redémarre que le worker en échec ; « one-for-all » redémarre tous les workers sous ce superviseur ; « rest-for-one » redémarre le worker en échec et tous ceux démarrés après lui (pour des chaînes où les workers suivants dépendent des précédents). Les agents ont besoin du même choix : si un agent de recherche s'arrête en plein milieu de son travail, le résumeur doit-il garder ce qu'il a déjà, ou son résultat doit-il désormais se fonder sur la moitié des sources seulement ? Cela dépend de la charge de travail, mais l'équipe doit trancher au moment de la conception, pas en plein incident.

**3. Les redémarrages ont un budget.** Un superviseur Erlang limite le nombre de redémarrages autorisés sur une fenêtre de temps donnée. Au-delà de ce plafond, il arrête de redémarrer le worker et escalade, ce qui empêche une boucle de crash de s'emparer du système. Le budget de redémarrage doit tenir compte du nombre de tentatives, du temps écoulé et des tokens consommés, et le superviseur doit s'arrêter à la première limite atteinte.

**4. L'escalade se termine toujours par un humain.** En Erlang, un échec remonte l'arbre jusqu'à ce qu'un superviseur puisse le traiter, ou jusqu'à l'arrêt de l'application. Dans un système d'agents, il faut un humain au sommet. Un bon arbre transmet les cas à quelqu'un disposant d'assez de contexte pour trancher, et met le travail en attente jusqu'à sa décision.

### Garder le superviseur « ennuyeux »
L'auteur insiste pour que le superviseur reste du code simple et déterministe. Les agents sont non déterministes par conception : donner deux fois le même prompt peut produire deux plans différents, ce qui est d'ailleurs une grande partie de leur intérêt. Le code qui décide de la suite après un échec doit, lui, se comporter exactement à l'inverse : un ingénieur qui le lit doit pouvoir en prédire le comportement.

Certaines équipes voudraient faire du superviseur lui-même un LLM — un agent orchestrateur qui raisonne sur les échecs et choisit une voie de reprise. Cela réintroduit précisément l'imprévisibilité qu'on cherchait à contenir. Si un modèle aide à diagnostiquer une panne, il faut traiter sa sortie comme une entrée de la politique de reprise, pas comme la politique elle-même. Il faut laisser les modèles faire le travail et garder la politique de reprise sous forme de simples instructions `if`.

### Où les agents diffèrent des workers Erlang
Un aspect du modèle Erlang ne se transpose pas directement. Quand Erlang redémarre un worker, celui-ci revient à vide. Pour un appel téléphonique, ce n'est pas grave : l'appel est coupé, l'appelant recompose, et le commutateur continue de fonctionner.

Un agent qui revient à vide répète en revanche tout ce qu'il avait déjà fait — ce qui peut inclure renvoyer un e-mail à un client, réémettre un remboursement, ou réécrire le même enregistrement en base de données. Les agents doivent donc reprendre exactement là où ils s'étaient arrêtés, ce qui implique de conserver un enregistrement durable du travail déjà accompli, en dehors du processus qui l'a exécuté.

C'est ce que l'auteur appelle « l'exécution durable agentique » : l'application de l'exécution durable aux agents, où le chemin parcouru n'est pas connu à l'avance et se construit au fil du raisonnement et des actions de l'agent. Les moteurs de workflow durable gèrent cela en séparant le code en deux catégories. Le code de workflow prend les décisions et doit être déterministe. Les activités, elles, s'occupent de tout ce qui touche le monde extérieur, y compris les appels aux modèles et aux outils. Le moteur écrit le résultat de chaque activité dans un historique en append-only (ajout seul) avant de passer à la suite.

Après un crash, le moteur rejoue le code du workflow depuis le début. Quand la relecture atteint une activité déjà terminée, le moteur renvoie le résultat déjà enregistré au lieu de ré-exécuter l'activité. Le nouveau travail ne reprend qu'à l'étape qui n'avait jamais été menée à son terme.

### Faire correspondre l'arbre aux workflows durables
L'arbre de supervision s'adapte bien aux moteurs de workflow durable, qu'une équipe utilise Temporal, Dapr Workflow, Restate ou un autre outil. L'auteur connaît le mieux Dapr Workflow, où la correspondance est directe :

- Le workflow parent joue le rôle du superviseur. Il exécute du code déterministe qui démarre des workflows enfants, attend leurs résultats, et décide de la conduite à tenir quand un enfant échoue.
- Chaque workflow enfant correspond à un agent qui exécute sa propre boucle de raisonnement, chaque appel à un modèle ou à un outil étant enregistré comme une activité. Comme chaque réponse de modèle est enregistrée, la relecture fournit à la boucle les mêmes réponses, ce qui garde ses décisions déterministes.
- Les politiques de retry tiennent lieu de budget de redémarrage, avec un nombre maximal de tentatives, des intervalles de backoff et un délai global fixés à l'avance. Comme ces politiques ne comptent pas les tokens, le parent suit lui-même l'usage de tokens rapporté par chaque enfant et escalade quand la limite est dépassée.
- L'escalade se fait via un événement externe. Le parent attend une décision humaine, au besoin pendant des heures ou des jours, sans qu'aucun processus ni conteneur n'ait besoin de rester actif pendant ce temps.

Comme chaque étape terminée est persistée, un crash n'importe où dans l'arbre ne coûte que l'étape en cours au moment de l'incident. Le superviseur lui-même survit aux redémarrages, puisque son état vit dans le même historique.

### Dessiner le superviseur de l'agent en premier
L'essentiel du temps de conception des systèmes multi-agents est consacré à ce que font les agents — prompts, outils, transferts de tâches, etc. Mais l'arbre de supervision ne devrait pas être négligé.

Avant toute mise en production, l'équipe devrait savoir qui possède les échecs de chaque agent, ce qui redémarre aussi en cas de panne, combien de tentatives, de minutes et de tokens sont alloués, et qui est alerté quand le budget est épuisé.

Erlang a répondu à ces questions il y a des décennies, et les réseaux téléphoniques ont fonctionné sur cette base. Les agents sont nouveaux, mais leurs façons d'échouer, elles, le sont rarement. Avant d'ajouter le prochain agent à un système, l'auteur recommande d'en dessiner d'abord le superviseur.

*(Article publié dans la rubrique « New Tech Forum » d'InfoWorld, un espace ouvert aux contributions externes de dirigeants technologiques, dont le contenu reflète le point de vue de son auteur et non celui de la rédaction.)*

## Pourquoi ça compte
À mesure que les architectures multi-agents passent du prototype à la production, la gestion des pannes devient le vrai facteur de fiabilité — et ce texte propose un cadre concret, éprouvé par des décennies de systèmes télécoms, pour structurer cette reprise plutôt que de la découvrir dans l'urgence. C'est une référence utile pour toute veille sur l'ingénierie des agents IA en production et sur l'exécution durable (durable execution).
