---
title: "[From the Archives] Data Engineering After AI"
date: 2026-12-21
url: "https://www.dataengineeringweekly.com/p/from-the-archives-data-engineering"
keywords: ["ingénierie des données", "ECL", "data contracts", "contexte sémantique", "IA agentique", "lineage"]
theme: "Data"
tone: "opinion"
used_in: ["2026-12-21"]
---

## Résumé
L'auteur part d'un sondage LinkedIn, où 53 % des répondants jugent que l'architecture et les arbitrages restent le cœur irréductible du métier malgré l'IA. Il en tire que l'ETL (Extract, Transform, Load) laisse la place à l'ECL (Extract, Contextualize, Link), centré sur le sens des données plutôt que sur leur déplacement. L'architecture proposée associe des data contracts exécutables (early binding) et un pipeline agentique de contextualisation (late binding) qui alimente un Context Store versionné. Le data engineer devient un « Context Architect », à la fois technique et organisationnel. L'auteur reconnaît que l'outillage et la gouvernance restent immatures.

## Points clés
- Le travail irréductible du data engineer n'a jamais été de déplacer des données, mais de leur donner du sens. L'IA rend banale l'écriture de transformations.
- Early binding : les data contracts doivent être des contraintes exécutables appliquées à la production, pas de la documentation dans un wiki. Ils sont d'autant plus critiques que l'IA amplifie les erreurs à grande échelle.
- Late binding : un pipeline agentique, déclenché par événements, infère le sens des données. Un LLM-as-Judge valide les inférences à forte confiance, et les experts métier tranchent les cas incertains. Le résultat alimente un Context Store versionné et interrogeable.
- Le critère de choix entre les deux approches est la frontière de responsabilité (accountability), pas l'organigramme. On contractualise là où quelqu'un est responsable, et on découvre le contexte ailleurs. Le contexte découvert peut ensuite « graduer » en contexte prescrit.
- Le contexte circule à côté du pipeline (métadonnées, lineage, provenance), comme l'historique git, et non à travers lui. Cela évite l'érosion du sens dans la Medallion architecture.
- Le rôle évolue vers celui de Context Architect. La gouvernance du Context Store (propriété, conflits entre équipes) reste une question ouverte.

## Analyse approfondie
*Note : cette section est une traduction fidèle mais condensée de l'article, et non une reproduction mot à mot intégrale.*

L'auteur a récemment mené un sondage LinkedIn pour savoir ce qui reste central dans le génie logiciel à mesure que l'IA écrit le code. 53 % ont répondu « architecture et arbitrages », 20 % « qualité et responsabilité (ownership) » et 25 % « product et découverte des problèmes ».

Le sondage ne portait pas spécifiquement sur la data, mais il s'applique directement à ce domaine. Quand l'IA génère un pipeline aussi aisément qu'un ingénieur senior, la vraie question est de savoir quel type de réflexion est trop important pour être automatisé. Et pourquoi il a été enfoui sous le travail mécanique. Pour l'auteur, le travail irréductible n'a jamais consisté à déplacer des données mais à porter leur sens, et l'ETL n'a jamais été conçu pour capturer ce sens.

### L'ère de l'ETL et sa fin
L'ETL correspondait à un moment historique précis : des systèmes sources cloisonnés, des formats hétérogènes, et quelqu'un devait écrire le code pour amener la donnée là où elle serait utilisable. Mais l'étape de transformation a toujours été la plus fragile. Les règles métier étaient encodées en SQL ou en Python, enfouies dans le code des pipelines, versionnées avec l'infrastructure mais rarement traitées avec la rigueur du code applicatif. Quand la définition d'« utilisateur actif » changeait, il fallait retrouver chaque endroit où elle vivait en espérant ne rien oublier.

