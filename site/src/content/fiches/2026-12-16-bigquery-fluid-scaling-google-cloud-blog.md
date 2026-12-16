---
title: "BigQuery fluid scaling | Google Cloud Blog"
date: 2026-12-16
url: "https://cloud.google.com/blog/products/data-analytics/bigquery-fluid-scaling/"
authors: ["Vinay Balasubramaniam", "Shiva Kavindpadi"]
keywords: ["BigQuery", "fluid scaling", "facturation à la seconde", "agents IA", "autoscaling", "slots"]
theme: "Data"
tone: "news"
used_in: ["2026-12-16"]
---

## Résumé
Google Cloud présente le « fluid scaling » de BigQuery. Ce mécanisme facture à la seconde et supprime la durée de facturation minimale de 60 secondes sur les slots autoscalés. Il vise les workloads agentiques, qui produisent des rafales de requêtes courtes et intenses séparées par des pauses pendant que le modèle raisonne. Google annonce jusqu'à 34 % d'économies pour les workloads autoscalés, et un test TPC-DS 10 To exécuté 4,3 fois plus vite pour 22 % de coût en plus. Mercado Libre et Citadel sont cités comme premiers utilisateurs.

## Points clés
- Le fluid scaling apporte une facturation réelle à la seconde, sans durée minimale ni frais de cooldown. Il est disponible dans les éditions Standard, Enterprise et Enterprise Plus.
- Les agents IA génèrent un trafic en rafales (par exemple 2 000 slots pendant 6 secondes, puis une pause). Les minimums de facturation de 1 à 5 minutes laissent alors de la capacité inactive.
- Il devient possible de créer des réservations isolées pour les agents, la BI et l'ETL sans pénalité de cooldown multiple. Les CUD basés sur la dépense gagnent aussi en efficacité.
- Chiffres annoncés : jusqu'à 34 % de gain de prix-performance sur un TPC-DS 10 To. Passer le plafond de 400 à 6 400 slots rend le workload 4,3 fois plus rapide pour seulement 22 % de coût en plus.
- Témoignage de Mercado Libre : environ 44 % de dépense de calcul quotidienne en moins et environ 32 % de slot-heures en moins. Citadel rapporte des coûts nettement réduits sans impact opérationnel.

## Analyse approfondie
**Vinay Balasubramaniam**, Director, Product Management
**Shiva Kavindpadi**, Product Manager

Dès le premier jour, nous avons conçu BigQuery pour offrir de l'analytique serverless. Elle passe d'une requête unique sur quelques mégaoctets de données à des workloads d'entreprise de plusieurs pétaoctets avec des milliers d'utilisateurs. Il n'est pas nécessaire de ré-architecturer votre plateforme, de dimensionner des clusters ni de gérer l'infrastructure sous-jacente. Le fluid scaling de BigQuery, annoncé plus tôt cette année, rend cette vision possible à l'ère agentique.

À mesure que les organisations passent de l'expérimentation de l'IA à sa mise en production, elles utilisent BigQuery pour servir une toute nouvelle classe de workloads agentiques très dynamiques.

Comparez le fonctionnement d'un agent IA autonome à celui d'un tableau de bord traditionnel. Un tableau de bord exécute un ensemble fixe de requêtes SQL selon un calendrier prévisible. Un agent, à l'inverse, agit comme un enquêteur à vitesse machine. Il interroge plusieurs jeux de données disparates pour formuler des hypothèses initiales. Il lance des requêtes parallèles pour valider les plus prometteuses, puis récupère un contexte granulaire pour faire émerger les informations pertinentes. Enfin, il passe immédiatement à l'action qui convient.

Mais au lieu d'un trafic régulier et prévisible, ces workflows agentiques génèrent des vagues soudaines et intenses de requêtes. Elles exigent un calcul massivement parallèle pendant quelques secondes, marquent une pause pendant que le modèle raisonne, puis repartent en rafale. Pour servir cette boucle dynamique, il faut de l'élasticité, une faible latence et une forte concurrence à l'échelle des agents. Le système doit monter en charge en quelques millisecondes pour que les agents ne se bloquent pas. Il doit redescendre à la seconde exacte où la requête se termine, pour que vous ne payiez pas le temps d'inactivité entre deux étapes de raisonnement.

