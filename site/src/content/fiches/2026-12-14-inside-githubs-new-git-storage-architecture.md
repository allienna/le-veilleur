---
title: "Inside GitHub’s new Git storage architecture"
date: 2026-12-14
url: "https://programmingdigest.net/links/23921/8e384055-4ef6-4411-8656-1644e3ae163f/email"
keywords: ["Git", "GitHub", "architecture de stockage", "agents IA", "Azure Blob Storage", "passage à l'échelle"]
theme: "Software"
tone: "news"
used_in: ["2026-12-14"]
---

## Résumé
GitHub présente Rubicon, sa nouvelle architecture de stockage Git. Elle est conçue pour que des milliers d'agents puissent pousser en parallèle sur un même dépôt. Elle repose sur une observation simple : seules les mises à jour de références ont besoin d'un accord entre écrivains. Les objets Git sont stockés dans Azure Blob Storage, les références dans un service de journal répliqué appelé Ref-CAS, et la maintenance est confiée à des nœuds de compaction séparés. En test interne, GitHub affirme avoir tenu 5 000 agents concurrents et 7 200 pushes par seconde sur un dépôt, avec une latence de lecture stable. L'architecture est en préversion privée limitée, avec un déploiement plus large prévu début 2027.

## Points clés
- Principe central : les objets Git sont immuables et adressés par leur contenu, donc seules les mises à jour de références exigent un consensus. Cela permet de découpler stockage, service des requêtes et maintenance.
- Les objets (packs, index, accélérateurs de lecture) vivent dans Azure Blob Storage. Les références et le manifeste des packs vivent dans Ref-CAS, un journal répliqué à quorum qui traite des dizaines de milliers d'opérations par seconde.
- Deux prototypes sur Blob Storage ont échoué : un journal indexé par un seul blob plafonnait à quelques centaines d'écritures par seconde, et des références réparties sur plusieurs blobs ralentissaient les lectures.
- Les virtual replicas sont du calcul jetable dont le disque local n'est qu'un cache. La compaction et le garbage collection tournent sur des nœuds dédiés, par shards sous lease, ce qui garde un nombre de packs à peu près constant malgré la hausse des pushes.
- Prochaines étapes : lectures d'objets uniques, partial replicas, materialized views, replicas globaux, scale to zero, API de commit atomique, flux d'événements, et des améliorations de Git lui-même (clones légers, historiques plus rapides).

## Analyse approfondie
# Dans les coulisses de la nouvelle architecture de stockage Git de GitHub

La nouvelle architecture de stockage Git de GitHub est conçue pour que des milliers d'agents puissent pousser simultanément vers un même dépôt. Voici comment elle fonctionne.

La semaine dernière, lors de GitHub Universe, nous avons annoncé notre nouvelle architecture de stockage Git, capable de gérer des milliers d'écritures par seconde avec des lectures qui passent à l'échelle à la demande. Lors de tests internes, nous avons démontré qu'elle pouvait supporter 5 000 agents concurrents travaillant sur un dépôt, envoyant 7 200 pushes par seconde vers ce dépôt, tout en servant le trafic de lecture avec une latence constamment faible. Cette nouvelle architecture est la fondation qui permettra à GitHub de supporter le développement agentique pour des centaines de millions de développeurs, et nous la construisons sous GitHub pendant que la plateforme continue de fonctionner.

Au cours de l'année écoulée, les agents ont changé l'aspect d'un dépôt très actif sur GitHub. Dans le premier article de cette série, nous avons exposé les deux principes de notre architecture de stockage Git de nouvelle génération : minimiser la coordination et découpler le stockage du calcul. Dans le dernier article, nous avons décrit le pont : la migration de 99,99999 % des dépôts vers Azure, la restriction du quorum d'écriture à des références individuelles, et la mise en place de virtual replicas adossées à Azure Blob Storage.

Nous avions aussi laissé une observation en suspens : très peu d'une écriture a besoin d'être ordonné. Les objets Git sont immuables et nommés d'après leur contenu, ce qui signifie que deux écrivains peuvent les stocker en même temps sans avoir à se mettre d'accord. La partie d'un push qui nécessite un accord est la mise à jour de référence, et une mise à jour de référence est minuscule en comparaison. Les virtual replicas étaient la première étape pour construire autour de ce constat, et le moyen par lequel nous intégrons les dépôts à la nouvelle architecture.

