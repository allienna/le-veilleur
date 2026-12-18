---
title: "Modular Data Stacks: From Data Monolith to Data Mesh · Whatnot Engineering Blog"
date: 2026-12-18
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.whatnot.com%2Fengineering%2Fmodular-data-stacks-from-data-monolith-to-data-mesh%3Futm_source=tldrdata/1/010001a283b53054-f7e7146a-2cc7-478b-8cb7-424b30218ed2-000000/ozTjCal3Gzpa5SH-jco3RZPAZbfX8sgdFhZG9id6GqI=452"
keywords: ["data mesh", "modular data stacks", "Snowflake", "dbt", "Dagster", "gouvernance des données"]
theme: "Data"
tone: "research"
used_in: ["2026-12-18"]
---

## Résumé
Whatnot, une place de marché en direct qui fonctionne 24h/24, a quitté sa plateforme de données monolithique pour des « modular data stacks ». Ce sont des environnements dédiés par domaine métier, avec leur propre compute, leur orchestration et leurs déploiements. Ils partagent des standards de plateforme et des interfaces explicites. Les domaines gagnent en indépendance, et la gouvernance et la sécurité restent centralisées. Sur trois mois, les pipelines à haute cadence ont respecté leurs objectifs de délai dans 99,87 % des exécutions, contre 57,06 % dans le monolithe. Le délai entre le merge et la production a baissé de 45 %.

## Points clés
- Dans le monolithe, un simple timeout d'un modèle dbt pouvait bloquer des milliers de pipelines. Ajouter des contrôles qualité, des métadonnées de propriété et du compute n'a pas supprimé les goulots d'étranglement.
- Trois principes guident la conception : Independence (cycle de vie des données maîtrisé de bout en bout, sans « noisy neighbors »), Consistency (fondations partagées, provisioning reproductible) et Trust (conformité, gouvernance et sécurité centralisées).
- Chaque stack inclut des bases et du compute Snowflake dédiés, un projet dbt préconfiguré, un runtime Dagster dédié, des workflows CI/CD, des contrôles d'accès et des interfaces d'entrée et de sortie. Un module Terraform partagé et des plug-ins assurent la cohérence.
- Les échanges entre stacks passent par les schémas « public ». Les permissions Snowflake limitent les lectures inter-stacks à ces schémas. Les data contracts fixent les responsabilités. Le masquage des valeurs sensibles est appliqué séparément de l'accès en lecture, avec propagation des tags.
- Résultats : plus d'une douzaine de stacks, dont Payments, Fraud et Discovery. Le temps merge-production passe de 11,13 à 6,07 minutes. En contrepartie, la charge d'infrastructure augmente et les dépendances inter-domaines sont plus difficiles à tracer.
- L'approche ne vaut pas pour tous : quand les équipes ont des besoins similaires en latence, accès et traitement, les coûts peuvent dépasser les bénéfices.

## Analyse approfondie
# Modular Data Stacks : du monolithe de données au data mesh

Les modular data stacks ont réduit de 45 % le temps entre le merge et la production, et fait passer de 57 % à 99,87 % la part des exécutions de pipelines à haute cadence terminées dans les temps.

Les utilisateurs (et leurs agents IA) livrent des pipelines de données plus vite que jamais. Chez Whatnot, les dépendances enchevêtrées sont devenues un risque majeur. Il y a un an, un timeout dans un seul modèle dbt pouvait paralyser des milliers de pipelines de données. Des domaines métier et des surfaces produit se retrouvaient alors avec des données périmées. Nous avions ajouté des contrôles qualité, des métadonnées de propriété et plus de compute, mais nous continuions à voir des goulots d'étranglement, des temps de merge en hausse et des durées d'exécution qui gonflaient. Pour une place de marché en direct qui tourne en continu, l'infrastructure partagée était devenue une contrainte de fiabilité. Notre stack de données monolithique craquait de partout.

Nous avons répondu en construisant des modular data stacks. Ce sont des environnements dédiés qui permettent aux domaines de gérer indépendamment leur compute, leur orchestration et leurs déploiements. Ils partagent des standards de plateforme et des interfaces explicites pour échanger des données.

## Le problème des domaines divergents