Dans les architectures traditionnelles de type virtual warehouse, la mise en route du calcul prend du temps, car les machines virtuelles doivent démarrer et réchauffer leurs caches de stockage locaux. Ce délai de démarrage oblige les organisations à laisser tourner leurs clusters bien après la fin d'une requête, au cas où une autre arriverait. BigQuery évite les cold starts de VM en s'exécutant sur l'infrastructure massive et multi-tenant de Google Cloud. Le calcul (Dremel), la mémoire distribuée haute vitesse (Shuffle) et le stockage à l'échelle de l'exaoctet (Colossus) y sont totalement découplés. BigQuery ne souffre donc pas de cold starts de VM.

> « Grâce au fluid scaling par seconde de BigQuery et à sa gouvernance native des workloads, nous avons réduit notre dépense de calcul quotidienne nette d'environ 44 % et nos slot-heures quotidiennes d'environ 32 % dès le départ, tout en protégeant nos SLA sur des millions de jobs quotidiens. » — **Facundo Cabrera**, Sr. Technical Leader, Mercado Libre

Nous avons conçu le fluid scaling de BigQuery pour relever ce défi. Il permet d'exécuter des workloads très variables avec un modèle d'autoscaling qui n'impose pas de compromis entre coût et performance. Le fluid scaling dans BigQuery permet une véritable facturation à la seconde et offre jusqu'à 34 % d'économies pour les workloads autoscalés. Il est disponible dans les éditions BigQuery Standard, Enterprise et Enterprise Plus. Le provisionnement des slots est quasi instantané, et il n'y a ni durée de facturation minimale ni frais de cooldown. Vous ne payez que le calcul réellement utilisé par vos agents.

### Pourquoi l'autoscaling traditionnel craque face aux workloads agentiques

Historiquement, les événements de scaling dans BigQuery étaient associés à une durée de facturation minimale de 60 secondes. Les autres plateformes de données cloud imposent souvent des planchers de facturation ou des fenêtres d'auto-suspension allant de 60 secondes à plusieurs minutes. C'est beaucoup plus flexible que le matériel on-premises d'autrefois. Mais cela crée de la capacité inactive à mesure que les workloads deviennent plus rapides et plus dynamiques, et que la demande de concurrence augmente côté analystes, applications et agents IA.

Les équipes plateforme qui doivent servir un mélange de workloads agentiques se heurtent systématiquement à trois obstacles :

- **Fenêtres d'inactivité pendant l'exploration interactive :** sur les plateformes de données cloud, des minimums de 1 à 5 minutes conviennent bien aux tableaux de bord prévisibles et aux pipelines batch, où un trafic continu garde le calcul occupé. Les workloads agentiques cassent ce schéma. Par exemple, un agent peut monter à 2 000 slots, terminer en 6 secondes, puis laisser la réservation inactive pendant qu'il raisonne ou appelle des outils externes. Si aucune autre requête n'arrive dans cette fenêtre, les secondes restantes sont perdues, et ces pertes s'accumulent au fil des exécutions sporadiques de la journée.
- **Contention entre agents, humains et pipelines :** pour éviter de payer des pénalités de cooldown répétées sur des réservations distinctes, les administrateurs regroupent agents, analystes humains et gros pipelines batch dans une seule réservation partagée. Il en résulte une contention de type « noisy neighbor ». Elle dégrade directement les tableaux de bord interactifs et les workflows agentiques temps réel qui exigent une latence inférieure à la seconde.
- **Ingénierie manuelle de la capacité :** au lieu de se concentrer sur la logique métier, les équipes de la plateforme de données passent souvent du temps à construire une orchestration sur mesure pour lisser les pics. Elles plafonnent aussi artificiellement bas les limites de l'autoscaler, sacrifiant la latence des requêtes pour garder une facturation prévisible.

### Ce que le fluid compute de BigQuery peut apporter

Le fluid scaling de BigQuery résulte d'améliorations d'ingénierie profondes dans la manière dont BigQuery provisionne, planifie et récupère le calcul en coulisses.

