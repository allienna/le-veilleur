---
title: "If you want failover to work, use it often • Benjamin Cane"
date: 2026-12-07
url: "https://programmingdigest.net/links/23869/8e384055-4ef6-4411-8656-1644e3ae163f/email"
authors: ["Benjamin Cane"]
keywords: ["failover", "haute disponibilité", "résilience", "infrastructure", "SRE", "déploiement continu"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-07"]
---

## Résumé
L'auteur applique au failover (bascule de trafic) le vieil adage des sauvegardes : un mécanisme de secours n'est fiable que si on le teste régulièrement. Un environnement de secours « à chaud » qui reste inactif pendant des mois peut accumuler des problèmes invisibles (connexions obsolètes, règles de pare-feu modifiées, identifiants expirés) que les health checks ne détectent pas forcément. La solution proposée est d'intégrer le failover aux opérations courantes, par exemple à chaque déploiement, plutôt que de le réserver aux urgences ou à des exercices ponctuels. L'article nuance toutefois ce conseil : tester un basculement planifié ne valide pas la détection et la récupération automatiques en cas de panne réelle, qui doivent être testées séparément.

## Points clés
- Un environnement de secours inactif peut sembler opérationnel (health checks au vert) tout en cachant des défaillances latentes (connexions persistantes périmées, pare-feu, identifiants expirés).
- Le mode actif-actif réduit ces risques mais n'élimine pas le problème de la capacité : si un environnement tombe, les autres doivent pouvoir absorber le surplus de trafic, ce qui n'est pas garanti en pratique même si c'était prévu sur le papier.
- Utiliser le failover à chaque changement/déploiement permet de l'exercer naturellement et fréquemment, ce qui pousse les équipes à l'automatiser plutôt qu'à le dérouler manuellement.
- À force de pratique, le failover devient une routine banale, bien comprise et automatisée, au lieu d'une procédure stressante réservée aux crises.
- Pratiquer le failover régulièrement oblige à se poser des questions architecturales essentielles : cohérence des données, sort du trafic en vol, durée réelle du basculement.
- Limite importante : un basculement planifié ne teste pas la détection automatique de panne ; ce mécanisme doit être testé indépendamment, car une bascule volontaire et une panne réelle ne sont pas équivalentes.

## Analyse approfondie
Il existe un vieux dicton à propos des sauvegardes : « Vos sauvegardes ne sont fiables que si vous les avez restaurées récemment. » Le même principe s'applique au failover.

Si vous ne l'utilisez pas assez souvent, il risque de ne pas fonctionner le jour où vous en avez besoin.

Imaginons que vous disposiez d'un environnement de secours en mode « warm standby ».

L'application tourne, l'infrastructure est provisionnée, et les health checks passent au vert. Tout semble prêt à recevoir du trafic, non ?

Peut-être, peut-être pas.

Lorsque vous démarrez un environnement, l'application établit des connexions vers ses dépendances comme les bases de données et les caches. Tout fonctionne bien au démarrage, mais que se passe-t-il quand cet environnement reste inactif pendant des mois ?

Si vous utilisez des connexions persistantes à la base de données sans délais d'inactivité (idle timeouts) ou durées de vie maximales (maximum connection lifetimes) appropriés, ces connexions peuvent devenir obsolètes sans que votre application s'en rende compte.

Lorsqu'un système est inactif, les dépendances peuvent changer, les règles de pare-feu peuvent être modifiées, et les identifiants peuvent expirer sans que vous le sachiez. Les health checks peuvent indiquer que le système fonctionne correctement, mais à moins qu'ils ne sollicitent les mêmes dépendances, chemins réseau et identifiants que le trafic réel, ils risquent de passer à côté de problèmes importants.

Ainsi, lorsque vous finissez par basculer le trafic de production vers cet environnement, vous risquez de découvrir des problèmes qui existaient depuis longtemps, sans avoir été détectés. Ce n'est jamais agréable de découvrir ces problèmes pendant une panne.

La solution facile pourrait être de passer en actif-actif. Oui, faire traiter le trafic par les deux environnements évite la plupart des scénarios que j'ai mentionnés pour les environnements passifs.

Mais répartir votre trafic sur deux environnements ou plus ne résout pas instantanément tous les défis.

En fonctionnement normal, votre trafic est répartit entre plusieurs environnements, et tout semble parfait. Mais que se passe-t-il quand le trafic augmente ? Peut-être que chaque environnement absorbe sa part sans problème, mais lorsque vous basculez, l'environnement restant doit soudainement gérer beaucoup plus de trafic. Peut-il réellement absorber ce volume ?

Vous avez peut-être prévu cette capacité, mais avoir un plan et le voir s'exécuter en production, ce sont deux choses différentes. Je vois souvent ce cas chez des équipes exploitant trois environnements ou plus. Leur failover habituel les fait passer à deux environnements, mais il arrive parfois qu'elles doivent fonctionner avec un seul, de manière inattendue. Et cet environnement restant peut ne pas être capable d'absorber tout le volume.

Ces défis deviennent plus faciles à identifier et à résoudre lorsque vous intégrez le failover aux opérations normales. Une façon efficace de le faire est d'utiliser le failover lors de vos changements.

Le logiciel évolue constamment ; il y a toujours une nouvelle version qui arrive dans le pipeline. Pourquoi ne pas en profiter pour exercer vos capacités de failover ?

Si votre architecture le permet, utilisez votre mécanisme de failover pour déplacer le trafic hors d'un environnement, déployez et validez vos changements, puis ramenez le trafic.

Vous venez d'exercer un failover planifié. A-t-il fonctionné ? Vous le saurez assez rapidement.

Plus vous publiez fréquemment, plus votre équipe opérationnelle se familiarise avec le processus. Plus elle l'utilise fréquemment, plus elle a intérêt à l'automatiser. Après tout, personne ne veut exécuter la même procédure compliquée manuellement chaque semaine.

Avec le temps, le failover devient un non-événement (nothing-burger) : automatisé, bien compris, et quelque chose avec lequel vos équipes deviennent très à l'aise. C'est très différent d'un processus utilisé uniquement pendant les urgences ou tous les X mois en guise d'« exercice ».

Utiliser régulièrement votre processus de failover ne fait pas que familiariser les gens avec la procédure ; cela vous oblige aussi à repenser votre architecture sous un angle différent.

Si vous prévoyez de basculer fréquemment, vous devez vous poser les questions suivantes :

- Qu'advient-il des données lors d'un basculement ? Sont-elles cohérentes, ou le délai de réplication va-t-il créer un problème ?
- Qu'advient-il du trafic en cours (in-flight traffic) ? Échouera-t-il, les clients réessaieront-ils (retry), ou cela impactera-t-il les utilisateurs ?
- Combien de temps le failover prend-il réellement ? Ce délai est-il acceptable ?

Lorsque le failover fait partie de votre modèle opérationnel standard, vous devez résoudre ces problèmes ou accepter consciemment les compromis. Cela renforce votre plateforme, non seulement à chaque changement, mais aussi pendant les urgences.

Une mise en garde cependant : utiliser le failover lors de changements planifiés valide votre capacité à déplacer le trafic, mais ne valide pas nécessairement ce qui se passe lors d'une panne inattendue.

Si votre système repose sur une détection et une récupération automatiques des pannes, vous devez tout de même tester ces mécanismes séparément. Un basculement de trafic planifié et une panne inattendue ne sont pas la même chose. Et si vous pouvez intégrer la détection et la récupération automatiques des pannes dans vos tests réguliers, c'est encore mieux.

Même si vous ne pouvez pas exercer chaque scénario de panne pendant les opérations normales, utiliser régulièrement vos mécanismes de failover vous donne des occasions de découvrir des problèmes tout en restant maître de la situation. Si quelque chose ne fonctionne pas, vous pouvez souvent ramener le trafic en arrière et comprendre ce qui s'est passé.

Découvrir que votre failover est défaillant pendant une urgence est le pire moment possible. Il n'y a alors pas de retour en arrière possible pour comprendre le problème.

## Pourquoi ça compte
Ce billet rappelle un principe fondamental de fiabilité trop souvent négligé : un mécanisme de reprise non testé régulièrement est un mécanisme dont on ne peut pas garantir le bon fonctionnement en situation réelle. Pour une veille tech, c'est un argument clair en faveur de pratiques SRE comme le chaos engineering ou l'intégration du failover dans le cycle de déploiement normal.