Chez Whatnot, une plateforme de données centralisée a accompagné la croissance de l'entreprise pendant des années. Garder les permissions, la CI, les backfills et le développement étroitement intégrés simplifiait le travail des équipes sur les données et permettait à une petite équipe plateforme de passer à l'échelle. Mais à mesure que l'entreprise grandissait et que les charges de travail se diversifiaient, cette même centralisation, qui avait accéléré le développement, a commencé à ralentir les équipes.

Nous avons d'abord absorbé cette croissance en organisant les données et le code autour des domaines de responsabilité, en ajoutant des pipelines de rafraîchissement dédiés aux charges sensibles à la latence, et en superposant des règles propres à chaque domaine aux politiques valables pour toute la plateforme. Ces changements ne suffisaient toutefois pas à répondre aux besoins de certaines équipes. Les charges à faible latence peinaient à atteindre leurs objectifs de performance parce qu'elles se disputaient des ressources partagées. Les pipelines sans dépendances inter-domaines restaient freinés par une orchestration centralisée. Les équipes aux besoins de ressources spécifiques étaient contraintes par une infrastructure conçue pour toute l'organisation.

Il nous fallait une fondation différente. Elle devait permettre aux équipes de faire évoluer indépendamment leur infrastructure, leur développement et leurs opérations, sans sacrifier la cohérence et les processus de gouvernance qui faisaient la valeur d'une plateforme centralisée. Les modular data stacks sont devenues notre approche pour décentraliser la propriété tout en préservant des standards partagés. Les équipes avancent de façon autonome, sans fragmenter la plateforme de données.

## Construire une stack reproductible

Nous avons commencé à mettre en place un data mesh construit à partir de modular data stacks. Ce sont des environnements dédiés, alignés sur des domaines métier (discovery, payments, users, etc.), qui embarquent les capacités centrales de la plateforme. Trois principes d'architecture guident la conception :

- **Independence (indépendance)** : les domaines doivent pouvoir maîtriser l'ensemble du cycle de vie des données de bout en bout, avec des charges de travail isolées des « noisy neighbors ».
- **Consistency (cohérence)** : les stacks doivent reposer sur des fondations partagées qui rendent le provisioning reproductible et les intégrations d'outils réutilisables.
- **Trust (confiance)** : les enjeux de conformité, de gouvernance et de sécurité doivent être centralisés et appliqués uniformément à tous les data products.

Ces principes nous aident à équilibrer l'autonomie des équipes et les fondations partagées nécessaires pour construire et partager des data products en confiance entre domaines.

Chaque modular data stack fournit les ressources nécessaires pour développer, exécuter et partager des data products. On y trouve des bases de données et du compute Snowflake dédiés, des environnements de développement avec un projet dbt préconfiguré, un runtime Dagster dédié, des workflows CI/CD, des contrôles d'accès et des interfaces pour recevoir et publier des données.

En plus du code, nous avons clarifié les structures de support. L'équipe plateforme est responsable du provisioning, de l'outillage partagé et des contrôles obligatoires. Les équipes de domaine sont responsables des data products, de la configuration des workloads et des responsabilités opérationnelles comme les backfills.

Ci-dessous, nous montrons comment nos principes se sont traduits en décisions produit et opérationnelles au fil du déploiement des stacks.

### Independence : laisser aux équipes de la marge de manœuvre

Les équipes qui soutiennent différentes parties de l'entreprise ont souvent des priorités opérationnelles différentes. Une plus grande maîtrise de leur stack les aide à itérer vite et à se concentrer sur les besoins de leur domaine. Elles contrôlent les priorités de leurs workloads, le timing de leurs pipelines et leur propre chemin vers la production.

Des warehouses Snowflake dédiés donnent à chaque domaine sa propre capacité de calcul. Les équipes peuvent arbitrer entre des workloads concurrents et ajuster la planification pour atteindre leurs objectifs de performance. Elles gèrent la contention au sein de leur stack sans affecter la capacité de calcul des autres domaines.

Les équipes ont la même flexibilité sur le moment où les pipelines s'exécutent et sur ce qui les déclenche. L'orchestration indépendante leur permet d'adapter les pipelines à leurs cas d'usage sans se disputer la priorité avec d'autres domaines. Des DAG plus petits, avec des dépendances amont claires, facilitent aussi la conception et la mise en œuvre de déclencheurs événementiels avec des outils comme les sensors Dagster. Les équipes réagissent ainsi plus vite aux changements pertinents.