Quand une rafale de requêtes arrive, BigQuery peut faire passer une réservation de zéro à des milliers de slots en quelques secondes. Il ne conserve cette capacité que pendant les secondes où la requête s'exécute, puis la rend au pool partagé dès la fin de l'exécution. Vous obtenez des performances parallèles maximales, sans délai de démarrage ni pénalité de cooldown.

Cela libère les architectes de la contrainte de concevoir leurs topologies de réservations autour de règles de facturation :

1. **Une vraie isolation des workloads pour maîtriser la latence de scaling :** vous pouvez désormais exécuter des réservations dédiées pour les agents IA sensibles à la latence, la BI de direction et les pipelines ETL d'arrière-plan, sans payer de pénalité de cooldown multi-réservations. Les agents temps réel bénéficient d'une élasticité de slots sans contention, pour une réactivité inférieure à la seconde, totalement à l'abri des gros jobs batch.
2. **Maximiser l'efficacité des CUD basés sur la dépense :** les engagements basés sur les ressources exigent de maintenir un plancher fixe de slots à chaque seconde. C'est mal adapté à des workloads calmes à un instant puis montant à des milliers de slots l'instant d'après. Les CUD basés sur la dépense (spend-based) se décomptent sur la dépense horaire en dollars plutôt que sur un plancher fixe de slots. Le fluid scaling rend ces CUD nettement plus efficaces, car 100 % de votre dépense engagée sert à l'exécution active des requêtes plutôt qu'à des fenêtres de cooldown inactives.

> « Citadel a été l'un des tout premiers adopteurs du fluid scaling de BigQuery. Nous l'avons activé sur tous nos workloads et avons immédiatement constaté que les workloads autoscalés tournaient plus efficacement. Le fluid scaling a considérablement réduit nos coûts sans aucun impact opérationnel. » — **Bryan Doyle**, MD, Head of Databases, Messaging and Data Warehouses, Citadel

### De l'efficacité à la performance : ce que montrent les données

La plupart des choix d'infrastructure imposent un arbitrage entre coût et vitesse. Le fluid scaling de BigQuery améliore les deux. Comme les pics brefs ne traînent plus une queue de facturation de 60 secondes, vous pouvez relever sereinement leurs limites d'autoscaling (max_slots). Les requêtes complexes et les investigations d'agents en plusieurs étapes se terminent alors plus vite, pour un coût identique ou inférieur. Lors de notre test interne TPC-DS 10 To en « power run » (99 jobs analytiques enchaînés), le fluid scaling a amélioré le prix-performance jusqu'à 34 % en moyenne pour les workloads autoscalés. Avec le fluid scaling de BigQuery, vos coûts ne croissent pas avec la taille de vos jobs. Relever la limite de l'autoscaler de 400 à 6 400 slots a fait tourner un workload dérivé de TPC-DS 10 To 4,3 fois plus vite, pour seulement 22 % de coût supplémentaire.

### Et ensuite

Les agents ont besoin d'une plateforme de données dont l'infrastructure s'adapte automatiquement à la vitesse de la pensée, et non l'inverse. BigQuery combine son héritage serverless, un scale-up quasi instantané et un fluid scaling à la seconde dans les éditions Standard, Enterprise et Enterprise Plus. Les entreprises obtiennent ainsi une base élastique pour déployer des agents autonomes et de l'analytique avancée sans friction.

Il est facile de démarrer avec le fluid scaling de BigQuery. Dans BigQuery, passez en revue votre topologie de réservations actuelle. Séparez les workloads d'agents et d'humains sensibles à la latence des pipelines batch, dans des réservations isolées. Relevez le plafond de votre autoscaler, puis laissez vos workloads monter en charge aussi fluidement que votre activité l'exige.

## Pourquoi ça compte
Cette annonce montre que les workloads d'agents IA, très en rafales, poussent les plateformes de données à revoir leurs modèles de facturation et d'autoscaling. Pour une veille Data et FinOps, c'est un signal concurrentiel face aux autres entrepôts cloud, qui appliquent encore des minimums de facturation de 60 secondes à plusieurs minutes. Il faut toutefois garder en tête que les chiffres cités sont des benchmarks internes et des témoignages clients.
