---
title: "Jammed Typewriters"
date: 2026-12-14
url: "https://leadershipintech.com/links/23934/3d78f33c-7ca0-4e03-9c70-68e56918a4cd/email"
keywords: ["adoption de l'IA", "path dependence", "processus produit", "QWERTY", "théorie des contraintes", "livraison logicielle"]
theme: "Leadership"
tone: "opinion"
used_in: ["2026-12-14"]
---

## Résumé
Selon le rapport Faros AI du T2 2026, les équipes qui adoptent massivement l'IA terminent plus de tâches et d'epics, mais déploient moins souvent. La revue de code s'allonge et les incidents se multiplient. L'auteur en tire une thèse : nos processus produit (story points, sprints, PRD avant prototype, circuits de revue et de release) ont été conçus pour une ressource qui était rare, le temps de développement. Comme le clavier QWERTY, ils survivent par path dependence et à cause des coûts de changement, bien que leur raison d'être ait disparu. Il propose un exercice concret pour identifier ses propres « machines à écrire coincées ».

## Points clés
- Faros AI (environ 22 000 développeurs, 4 000 équipes) : les groupes à forte adoption de l'IA ont fait +66 % d'epics et +34 % de tâches. Ils ont aussi déployé 11,7 % moins souvent par semaine, avec un temps de revue médian multiplié par 5 et des incidents par PR plus que triplés.
- Le QWERTY illustre la path dependence (Paul David, 1985) : un choix initial parfois arbitraire accumule une base installée, une main-d'œuvre formée et des investissements, et il continue de contraindre tout ce qui est construit dessus quand sa raison d'être a disparu.
- Le verrouillage tient quand le gain du changement paraît faible face à son coût. Dvorak ne promettait que quelques mots par minute, alors que l'IA change cette arithmétique pour les équipes produit.
- Plusieurs rituels datent d'une époque où le temps de développement était rare : story points, lots de sprint, PRD avant prototype, gates de revue et trains de release, handoffs entre équipes. Selon la théorie des contraintes, accélérer une étape qui n'est pas le goulot d'étranglement ne fait que grossir la file devant lui.
- Le changement est freiné par des raisons rationnelles : outillage, personnes formées à l'ancien process, critères d'évaluation, coordination entre équipes. Certains garde-fous restent légitimes (Chesterton), et les données Faros viennent d'un éditeur.
- Exercice proposé : pour un rituel, noter sa raison d'origine, si elle tient toujours, le coût du changement et la vraie raison de le garder ou non. Puis demander à l'équipe : « Si on démarrait aujourd'hui, l'inventerait-on ? »

## Analyse approfondie
*Note : la section ci-dessous est une restitution détaillée et reformulée du texte source, section par section. Ce n'est pas une traduction mot à mot intégrale.*

### Introduction : un paradoxe de productivité
Dans son rapport du T2 2026, Faros AI a analysé deux ans de télémétrie d'ingénierie portant sur environ 22 000 développeurs répartis en 4 000 équipes. L'étude compare, au sein des mêmes entreprises, des groupes à faible et à forte adoption de l'IA. Les groupes à forte adoption ont terminé 66 % d'epics en plus et 34 % de tâches en plus. Pourtant, ils ont déployé 11,7 % moins souvent chaque semaine. Le temps de revue médian a été multiplié par cinq, et le nombre d'incidents par pull request a plus que triplé.

Les ingénieurs ont donc écrit plus de code et terminé plus de travail, mais leurs entreprises ont livré moins souvent. La production supplémentaire s'est accumulée quelque part entre le clavier du développeur et le client. L'auteur propose de chercher l'explication en partant du clavier lui-même.

### Une raison périmée
Christopher Latham Sholes était imprimeur à Milwaukee, homme politique et inventeur amateur. En 1868, lui et ses collaborateurs ont breveté une machine à écrire dont les touches étaient à peu près dans l'ordre alphabétique, puis il a continué à les réorganiser. Au début des années 1870, il s'est associé à Remington, le fabricant d'armes. Celui-ci a vendu la machine 125 $ en 1874 et revendiquait plus de 100 000 machines QWERTY en service en 1890. En 1893, Remington et les autres grands fabricants ont fusionné dans l'Union Typewriter Company, et le QWERTY est devenu le standard.