Nous avons conservé les définitions des data products dans un seul dépôt, en utilisant les frontières de domaine pour préserver la modularité. Créer de l'isolation dans un monorepo a demandé de résoudre plusieurs problèmes, notamment l'isolation des déploiements et l'application de standards partagés à des stacks aux dépendances variées. Nous avons utilisé des workflows CI/CD dédiés. Ils permettent aux stacks de se déployer indépendamment et d'appliquer des exigences propres au domaine en plus des politiques globales.

Les équipes aux processus de données sophistiqués ou aux produits orientés application, comme notre équipe Discovery, ont mis cette indépendance à profit pour adapter leurs workloads en vue de la fiabilité et de l'efficacité. Le compute dédié isole les charges lourdes. L'orchestration sur mesure et l'outillage d'intégrité des données exigent que les données amont passent des contrôles de fraîcheur et de justesse avant l'exécution des pipelines dépendants. La possibilité de personnaliser fortement leur stack a aidé l'équipe à livrer des données de façon plus fiable aux applications en aval et au reste de l'entreprise.

### Consistency : s'appuyer sur des fondations partagées

Chaque stack part d'un socle commun. Il nous permet de standardiser le provisioning et de définir des méthodes standard de personnalisation des stacks. Cela réduit le travail d'infrastructure nécessaire pour créer et partager des data products dans l'entreprise.

Nous provisionnons les stacks via un module Terraform partagé. L'infrastructure reste ainsi définie en code, et les mises à jour fondamentales s'appliquent plus facilement et de façon homogène à toutes les stacks.

```
module "payments_modular_data_stack" {
  source     = "modules/modular_data_stack"
  stack_name = "PAYMENTS"
  admins     = ["...@whatnot.com",]
  plugins    = [laser, sigma,]
  ...
}
```

Une structure de stack cohérente nous permet de définir des extensions réutilisables des capacités de base, appelées plug-ins. Les plug-ins permettent aux équipes d'adapter leurs environnements à des cas d'usage propres à leur domaine. Les intégrations restent cohérentes d'une stack à l'autre, et la connexion avec d'autres outils et domaines reste simple.

Aujourd'hui, les plug-ins prennent principalement en charge des intégrations. Ils provisionnent des schémas et des rôles Snowflake dédiés, par lesquels les outils accèdent aux données d'une stack via des « sharing ports » dédiés. Les équipes peuvent accorder l'accès à des clients approuvés sans rendre les données largement disponibles dans toute l'entreprise.

Nous prévoyons d'étendre ce modèle pour que les équipes puissent remplacer les outils par défaut comme dbt et Dagster par des alternatives adaptées à leurs cas d'usage (par exemple PySpark pour les transformations de données). La plateforme fournirait un cadre cohérent pour intégrer ces outils dans la stack.

### Trust : construire par-delà les frontières de domaine

Quand les domaines maîtrisent davantage leurs propres stacks, il devient plus important de définir des attentes explicites entre producteurs et consommateurs de données. Les producteurs ont besoin de latitude pour nettoyer, transformer et combiner les données sans que les équipes en aval construisent des dépendances sur des modèles internes. Les consommateurs ont besoin d'une interface cohérente entre les stacks pour découvrir les data products publiés et les utiliser dans leurs propres projets.

Nous utilisons les schémas publics comme interface de publication pour les interactions inter-stacks. Les équipes exposent leurs data products via le schéma public de la base de données de leur stack. Les consommateurs utilisent des sources dbt pour les références inter-stacks. Chaque stack exécute ses requêtes avec des rôles Snowflake dédiés, et les permissions Snowflake font respecter cette frontière en limitant les lectures inter-stacks aux schémas publics. Cela établit une frontière définie entre les transformations internes d'un domaine et les données qu'il met à disposition des consommateurs.

Exemple de source dbt utilisée pour importer des données d'une autre stack :

```
version: 2
sources:
  - name: payments_mds
    description: >
      Cross-stack source pointing at the public schema of the Payments modular data stack.
    database: payments_prod
    schema: public
    config:
      meta:
        service_tier: t1
    tables:
      - name: payments__entity_table
```