L'IA sait désormais générer ce type de code. Ce n'est pas parfait, mais cela suffit pour que la construction mécanique de pipelines ne soit plus un facteur de différenciation. Si votre identité professionnelle repose sur l'écriture de logique de transformation, elle est sous pression. L'auteur y voit pourtant de la clarté plus qu'une perte : le travail mécanique masquait le travail essentiel.

### Présentation d'ECL : Extract, Contextualize, Link
Le cadre émergent est moins une architecture technique qu'une réorientation de l'objectif.

- **Extract** demeure. Il faut toujours déplacer les données, et cela exige du jugement d'ingénierie sur la fiabilité, la latence, le volume et les modes de défaillance. L'IA prendra en charge la partie mécanique, mais les décisions architecturales (quoi extraire, quand, comment) restent à ceux qui comprennent les sources et les conséquences en aval.
- **Contextualize** est le véritable changement. Il s'agit de donner un sens sémantique aux données : le « revenu » n'est pas calculé de la même façon par la Finance et par les Ventes, un timestamp de clickstream ne signifie pas la même chose qu'un timestamp de facturation, et un null peut signifier une absence d'information dans un système et un choix explicite de l'utilisateur dans un autre. L'IA peut produire ce travail à grande échelle (inférer des définitions de champs, classer des entités, cartographier des relations). Elle ne peut pas en être responsable. Juger si une inférence est correcte, avoir l'autorité organisationnelle pour déclarer une définition, décider de formaliser un motif découvert en contrat appliqué : cela revient aux humains.
- **Link** concerne les relations entre entités à travers le paysage de données, par exemple relier un client du CRM à un utilisateur de la base produit, ou un événement analytique à une session du support. Plus l'IA génère le code qui consomme les données, plus cette capacité prend de la valeur. Le linkage rend le contexte portable.

L'article décrit ensuite ECL comme trois pipelines concrets.

### Early binding : les contrats comme contraintes exécutables
La première technique consiste à capturer l'intention sémantique à la production de la donnée, avant son déplacement. Les data contracts en sont la mise en œuvre : des accords entre producteurs et consommateurs précisant le schéma, les attentes de qualité, la propriété et le sens de chaque champ.

Data Engineering Weekly avait identifié cette lacune dans l'article *Data Contracts: A Missed Opportunity*. Pendant que l'industrie de la donnée débattait de la définition des contrats et rédigeait des cadres de gouvernance, le génie logiciel avait convergé vers un autre principe : traiter les spécifications comme des contraintes exécutables, avec de vraies sémantiques d'échec. Les data people y voyaient de la documentation, les ingénieurs logiciel des interfaces, qui peuvent casser, impliquent du versioning et imposent un comportement au lieu de le décrire.

Un contrat qui vit dans un wiki et se met à jour quand quelqu'un y pense est de la documentation. Un contrat appliqué à la production, qui fait échouer un pipeline quand le schéma change sans préavis, alerte un consommateur quand un seuil de qualité est violé, et sur lequel un agent IA peut raisonner de façon déterministe, c'est de l'architecture. Cela compte davantage à l'ère de l'IA : si un agent génère du code de transformation à partir d'un contrat ambigu ou non appliqué, ses erreurs seront systématiques plutôt qu'isolées. L'early binding est le mécanisme qui formalise l'intention humaine en quelque chose que l'IA peut exploiter.

### Le problème que l'early binding seul ne résout pas
Prenons un jeu de données bien contractualisé qui traverse une Medallion architecture. En Bronze, il reste proche de la source et les garanties du contrat sont largement intactes. Silver applique des règles de conformité (déduplication, cast de types, standardisation légère). En Gold, le pipeline a pris une série de décisions éditoriales : les agrégations réduisent des événements granulaires à des métriques, la logique métier est figée dans la forme de la table, et le résultat est optimisé pour les questions qui semblaient importantes à la construction.

Les contrats d'early binding aident à la source mais n'empêchent pas cette érosion à chaque saut suivant, surtout s'ils sont descriptifs plutôt qu'exécutables. Sans mécanisme empêchant la dérive du sens, le jeu du téléphone se joue en silence. Il faut une approche complémentaire, capable de retrouver le contexte quand on en a besoin.

