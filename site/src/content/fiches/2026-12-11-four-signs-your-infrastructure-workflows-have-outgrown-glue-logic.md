---
title: "Four signs your infrastructure workflows have outgrown glue logic"
date: 2026-12-11
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fplatformengineering.org%2Fblog%2Ffour-signs-infrastructure-workflows-outgrown-glue-logic%3Futm_source=tldrit/1/010001a2601e4d34-7c6aa6fd-d64a-44d5-ada7-26068877a636-000000/EJf-cvjvFv_ntKpz2WTEEjNEJq1wVM-Gd29j9P792Og=452"
keywords: ["orchestration", "DevOps", "Infrastructure as Code", "agents IA", "MCP", "platform engineering"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-11"]
---

## Résumé
L'article soutient que les équipes de plateforme s'appuient historiquement sur une mosaïque d'outils (Terraform, Ansible, Docker/Kubernetes, Prometheus/Grafana) reliés par des scripts "glue" ad hoc, ce qui finit par créer des angles morts d'observabilité, des tickets manuels malgré l'automatisation, des ressources orphelines sans propriétaire ni date de fin, et un blocage sur l'intégration d'agents IA faute de gouvernance. L'auteur, qui a travaillé chez Puppet, identifie quatre signes révélateurs que ces workflows ont dépassé la simple logique de glue. Sa solution est l'orchestration unifiée : workflows versionnés dans Git, formulaires typés avec approbations basées sur le risque, gestion de bail/expiration des ressources, et exposition contrôlée de workflows comme outils MCP pour les agents IA. Le texte se conclut par une méthode en cinq étapes pour migrer progressivement, et renvoie vers un webinaire du 15 décembre.

## Points clés
- Les scripts de glue dispersés entre CI/CD, crontabs et consoles cloud rendent impossible de savoir ce qui a tourné ou échoué, surtout quand leur auteur quitte l'équipe.
- Le self-service mal conçu ne supprime pas la charge manuelle : l'automatisation existe mais reste réservée à l'équipe plateforme, qui continue de traiter chaque demande comme un ticket.
- Sans workflow centralisé, les ressources créées (VM, environnements de test) n'ont ni propriétaire ni date d'expiration, ce qui alimente une facture cloud incontrôlée.
- L'intégration d'agents IA dans l'infrastructure est freinée par l'absence de gouvernance transversale : les serveurs MCP de chaque outil n'appliquent que leurs propres permissions, sans vue d'ensemble sur une tâche qui traverse plusieurs outils.
- La solution proposée repose sur une orchestration unifiée gouvernant les agents comme des membres d'équipe : approbation selon le risque, pas d'identifiants détenus par l'agent, traçabilité complète.
- Une méthode progressive en cinq étapes est proposée pour migrer une chaîne douloureuse vers un workflow gouverné, avant d'y exposer un agent IA.

## Analyse approfondie
Chaque équipe plateforme dispose déjà des outils d'infrastructure individuels en qui elle a confiance. Terraform construit l'infrastructure, Puppet ou Ansible la configure, et Docker ou Kubernetes exécutent les charges de travail. Prometheus et Grafana surveillent et interviennent en cas de panne.

Ce qui manque à la plupart des équipes, c'est un endroit unique où les workflows s'exécutent de manière fluide. À la place, on trouve un fourre-tout d'outils DevOps maintenus ensemble par des scripts disparates. Chaque outil ou script fait maison fonctionne individuellement. Mais ensemble, ils rendent difficile de savoir ce qui a été exécuté, où cela a échoué, ou quelles étaient les dépendances de chacun.

Rien de tout cela n'apparaît sur une roadmap ou dans les réunions produit. Cela apparaît à 2 heures du matin, dans une file de tickets qui ne cesse de grossir, et dans une facture de provisioning croissante que personne ne peut expliquer. Les scripts de glue finissent toujours par échouer, à cause de divers trous dans les transitions (handoffs) et d'un manque d'observabilité.

Il y a des années, chez Puppet, je donnais des conférences sur ce que nous appelions le « fourre-tout DevOps ». Les outils ont changé depuis, mais étonnamment, le problème n'a fait que croître en ampleur. À l'époque, l'automatisation événementielle (event-driven) était encore balbutiante et les orchestrateurs unifiés n'étaient même pas évoqués. Le résultat, c'était de l'inefficacité, car des scripts ponctuels ne pouvaient être ni réutilisés ni répétés. C'est devenu coûteux, car le temps passé à construire de la logique de glue n'était pas consacré à apporter de la valeur au développement produit. Enfin, c'est devenu risqué, car progresser vite signifiait souvent contourner la gouvernance.

Voici quatre signes indiquant que votre équipe a atteint ce point, et comment l'orchestration unifiée peut aider aujourd'hui.

## 1. Personne ne peut répondre à « qu'est-ce qui a tourné ou cassé cette nuit ? »

Supposons qu'une exécution de provisioning échoue. Pour en comprendre la raison, vous ouvrez les logs d'intégration continue (CI), puis l'historique des jobs AWX, puis la console cloud, puis Slack, et vous recollez les morceaux à la main. L'étape Terraform a réussi, mais l'étape Ansible dépasse le délai (timeout). La relance s'exécute deux fois, et l'une de ces exécutions s'arrête à mi-chemin. Les trous de connaissance entre vos outils signifient que vous devez remédier au problème sans savoir exactement où les choses ont mal tourné. Comme personne ne voit le workflow complet du début à la fin, personne ne sait quels jobs en aval l'échec a entraînés avec lui.

Une partie du problème vient des outils disparates et des trous de connaissance qu'ils créent. Les systèmes d'intégration et de livraison continues (CI/CD) sont conçus pour builder et tester du code, et pourtant ils finissent par exécuter des vérifications de drift nocturnes, des cycles de patching hebdomadaires et des rotations de certificats. Tout ce qui n'y trouve pas sa place atterrit dans des crontabs sur des jump hosts, où les échecs se produisent discrètement, souvent en dehors de Git. Ce problème s'aggrave lorsque la personne qui a écrit ces scripts disparates quitte votre équipe, car plus personne n'a la vision complète de la façon dont les systèmes sont interconnectés.

Une plateforme d'orchestration unifiée ne se contente pas de connecter vos outils, elle place l'ensemble de votre cycle DevOps sous contrôle. Elle remplace la logique de glue d'un fourre-tout d'outils déconnectés par un seul workflow et un seul enregistrement pour chaque exécution. Tout est versionné dans Git, tandis que les relances, les timeouts et les alertes sont définis de manière cohérente sur l'ensemble du processus.

Les workflows peuvent démarrer selon un planning, en réponse à un événement ou une alerte, ou via un appel API, puis s'exécuter sur des workers que vous contrôlez. Ensuite, quand quelque chose casse, vous n'avez pas besoin de reconstituer ce qui s'est passé à travers plusieurs consoles différentes. Vous pouvez simplement partir d'un seul enregistrement d'exécution qui raconte toute l'histoire du début à la fin, sans trou de connaissance.

## 2. Chaque demande en self-service se transforme encore en ticket

Un développeur de votre organisation a besoin d'un environnement de test, il ouvre donc un ticket. Quelqu'un de l'équipe plateforme le prend en charge, exécute le même module Terraform que la semaine précédente avec des variables différentes, et clôture le ticket deux jours plus tard. Multipliez maintenant cela par chaque équipe de votre entreprise, chaque semaine.

Même lorsque le travail lui-même est automatisé, les cas particuliers ne le sont généralement pas, et ces demandes se multiplient. Chez Puppet, un schéma que nous avons vu se répéter était un processus solide pour provisionner quelque chose comme un nouveau load balancer, suivi d'une personne qui récupérait le résultat à la main et le faisait avancer jusqu'à la clôture du ticket à l'origine de la demande. L'automatisation prenait quelques minutes, mais la demande prenait encore des jours.

L'automatisation existe déjà, mais seule l'équipe plateforme a les permissions pour l'exécuter. Ce qui manque, c'est un moyen sûr de la confier aux demandeurs. L'équipe plateforme faisait office d'interface, les files de tickets étaient traitées comme un produit interne via un portail, et chaque demande attendait dans la même file, qu'il s'agisse d'un bac à sable (sandbox) dans un compte de dev ou d'un changement en production.

Avec un orchestrateur, chaque demande suit un processus reproductible, via un formulaire adossé à un workflow dans un outil de confiance. Le formulaire a des champs typés, donc une demande invalide s'arrête avant que quoi que ce soit ne s'exécute. Les demandes à faible risque, comme un sandbox dans un compte de dev, passent directement. Une demande pour la production se met en pause jusqu'à ce que quelqu'un l'approuve. L'avantage ici, c'est que l'équipe plateforme écrit le workflow une seule fois, et que les autres équipes (typiquement de développement) l'utilisent sans avoir à ouvrir de ticket.

## 3. Rien de ce que vous créez n'a de propriétaire ni de date de fin

Le self-service résout le problème de la file d'attente, mais en crée un nouveau : davantage de choses sont créées. Des environnements de test nécessaires pendant une semaine tournent encore en mars. Une machine virtuelle (VM) porte un nom que personne ne reconnaît. La finance demande ce qu'elle coûte, et personne ne peut dire à qui elle appartient.

Les politiques de tagging aident, mais seulement si chaque chemin qui crée une ressource les applique. Les scripts ad hoc et les clics dans la console créent généralement trop de bruit et n'ont pas de date ou d'heure de fin définie. Lorsque des dates d'expiration existent malgré tout, le nettoyage dépend de quelqu'un qui doit poser un rappel dans un calendrier et agir en conséquence.

Lorsque chaque demande passe par un workflow, celui-ci enregistre ce qu'il a créé, qui l'a demandé, et quand cela doit se terminer. Donnez à chaque environnement un bail (lease). Envoyez un rappel au propriétaire avant son expiration. Puis, exécutez un workflow de nettoyage pour tout ce que personne ne prolonge, en utilisant le même code Terraform ou Ansible que celui qui l'a construit.

Ce n'est pas une idée nouvelle. Quand j'étais chez Puppet, notre équipe de site reliability engineering faisait tourner un outil interne qui passait au crible nos comptes Amazon Elastic Compute Cloud (Amazon EC2) à la recherche d'instances sans tag de centre de coûts, et qui terminait les instances errantes. Cela fonctionnait parce que le nettoyage était géré par un workflow, via un outil interne développé par une entreprise reconnue pour l'Infrastructure as Code (IaC).

Mettre en place le provisioning n'est qu'une partie du puzzle des économies de coûts. Ce qui compte le plus, c'est le nettoyage, qui doit idéalement être automatisé.

## 4. Vous avez un mandat IA, mais aucun moyen sûr de laisser entrer des agents

La direction veut des agents IA dans les opérations dès que possible (idéalement, hier). Vos outils IaC embarquent déjà des serveurs Model Context Protocol (MCP), et les développeurs demandent pourquoi leur assistant de code ne peut pas simplement créer un environnement de test. Puis la sécurité demande ce que l'agent pourra toucher, qui approuve ce qu'il fait, et comment on sait ce qu'il a exécuté.

Avec des scripts de glue, il n'y a pas de bonnes réponses à ces questions. Chaque script suppose qu'une personne de confiance l'a exécuté, avec les accès de cette personne, donc la seule façon de laisser entrer un agent est de lui donner des identifiants et de le pointer directement vers les outils. Le serveur MCP de chaque outil fait respecter les permissions propres à cet outil, mais ce contrôle s'arrête à la frontière de l'outil, et la tâche que vous confiez à un agent couvre généralement quatre ou cinq outils. Ensuite, les appels de l'agent se retrouveraient dispersés dans les mêmes logs d'outils que tout le monde, sans rien pour les relier entre eux. Le mandat reste donc bloqué en revue de sécurité, ou avance sans contrôles.

L'approche la plus sûre consiste à gouverner les agents comme vous gouverneriez un membre d'équipe. Le workflow décide de ce que l'agent peut toucher, et les approbations dépendent du risque. Un sandbox dans un compte de dev devrait passer directement, tandis que tout ce qui touche la production attend l'approbation d'une personne.

Voici à quoi cela ressemble en pratique : un développeur teste du code écrit par un assistant IA et veut l'exécuter dans un environnement isolé. Plutôt que de distribuer des accès cloud, l'équipe plateforme expose un workflow « créer un sandbox » comme outil MCP. L'agent l'appelle avec des entrées typées. Le workflow crée une VM de courte durée, exécute le code, puis détruit la VM une fois terminé. L'agent ne détient jamais d'identifiant, et chaque appel laisse le même enregistrement d'exécution qu'une demande humaine.

Cela ne signifie pas que toute tâche est prête pour un agent. Pour l'instant, gardez les agents à l'écart de ce qui suit :

- **Les changements irréversibles sans rollback testé**, comme la suppression de volumes ou de sauvegardes, les bascules DNS, ou les changements de pare-feu sur des réseaux partagés. Laissez l'agent diagnostiquer, et qu'une personne exécute.
- **Les chaînes qui n'existent pas encore sous forme de workflow.** Si la séquence vit dans un runbook et dans la tête des gens, il n'y a rien à quoi circonscrire l'agent. Construisez d'abord le workflow, puis ajoutez l'agent.

Pour un regard plus approfondi sur ce schéma, voir l'article de Kai Waehner, *What AI Agents Can Actually Do for Infrastructure Automation*.

## Par où commencer

Vous n'avez pas besoin de tout reconstruire d'un coup. Choisissez une chaîne qui vous fait déjà mal et avancez sur celle-ci en premier.

1. **Listez vos workflows.** Notez chaque job planifié, pipeline et script qui touche à l'infrastructure, et où chacun s'exécute.
2. **Choisissez une chaîne douloureuse.** Sélectionnez-en une qui traverse au moins trois outils et qui est aujourd'hui débuguée à la main. Une demande de provisioning est un bon candidat.
3. **Exécutez-la comme un seul workflow.** Gardez le code Terraform et Ansible tel qu'il est. Enveloppez les étapes dans un seul workflow orchestré, versionné dans Git, avec des relances et des alertes.
4. **Ouvrez-le.** Placez un formulaire devant, ajoutez une approbation là où le risque le justifie, et donnez à tout ce qu'il crée un propriétaire et une date d'expiration.
5. **Puis ajoutez l'agent.** Une fois le workflow gouverné, l'exposer à un agent IA devient un petit pas, pas un acte de foi.

Nous parcourrons tout cela de bout en bout lors du webinaire de platformengineering.org le 15 décembre, avec une démonstration en direct d'une demande de provisioning, du formulaire jusqu'à l'environnement en fonctionnement. Réservez votre place.

## Pourquoi ça compte
Ce texte illustre un virage concret du platform engineering : passer de scripts de glue à une orchestration gouvernée devient la condition préalable pour intégrer des agents IA en toute sécurité dans les opérations d'infrastructure, un sujet central pour toute veille sur l'adoption de l'IA agentique en entreprise.