Le reste de l'architecture s'appuie sur cette observation. Seules les mises à jour de références nécessitent un accord. Cela permet aux parties de l'infrastructure Git qui étaient auparavant étroitement couplées (stocker les données, servir les requêtes et maintenir les dépôts) de passer à l'échelle indépendamment. Pour les développeurs, Git reste Git : ils font des push, des fetch et des branches de la même manière, avec les mêmes protections en place. Ci-dessous, nous passons en revue les exigences qui sous-tendent la conception, suivons une requête à travers le système, et approfondissons deux de ses composants.

### Les exigences

Nous envisageons l'échelle de la plateforme GitHub selon deux axes :

1. **L'échelle horizontale** correspond au nombre de développeurs et d'agents pouvant travailler sur de nombreux dépôts. Beaucoup des approches actuelles de GitHub sur cet axe ont été éprouvées au fil des ans et sont reprises dans la nouvelle architecture : partitionnement des tenants sur l'infrastructure, isolation et/ou application d'une équité du trafic entre tenants, et routage sensible à la charge, pour n'en citer que quelques-unes.
2. **L'échelle verticale** correspond au nombre de développeurs et d'agents pouvant travailler sur **un seul** dépôt. Comme les agents écrivent davantage de code, nous nous attendons à ce que chaque dépôt devienne plus gros et plus actif ; la plupart de nos exigences viennent donc de l'axe vertical.

Aujourd'hui, les dépôts les plus actifs de GitHub.com reçoivent au plus quelques dizaines d'écritures par seconde, généralement par courtes rafales. À mesure que ce travail se déplace vers des agents qui tournent en parallèle, jour et nuit, nous nous attendons à ce que ces rafales deviennent un débit soutenu d'ici un an. Chaque push entraîne davantage de lectures : les exécutions de CI et les systèmes de déploiement récupèrent le nouveau commit, et d'autres agents le fetchent pour obtenir du contexte. Ce fan-out de lecture produit un fort effet d'amplification sur le trafic global, proportionnel aux écritures.

Nous voyons déjà cette tendance se concrétiser sur les dépôts situés en haut de la courbe. Le graphique ci-dessous montre les requêtes quotidiennes vers un dépôt de GitHub de mars à mai, période pendant laquelle son trafic a été multiplié par environ 4. Sa croissance s'est poursuivie sur une trajectoire exponentielle depuis.

Nous devons planifier pour un monde où le développement piloté par des agents continue d'accélérer à ce rythme. Plutôt que de planifier pour l'incrément suivant, nous nous sommes fixé un objectif d'au moins deux ordres de grandeur d'échelle en plus. Pour un seul dépôt, cela signifiait que la nouvelle architecture devait :

- Accepter des milliers d'écritures par seconde.
- Supporter plusieurs nœuds écrivains. Il y a deux raisons à cela :
  - L'expérience nous a appris que l'indexation des packs entrants et la vérification de la connectivité des objets sont les parties les plus coûteuses en CPU d'une écriture, et que ce coût croît avec la taille de l'écriture ; un nœud unique deviendrait donc rapidement limité par le calcul.
  - Répartir ce travail sur de nombreux nœuds améliore la tolérance aux pannes et raccourcit la récupération en cas de défaillance d'un nœud.
- Minimiser la latence de commit. Un agent attend chaque push avant de passer à son étape suivante.
- Enregistrer les changements dans l'ordre pour chaque référence, avec la capacité de linéariser rapidement entre références. Une virtual replica qui prend du retard doit rattraper son retard en téléchargeant *uniquement* les données dont elle a besoin pour servir la requête entrante.
- Garder les lectures peu coûteuses quand rien n'a changé, ce qui est le cas courant vu le ratio lectures/écritures.
- Laisser chaque composant passer à l'échelle indépendamment.

Par-dessus, le système devait aussi améliorer la fiabilité globale et passer à l'échelle à l'international.

En mai 2026, dans la foulée de la migration initiale vers Azure, nous avons commencé à travailler sur une conception capable de répondre à ces exigences. Nous avons essayé plusieurs approches. Dans toutes, les données de packs vivaient dans Azure Blob Storage, et dans certaines nous avons aussi expérimenté d'y conserver l'état des références. Nous reviendrons plus bas sur certains compromis constatés, mais nous avons retenu une conception qui, selon nous, maximisait le débit tout en préservant les garanties de correction, de durabilité, de disponibilité et de latence qu'exige une plateforme comme GitHub. Nous l'avons appelée « Rubicon », clin d'œil au point de non-retour que l'industrie a franchi avec le développement agentique.