On a souvent appris que Sholes avait séparé les paires de lettres fréquentes pour que les barres de frappe ne se heurtent pas et ne se coincent pas. Les historiens n'en sont pas sûrs : « E » et « R » sont côte à côte alors que « er » est l'une des paires les plus courantes de l'anglais. En 2011, Koichi et Motoko Yasuoka (université de Kyoto) ont avancé que les télégraphistes qui transcrivaient le morse avaient davantage façonné la disposition que la mécanique de la machine.

La raison d'origine de ce layout est si ancienne et floue que les chercheurs en débattent encore. Blocage mécanique ou télégraphie, nous avons perdu cette raison depuis plus d'un siècle. Sans comprendre pourquoi, vous avez tapé votre dernier e-mail en QWERTY, et l'auteur écrit cet article sur le même clavier.

### Comment un choix se verrouille
L'économiste Paul David a rendu le clavier célèbre avec son article de 1985, « Clio and the Economics of QWERTY ». Son récit repose sur une chaîne de décisions sensées. Remington formait des dactylos à la frappe au toucher sur son layout, et les entreprises embauchaient ces dactylos. Une fois qu'un dactylo connaissait le QWERTY, aucun employeur ne voulait payer pour le reformer, et aucun fabricant ne voulait vendre une machine que personne ne savait utiliser. Chaque choix avait du sens isolément, mais l'ensemble a soudé la disposition.

David appelle cela la path dependence (dépendance au chemin). Un choix précoce, parfois arbitraire, rassemble une base installée, une main-d'œuvre formée et un tas d'investissements qui le présupposent. Longtemps après la disparition de sa raison d'origine, il continue de contraindre tout ce qui est construit par-dessus.

L'auteur a écrit l'an dernier sur le Success Trap : les entreprises qui gagnent cessent d'explorer parce qu'exploiter ce qui marche paraît plus sûr. La path dependence est voisine, mais le Success Trap repose sur le confort. La path dependence piège aussi les organisations affamées, paranoïaques et lucides. On peut voir le problème clairement et perdre de l'argent à le corriger, car on paie le coût du changement d'avance et on n'en touche le bénéfice que quand tout le monde autour a changé aussi.

Cela explique pourquoi la curiosité seule ne suffit pas. Dans « Don't Stop Asking Why », l'auteur a montré que le développement logiciel avait emprunté ses premières méthodes à l'usine, et il soutenait qu'il fallait questionner les pratiques héritées. Il le pense toujours : demander pourquoi est nécessaire, mais insuffisant.

### Le clavier qui n'a pas gagné
Le récit habituel présente le clavier simplifié Dvorak, conçu dans les années 1930, comme le meilleur design vaincu par l'inertie. Les preuves de cette version sont minces. Dans un article de 1996 paru dans *Reason*, les économistes Stan Liebowitz et Stephen Margolis ont examiné la célèbre étude de la Navy de 1944, qui montrait de forts gains avec Dvorak. D'après Earle Strong, qui a ensuite testé les affirmations de Dvorak pour le gouvernement, le principal expert en études de temps et mouvements de la Navy dirigeait cette étude, et cet expert était August Dvorak lui-même, par ailleurs détenteur du brevet. Dans les années 1950, la General Services Administration a demandé à Strong de mener un test contrôlé. Les dactylos gouvernementaux reformés sur Dvorak avaient besoin de plus de 25 jours rien que pour retrouver leur ancienne vitesse en QWERTY. Strong en a conclu que la reconversion ne serait jamais rentabilisée.

Le QWERTY ne prouve donc peut-être pas que les marchés verrouillent des produits inférieurs. Il montre peut-être seulement qu'une amélioration modeste ne justifiait pas le coût du changement. Le verrouillage tient quand le gain semble petit face au coût. Dvorak promettait quelques mots par minute de plus, et la plupart des dactylos ont raisonnablement décliné.

L'IA a changé cette arithmétique pour les équipes produit : le gain en jeu n'est plus de quelques mots par minute.

