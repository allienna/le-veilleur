---
title: "If you want failover to work, use it often • Benjamin Cane"
date: 2026-12-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fbencane.com%2Fposts%2F2026-11-25-failover-often%2F%3Futm_source=tldrdev/1/010001a22c62e593-aba5ef8c-cf1f-4efe-870e-add7c067cea2-000000/gtSm3jKju_jyHhnXONLzc3teX8SbN-7KlZg8Dh1d-u0=452"
authors: ["Benjamin Cane"]
keywords: ["failover", "haute disponibilité", "architecture résiliente", "infrastructure", "opérations", "active-active"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-01"]
---

## Résumé
L'auteur applique au failover la logique bien connue des sauvegardes : un mécanisme de bascule n'est fiable que si on le teste régulièrement, sinon il risque de ne pas fonctionner le jour où on en a vraiment besoin. Un environnement de secours « warm standby » qui semble opérationnel (health checks au vert) peut en réalité masquer des connexions obsolètes, des règles de pare-feu modifiées ou des identifiants expirés, invisibles jusqu'au moment du vrai basculement. La solution proposée consiste à intégrer le failover aux opérations courantes, par exemple en l'utilisant à chaque déploiement, plutôt que de le réserver aux urgences ou à des exercices espacés. L'auteur nuance toutefois : s'exercer sur des bascules planifiées ne remplace pas le test des mécanismes de détection et de récupération automatique des pannes réelles.

## Points clés
- Un environnement de secours inactif peut se dégrader silencieusement (connexions persistantes devenues obsolètes, changements de dépendances, règles réseau ou identifiants expirés) sans que les health checks ne le détectent.
- Le mode actif-actif réduit certains risques mais en introduit d'autres : si le trafic augmente avec le temps, l'environnement restant lors d'un basculement peut ne plus être capable d'absorber la charge totale, un problème fréquent chez les équipes qui passent de trois environnements à un seul en cas de panne en cascade.
- Utiliser le failover à chaque déploiement (bascule du trafic, déploiement, validation, re-bascule) permet de transformer un scénario d'urgence rare en une procédure courante, bien comprise et naturellement poussée vers l'automatisation.
- Pratiquer le failover régulièrement oblige à répondre à des questions structurantes : que devient la cohérence des données lors de la bascule (risque de retard de réplication), que se passe-t-il pour le trafic en cours (échec, retries côté client, impact utilisateur), et combien de temps dure réellement le basculement.
- Limite importante : s'exercer sur des bascules planifiées valide la capacité à déplacer le trafic, mais ne valide pas les mécanismes de détection et de récupération automatique face à une panne réelle et inattendue — ces derniers doivent être testés séparément.
- Découvrir les failles du failover pendant une vraie panne est le pire moment possible, car il n'y a alors pas de retour en arrière simple : mieux vaut détecter les problèmes en amont, en situation maîtrisée.

## Analyse approfondie
L'article part d'un parallèle simple : on dit souvent qu'une sauvegarde n'est fiable que si on l'a déjà restaurée avec succès ; il en va de même pour un mécanisme de failover, qui ne peut être considéré comme fonctionnel que s'il est utilisé suffisamment souvent.

L'auteur prend l'exemple d'un environnement de secours de type « warm standby » : l'application tourne, l'infrastructure est provisionnée, les health checks sont au vert. Tout semble prêt à recevoir du trafic — mais ce n'est pas garanti. Au démarrage, l'application établit ses connexions vers ses dépendances (bases de données, caches). Tout fonctionne bien à ce moment-là, mais que se passe-t-il quand cet environnement reste inactif pendant des mois ? Si les connexions persistantes à la base de données n'ont pas de délai d'inactivité ou de durée de vie maximale appropriés, elles peuvent devenir obsolètes sans que l'application ne s'en rende compte.

Pendant cette période d'inactivité, les dépendances peuvent évoluer, les règles de pare-feu être modifiées, les identifiants expirer — tout cela à l'insu des équipes. Les health checks peuvent continuer d'indiquer que tout va bien, à moins qu'ils ne sollicitent exactement les mêmes dépendances, chemins réseau et identifiants que le trafic réel. Résultat : au moment où l'on bascule enfin le trafic de production vers cet environnement, on découvre des problèmes latents, parfois présents depuis longtemps — une très mauvaise surprise à vivre en plein incident.

Une réponse évidente serait de passer en actif-actif : faire traiter du trafic réel par les deux environnements en permanence évite la plupart des scénarios décrits pour les environnements passifs. Mais répartir le trafic sur deux environnements ou plus ne résout pas tout instantanément. En fonctionnement normal, le trafic est distribué et tout semble aller bien. Mais que se passe-t-il quand le trafic augmente avec le temps ? Chaque environnement absorbe peut-être sa part sans problème, mais lors d'un basculement, l'environnement restant doit soudain gérer une charge nettement plus importante. Est-il réellement capable de l'assumer ?

On a pu planifier cette capacité, mais il y a une différence entre avoir un plan et le voir s'exécuter réellement en production. L'auteur observe ce phénomène surtout chez les équipes qui exploitent trois environnements ou plus : un basculement normal les ramène à deux, mais il arrive qu'elles doivent, de façon imprévue, fonctionner avec un seul — et cet environnement restant peut ne pas être capable d'absorber tout le volume.

Ces difficultés deviennent plus faciles à identifier et à résoudre lorsque le failover est intégré aux opérations courantes. Une méthode efficace consiste à l'utiliser systématiquement lors des changements. Les logiciels évoluent constamment, de nouvelles mises en production arrivent sans cesse : pourquoi ne pas en profiter pour exercer sa capacité de bascule ? Si l'architecture le permet, on peut utiliser le mécanisme de failover pour déplacer le trafic hors d'un environnement, déployer et valider les changements, puis ramener le trafic. On vient ainsi d'exercer une bascule planifiée — et on sait très vite si elle a fonctionné.

Plus les mises en production sont fréquentes, plus l'équipe d'exploitation se familiarise avec la procédure. Plus elle l'utilise, plus elle a intérêt à l'automatiser : personne ne souhaite exécuter manuellement, chaque semaine, la même procédure complexe. Avec le temps, le failover devient un non-événement : automatisé, bien compris, une opération avec laquelle les équipes sont à l'aise. C'est très différent d'un processus que l'on n'utilise qu'en cas d'urgence, ou tous les X mois sous forme d'« exercice ».

Utiliser régulièrement son processus de failover ne fait pas que familiariser les équipes avec la procédure : cela oblige aussi à repenser son architecture sous un angle différent. Si l'on bascule fréquemment, il faut se poser certaines questions :

- Que devient la donnée lors du basculement ? Reste-t-elle cohérente, ou un retard de réplication va-t-il poser problème ?
- Qu'advient-il du trafic en cours ? Échouera-t-il, les clients retenteront-ils, ou les utilisateurs seront-ils impactés ?
- Combien de temps prend réellement le basculement ? Ce délai est-il acceptable ?

Lorsque le failover fait partie du mode de fonctionnement standard, on est contraint de résoudre ces problèmes, ou d'accepter consciemment les compromis correspondants. Cela renforce la plate-forme, non seulement à chaque changement, mais aussi lors des véritables urgences.

L'auteur apporte toutefois une réserve importante : utiliser le failover lors de changements planifiés valide la capacité à déplacer le trafic, mais ne valide pas nécessairement ce qui se passe lors d'une panne réelle et inattendue. Si le système repose sur une détection automatique des pannes et une récupération automatisée, ces mécanismes doivent être testés séparément — un basculement de trafic planifié et une panne imprévue ne sont pas la même chose. Et si l'on peut intégrer la détection et la récupération automatiques des pannes à ses tests réguliers, c'est encore mieux.

Même s'il n'est pas possible d'exercer chaque scénario de panne en conditions normales, utiliser régulièrement ses mécanismes de failover offre des occasions de découvrir des problèmes alors qu'on garde le contrôle de la situation. Si quelque chose ne fonctionne pas, on peut souvent remettre le trafic sur l'environnement d'origine et comprendre ce qui s'est mal passé. Découvrir que son failover est défaillant en plein incident réel est le pire moment possible : il n'y a alors pas de retour en arrière simple, pas de « fail back » pour comprendre tranquillement ce qui a échoué.

## Pourquoi ça compte
Ce billet rappelle une leçon essentielle de fiabilité opérationnelle : un dispositif de résilience non exercé régulièrement est une fausse garantie, et intégrer le failover aux déploiements courants est un moyen concret de transformer un risque caché en pratique maîtrisée et automatisée.