### L'architecture, de haut en bas

Parcourons Rubicon de haut en bas. Beaucoup de choses restent identiques : les requêtes des clients Git, de l'API et de l'interface web arrivent sur Spokes, qui continue d'assurer le routage et la répartition de charge, et sert l'API interne que le reste de GitHub utilise pour lire et écrire les données de dépôt. Spokes conserve aussi son rôle de service de placement et d'équilibrage, en maintenant le partitionnement, l'isolation et l'équité entre tenants nécessaires à l'échelle horizontale. Le plan de données sous Spokes, en revanche, est nouveau.

Spokes route chaque requête vers l'une des quelques virtual replicas affectées à ce dépôt. Les virtual replicas forment une flotte unique de calcul jetable qui sert les lectures, les écritures, ou les deux. Le disque local d'une virtual replica est un cache qui peut être reconstruit à tout moment.

Spokes route le trafic d'un dépôt vers les mêmes virtual replicas quand c'est possible, ce qui garde leurs caches chauds et la latence basse, mais rien dans la correction ne dépend de l'arrivée d'une requête sur une virtual replica en particulier. Quand une virtual replica disparaît, les autres virtual replicas du dépôt continuent de servir, et une remplaçante remplit son cache au fil du trafic.

Quand un dépôt devient actif, nous ajoutons des virtual replicas. Séparément, une flotte de nœuds de compaction travaille en arrière-plan, directement sur Blob Storage et Ref-CAS, pour fusionner les packs de chaque dépôt et supprimer les objets inatteignables. Ce travail ne s'exécute jamais sur une virtual replica, de sorte que leur CPU et leur mémoire peuvent être presque entièrement dédiés au service des requêtes.

L'état durable vit à deux endroits :

1. **Les objets Git**, sous forme de packs et de données auxiliaires d'accélération de lecture, vivent dans Azure Blob Storage.
2. **Les références** et la liste des packs qui composent le dépôt (le pack manifest) vivent dans un service de journal répliqué distinct que nous appelons Ref-CAS (pour « Reference Compare-and-Swap »).

Parcourons l'architecture du point de vue d'une écriture et d'une lecture :

- **Écriture :** une virtual replica indexe le pack entrant et l'envoie dans Blob Storage, puis commite une transaction vers Ref-CAS qui inscrit le pack dans le manifeste et met à jour les références. Plus tard, un nœud de compaction fusionne ce pack avec d'autres pour garder des lectures rapides.
- **Lecture :** une virtual replica vérifie sa version de références auprès de Ref-CAS, tire les packs dont elle a besoin depuis Blob Storage vers son cache, et sert la lecture à partir de là.

L'architecture comporte de nombreuses approches distinctes, de la pile logicielle des virtual replicas à la façon dont le routage du trafic et l'ordonnancement des charges sont réglés pour différents cas d'usage (par exemple, beaucoup de petits dépôts contre un seul gros). Approfondissons deux composants de l'architecture et racontons leur histoire à travers les deux principes de conception.

### Blob Storage et Ref-CAS : séparer les objets des références

Les services de stockage d'objets comme Azure Blob Storage sont remarquablement bons dans leur domaine, et conviennent naturellement à de nombreuses applications riches en données comme le stockage de code source. Ils sont durables et répliqués, peuvent contenir autant que nécessaire, ont un coût par octet relativement faible, et offrent un débit agrégé exceptionnellement élevé tant que le trafic est réparti sur de nombreuses clés. Par conséquent, presque tout ce qui est durable dans la nouvelle architecture de stockage Git vit dans Azure Blob Storage, notamment :

- Les packs et index écrits par les pushes, la compaction et le garbage collection.
- Divers accélérateurs de lecture (comme les multi-pack indexes, les reachability bitmaps et quelques formats personnalisés) que notre processus de maintenance construit à partir de ces packs.
- Les enregistrements qui permettent à la compaction et au garbage collection de reprendre ou d'auditer leur travail, ainsi que les leases que les nœuds de compaction utilisent pour réclamer du travail.
- Les réponses en cache pour les fetchs fréquemment répétés.
- Les checkpoints de l'état des références du dépôt, mais pas l'état faisant autorité utilisé pour servir les requêtes.