### Ce qui est devenu bon marché
Commençons par la découverte. En avril, l'équipe d'ingénierie d'Uber a décrit ce qui s'était passé quand les product managers ont commencé à prototyper avec des outils d'IA. L'un a exploré six concepts distincts pour un même problème en une vingtaine de minutes. Un autre a dit que deux heures de prototypage avaient débloqué quatre semaines de discussion. Les équipes d'Uber construisent désormais souvent des prototypes avant que le PRD soit terminé, ce qui leur permet de tester leurs hypothèses avant de figer exigences et architecture.

La livraison a aussi accéléré, au moins là où l'on écrit du code, comme le montrent les chiffres de Faros cités plus haut : les équipes ont clos plus de tâches et plus d'epics.

Une mise en garde s'impose. Le sentiment de vitesse de vos développeurs est un mauvais instrument de mesure. Dans un essai randomisé de 2025, METR a constaté que 16 développeurs open source expérimentés avaient mis 19 % de temps en plus pour résoudre de vraies issues dans leurs propres dépôts quand ils pouvaient utiliser l'IA. Ensuite, ils croyaient que l'IA les avait accélérés de 20 %. Le suivi de METR avec des outils plus récents indique plutôt une accélération, mais METR qualifie lui-même ses données de preuve faible. Dans tous les cas, il faut juger le changement à ce que votre système livre, pas à la vitesse ressentie du travail.

### Les machines à écrire coincées de votre processus
La plupart des organisations produit suivent encore un processus conçu autour d'une ressource rare : le temps que mettent des personnes qualifiées à construire du logiciel. Beaucoup de nos rituels servent à rationner ce temps. L'IA l'a rendu moins rare, mais les rituels sont restés.

**Les story points.** En 2019, Ron Jeffries, l'un des fondateurs de l'Extreme Programming, a écrit sur leur origine : « J'ai peut-être inventé les story points, et si c'est le cas, je suis désolé maintenant. » Ses premières équipes estimaient le travail en « jours idéaux » et multipliaient par un facteur de charge, généralement autour de trois, pour obtenir le temps calendaire réel. Les parties prenantes étaient déroutées par des jours qui en duraient trois, et les équipes ont donc rebaptisé ces unités « points ». Les points servaient à décider quelle quantité de temps de développement tenait dans une itération. Jeffries préfère maintenant découper le travail assez petit pour que les estimations comptent à peine. Quand construire devient bon marché, le rationner importe moins, et la réunion d'estimation peut coûter plus cher que le travail estimé.

**Le lot de sprint.** On rassemble le travail dans un sprint, on le planifie au début et on le démontre à la fin. Un lot de deux semaines avait du sens quand une fonctionnalité demandait deux semaines de construction. Quand un prototype prend un après-midi, le lot ajoute surtout du temps d'attente. L'IA augmente le volume que l'on peut absorber, et un lot fixe le plafonne.

**La spec avant le prototype.** Le PRD venait en premier parce que construire quelque chose pour apprendre coûtait trop cher. Uber cadre désormais le problème, construit un prototype, puis rédige un PRD plus précis, nourri de ce que le prototype a appris.

**La revue et la release.** Selon les données Faros, les pull requests ont grossi de 51 %, le temps de revue médian a été multiplié par cinq et les déploiements ont baissé. Nos gates de revue, étapes d'approbation et trains de release étaient dimensionnés pour la quantité de code qu'une équipe humaine pouvait produire. Ils en reçoivent désormais bien plus, et la file s'engorge. Eli Goldratt a décrit ce schéma il y a des décennies dans la théorie des contraintes (Theory of Constraints) : accélérer une étape qui n'est pas la contrainte n'accélère pas le système, cela fait seulement grossir le tas devant la contrainte.

**La forme de l'organisation.** Les handoffs entre produit, design et ingénierie supposaient que chaque étape prenait des semaines. Quand les étapes prennent des heures, les handoffs eux-mêmes deviennent la partie la plus longue du cycle. Selon la loi de Conway, nos organigrammes et nos architectures se reflètent, et nos processus reflètent les deux.