### Late binding : le pipeline agentique de contextualisation
Le late binding traditionnel différait l'*application* des règles métier au moment de la requête, mais pas leur *définition* : les experts devaient toujours les spécifier en amont, via une couche sémantique. Dans les domaines complexes, cette ingénierie de la connaissance était un goulot d'étranglement. L'approche plus prospective consiste à différer la définition elle-même et à la confier à un pipeline dédié.

Le pipeline Contextualize est un pipeline agentique distinct, qui tourne en parallèle de l'infrastructure de données. Sa mission unique est de construire et maintenir un stock vivant et validé de contexte sémantique. Ce n'est ni une partie du pipeline Extract ni un processus de requête : c'est un artefact d'ingénierie de premier ordre, avec son modèle de déclenchement, sa couche de validation et son stockage.

- **Déclenchement** : par événements, pas par planification. Chaque nouveau dataset lance le pipeline. Pour les datasets existants, un profilage continu surveille les changements significatifs (nouvelle colonne, colonne supprimée, dérive de distribution) et relance le pipeline pour les entités concernées.
- **Agent** : il analyse schéma, valeurs d'exemple, profils statistiques et lineage pour inférer le sens. Que représente ce champ ? À quelle entité métier appartient-il ? Quelles relations a-t-il avec d'autres données ? Il produit des artefacts de contexte structurés et versionnés, sans qu'un expert ait dû prévoir chaque scénario.
- **Validation** : les inférences ne sont pas commitées automatiquement. Elles passent par un workflow proche de l'étiquetage (labeling). Un LLM-as-Judge valide les inférences à forte confiance avant toute revue humaine, les experts métier étiquettent celles à confiance moyenne, et celles à faible confiance ou contestées sont signalées pour investigation. Les humains ne relisent pas tout, seulement l'incertain. Toutes les techniques d'automatisation du labeling issues des pipelines ML s'appliquent.
- **Context Store** : les artefacts validés arrivent dans un store dédié, versionné et interrogeable, contenant définitions sémantiques, classifications d'entités et cartes de relations. C'est le nouveau composant d'infrastructure qu'exige ECL. Les agents en aval l'interrogent d'abord, ancrent leur compréhension dans un contexte validé, puis interrogent les données. Le contexte est stable, réutilisable et auditable, à l'opposé d'une inférence éphémère au moment de la requête.

### Early vs late binding : quand choisir quoi
Le critère n'est pas la maturité sémantique d'un domaine, mais l'origine de la donnée par rapport à la frontière de responsabilité (accountability boundary).

Quand un dataset naît dans un environnement contrôlé, produit par une équipe ou un système relevant de la responsabilité de l'organisation, l'early binding est l'outil adapté. Producteur et consommateur partagent un contexte organisationnel, les contrats peuvent être négociés et appliqués, et l'équipe productrice peut répondre du schéma et de la sémantique qu'elle déclare. Un contexte prescrit est possible parce que la relation qui le rend applicable existe.

Quand le dataset vient de l'extérieur (flux tiers, données de partenaires, jeux publics, marketplaces), cette relation n'existe pas. On ne peut pas imposer un contrat à un fournisseur externe, le schéma peut changer sans préavis, la sémantique est inférée et non déclarée. C'est là que le pipeline Contextualize trouve sa place : le contexte découvert est le seul disponible.

La frontière n'est toutefois pas uniquement organisationnelle. Des données internes mal gouvernées (équipe sans responsabilité envers ses consommateurs, schémas non documentés, définitions incohérentes) sont de fait incontrôlées. Le vrai test est la responsabilité, pas la position dans l'organigramme : on fait de l'early binding là où la responsabilité existe, et on laisse le pipeline Contextualize découvrir là où elle n'existe pas.