La plupart de ces données sont écrites une fois sous une clé distincte et ne changent jamais ensuite, ce qui les rend très adaptées à Blob Storage.

Les références sont l'inverse. Les références d'un dépôt très actif constituent un état relativement petit que de nombreuses écritures se disputent pour mettre à jour en même temps. Ce schéma d'accès est plus difficile à servir depuis Blob Storage, et nos premiers prototypes nous ont montré pourquoi. Le stockage d'objets est un choix intuitif pour ce type de charge, et qui fonctionne bien jusqu'à un certain niveau d'échelle : les écritures conditionnelles offrent un compare-and-swap gratuitement, et les données sont déjà durables et répliquées. Cependant, nous avons rencontré une série de choix difficiles, illustrés ci-dessous par deux approches que nous avons essayées.

Notre **première approche** était un write-ahead log pour toutes les références d'un dépôt, indexé par un seul blob. Chaque mise à jour est une écriture conditionnelle sur ce blob. C'est correct, et les lectures sont peu coûteuses : une virtual replica demande si le blob a changé, et si ce n'est pas le cas, elle a terminé. C'est sur les écritures que ça pèche. Une seule écriture conditionnelle sur un blob peut être en vol à la fois ; même en regroupant dans l'écriture suivante tous les pushes arrivés pendant une écriture, le plafond d'écriture du dépôt est d'une écriture par aller-retour vers un seul blob. En pratique, cela nous a donné un débit d'écriture de l'ordre de quelques centaines par seconde.

Notre **deuxième approche** répartissait les références sur plusieurs blobs de segments, chaque référence étant hachée vers l'un d'eux. Les écritures vers des références de segments différents ne s'attendent plus les unes les autres, ce qui relève le plafond. Mais une lecture doit maintenant vérifier chaque segment pour savoir si quelque chose a changé, et elle n'est aussi rapide que le segment le plus lent. Nous avions échangé de la latence d'écriture contre de la latence de lecture, alors que les lectures dépassent les écritures de plusieurs ordres de grandeur. On peut le visualiser en montrant côte à côte plusieurs écritures et une lecture :

Aucune des deux options ne satisfaisait toutes les exigences ; nous avons donc construit autre chose : un service de journal répliqué dédié aux références, le service Ref-CAS. C'est le (petit) groupe de consensus dont nous disions, à la fin de l'article précédent, qu'il restait quelque part dans la pile. Voici comment il fonctionne.

Chaque mise à jour de référence dans Ref-CAS est un compare-and-swap commité par un quorum. Une transaction ne verrouille que les références qu'elle touche, vérifie que chacune a toujours la valeur attendue par l'écrivain, et devient visible une fois qu'une majorité des replicas du journal l'ont enregistrée. Les agents poussent surtout vers leurs propres branches, donc la plupart des mises à jour n'entrent pas en contention et se répliquent en parallèle. Quand deux pushes mettent à jour la même référence, un seul s'ajoutera au journal.

Chaque commit vers Ref-CAS reçoit un log sequence number (LSN), et la version du dépôt est le LSN de son dernier commit. Les lectures commencent par une vérification de version. Une virtual replica envoie la version de l'état des références qu'elle détient déjà. Si cette version est toujours la version courante, la réponse ne contient aucune référence, et un dépôt inchangé coûte une seule comparaison. Si la virtual replica est en retard, elle reçoit les références courantes et la version, accompagnées de pointeurs vers les données de packs et de tout ce qu'il faut savoir d'autre, comme le moment du dernier cycle de garbage collection.

Contrairement au groupe de consensus de notre architecture historique, Ref-CAS ne détient ni ne valide jamais de données d'objets. Il ne stocke que des pointeurs vers elles. Une virtual replica envoie le pack d'un push vers Blob Storage avant de commiter la transaction de références. Une référence ne pointe donc jamais que vers des objets déjà durables.

Ces approches nous permettent de traiter l'état des références seul à raison de dizaines de milliers d'opérations par seconde, et fournissent une base pour des annotations supplémentaires sur le journal de réplication qui aident les lectures à décider quoi télécharger pour une requête donnée.

### La compaction : garder les lectures rapides

Mais supporter des milliers d'écritures par seconde sur un seul dépôt crée un problème de second ordre : maintenir la performance des lectures et des écritures. Pour cela, il nous fallait une approche différente de la compaction.

