---
title: "When Disaster Recovery Meets Event Streaming: Lessons Learned from Our First Kafka Business Continuity Exercise 🤯"
date: 2026-12-15
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fblogit.michelin.io%2Fsimulating-an-kafka-cloud-drp%3Futm_source=tldrdata/1/010001a27442c70e-254b5afa-e577-43f8-955e-ea026ebc0aa2-000000/Vfev9BtneCZBWGyJIJkW473CC0bsyL8JN-iSY5ED9cs=452"
keywords: ["Kafka", "reprise après sinistre", "idempotence", "Cluster Linking", "Kafka Streams", "continuité d'activité"]
theme: "Data"
tone: "research"
used_in: ["2026-12-15"]
---

## Résumé
Michelin a simulé la perte complète d'une plateforme Kafka qui supporte l'un de ses processus métier les plus critiques. La plateforme compte environ 200 microservices, 200 connecteurs et plus de 1 000 topics. Le basculement technique a pris environ cinq minutes. Aucune perte de données définitive n'a été observée. Les vraies difficultés sont venues de la reconstruction des state stores, très gourmande en mémoire, et du traitement en double d'événements rejoués, que certains microservices non idempotents ne géraient pas correctement. La conclusion de l'équipe : dans une architecture événementielle, l'idempotence compte autant que le plan de reprise après sinistre lui-même.

