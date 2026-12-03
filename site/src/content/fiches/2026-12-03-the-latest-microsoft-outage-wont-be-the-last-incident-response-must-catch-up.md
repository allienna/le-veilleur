---
title: "The latest Microsoft outage won’t be the last – incident response must catch up"
date: 2026-12-03
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.itpro.com%2Fcyber-resilience%2Fincident-response%2Fthe-latest-microsoft-outage-wont-be-the-last-incident-response-must-catch-up%3Futm_source=tldrit/1/010001a236ec627e-fa401374-9e3f-4be4-8abd-e970993a7d47-000000/PpcdIiModEs69Y1m2W675uqURBeeMb901xeUqWcDPO8=452"
authors: ["Kate O'Flaherty"]
keywords: ["continuité d'activité", "panne cloud", "gestion de crise", "Microsoft 365", "résilience informatique", "dépendance fournisseur"]
theme: "Sécurité"
tone: "news"
used_in: ["2026-12-03"]
---

## Résumé
L'article revient sur la panne massive de Microsoft 365 survenue mi-novembre, qui a paralysé banques, écoles et le NHS, pour un coût estimé à 7 milliards de dollars selon l'Anderson Economic Group. L'auteure montre que ces incidents, dont le précédent CrowdStrike de 2024, se multiplient et s'aggravent à mesure que les organisations concentrent leurs opérations (mail, chat, fichiers, sécurité) chez un même fournisseur cloud. Des experts en cybersécurité expliquent que les plans de réponse aux incidents, pensés pour des attaques, sont mal adaptés aux pannes de fournisseurs, notamment quand ces plans eux-mêmes sont stockés sur les services tombés en panne. Ils appellent les entreprises à bâtir des dispositifs de continuité réellement indépendants des plateformes principales et à les tester régulièrement.

## Points clés
- La panne Microsoft 365 de novembre a coûté environ 7 milliards de dollars à l'économie mondiale et a touché banques, écoles et services de santé (NHS).
- La concentration des services critiques (mail, chat, fichiers, sécurité) chez un seul fournisseur crée un point de défaillance unique.
- Les plans de réponse aux incidents sont généralement conçus pour des cyberattaques, pas pour des pannes où l'entreprise ne peut qu'attendre la résolution par le fournisseur.
- De nombreuses entreprises ont perdu l'accès à leurs propres plans de continuité parce qu'ils étaient hébergés sur les services Microsoft tombés en panne (SharePoint, Outlook, Teams).
- Les experts recommandent un canal de communication réellement hors bande, des copies hors ligne des plans et contacts critiques, et une solution de messagerie de secours indépendante de Microsoft.
- Les plans de continuité doivent être testés en conditions réalistes (« rehearse, rehearse, rehearse ») pour révéler leurs failles avant un véritable incident.

## Analyse approfondie

### Les risques liés aux pannes
Microsoft attribue la panne à un problème survenu lors d'une mise à niveau de capacité réseau, qui a rendu des serveurs indisponibles. Corey Nachreiner, directeur de la sécurité chez WatchGuard Technologies, souligne que les grands fournisseurs cloud « exploitent des réseaux d'une complexité colossale », si bien qu'une erreur isolée peut « se propager bien plus loin que quiconque ne l'avait anticipé ». Le problème est amplifié par le fait que la plupart des organisations dépendent d'un même petit groupe de fournisseurs, ce qui crée un point de défaillance unique.

Amy Stokes-Waters, directrice générale de The Cyber Escape Room Co., pointe le risque de concentration : lorsque la messagerie, le chat, les fichiers et la sécurité reposent tous sur un seul prestataire, une seule défaillance peut tout paralyser. Elle rappelle que, lors de la récente panne Microsoft 365, certaines entreprises ont dû recourir au fax pour communiquer, tous leurs canaux habituels étant hors service — une situation qu'elle juge incompatible avec une véritable résilience.

Au-delà de la perte de productivité, les pannes augmentent le risque d'incidents de sécurité, les attaquants pouvant en profiter. James John, responsable de la réponse aux incidents chez Bridewell, avertit que si les outils de sécurité ou les services d'identité sont eux-mêmes affectés, les organisations peuvent perdre à la fois leur visibilité et leur capacité à réagir, les laissant exposées au moment où elles en ont le plus besoin.

### Des plans de réponse aux incidents mal adaptés
Si de nombreuses entreprises savent comment réagir à une intrusion, leurs plans de réponse aux incidents couvrent mal la gestion des pannes, la plupart ayant été conçus en pensant à un attaquant, selon Stokes-Waters. Les pannes retiennent moins l'attention car elles sont perçues comme un problème purement informatique — alors que pour l'entreprise, l'indisponibilité reste l'indisponibilité : les clients ne peuvent plus joindre l'entreprise, le personnel ne peut plus travailler, mais les décisions doivent continuer à être prises.