Chaque push ajoute un pack à Blob Storage. Git peut servir un dépôt à partir de nombreux packs, mais chaque pack supplémentaire rend les recherches un peu plus coûteuses ; le nombre de packs ne peut donc pas croître sans limite. Dans notre architecture historique, la compaction s'exécute sur les mêmes replicas que celles qui servent le trafic, et elle doit s'exécuter sur chaque replica. Dans la nouvelle architecture, elle s'exécute entièrement en arrière-plan sur des nœuds séparés, directement sur le stockage durable, en utilisant le service Ref-CAS pour notifier les virtual replicas de l'évolution de l'état.

Les nœuds de compaction réclament chacun la propriété d'un sous-ensemble des données du dépôt via une lease, ce qui nous permet de faire passer la compaction à l'échelle horizontalement. Voici comment un nœud de compaction traite un seul shard des packs d'un dépôt :

Le nœud prend d'abord une lease sur le shard dans Blob Storage, de sorte qu'un seul nœud compacte un shard à la fois. Pendant ce temps, les virtual replicas continuent d'envoyer des packs et de les inscrire dans le pack manifest. Le nœud lit le manifeste pour trouver les nouveaux packs et les rassemble dans un segment ouvert, qui est en quelque sorte une zone d'attente pour les données sur le point d'être compactées. Quand le segment atteint une limite définie en nombre de packs, en taille ou en âge, le nœud le scelle pour qu'il n'accepte plus de nouveaux packs, puis combine ses packs en packs moins nombreux et plus gros. Pendant la compaction, le segment suivant du shard peut commencer à capturer ses packs d'entrée. Avant que quoi que ce soit soit publié, le nœud vérifie que les nouveaux packs contiennent exactement les mêmes objets que les entrées. Il envoie ensuite les nouveaux packs et les ajoute au manifeste. Une seconde transaction retire les entrées du manifeste, et un nettoyage les supprime plus tard.

Pour passer à l'échelle, ce processus s'exécute indépendamment pour de nombreux shards à la fois. Le hash de chaque pack correspond à un shard, donc ajouter des shards et des nœuds ajoute du débit de compaction. Un pack compacté encore sous la limite de taille retourne dans un shard selon son propre hash et fusionne à nouveau, de sorte que les packs grossissent par paliers jusqu'à atteindre la limite. Le résultat net est un nombre de packs effectivement constant alors que les pushes augmentent :

La compaction fusionne les packs, mais conserve chaque objet. Le garbage collection est l'étape qui supprime les objets que plus rien ne référence, comme ceux laissés par les branches supprimées et les force-pushes. Dans notre nouvelle architecture, le garbage collection fonctionne de façon très similaire à la compaction, en utilisant des workers dédiés pour la partie gourmande en calcul. Il présente aussi quelques comportements particuliers pour supprimer les données en toute sécurité, qui méritent leur propre discussion.

Grâce à ces approches, nous avons pu démontrer de façon constante une courbe de latence plate alors que les écritures augmentent, et nous prévoyons d'autres optimisations pour rendre les processus de compaction et de garbage collection eux-mêmes plus performants.

### La suite

Les deux principes de départ permettent à chaque partie de cette architecture de passer à l'échelle seule. Nous faisons passer les lectures et les écritures à l'échelle en ajoutant des virtual replicas. Ref-CAS ordonne chaque référence indépendamment plutôt que le dépôt entier. Nous faisons passer la maintenance à l'échelle en ajoutant des nœuds de compaction. Notre objectif est que chaque dépôt, du projet personnel d'un développeur au monorepo le plus actif, tourne sur la même architecture sans traitement spécial pour les plus sollicités. Les dépôts ne restent pas petits. Un projet personnel peut recevoir une flotte d'agents du jour au lendemain, et il ne devrait nécessiter ni migration ni traitement spécial de notre part pour suivre. Une seule architecture signifie aussi que chaque amélioration que nous apportons atteint tous les dépôts en même temps.

Cette fondation nous permet d'aller beaucoup plus loin. Nous nous concentrons ensuite sur trois domaines : faire passer l'architecture à l'échelle au-delà de ce que nous prévoyons aujourd'hui d'avoir besoin, rendre les agents plus efficaces dans le travail qu'ils font sur GitHub, et faire évoluer Git lui-même pour le développement agentique.