La boucle de rétroaction fonctionne dans les deux sens. Un contexte découvert, construit par profilage, inférence et validation répétés, peut graduer en contexte prescrit. Un dataset externe ingéré assez régulièrement pour être profilé, validé et republié comme produit de données interne passe alors de non contrôlé à contrôlé. Le pipeline Contextualize rend cette transition possible, et rend le contrat obtenu digne de confiance plutôt que supposé.

Un environnement qui traite toute donnée comme contractualisable est fragile : il ne peut contractualiser que ce qu'il comprend déjà et n'a aucun mécanisme pour les données non contrôlées, de plus en plus nombreuses. Un environnement qui traite tout comme à découvrir ne formalise jamais ce qu'il apprend en garanties applicables. La bonne architecture lit correctement la frontière de responsabilité et applique la bonne technique de chaque côté.

### Propagation du contexte : un relais, pas un pipeline
Comment le contexte voyage-t-il sans se perdre ? Le modèle mental conventionnel est faux : le contexte ne circule pas *à travers* le pipeline de données, sinon il serait perdu à chaque transformation (le problème d'érosion de la Medallion). Il circule *à côté*, sous forme de métadonnées, d'enregistrements de lineage et de provenance des contrats. Les transformations changent les données, les métadonnées préservent le sens.

Le relais fonctionne ainsi. L'early binding appose le contexte prescrit à l'origine (schéma, sémantique des champs, équipe propriétaire, seuils de qualité) sous forme de contrat exécutable vivant dans les métadonnées, et non dans les valeurs des colonnes. Les outils de lineage le propagent à travers Bronze, Silver et Gold, en gardant trace des transformations appliquées et du contrat en vigueur à chaque étape. Le pipeline Contextualize lit ce lineage pour comprendre non seulement ce qu'un champ est aujourd'hui, mais aussi son histoire et les engagements pris à la source. Les inférences validées arrivent dans le Context Store, destination du relais : un enregistrement durable et interrogeable de ce que signifient les données.

L'analogie est git. Un fichier peut être très modifié au fil de dizaines de commits (refactorisé, renommé, déplacé, réécrit) sans que le contexte de son évolution soit perdu, car il vit dans l'historique et non dans le fichier. La couche Gold est le dernier commit, le graphe de lineage est le git log, et le Context Store est la compréhension acquise en lisant ce log de façon systématique plutôt qu'en espérant que le fichier actuel dise tout.

Ce changement de perspective modifie ce que les data engineers construisent. Les transformations sont de plus en plus automatisables. L'infrastructure de métadonnées, le graphe de lineage, le pipeline Contextualize et le Context Store constituent la surface d'ingénierie qui exige un jugement humain durable.

### Le Context Store, nouvelle surface d'ingénierie
Le Context Store est l'endroit où vivent les définitions métier, non comme documentation dans un wiki ni comme logique figée dans une table Gold, mais comme artefacts versionnés et validés que les systèmes en aval peuvent interroger et croire. C'est là que le workflow de validation résout les interprétations concurrentes du « revenu » entre Finance et Ventes. Ce n'est pas de la politique organisationnelle mais un processus fondé sur la confiance, qui détermine quelle inférence mérite d'être formalisée. C'est aussi là que les consommateurs IA trouvent un contexte ancré et stable pour agir de façon fiable.

Cette surface distingue la donnée interrogeable de la donnée digne de confiance. Une table peut être parfaitement partitionnée, indexée et répliquée tout en étant sémantiquement fausse, parce que sa définition a dérivé de son contrat source trois transformations plus tôt sans qu'aucun pipeline Contextualize ne le détecte. Le Context Store ferme ce mode de défaillance.

Plus l'IA génère de code et plus les agents consomment de données à grande échelle, plus l'enjeu monte : un agent opérant sur un artefact de contexte périmé ou contradictoire produit des erreurs systématiques plutôt que récupérables. Le travail qui gouverne la fiabilité (concevoir le modèle de déclenchement, structurer le workflow de labeling, fixer le seuil de confiance qui mérite la formalisation, versionner les artefacts) exige du jugement humain à chaque étape. Les patterns à grande échelle sont encore en construction, l'outillage mûrit, et la gouvernance de la propriété du Context Store, l'arbitrage des conflits entre équipes et le passage du contexte découvert au contexte prescrit sont des questions réellement ouvertes.

### Le nouveau data engineer : Context Architect
Retour au sondage : les 53 % qui placent l'architecture et les arbitrages au cœur de l'humain trouvent ici leur illustration concrète avec ECL. Le data engineer de la prochaine décennie possède l'architecture du sens. Il conçoit les fondations contractuelles à la source (exécutables, applicables, versionnées), construit l'infrastructure de lineage qui porte le contexte à travers chaque couche, conçoit et gouverne le pipeline Contextualize et le Context Store, et sait quand prescrire le contexte en amont et quand le laisser se découvrir.

Ce n'est pas qu'un rôle technique. L'érosion du contexte est autant un échec organisationnel que technique : les équipes ne partagent pas de définitions sémantiques faute de modèle de propriété qui les y incite, et personne n'applique les contrats parce que les équipes productrices ne répondent pas de leurs consommateurs. Le data engineer construit à la fois le système technique et l'accord organisationnel qui le tient, à l'intersection de l'architecture et de la coordination, les deux choses que les répondants ont justement jugées irréductiblement humaines.

Le titre « Data Engineer » devra peut-être évoluer. Ce que l'on décrit est un **Context Architect** : quelqu'un dont la matière première n'est pas le mouvement des données mais leur sens, pas les pipelines mais la provenance, pas la logique de transformation mais l'infrastructure sémantique qui la rend fiable.

### Une frontière ouverte
L'auteur précise ce qu'ECL est et n'est pas : une réorientation, une manière de penser ce qu'est le travail maintenant que l'IA en fait une partie croissante, pas une méthodologie achevée. L'outillage reliant les contrats d'early binding au pipeline Contextualize et au Context Store est encore en maturation, et les modèles organisationnels (qui possède le Context Store, comment arbitrer les conflits, comment le contexte découvert mérite sa formalisation) n'ont pas de gabarits établis. Les praticiens construisent en ce moment des pipelines contextuels fiables en production, en avançant à tâtons.

C'est ce qui rend le moment intéressant. Ceux qui investiront dans le travail architectural et organisationnel du contexte (contrats comme infrastructure exécutable, lineage comme préoccupation de premier ordre, gouvernance du pipeline Contextualize et du Context Store aussi sérieuse que celle de l'ancien pipeline ETL) définiront la discipline de la décennie à venir. Les 53 % avaient raison : l'architecture et les arbitrages sont irréductiblement humains. On ne savait simplement pas encore quelle architecture ni quels arbitrages. Maintenant, on le sait.

### Commentaires de lecteurs
- Un premier commentaire souligne un point d'achoppement du déploiement en entreprise : un pipeline Contextualize déclenché par des dérives de distribution produit des inférences sur une colonne changeante, que les requêtes en aval risquent de croire avant que les conflits entre équipes soient réglés. Quand la Finance et les Ops définissent différemment le même champ, qui détient l'autorité d'écriture sur le Context Store ?
- Un second lecteur salue l'article et demande quelles bases et structures de données conviennent le mieux au Context Store. Il pense que les bases de graphes représentent bien le lineage. Il estime que le Context Architect est surtout un data architect concentré sur la capture de la sémantique de bout en bout.

## Pourquoi ça compte
L'article propose un cadre concret (ECL, Context Store, contrats exécutables) pour repositionner le métier de data engineer face à la génération de code par l'IA. Pour une veille tech, il signale un déplacement de valeur vers la sémantique, le lineage et la gouvernance, et il pose des questions ouvertes (propriété du Context Store, outillage) à suivre de près.
