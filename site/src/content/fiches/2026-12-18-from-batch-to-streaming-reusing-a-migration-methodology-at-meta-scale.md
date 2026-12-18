---
title: "From Batch to Streaming: Reusing a Migration Methodology at Meta Scale"
date: 2026-12-18
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fengineering.fb.com%2F2026%2F12%2F14%2Fdata-infrastructure%2Ffrom-batch-to-streaming-reusing-a-migration-methodology-at-meta-scale%2F%3Futm_source=tldrdata/1/010001a283b53054-f7e7146a-2cc7-478b-8cb7-424b30218ed2-000000/7iCiLKI_e5jeCRF6A-Z-gJjUo9IzZ9ahw7uLdb0EH60=452"
authors: ["Équipe d'ingénierie de Meta"]
keywords: ["migration de pipelines", "stream processing", "RocksDB", "ads ranking", "rollback", "Meta"]
theme: "Data"
tone: "research"
used_in: ["2026-12-18"]
---

## Résumé
Meta explique comment la méthodologie de migration utilisée pour son système d'ingestion de données (batch) a été réutilisée pour migrer les pipelines temps réel du ads ranking. Ces pipelines tournent sur XStream et passent d'un état stocké dans ZippyDB, une base distante, à un état stocké localement avec RocksDB et sauvegardé périodiquement dans le cloud. Le cycle de vie (shadow, reverse shadow, cleanup), l'automatisation et la planification par lots ont été conservés. Le cutover, la vérification de correction sans correspondance exacte et le rollback ont dû être conçus de zéro pour le streaming. Meta en tire l'idée d'un framework de migration commun.

## Points clés
- Le changement d'architecture : l'état des pipelines stateful quitte ZippyDB (requêtes réseau, capacité réservée par shard) pour le disque local via RocksDB, avec sauvegarde cloud. Cela exploite la forte localité des accès et réduit le stockage nécessaire.
- Ce qui est réutilisé : le cycle de vie en trois phases, un CLI et un dashboard partagés, et la planification des capacités par lots (selon le type de pipeline et l'historique requis, d'environ une semaine à un mois).
- Cutover propre : il se fait sur un instant défini par le temps des événements, pas par l'horloge. L'ancien pipeline écrit les fenêtres qui finissent au plus tard au cutover, le nouveau celles qui finissent à partir de ce moment. Le retard de traitement ne déplace donc pas la frontière.
- Correction sans égalité parfaite : au plus 2 % d'utilisateurs divergents par contrôle horaire, plus un contrôle de couverture et de volume d'écriture. « Pas assez de données » est un verdict à part entière, pour éviter qu'un pipeline cassé passe.
- Rollback sécurisé : l'ancien pipeline sauvegarde son état dans une base de secours avant le cutover. Un backfill rejoue ensuite les événements pour réécrire les valeurs correctes.
- Vers un framework commun : seuls trois éléments seraient propres à chaque système, à savoir les critères de promotion, la façon d'avancer d'une étape et la façon de revenir en arrière.

## Analyse approfondie
*Note : cette section suit de près la structure et le contenu de l'article, mais c'est un rendu détaillé en français, pas une traduction mot à mot.*

**Introduction.** Meta présente comment la méthodologie appliquée récemment à la migration de son système d'ingestion de données a servi à migrer les pipelines de données du ads ranking. L'article décrit ce qui a été réutilisé, ce qu'il a fallu construire et où la prochaine migration pourrait être simplifiée.