**Pousser l'architecture plus loin.** Nous prévoyons d'aller plus loin avec cette architecture. Chacune de ces améliorations permet à un dépôt de gérer davantage d'activité tout en réduisant le travail derrière chaque requête :

- **Ne lire que le nécessaire.** Récupérer un seul objet depuis Blob Storage plutôt que le pack entier qui le contient.
- **Organiser les packs par type.** Regrouper commits, trees et blobs dans leurs propres packs. Beaucoup de requêtes toucheront alors moins de données.
- **Partial replicas.** Servir des requêtes sans avoir chaque pack sur le disque local.
- **Materialized views.** Conserver les données du dépôt sous des formes prêtes à l'emploi, comme des archives préparées, une copie shallow quasi en direct de la branche par défaut, et le contexte de session d'agent stocké avec chaque commit.
- **Replicas globaux.** Placer des replicas dans n'importe quelle région, près des charges de travail qui les utilisent. Les lectures restent à une obsolescence bornée par rapport à la dernière écriture.
- **Scale to zero.** Faire croître et décroître la flotte avec les dépôts réellement actifs.

**Rendre les agents plus efficaces.** Faire passer l'infrastructure à l'échelle n'est qu'un côté du support des agents. L'autre côté consiste à rendre chaque opération d'agent moins coûteuse : moins d'octets à récupérer, moins d'allers-retours, et moins d'attente des changements. Chacun de ces éléments à suivre rapidement s'appuie sur le travail de stockage décrit dans cet article :

- **Travailler sans clone.** Beaucoup de tâches d'agents n'ont jamais besoin d'un arbre de travail complet. Elles ont besoin de quelques fichiers et d'assez de contexte pour faire un changement. Elles peuvent lire les deux directement depuis le serveur.
- **API de commit atomique.** Intégrer un changement multi-fichiers en une seule opération. Le changement entier est commité, ou il est proprement rejeté en cas de conflit.
- **Flux d'événements.** Les agents et les systèmes qui les entourent fonctionnent mieux avec des informations en temps réel. Un flux d'événements générique leur permet de s'abonner aux changements et de réagir au fur et à mesure.

**Faire évoluer Git.** Il y a aussi du travail à faire dans Git lui-même. GitHub contribue de longue date au projet Git, et nous ne nous arrêtons pas là. Quelques exemples du travail que nous sommes enthousiastes de poursuivre :

- **Clones légers.** Le partial clone, le shallow clone et le sparse checkout permettent chacun à un agent de récupérer moins. Chacun a des lacunes. Ils ne fonctionnent pas toujours bien ensemble non plus. Nous voulons améliorer chaque pièce et les faire s'assembler.
- **Supprimer les coûts d'échelle cachés.** Git a encore des chemins de code qui ralentissent beaucoup plus vite que le dépôt ne grossit. Des versions récentes en ont corrigé plusieurs, mais nous nous attendons à en trouver d'autres.
- **Parcours d'historique plus rapides.** Des métadonnées comme le commit-graph peuvent répondre aux questions de merge-base et d'atteignabilité sans parcourir chaque commit. Cela compte surtout quand un appel d'API d'agent se transforme en travail Git côté serveur.
- **Éviter les pièges courants.** Les agents font les mêmes erreurs que les développeurs. Git peut en détecter davantage et avertir avant qu'elles ne causent des dégâts.

Les agents ont changé la façon dont le logiciel se construit. GitHub et Git changent avec eux. Nous sommes enthousiastes à l'idée de faire franchir la ligne de départ à cette nouvelle architecture. Elle est disponible en préversion privée limitée dès maintenant, avec un déploiement plus large au début de l'année prochaine. Nous avons hâte de voir ce que les équipes construiront quand le nombre d'agents travaillant sur un dépôt ne sera limité que par leurs idées. Nous continuerons de faire évoluer Git et GitHub aux côtés de nos clients et de la communauté Git.

## Pourquoi ça compte
Cet article montre comment la plateforme de dépôts la plus utilisée au monde se réarchitecture pour une charge dominée par des agents. Il en tire un enseignement général : séparer les données immuables, stockées en object storage, de l'état mutable petit et contendu, tenu dans un journal à consensus, permet de passer à l'échelle sans changer l'expérience Git. Ces choix devraient influencer les outils, les CI et les pratiques de développement agentique des prochaines années.