Pannes et cyberattaques appellent des réponses différentes, faute de contrôle dans le premier cas. Lors d'une cyberattaque, l'équipe enquête, contient la menace et évince l'attaquant des systèmes. Lors d'une panne, en revanche, il n'y a rien à investiguer ni à contenir : l'entreprise dépend d'un tiers pour résoudre le problème. Il s'agit alors d'attendre la correction de quelqu'un d'autre en surveillant la page de statut, et de décider à quel moment arrêter d'attendre. La plupart espèrent un retour à la normale en une heure ; si cette heure se transforme en une journée ou plus, la situation devient critique.

### Des dispositifs de continuité à revoir
Durant la panne de novembre, de nombreuses entreprises n'ont même pas pu accéder à leurs plans de réponse aux incidents, ceux-ci étant stockés sur un service Microsoft. Daryl Flack, partenaire chez Avella Security, estime que la question centrale à se poser est de savoir si les dispositifs de continuité « fonctionnent réellement quand les systèmes principaux ne fonctionnent pas ». Un plan de crise conservé dans SharePoint, des contacts dans Outlook et des appels de crise organisés via Teams ne constituent pas des solutions de repli crédibles si ces services sont eux-mêmes indisponibles.

James John ajoute qu'une organisation privée d'e-mail, de Teams ou de ses fichiers se retrouve dans une situation opérationnelle très proche, que la cause soit une attaque ou une défaillance logicielle. Il recommande de disposer d'un canal de communication véritablement hors bande, ainsi que d'un arbre téléphonique convenu et de copies hors ligne des plans de réponse, des procédures d'escalade et des contacts critiques.

### Intégrer les pannes dans la réponse aux incidents
La réponse aux incidents doit être préparée avant qu'un événement ne survienne, plutôt que d'être improvisée pendant ou après une panne. Stokes-Waters invite les entreprises à se poser la question suivante : si Microsoft tombait de nouveau en panne demain à 9h, comment l'équipe en serait-elle informée et comment communiquerait-elle ? Si la réponse passe par Teams ou Outlook, c'est là que se situe le premier problème. Elle recommande de cartographier ce qui dépend réellement des plateformes principales — y compris les outils d'identité et de sécurité — puis de mettre en place un canal de communication indépendant de ces plateformes et de vérifier son bon fonctionnement avant d'en avoir besoin.

À la suite de la panne de novembre, Flack suggère que les entreprises se demandent quelles fonctions critiques ont été arrêtées ou dégradées, quels fournisseurs se trouvaient derrière elles, et si les dirigeants pouvaient communiquer, accéder au plan de réponse aux incidents et prendre des décisions. Il faut aussi vérifier si les solutions de contournement manuelles étaient réellement utilisables en pratique.

La continuité de la messagerie doit également figurer parmi les priorités des RSSI. Des services tiers de continuité ou d'archivage de la messagerie peuvent maintenir le flux de courriels, en file d'attente, lorsque Exchange Online est indisponible, selon Nachreiner. Un serveur basique sur site ne disposera pas de l'historique, mais pourra gérer les e-mails temporaires ; il est conseillé de conserver une solution d'hébergement de messagerie secondaire prête à être activée. Dans le même esprit, il recommande de conserver des comptes administrateurs d'urgence et des listes de contacts en dehors du système affecté, afin que l'équipe puisse continuer à fonctionner même si Entra ID ou Exchange sont inaccessibles, ainsi que de sauvegarder la messagerie, les fichiers et les configurations avec un outil distinct de celui de Microsoft.

Une fois le plan de gestion des pannes défini, Stokes-Waters insiste sur la nécessité de le répéter encore et encore. Les exercices doivent reproduire une situation la plus réaliste possible, en impliquant les personnes qui seraient effectivement présentes, sous une pression temporelle réelle, afin d'observer où le dispositif se fissure. Les failles ainsi identifiées pourront être corrigées en amont — car découvrir un problème lors d'un exercice coûte bien moins cher que de le découvrir devant ses clients.

## Pourquoi ça compte
Ce cas illustre un risque systémique croissant pour la veille tech : la concentration massive des infrastructures professionnelles autour de quelques hyperscalers transforme toute panne cloud en crise de continuité d'activité à grande échelle, et pousse les RSSI à repenser leurs plans de réponse aux incidents au-delà du seul scénario d'attaque.