## Points clés
- Architecture testée : applications Active/Active sur deux régions Azure, Kafka en Active/Passive via Confluent Cloud Cluster Linking. Aucun exercice de DRP complet n'avait jamais été mené.
- RTO : environ 5 minutes pour le basculement technique (reconfiguration et redémarrage). Cela n'inclut ni la détection de l'incident, ni la décision de déclencher le DRP, ni la communication avec les équipes dépendantes.
- RPO : 33 enregistrements manquants et 93 messages à retraiter avant la simulation. L'écart de 33 enregistrements a disparu après la reprise, car les microservices ont rejoué les événements depuis leurs derniers offsets validés.
- La reconstruction des state stores à partir des topics changelog a fortement augmenté la consommation mémoire (Kubernetes et heap Java), surtout pour les services sans PVC. Plusieurs services ont rencontré des erreurs Java Heap Space.
- Le principal problème métier n'était pas la perte de données mais le traitement en double. Certains microservices n'étaient pas idempotents. Le Output Record Comparator a permis de le mesurer.
- Prochaines étapes : tester sous charge de pointe (l'exercice tournait à ~500 messages/s) et inclure les consommateurs en aval dans les exercices.

## Analyse approfondie

### Le point de départ

Les plans de reprise après sinistre (Disaster Recovery Plans) sont souvent conçus, documentés, relus… et parfois oubliés jusqu'au jour où on en a réellement besoin 😱.

Nous avons décidé de valider le nôtre en simulant la perte d'une plateforme Kafka entière, qui supporte l'un de nos processus métier les plus critiques.

Notre écosystème événementiel comprend environ **200 microservices, 200 connecteurs Kafka Connect et plus de 1 000 topics Kafka**. Il est fortement interconnecté avec de nombreuses autres applications, via des topics Kafka publics ou des connecteurs Kafka.

Au sein de l'application, les microservices communiquent via des topics Kafka, ce qui crée une toile complexe de dépendances. Dans une telle architecture, un seul événement bloqué ou rejoué peut provoquer des défaillances en aval, bloquer des processus métier et impacter des applications externes.

Un dispositif de Disaster Recovery Kafka en Active/Passive fonctionnait avec succès depuis des années. La réplication fonctionnait comme prévu et l'infrastructure était prête. **Mais nous n'avions jamais testé un scénario de Disaster Recovery à pleine échelle, impact métier compris.**

#### L'architecture existante

Notre architecture de production reposait sur deux régions Azure :

- **Couche applicative – Active/Active :** les microservices de production tournaient simultanément dans la *Région #1* et la *Région #2*, sur des clusters Kubernetes Michelin.
- **Couche Kafka – Active/Passive :** les données Kafka étaient répliquées du cluster primaire de la *Région #1* vers un cluster de Disaster Recovery dans la *Région #2* grâce à Confluent Cloud Cluster Linking.
- **Préparation au DR :** aucun exercice de plan de reprise après sinistre (DRP) à pleine échelle n'avait jamais été réalisé pour valider la reprise métier de bout en bout.

Si cette architecture protégeait contre les pannes d'infrastructure, des questions subsistaient sur la cohérence d'état et la reprise des applications lors d'une panne régionale.

Le dispositif Kafka reposait sur :

- Un Cluster Link entre les deux clusters.
- La réplication des topics vers le cluster secondaire.
- La synchronisation des offsets des consumer groups.

Un cluster gère le trafic de production tandis que l'autre reçoit en continu les données répliquées et les offsets des consommateurs.

En cas de défaillance régionale, les applications devaient se reconnecter au cluster DR de la *Région #2*, qui deviendrait la nouvelle source de vérité.

Mais le véritable défi est de préserver la cohérence métier pendant le basculement et la reprise.

#### Les principaux risques de l'approche Active/Passive

Même avec des topics répliqués et des offsets de consommateurs synchronisés, la reprise de Kafka Streams peut introduire des problèmes de cohérence :

- Des événements manquants (depuis l'*input_topic* et/ou le topic *-repartitioned*)
- Des événements en double (depuis l'*input_topic* et/ou le topic *-repartitioned*)

Ces problèmes peuvent conduire à :

- **Des incohérences des state stores**, pouvant entraîner l'absence d'événements attendus dans l'*output_topic* ou la production d'événements inattendus.
- **Une divergence des microservices en aval**, car différents consommateurs traitent des sorties incohérentes de l'*output_topic*.

Pourtant, une question fondamentale demeurait :

**Si nous basculons demain toute une plateforme de streaming Kafka, le métier peut-il encore faire confiance aux données après la reprise ?**

#### TL;DR

- Architecture de DR Kafka Active/Passive testée de bout en bout.
- Aucune perte de données définitive observée pendant l'exercice.
- Reprise technique de la plateforme en environ cinq minutes.
- La reconstruction des state stores a révélé des besoins en ressources inattendus.
- Le traitement en double, plutôt que la perte définitive de données, s'est révélé être le principal défi métier.
- Des consommateurs idempotents ont été essentiels pour limiter l'impact d'une reprise par rejeu.

### Conception de l'expérience

Nous voulions simuler un scénario réaliste de reprise après sinistre sur une architecture proche de la production. Plutôt que de tout reconstruire, nous avons réutilisé notre plateforme de pré-production existante comme base de l'expérience.

#### Reproduire l'architecture de production

Notre environnement isolé comprenait :

- **Deux namespaces Kubernetes**, l'un en *Région #1* et l'autre en *Région #2*, exécutant exactement les mêmes microservices qu'en production.
- **Un dispositif de réplication Kafka Connect existant**, déjà utilisé pour fournir aux équipes de développement un environnement de données proche de la production.
- **Un nouveau cluster Kafka en *Région #2***, entièrement alimenté par une copie des topics du cluster Kafka isolé de la *Région #1* via Cluster Linking.

Le dispositif Kafka Connect existant (*Input Replicators*) répliquait en continu les événements entrants produits par d'autres applications sur le cluster Kafka de production en *Région #1* vers notre cluster Kafka isolé en *Région #1*.

Point important : les Input Replicators ne copient que les topics d'entrée produits par des systèmes externes, de la production vers le cluster isolé de la *Région #1*. Tout ce que produit notre propre application (topics de sortie, de repartitionnement et changelog) est ensuite répliqué vers la *Région #2* par le nouveau Cluster Linking, exactement comme en production.

La différence clé avec notre pré-production habituelle ?

**Nous avons ajouté un second cluster Kafka et un Cluster Linking pour reproduire notre architecture de DR.**

#### Préparer la boîte à outils de reprise et de validation

Nous avons aussi préparé plusieurs outils pour rendre l'exercice mesurable et reproductible :

- **Cluster Linking & Schema Linking :** réplication des données Kafka et des schémas entre les régions.
- **Utilitaires de comparaison d'offsets :** comparaison des offsets de consommateurs entre le cluster DR et l'environnement isolé.
- **Output Record Comparators :** validation de la cohérence des données métier et détection des différences dans les résultats de traitement.
- **Dashboards Grafana :** suivi du comportement du système et de l'avancement de la reprise.
- **Scripts de failover automatisés :** orchestration du processus de reprise.
- **Procédures de failback :** retour sûr à l'architecture initiale.

Nous voulions aller au-delà des simples redémarrages de services et vérifier que les sorties métier restaient correctes après la reprise.

#### Simuler un sinistre : failover vers la *Région #2*

Une fois l'environnement et les outils de validation prêts, nous avons simulé la défaillance du cluster Kafka de la *Région #1*.

Le processus de reprise comprenait cinq étapes principales :

1. **Changer la configuration de tous les microservices et de leurs connecteurs Kafka orientés application** pour qu'ils consomment depuis le cluster Kafka de la *Région #2* et y produisent.
2. **Arrêter le Cluster Linking** entre les clusters Kafka isolés des *Régions #1* et *#2*, et **arrêter les Kafka Connect Input Replicators** qui copient les événements du cluster Kafka de production vers le cluster isolé de la *Région #1*. Les deux clusters isolés sont alors « gelés » au même instant, ce qui rend les données de la *Région #2* exploitables pour l'exercice de failover et comparables à la référence de la *Région #1*.
3. **Annuler (rollback) les transactions Kafka en cours** des microservices et des connecteurs orientés application : les transactions en cours sur le cluster de la *Région #1* sont oubliées, et le traitement redémarre depuis le dernier offset validé sur le cluster de la *Région #2*.
4. **Redémarrer tous les microservices et connecteurs orientés application** pour s'assurer qu'ils se reconnectent au nouveau cluster Kafka et, pour les microservices, reconstruisent leur état interne.
5. **Exécuter nos outils de validation** pour comparer l'activité de traitement et les sorties métier, tout en comparant les offsets des consommateurs entre l'environnement isolé de la *Région #1* et l'environnement DR de la *Région #2*.

Cela nous a permis de simuler un failover Kafka complet sans impacter la production.

#### Retour à l'architecture initiale : failback vers la *Région #1*

La reprise n'est que la moitié de l'histoire. Nous devions aussi valider le retour à l'architecture initiale. Une stratégie de reprise après sinistre doit fonctionner dans les deux sens.

Pour simuler le failback, nous avons suivi un processus similaire :

1. **Rebasculer la configuration de tous les microservices et connecteurs Kafka** pour qu'ils consomment depuis le cluster Kafka de la *Région #1* et y produisent.
2. **Rétablir le Cluster Linking** dans le sens inverse, de la *Région #2* vers la *Région #1*, afin de répliquer les données produites pendant la phase de DR et de remettre l'environnement d'origine à jour.
3. **Annuler les transactions Kafka en cours et redémarrer tous les microservices et connecteurs orientés application** pour s'assurer qu'ils se reconnectent au cluster Kafka primaire d'origine et, pour les microservices, reconstruisent leur état interne.
4. **Valider à nouveau le système**, en utilisant nos outils de comparaison pour vérifier que les données métier restent cohérentes après le cycle failover/failback.

Une fois l'expérience terminée, nous avons supprimé la configuration temporaire de Cluster Linking et décommissionné le cluster Kafka supplémentaire de la *Région #2*.

Nous avons ensuite redémarré les Kafka Connect Input Replicators arrêtés pendant le failover. Ils ont repris la réplication des événements de production vers le cluster isolé de la *Région #1*, ce qui a permis à l'environnement de pré-production de retrouver son architecture d'origine et de continuer à remplir sa fonction initiale : fournir aux équipes de développement un environnement proche de la production.

### Le parcours pour mesurer ce qui compte

Dans un scénario de reprise après sinistre, remettre les services en ligne ne suffit pas. Il faut mesurer la reprise, comparer le comportement du système et s'assurer que les données métier restent cohérentes. Notre objectif était d'évaluer trois dimensions complémentaires :

- **RTO :** à quelle vitesse pouvions-nous rétablir la plateforme technique ?
- **RPO :** quelle quantité de données pouvait manquer ou être retardée pendant la transition ?
- **Reprise métier :** les sorties métier obtenues étaient-elles toujours correctes après tous les rejeux, redémarrages et opérations de reprise ?

Ces dimensions sont liées mais distinctes. Une plateforme peut être techniquement disponible alors que ses données métier sont encore en cours de reconstruction ou de réconciliation.

#### Mesurer le Recovery Time Objective (RTO)

Le **Recovery Time Objective (RTO)** définit la durée maximale d'indisponibilité acceptable après une panne.

La reprise effective de la plateforme a été étonnamment rapide. Hors activités de préparation et de mesure, la reprise technique a pris environ **cinq minutes**.

Ces cinq minutes mesurées ne couvrent que la bascule technique (reconfiguration et redémarrage des microservices et des connecteurs). Elles n'incluent ni la détection de l'incident, ni la décision de déclencher le DRP, ni la communication avec les équipes dépendantes, qui s'ajouteraient dans un RTO réel. Cela a confirmé que le failover Kafka lui-même n'était pas le principal défi.

Le principal défi est apparu lors de la reconstruction des state stores. Reconstruire l'état à partir des topics internes, en particulier des topics changelog, a considérablement augmenté l'utilisation mémoire de Kubernetes et la consommation de heap Java. C'était particulièrement visible pour les microservices sans PVC (PersistentVolumeClaims). Nous avons donc augmenté les allocations de ressources Kubernetes pour absorber ces besoins mémoire supplémentaires.

La plateforme a redémarré vite. Mais les données étaient-elles correctes ?

#### Mesurer le Recovery Point Objective (RPO)

Le **Recovery Point Objective (RPO)** définit la quantité maximale de données qu'une organisation peut tolérer de perdre après un sinistre. Pour évaluer notre écart de réplication, nous avons utilisé une approche simple mais efficace : comparer les offsets des consommateurs entre deux environnements :

- ***Région #1* :** notre environnement de référence isolé de pré-production.
- ***Région #2* :** notre environnement de Disaster Recovery.

Pour chaque combinaison consumer group, topic et partition, nous avons calculé l'écart d'offset ainsi :

**Écart d'offset = offset Région #1 − offset Région #2**

Un écart d'offset positif indique que la *Région #2* est en retard sur la *Région #1* pour la partition concernée. Cette comparaison nous a permis d'identifier les enregistrements manquants et les messages nécessitant un retraitement. Nous avons effectué la comparaison avant et après la reprise afin d'évaluer l'impact du processus de failover et des mécanismes de reprise.

##### Avant la simulation du sinistre

Notre première comparaison d'offsets montrait :

- **33 enregistrements manquants** sur le cluster Kafka de la *Région #2*.
- **93 messages à retraiter** sur la *Région #2*.

Ce sont deux indicateurs distincts, sans lien direct entre eux. Le premier met en évidence un écart de réplication observé sur le cluster DR au moment du failover, tandis que le second identifie des messages qui devaient encore être retraités.

Au moment de l'exercice, la plateforme traitait environ **500 messages par seconde**. Bien que l'écart initial représente un nombre relativement faible d'enregistrements par rapport au volume global de trafic, son impact métier potentiel ne pouvait pas être évalué à partir du seul nombre d'événements manquants.

Il faut noter qu'il s'agissait d'une simulation contrôlée et non d'un véritable sinistre. Le failover lui-même a été extrêmement rapide, environ une seconde, grâce à un simple changement d'environnement. Le Cluster Linking fonctionnait correctement jusque-là, l'écart de réplication était donc naturellement très faible.

Dans un vrai sinistre, une fenêtre de détection et de failover plus longue pourrait entraîner un écart de réplication plus important.

##### Après la simulation du sinistre

Après le rollback des transactions Kafka en cours et le redémarrage de nos microservices et de nos connecteurs Kafka orientés application (pas les Input Replicators 😉), nous avons effectué une nouvelle comparaison d'offsets entre la *Région #1* et la *Région #2*.

L'écart initial de **33 enregistrements n'était plus observé.** Le Cluster Linking lui-même n'avait pas rattrapé son retard, puisque nous l'avions arrêté sans attendre. L'écart a été comblé par notre propre traitement : une fois les transactions en cours annulées, les microservices et les connecteurs ont repris depuis leurs derniers offsets validés et retraité les événements, ce qui a régénéré les enregistrements manquants sur la *Région #2*.

Par ailleurs, **notre analyse du traitement a identifié 93 messages retraités** sur la *Région #2*. Cependant, retraiter ces messages ne garantissait pas nécessairement que leurs effets métier soient corrects.

Nos applications Kafka Streams utilisent l'exactly-once. Comme le Cluster Linking réplique les offsets des consommateurs de manière asynchrone, les offsets validés sur le cluster DR peuvent être en retard sur la progression réelle, ce qui explique le retraitement de certains messages.

En analysant les résultats de ce retraitement, nous avons découvert un autre défi, plus subtil : certains microservices n'étaient pas totalement idempotents et pouvaient appliquer plusieurs fois la même opération métier.

C'est là que l'exercice est devenu intéressant. Nous avions récupéré les enregistrements manquants, mais le rejeu des messages a exposé des faiblesses dans la façon dont certaines applications géraient les doublons.

La leçon principale était claire :

**Aucune perte de données définitive n'a été observée, mais une récupération réussie des données ne garantissait pas automatiquement la cohérence métier.**

Cela est devenu l'un des constats les plus importants de l'exercice.

#### Ce qui nous a le plus surpris

En regardant l'ensemble des résultats, quelques constats se sont démarqués :

- La reconstruction des state stores a demandé plus de ressources que prévu.
- La consommation mémoire est devenue un enjeu important pendant la reprise.
- La plupart des problèmes de reprise provenaient de la conception applicative, pas de l'infrastructure.
- Kafka Cluster Linking s'est comporté exactement comme prévu. Le mécanisme de réplication n'était pas là où nous avons rencontré les plus grands défis.

Et cela nous amène au constat peut-être le plus intéressant de tout l'exercice.

#### Le problème principal n'était pas la perte de données, mais le traitement en double.

L'exercice a aussi révélé que certains événements étaient consommés plusieurs fois après le failover. C'est une conséquence normale d'une reprise par rejeu. Quand les applications redémarrent depuis les offsets validés, certains enregistrements peuvent être traités à nouveau. Plutôt que de chercher à l'éliminer, les applications doivent être conçues pour le gérer en toute sécurité.

Cela soulevait une question bien plus importante :

**Les microservices peuvent-ils consommer le même événement deux fois sans danger ?**

La réponse dépend de leur conception.

Et c'est là que **l'idempotence devient critique**.

### Pourquoi l'idempotence change tout

Vous avez configuré vos garanties de traitement Kafka, géré soigneusement vos offsets de consommateurs et vous êtes assuré que les acquittements sont correctement traités. Tout devrait bien se passer… n'est-ce pas ? Eh bien, pas toujours !

Les garanties techniques n'apportent pas automatiquement une idempotence au niveau métier, surtout lorsque des systèmes externes ou des effets de bord métier sont en jeu.

Prenons une analogie simple avec une boulangerie.

#### Un gâteau de huit parts 🎂

Imaginez un microservice chargé d'assembler des gâteaux à partir de parts individuelles.

Chaque gâteau contient 8 parts et le microservice compte combien il en a reçu.

#### **Sans idempotence 😭**

Un rejeu d'événement peut déclencher plusieurs fois la même action. Par exemple, la part numéro 7 pourrait être comptée deux fois. Résultat :

- Le compteur devient incorrect.
- L'état du gâteau devient incohérent.
- Et soudain, on pense avoir assez de parts pour faire un gâteau… alors que ce n'est pas le cas !

#### **Avec idempotence 🤩**

Les événements sont identifiés par des identifiants métier. Les identifiants déjà traités sont suivis. Les événements en double sont ignorés sans risque. Chaque part a son propre identifiant unique. Le **microservice suit les identifiants des parts** et ne produit le gâteau qu'une fois les 8 parts distinctes reçues.

Une approche d'implémentation consiste à utiliser directement la Processor API de Kafka Streams. Toute la logique métier est encapsulée dans un processor dédié *« Reconstruct the Cake! »*, chargé de :

- Ignorer les parts déjà traitées.
- Suivre les parts nouvellement reçues.
- Empêcher les doublons grâce à l'identifiant de la part.
- Ne produire le gâteau que lorsque les 8 parts distinctes ont été collectées.

Cela offre un contrôle complet sur la logique de traitement et la gestion d'état.

👉 À consulter : documentation Confluent – Defining a Stream Processor

Pas de parts en double, pas de compteurs erronés, pas de logique métier mal cuite ! 😁

**L'exercice a confirmé que les applications de streaming résilientes ne se construisent pas autour d'une livraison parfaite. Elles se construisent autour d'un retraitement sûr.**

### Enseignement clé : la reprise ne se résume pas à un redémarrage

L'exercice de failover a fourni des enseignements précieux sur les forces et les limites de notre architecture.

#### L'impact métier compte plus que les métriques techniques

L'un des résultats les plus précieux a été l'**Output Record Comparator**, qui nous a permis de comparer les sorties en aval et de mesurer l'impact métier réel.

Les résultats ont montré à quel point les applications se comportaient différemment en consommant les mêmes événements Kafka :

- Certains systèmes ont entièrement réconcilié leurs données.
- D'autres ont révélé des problèmes de synchronisation.
- Certains flux se sont montrés plus sensibles au traitement en double.

Cela a renforcé une idée clé :

**Deux applications peuvent consommer les mêmes événements Kafka et présenter des comportements de reprise totalement différents.**

#### Ce que nous avons appris

**Ce qui a bien fonctionné**

- La réplication par Cluster Linking s'est comportée comme prévu.
- La stratégie Active/Passive s'est révélée suffisante pour nos besoins actuels.
- Aucun enregistrement n'a été perdu pendant l'exercice, y compris après le failback.
- La plupart des services se sont rétablis et ont redémarré avec succès.
- Nos outils de validation ont donné une visibilité concrète sur le comportement des applications et les sorties métier.

**Axes d'amélioration**

L'exercice a également mis en lumière plusieurs défis qui n'apparaîtraient pas forcément en exploitation normale :

- La reconstruction des state stores peut être extrêmement gourmande en mémoire.
- Plusieurs services ont rencontré des problèmes de Java Heap Space pendant la reprise.
- Le capacity planning doit inclure les scénarios de reprise, pas seulement les charges quotidiennes.
- Une conception applicative idempotente s'est révélée critique pour limiter l'impact métier pendant les opérations de rejeu et de reprise.

**Ces constats ont confirmé que valider un plan de reprise après sinistre ne concerne pas uniquement la résilience de l'infrastructure. Il s'agit tout autant de comprendre comment les applications se comportent lorsqu'elles traitent des données historiques et rejouées.**

#### Prochaines étapes

Deux points restent à valider.

**Tester la reprise en conditions de pic d'activité**

Cet exercice a été mené à un niveau de trafic modéré, d'environ **500 messages par seconde**. Bien que l'architecture se soit comportée comme prévu, les caractéristiques de reprise peuvent changer sensiblement quand les volumes de trafic augmentent.

Pendant l'exercice, nous avons volontairement arrêté le Cluster Linking avant que la réplication ne soit totalement rattrapée et annulé les transactions en cours. Le scénario a produit le comportement que nous voulions tester, mais une validation supplémentaire est nécessaire dans des conditions plus exigeantes, proches de la production, notamment concernant :

- La reconstruction des state stores
- La consommation mémoire
- La capacité de traitement en aval

**Étendre les tests aux consommateurs en aval**

Notre plateforme joue le rôle de colonne vertébrale événementielle et échange des événements avec de nombreuses autres applications.

In fine, la validation du Disaster Recovery doit dépasser notre plateforme et inclure les consommateurs qui dépendent de ces événements. Tant qu'ils ne participeront pas à des exercices similaires, nos mesures de RTO et de RPO ne reflètent que les capacités de reprise de notre propre plateforme, pas celles de l'ensemble du workflow métier.

Les prochains exercices devront progressivement impliquer ces applications afin d'identifier les lacunes d'intégration et de valider la reprise métier de bout en bout.

#### La vraie leçon

Le plus grand défi d'un plan de reprise après sinistre Kafka n'est pas de récupérer l'infrastructure.

La reprise ne consiste pas à remettre une plateforme en ligne. Elle consiste à s'assurer que les données métier restent correctes après le failover et le rejeu.

C'est l'enseignement le plus important de cet exercice :

**Dans les architectures événementielles, l'idempotence est tout aussi importante que la reprise après sinistre elle-même.**

Un plan de reprise après sinistre ne devrait jamais être considéré comme validé après un seul redémarrage réussi. Les scénarios de reprise doivent être testés à répétition, sous des charges réalistes et parfois plus lourdes, pour faire apparaître des comportements que l'exploitation normale ne révèle jamais.

S'il ne fallait retenir qu'une chose de cette expérience, ce serait celle-ci :

**Concevez comme si chaque événement pouvait être livré deux fois. Car un jour, lors d'un rejeu, d'un failover ou d'un exercice de reprise après sinistre, ce sera probablement le cas.**

Comme le dit Victor Rentea lors de son interview à Devoxx (voir l'interview de Victor à Devoxx) :

« Clairement, la première chose est de concevoir vos consommateurs pour qu'ils soient idempotents et de les rendre résilients. »

Nous avons lancé cet exercice pour valider un plan de reprise après sinistre Kafka. Nous l'avons terminé avec une conclusion plus importante :

**L'infrastructure peut être récupérée en quelques minutes. La justesse métier dépend de années de choix de conception applicative.**

### Un grand merci ! 🫡

Un immense merci à toute l'équipe qui a rendu cet exercice de reprise après sinistre possible !

Une mention spéciale aux principaux contributeurs avec qui j'ai eu le plaisir de travailler : Adam Souquieres (notre expert Confluent), Adrien Calimé, Alexandre Bosch et Quentin Joignaud.

Cet exercice a nécessité une combinaison d'expertise Kafka, de connaissance applicative, d'expérience opérationnelle et de compréhension métier.

## Pourquoi ça compte
Ce retour d'expérience montre qu'un DRP Kafka validé au niveau infrastructure ne garantit pas la correction métier. Les rejeux après failover exposent des défauts d'idempotence et des besoins mémoire que l'exploitation courante ne révèle pas. Pour une veille data et streaming, c'est un cas concret et chiffré qui plaide pour tester régulièrement les scénarios de reprise et concevoir les consommateurs pour un retraitement sûr.