L'article précédent décrivait une migration sans perturber les équipes utilisatrices. La méthode reposait sur quelques idées : donner à chaque job un cycle de vie de migration clair, définir des critères de succès objectifs, tester les nouveaux jobs côte à côte avec les anciens, automatiser et planifier par lots. Quelques mois plus tard, Meta a pu tester cette méthode sur un système très différent : les pipelines temps réel du ads ranking. Ce système décide quelles publicités montrer à chaque personne. Des modèles de machine learning notent les publicités candidates à partir de signaux d'activité récente (par exemple, les pubs avec lesquelles quelqu'un a interagi dans la dernière heure ou semaine). Ces signaux doivent rester frais et sont donc calculés en continu par des pipelines de streaming.

### Pourquoi migrer les pipelines de données du ads ranking
Les pipelines temps réel tournent sur XStream, la plateforme de stream processing de Meta (le papier « Turbine: Facebook's Service Management Platform for Stream Processing » donne le contexte). Beaucoup sont stateful : pour calculer « combien de fois cette personne a interagi avec ce type de pub la semaine passée », le pipeline doit se souvenir de ce qu'il a vu. Cet état vivait dans ZippyDB, la base clé-valeur distribuée de Meta, et chaque lecture ou mise à jour passait par le réseau.

Les workloads de streaming ont une forte localité : chaque pipeline lit et met à jour sans cesse les mêmes clés. Une base distante généraliste traite ce cas comme n'importe quel autre, avec une requête réseau par opération et une capacité réservée par shard pour le pic de charge, maintenue même si elle n'est pas pleinement utilisée. À l'échelle de Meta, surtout pour les gros pipelines, cela représentait une part importante de surcoût et rendait chaque nouveau signal temps réel plus gourmand en ressources.

L'équipe XStream a construit une alternative. Chaque pipeline conserve désormais son état sur le disque local de sa machine avec le moteur open source RocksDB, et le sauvegarde périodiquement dans le stockage cloud. En cas de panne de machine, le pipeline restaure depuis la dernière sauvegarde. Cela tire pleinement parti de la localité des accès et réduit le stockage nécessaire. Le nouveau système était prêt ; le plus difficile était d'y déplacer des centaines de pipelines en production sans interruption.

### Même méthodologie, problème différent
Les deux migrations ont des points communs : la sortie ne doit pas changer, seule la mécanique sous-jacente change ; le risque principal n'est pas un crash mais des données subtilement fausses, d'où des contrôles au niveau des données ; et le nombre de jobs interdit toute vérification manuelle.

Cinq grandes différences existent :
1. **Pas de ligne d'arrivée :** un job batch produit une table quotidienne ou horaire juste ou fausse. Un pipeline de streaming ne s'arrête jamais, donc aucun moment naturel pour comparer.
2. **Deux pipelines s'accordent rarement exactement :** deux pipelines traitant le même flux ont quelques secondes d'écart, et leurs derniers résultats peuvent différer légèrement même si les deux sont corrects.
3. **Les nouveaux pipelines doivent chauffer :** un pipeline qui compte l'activité de la semaine écoulée n'est utile qu'après une semaine de données.
4. **Les contrôles de santé sont complexes :** le statut d'un pipeline dit s'il tourne, pas si sa sortie est complète et correcte. Tout jugement vient donc des données réellement produites.
5. **Plusieurs types de pipelines :** ils diffèrent par leurs destinations (certains alimentent plusieurs cibles à la fois, et la copie doit toutes les reproduire), leur gestion du temps et l'endroit où leur sortie apparaît en aval. Aucune règle unique ne convenait, et chaque étape, de l'arrêt de la sortie de l'original à la décision de concordance, devait s'adapter au type.

Meta a donc gardé le processus global et reconstruit les parties dépendant du temps et du type de pipeline.

### Ce qui a été réutilisé
**Un cycle de vie de migration clair.** Chaque job passe par trois phases : shadow, reverse shadow et cleanup. Il ne passe à la suivante que lorsque sa sortie correspond à l'ancien système, sans ralentissement ni consommation de ressources supplémentaire, pendant plusieurs jours consécutifs. Les trois phases sont conservées ; leur fonctionnement change.

*Phase 1 : Shadow.* Reste identique : une copie de chaque pipeline tourne sur le nouveau système et lit les mêmes données live que l'original, qui continue de servir tout le monde. On compare les deux, et la copie n'avance qu'après plusieurs jours de contrôles propres. Change : les contrôles eux-mêmes. La copie doit d'abord chauffer, et deux pipelines live ayant toujours quelques secondes d'écart, leurs résultats ne coïncident presque jamais exactement. La section « Vérifier la correction sans correspondance exacte » détaille le jugement.

*Phase 2 : Reverse shadow.* Reste identique : les deux pipelines échangent leurs rôles au cutover. La copie prend le relais, l'original continue en parallèle, ce qui permet de continuer à comparer et de revenir en arrière sans rien reconstruire. Change : précédemment, l'ancien job écrivait simplement dans la table shadow. Ici, les deux pipelines écrivent en continu, d'où la conception d'un nouveau mécanisme de passage (« Un cutover propre »). Le retour arrière change aussi (« Rollback sécurisé »).

*Phase 3 : Cleanup.* Reste identique : quand les deux pipelines concordent assez longtemps, l'original est retiré. C'est la seule étape irréversible. Le pipeline original tourne jusqu'au bout, donc annuler une migration ne demande aucune reconstruction avant cette dernière étape, qui n'intervient qu'après une semaine de trafic réel sans problème sur le nouveau pipeline.

**Automatisation et vue partagée.** Les tableurs ne suivent pas des milliers d'éléments mobiles. Meta a réutilisé deux outils : un outil en ligne de commande qui effectue chaque changement d'étape après avoir vérifié qu'il est sûr, puis l'enregistre ; et un dashboard montrant étape et santé de chaque pipeline, pour que ingénieurs et direction voient la même chose. Les ingénieurs approuvent toujours chaque promotion, et un rollback se lance en une seule commande.

**Planification des capacités par lots.** Faire tourner une copie de chaque pipeline implique de maintenir deux versions un temps. La copie a besoin de ses propres ressources de calcul et de stockage, et pendant sa montée en température l'original copie aussi chaque changement d'état dans un stockage de secours séparé, pour toujours avoir un point de retour. Après le cutover, l'original est prévu pour tourner en arrière-plan au moins une semaine, en conservant son état complet dans l'ancienne base.

Cette fenêtre de sécurité est un vrai compromis : tant que l'original reste chaud, le rollback ne demande aucune reconstruction, mais chaque jour supplémentaire coûte la maintenance de deux systèmes. Les pipelines ont donc été regroupés par type et par historique nécessaire (d'environ une semaine à un mois), car ce chiffre détermine la durée de montée en température : une nouvelle copie démarre vide et doit construire une fenêtre complète avant que sa sortie puisse concorder. On a commencé par les groupes dus en premier et, dans chacun, par les plus petits pipelines, pour valider rapidement le processus. La capacité des groupes suivants a ensuite été dimensionnée d'après la consommation réelle des copies, avec de la marge, car les pipelines suivants ne ressemblaient pas toujours aux premiers.

### Ce qui a été construit de zéro
**Un cutover propre.** Avec des données batch, le passage serait simple : l'ancien système écrit les données d'aujourd'hui, le nouveau celles de demain. Un pipeline de streaming, lui, écrit en continu dans un store lu en temps réel par les modèles de ranking. Et deux pipelines live ne sont jamais parfaitement synchrones : l'un peut avoir quelques secondes, voire minutes, de retard. Il fallait un passage où chaque résultat soit écrit par l'un ou l'autre pipeline, quel que soit leur retard.

Meta choisit un instant de cutover, qui se réfère au moment où les événements se sont produits et non à l'horloge. Chaque pipeline produit des résultats par fenêtres de temps et vérifie chaque résultat contre cet instant : l'original abandonne tout résultat d'une fenêtre se terminant après le cutover, le nouveau abandonne tout résultat d'une fenêtre se terminant avant.

L'analogie : deux facteurs se partagent une tournée selon le cachet de la poste. L'un distribue toutes les lettres cachetées avant lundi, l'autre celles de lundi et après. Chaque lettre portant un seul cachet, un seul facteur en est responsable, quelle que soit sa vitesse. Le même principe s'applique :
- **Chaque résultat a un propriétaire.** Il est étiqueté avec l'heure de ses événements, donc tombe d'un côté ou de l'autre du cutover. L'outil ne coupe pas les écritures de l'original avant que l'instant de cutover soit passé, donc l'original termine toujours son côté.
- **Les deux côtés se chevauchent seulement au cutover.** L'original écrit les résultats étiquetés au plus tard au cutover, le nouveau ceux étiquetés au plus tôt à cet instant : un résultat étiqueté exactement au cutover est écrit par les deux, volontairement, comme marge de sécurité ; les deux le calculent depuis les mêmes événements.
- **Le retard de traitement ne déplace pas la frontière.** Un pipeline en retard écrit plus tard, mais la frontière étant définie par le moment des événements et non par l'horloge, la division reste fixe.
- **Les résultats à la frontière se corrigent d'eux-mêmes.** Autour du cutover, les deux pipelines peuvent écrire les données du même utilisateur, et le store garde l'écriture arrivée en dernier, pas la plus récente. Si l'original est en retard, son dernier résultat d'avant le cutover peut arriver après le premier résultat du nouveau et le remplacer. Cette valeur est périmée, pas fausse : correcte à son instant, elle ignore seulement les événements de l'utilisateur dans l'intervalle entre les deux pipelines. Les contrôles de lag et de qualité qui conditionnent le cutover maintiennent les deux pipelines proches, donc cet écart reste petit. Comme chaque mise à jour recalcule toute la fenêtre de temps de l'utilisateur depuis les événements bruts, sa prochaine mise à jour, écrite uniquement par le nouveau pipeline, rétablit la valeur complète : aucune donnée n'est perdue.

Après le cutover, l'original continue en arrière-plan en dry run : il traite chaque événement, tient son état à jour et journalise ce qu'il aurait écrit, mais n'écrit plus dans le store lu par les modèles. Ainsi, en cas de problème, le retour arrière ne demande aucune reconstruction, et on peut continuer à comparer le nouveau pipeline au journal de l'original. Chaque écriture enregistrant quel pipeline l'a faite, on peut vérifier a posteriori l'absence de trous ou de chevauchements.

**Vérifier la correction sans correspondance exacte.** Dans la migration précédente, le succès voulait dire 100 % de concordance. C'est impossible ici, car deux pipelines live sont rarement parfaitement synchrones : une comparaison naïve montre des différences partout et noie les vrais bugs.

Meta a donc changé ce qui est comparé : les valeurs ne sont jugées que là où les deux pipelines ont écrit le même utilisateur presque au même instant. Mesuré sur leurs pipelines, au même instant les sorties ancienne et nouvelle concordent presque toujours ; les différences croissent seulement avec l'écart de temps. Au plus 2 % des utilisateurs comparés peuvent différer lors d'un contrôle horaire, avec un nombre minimal de comparaisons pour que l'heure compte.

Le seuil de 2 % vient de mesures : sur 30 jours, 98,5 % des contrôles horaires de pipelines sains sont restés sous 2 %, et 99,7 % des utilisateurs avaient des valeurs identiques. Ce petit reste est ce que produit un pipeline correct quand les deux écrivent à un instant d'écart. Un pipeline sain peut brièvement dépasser 2 % quand quelques utilisateurs tombent sur ce cas limite de timing, puis revient en quelques contrôles ; un pipeline qui reste au-dessus signale un vrai problème.

Tout le reste est vérifié en couverture plutôt qu'en valeur : chaque utilisateur écrit par l'original doit aussi apparaître dans le nouveau pipeline. Le vérificateur compare une tranche de temps à la fois, et une petite tolérance couvre les enregistrements dont le partenaire tombe juste hors de la tranche.

Chaque semaine, des milliers d'utilisateurs d'un pipeline typique reçoivent une comparaison de valeur exacte, et sur les pipelines sains 99,8 % à 100 % concordent. Chaque autre utilisateur écrit par l'original est vérifié en présence, et plus de 99,7 % apparaissent aussi dans le nouveau pipeline.

Des signaux plus simples sont surveillés en parallèle : le nouveau pipeline suit-il le rythme, et écrit-il à peu près autant que l'original ? Le contrôle du volume d'écriture détecte une copie qui perd silencieusement une partie de sa sortie, un défaut que la comparaison de valeurs seule pourrait manquer.

Tous ces contrôles se battent contre l'horloge. Quand un pipeline a même quelques minutes de retard, les bords de chaque fenêtre de comparaison coupent les enregistrements en deux et un pipeline sain semble perdre des données. Élargir la fenêtre n'est pas possible : le log rapide ne garde le détail complet qu'environ 90 minutes, et la copie complète arrive deux jours plus tard, donc chaque verdict est un compromis entre fraîcheur et complétude.

Même le temps n'est pas homogène : une famille de pipelines horodate avec l'horloge murale, une autre avec un temps logique, donc la même règle ne peut juger les deux. Les pipelines les plus épars produisent si peu en une heure qu'il n'y a rien à juger. Un vérificateur qui appellerait cela un succès laisserait passer un pipeline cassé, d'où la nécessité de faire de « pas assez de données » un verdict à part.

La leçon principale : « pas de verdict » doit être un résultat à part entière. Si un contrôle compare par accident deux jeux de données vides, tout concorde et un pipeline cassé passe. Chaque contrôle exige désormais un minimum de données avant de pouvoir répondre oui. Quand une heure est trop mince, on regarde plus profond : un contrôle plus lent lit une journée entière du log complet et, pour les pipelines les plus épars, additionne les jours précédents en jugeant chaque jour séparément, pour qu'un historique propre ne masque jamais une mauvaise journée.

Comme chaque verdict s'appuie sur des preuves par pipeline, on a pu distinguer un problème de migration d'un problème déjà présent dans l'original, et router chacun vers le bon responsable.

**Rollback sécurisé.** Un cutover n'est sûr que si on peut l'annuler, ce qui est plus difficile en streaming qu'il n'y paraît : quand un problème apparaît, l'original a cessé d'écrire et le flux live a continué sans lui.

Le chemin du retour est donc préparé à l'avance. Pendant la montée en température de la copie, l'original sauvegarde aussi sa mémoire dans une base de secours distincte, tirée d'un pool partagé appartenant à l'outil de migration. L'outil n'autorise pas la copie à écrire des résultats tant que cette sauvegarde n'a pas été remplie sur au moins une fenêtre d'historique complète (une semaine pour un pipeline qui compte la semaine passée). L'original dispose ainsi toujours d'un point de départ complet.

Quand la copie commence à écrire, la sauvegarde se met en pause et l'outil note le moment exact. En cas de problème, le rollback est une seule commande, applicable à un pipeline ou à un lot entier :
- La copie cesse d'écrire et l'original reprend immédiatement. Son état n'a jamais cessé d'être mis à jour, donc ses résultats sont corrects dès la première écriture.
- L'outil répare ce que la copie a écrit. Un job de backfill temporaire part de la sauvegarde, rejoue chaque événement depuis le début des écritures de la copie et réécrit ces résultats avec les valeurs de l'original. Tant que le résultat d'un utilisateur n'a pas été réécrit, par cette réparation ou par la prochaine mise à jour de l'original, les lecteurs peuvent encore voir la valeur écrite par la copie. Le backfill doit retraiter tous les événements entre le début des écritures de la copie et le rollback : plus la copie a écrit longtemps, plus la réparation est longue.
- Ce n'est qu'après la réparation que la sauvegarde reprend. La migration retourne à la première étape et doit regagner sa promotion.

### Vers un outillage de migration réutilisable
Côte à côte, les outils de migration pour l'ingestion et pour le stream processing font en grande partie les mêmes choses. Tous deux regroupent le travail en lots, font passer chaque job par un ensemble fixe d'étapes et ne le promeuvent que si ses contrôles passent. Tous deux peuvent annuler n'importe quelle étape avant la dernière et enregistrent chaque action pour une progression visible de tous. Ils partagent aussi des soupapes de sécurité : un dry run montrant ce qui se passerait sans rien changer, et un moyen de mettre un job de côté pendant une investigation.

Quelques points diffèrent. Chaque système décide à sa façon si la nouvelle version est correcte : l'outil d'ingestion attend une concordance exacte sur la table de chaque jour, l'outil de streaming compare à la variation normale. Chacun a aussi sa manière de passer de l'ancien au nouveau. Et l'outil de streaming applique les changements différemment : au lieu d'agir immédiatement, il enregistre l'étape où un job doit être, et un processus d'arrière-plan effectue le changement et confirme son succès, ce qui permet de réessayer sans risque si quelque chose échoue en cours de route.

Cela suggère un framework de migration partagé, qui gérerait tout ce que les deux outils ont en commun : lots, étapes, porte retenant un job tant que ses critères ne passent pas, rollback en une commande, suivi de progression avec dashboard et soupapes de sécurité, le tout selon l'approche « enregistrer puis confirmer ». Une équipe démarrant une nouvelle migration n'écrirait que trois éléments propres à son système :
- Les critères de promotion (ce qu'un job doit passer avant l'étape suivante).
- Comment faire avancer un job à l'étape suivante (cutover compris).
- Comment le ramener à une étape antérieure en cas de problème.

L'outil d'ingestion contient déjà le début de cette conception, un exécuteur d'étapes commun qui pose à chaque système deux questions : « ce job est-il prêt ? » et « comment le déplacer ? ». S'appuyer dessus donnerait à la prochaine équipe un processus de migration éprouvé dès le premier jour.

### Remerciements
La migration est un effort conjoint des équipes feature engineering, stream processing, stockage et capacité de Meta. L'article remercie ces équipes, la direction et une vingtaine de contributeurs nommés.

## Pourquoi ça compte
Ce retour d'expérience montre comment migrer en production des systèmes de streaming stateful sans interruption : cutover défini par le temps des événements, critères de correction statistiques et rollback préparé à l'avance. Il intéresse tous ceux qui gèrent des migrations de pipelines de données à grande échelle, et l'idée d'un framework de migration réutilisable est transposable bien au-delà de Meta.