Nous utilisons aussi des schémas distincts pour donner aux outils l'accès à des jeux de données adaptés à leurs besoins. Par exemple, un outil de BI peut fonctionner au mieux avec une seule table dénormalisée, moins adaptée à la modélisation ad hoc des équipes en aval. Conserver cette table dans un schéma propre à l'outil soutient le workflow BI. L'interface publique de la stack reste alors centrée sur les data products destinés à une réutilisation plus large. Ces schémas d'outils et les grants Snowflake associés sont provisionnés via les plug-ins.

Pour les data products publiés entre domaines, nos data contracts existants établissent la propriété, les attentes de maintenance et les responsabilités d'alerting. Avec l'accès limité par schéma, ces interfaces et ces accords forment une base pour partager les données entre domaines. Les consommateurs savent où trouver les produits publiés et disposent d'attentes à l'aune desquelles les évaluer.

Les équipes qui travaillent avec des données sensibles ont besoin de protections standard activées par défaut, surtout quand les données traversent les frontières de domaine. Le masquage de la visibilité des valeurs sensibles est un point crucial. Nous avons choisi d'appliquer le masquage séparément de l'accès en lecture standard : avoir le droit d'interroger un jeu de données n'accorde pas automatiquement le droit de voir les valeurs protégées qu'il contient. Les équipes peuvent ainsi rendre les données disponibles pour l'analyse tout en maintenant une barrière d'accès supplémentaire autour des champs sensibles.

Nous utilisons la propagation de tags de Snowflake pour transmettre les tags de sensibilité et le masquage associé aux objets en aval qui le supportent. Le masquage suit ainsi les données sensibles partout où elles se propagent, y compris entre stacks. La détection automatisée des champs potentiellement sensibles signale les schémas qui nécessitent un tagging supplémentaire avant le merge des changements. Les bonnes pratiques sont ainsi intégrées au workflow de développement.

## Ce que ça a coûté, et ce que nous en avons retiré

Nous disposons désormais de plus d'une douzaine de modular data stacks, qui soutiennent des domaines comme Payments, Fraud et Discovery. Cette séparation a des contreparties. Chaque stack ajoute de l'infrastructure que l'équipe plateforme doit provisionner et maintenir. L'orchestration indépendante rend les dépendances inter-domaines plus difficiles à tracer et les changements plus coûteux à coordonner.

Les équipes qui utilisent les modular data stacks ont lancé des cas d'usage impliquant des données sensibles, jusque-là bloqués par la frontière d'accès partagée du projet central. Elles constatent aussi des gains de performance des pipelines et de vitesse de déploiement.

Au cours des trois derniers mois, les pipelines à haute cadence, définis comme ceux dont les intervalles de rafraîchissement cibles sont d'une heure ou moins, se sont terminés dans les délais fixés par leurs équipes dans 99,87 % des exécutions sur les modular data stacks, contre 57,06 % dans le monolithe central. Sur la même période, le temps moyen entre le merge et la production était inférieur de 45,46 % sur les modular data stacks : 6,07 minutes contre 11,13 minutes dans le monolithe, d'après les métriques GitHub Actions dans Datadog.

Créer et faire évoluer un data mesh exige un investissement soutenu des équipes plateforme comme des équipes de domaine. Il faut maintenir des environnements séparés, gérer les dépendances inter-domaines et coordonner les changements des interfaces partagées. Quand les équipes ont des exigences similaires en matière de latence, d'accès et de traitement, ces coûts peuvent dépasser les bénéfices d'une plus grande autonomie et d'une meilleure isolation.

Dans une entreprise qui ne dort jamais, pourtant, les données alimentent tout, des expériences des acheteurs et des vendeurs aux décisions internes. Les soutenir de façon fiable exige une plateforme qui s'adapte à un large éventail d'exigences de latence, de garanties de justesse et d'approches de traitement. Bâtir les fondations de la plateforme de données sur des modular data stacks est notre manière de répondre à ces besoins et de continuer à faire évoluer la plateforme au rythme de Whatnot.

## Pourquoi ça compte
Ce retour d'expérience chiffré montre comment passer d'une plateforme de données centralisée à un data mesh pragmatique. Les gains sont mesurés (fiabilité, vitesse de déploiement), et les coûts et les limites de l'approche sont explicités. Il est utile à toute équipe data confrontée aux goulots d'étranglement et aux risques de couplage d'un monolithe dbt/Snowflake/Dagster.