### Pourquoi vous ne changerez probablement pas
Si l'on applique les mécanismes de David à votre organisation produit, la résistance devient compréhensible.

Vous avez une base installée. Votre configuration Jira, vos modèles de planification, vos rapports de pilotage et votre cadence d'OKR trimestriels supposent tous l'ancien rythme. En changer un oblige à changer les autres.

Vos équipes sont formées à l'ancien processus. Certains de vos meilleurs managers ont construit leur carrière en faisant tourner correctement le processus actuel. Les scrum masters, les release managers et la personne qui mène une réunion de planification sans faute sont vos dactylos QWERTY. Vous leur demanderiez d'accepter leurs propres 25 jours de lenteur avant de devenir plus rapides.

Viennent ensuite les actifs complémentaires. Les évaluations de performance et les critères de promotion récompensent souvent la vélocité et la prévisibilité, toutes deux mesurées dans les anciennes unités.

Enfin, il y a un problème de coordination. Une équipe ne peut pas passer à la livraison continue si les équipes dont elle dépend livrent encore par un train qui part un jeudi sur deux. Comme le dactylo qui ne pouvait pas changer seul, la première équipe à bouger paie le coût complet et n'obtient qu'une partie du bénéfice.

Aucune de ces raisons ne relève de la complaisance. Chacune est une réponse rationnelle à des coûts de changement, ce qui les rend plus difficiles à réfuter qu'un simple entêtement.

### Là où le raisonnement atteint ses limites
Certains processus existent pour des raisons toujours vivantes. G.K. Chesterton conseillait de ne pas abattre une clôture avant de savoir pourquoi on l'a dressée, et ce conseil s'applique ici. Le rapport Faros qui montre un code plus rapide montre aussi une hausse des bugs et des incidents. Cela plaide pour investir davantage dans la revue et les tests, reconstruits pour absorber un volume à vitesse machine, plutôt que pour retirer les garde-fous.

Uber dit que les prototypes n'ont pas remplacé les PRD. L'entreprise indique que le rôle du PRD évolue vers la capture de l'intention, des arbitrages, des indicateurs de succès et des décisions, tandis que le prototype montre à quoi ressemble l'idée. Cela ressemble à un processus qui évolue, et cela mérite d'être salué.

Faros vend de l'analytique d'ingénierie, et ses données viennent de ses propres clients. Il faut donc traiter ces chiffres comme un signal fort, puis aller regarder les siens. Et comme le montre l'histoire de Dvorak, l'ancienne méthode résiste parfois mieux que ses détracteurs ne le disent. Le travail consiste à re-dériver chaque processus à partir des coûts d'aujourd'hui, puis à décider.

### Trouvez votre QWERTY
Choisissez un rituel récurrent de votre organisation produit : l'estimation, la frontière du sprint, le modèle de PRD, le train de release ou la chaîne d'approbation conviennent tous.

Notez quatre choses. D'abord, la raison d'origine de son existence. Ensuite, si cette raison tient toujours maintenant que construire est bon marché. Puis ce que coûterait le changement en outils, en reformation et en coordination avec les autres équipes. Enfin, la raison honnête pour laquelle vous le changerez ou non.

Portez ensuite le sujet devant votre équipe et demandez : si nous démarrions cette équipe aujourd'hui, avec les outils d'aujourd'hui, inventerions-nous ceci ?

Si la réponse est non, vous avez trouvé une machine à écrire coincée. Vous déciderez peut-être de continuer à taper dessus, mais vous saurez au moins pourquoi.

La source se clôt sur un commentaire de l'éditeur de la newsletter, qui juge le texte très instructif sur la complexité du travail humain aux résultats réels : construire quelque chose que des utilisateurs utiliseront.

## Pourquoi ça compte
L'article donne un cadre clair (path dependence, théorie des contraintes) pour comprendre pourquoi les gains de productivité de l'IA ne se traduisent pas en livraison plus fréquente. Il aide les dirigeants tech à repenser leurs rituels plutôt qu'à seulement ajouter des outils. Les données de Faros sont à lire avec prudence, puisque l'éditeur vend de l'analytique d'ingénierie.
