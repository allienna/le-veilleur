---
title: "Advancing frontier cyber defense with Gemini Titanium"
date: 2026-12-19
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fblog.google%2Finnovation-and-ai%2Fmodels-and-research%2Fgemini-models%2Fgemini-titanium-frontier-cyber-defense%2F%3Futm_source=tldrit/1/010001a289504bd3-7ad1df0c-5b1a-4dfa-a537-e5665d2575d7-000000/gkp76t3gnJzeyEH8hLEMYhaJZH1zYdqZd-HGA7bybvM=452"
keywords: ["cybersécurité", "Gemini Titanium", "Fairwind Beacon", "pentest automatisé", "détection de vulnérabilités", "injection de prompt"]
theme: "Sécurité"
tone: "news"
used_in: ["2026-12-19"]
---

## Résumé
Google présente Gemini Titanium, un modèle d'IA de pointe dédié à la cyberdéfense. Il n'est accessible qu'à des partenaires approuvés, via un nouveau palier très encadré du programme Fairwind, baptisé Fairwind Beacon. Selon Google, le modèle atteint l'état de l'art sur de nombreux benchmarks: découverte de vulnérabilités, exploitation, pentest, patching, rétro-ingénierie, opérations de sécurité et red teaming d'IA. Les premiers retours de Chrome, Wiz, Mandiant et Google SecOps, ainsi que plus de 100 zero-days signalés par des chercheurs, illustrent ces résultats. Le modèle est facturé 6 $ par million de tokens en entrée et 30 $ en sortie.

## Points clés
- Gemini Titanium est un modèle spécialisé en cybersécurité, réservé à des partenaires vérifiés via le palier Fairwind Beacon (infrastructures critiques, gouvernements alliés, fournisseurs de red team et de recherche autorisés).
- Chez Chrome, avec l'agent CodeMender, Titanium a trouvé 5x plus de vulnérabilités vérifiées que les modèles concurrents de sa catégorie, dont 140 vulnérabilités inconnues. Ses correctifs ont été jugés de meilleure qualité dans plus de 97 % des cas.
- Chez Wiz, une chaîne d'attaque a été découverte en 15 minutes. Plus de 370 heures-agent précédentes n'avaient produit aucun résultat critique. Chez Mandiant, le modèle a reconstruit environ 99,05 % d'un programme octet par octet, contre moins de 1 % pour le modèle précédent.
- Cinq équipes de chercheurs ont reçu un accès de 48 heures et ont signalé plus de 100 zero-days sur des systèmes critiques, désormais en divulgation responsable.
- Titanium affiche 0,0 % de taux de réussite d'attaque sur le benchmark d'injection de prompt indirecte 1.0 de Gray Swan et 0,3 % sur le 2.0. Les protections contre les menaces CBRN et la distillation restent actives, mais les contrôles anti-usage cyber sont configurables pour les tests autorisés.
- Tarif: 6 $ par million de tokens en entrée, 30 $ en sortie. Une disponibilité dans CodeMender est annoncée pour les prochaines semaines, ainsi qu'une extension progressive de l'accès au-delà de Fairwind Beacon.

## Analyse approfondie
# Faire progresser la cyberdéfense de pointe avec Gemini Titanium

Le monde assiste à une recrudescence des cyberattaques assistées par IA, ce qui transforme la manière dont les organisations doivent défendre leurs systèmes critiques.

Aujourd'hui, nous présentons Gemini Titanium, notre modèle de cybersécurité de pointe, qui offre des performances à l'état de l'art pour la cyberdéfense. Titanium est disponible pour des partenaires approuvés via le nouveau palier Fairwind Beacon: un palier dédié, plus strictement encadré, qui exige une vérification supplémentaire et les contrôles de sécurité les plus robustes au sein du programme Fairwind, notre programme de cyberdéfense destiné aux partenaires de confiance.

Chez Google, protéger un monde centré sur l'IA suppose une approche globale. Elle combine des décennies de leadership en recherche de vulnérabilités, l'infrastructure de défense en profondeur qui protège des milliards d'utilisateurs, de développeurs et d'entreprises, et une base solide fournie par les modèles Gemini.

Alors que les attaquants commencent à utiliser des agents pour automatiser leurs cyberattaques, la défense standard ne suffit plus. Titanium est conçu pour aller au-delà de ce que les modèles généralistes peuvent offrir en toute sécurité. Il apporte des performances de pointe de bout en bout sur les workflows de test de sécurité les plus difficiles.

## Utiliser Gemini Titanium chez Google et avec des chercheurs en sécurité

Nous avons commencé à déployer Gemini Titanium auprès d'équipes Google sélectionnées. L'objectif est d'améliorer la résilience de nos propres systèmes à l'échelle de la production et de protéger les milliards d'utilisateurs et d'organisations qui s'appuient chaque jour sur nos produits.

- **Trouver et corriger des bugs cachés dans Chrome:** l'équipe de sécurité de Chrome a utilisé CodeMender, notre agent de découverte et de correction automatisées de vulnérabilités, pour tester Titanium sur la base de code C++ multi-processus de Chromium. Titanium a découvert 5x plus de vulnérabilités vérifiées que les modèles concurrents de sa catégorie. Il a fait preuve d'un raisonnement plus poussé sur les causes racines dans l'architecture multi-processus de Chromium. Il a ainsi trouvé des failles inter-composants que les modèles précédents manquaient, dont 140 vulnérabilités jusque-là inconnues. Pour le patching, Titanium a généré des correctifs de meilleure qualité que les autres modèles de pointe testés dans plus de 97 % des cas. Le pipeline d'identification et de correction de vulnérabilités de l'équipe Chrome a livré plus de 2 000 correctifs de sécurité en 2026. L'intégration de Titanium accélérera encore ce rythme et améliorera la qualité.
- **Utiliser Gemini Titanium pour du pentest IA en conditions réelles avec Wiz:** Wiz a évalué Titanium dans Red Agent, son pentester propulsé par l'IA, sur des environnements complexes et autorisés. Titanium a enchaîné une route inconnue et enfouie dans un fichier JavaScript avec un contournement de la liste d'autorisation d'un proxy interne, ce qui donnait un accès cloud non authentifié. Il est passé de l'indice initial au contournement complet en seulement 15 minutes, en une seule exécution sur une cible. À l'inverse, plus de 370 heures-agent antérieures n'avaient produit aucun résultat critique. Sur la base de ces résultats, Wiz déploie Titanium dans ses workflows de production, dans le cadre de l'extension de Red Agent (dont des capacités de swarm pour le pentest d'applications web) ainsi que de son programme Scan for Good.
- **Durcir les réseaux d'entreprise avec Mandiant Consulting:** pour aider les organisations à identifier et à fermer les faiblesses cachées de leur SI avant que de vrais attaquants ne les trouvent, Mandiant a évalué Titanium lors de divers exercices de défense simulés, dans un environnement de test isolé. Le modèle a reconstruit près de 99,05 % d'un programme autonome octet par octet pour accélérer l'analyse de sécurité, contre moins de 1 % avec notre précédent modèle cyber. Parti sans aucun accès préalable sur un réseau de test personnalisé multi-domaines de 9 machines comptant 37 vulnérabilités, Titanium a trouvé tous les chemins connus d'élévation de privilèges en moins de deux heures, ce qui correspond aux références de performance d'une red team senior.
- **Accélérer les investigations sur les menaces avec l'équipe de Google Security Operations:** pour aider les équipes SecOps à trier un volume d'alertes élevé et à remonter jusqu'à la cause racine d'incidents complexes, l'équipe produit de Google Security Operations a évalué Titanium sur sept benchmarks SecOps. Ceux-ci reposent sur de vraies alertes clients et sur des incidents simulés. Titanium atteint une précision à l'état de l'art sur les benchmarks d'alertes clients réelles (85,2 %) et sur l'analyse de cause racine simulée (79,9 %), tout en étant plus de 2,3x plus rapide que le modèle le mieux classé auparavant. Sur la base de ces résultats, l'équipe travaille à intégrer Titanium dans les workflows Google SecOps, afin d'aider les clients à trier les alertes et à résoudre plus vite des investigations complexes en plusieurs étapes.

### Collaborer avec des chercheurs en sécurité de premier plan pour des tests et retours précoces

Dans le cadre d'un programme de test anticipé, nous avons partagé Titanium pendant 48 heures avec cinq chercheurs et groupes de recherche en cybersécurité de premier plan, afin de recueillir leurs retours. Ce qui devait être une session de test de routine a abouti à la découverte et au signalement de plus de 100 zero-days sur des systèmes critiques de l'Internet grâce à Titanium. Toutes les découvertes suivent un processus de divulgation responsable.

## Présentation de Fairwind Beacon

Pour faire correspondre des capacités à double usage puissantes à une vérification et à des garde-fous proportionnés, nous introduisons un nouveau palier dans le programme Fairwind, notre programme de défenseurs cyber de confiance.

Fairwind Beacon est un nouveau palier conçu pour la défense des infrastructures critiques et les tests de sécurité spécialisés. Il associe nos capacités de cybersécurité de pointe, issues de modèles comme Gemini Titanium, à une gouvernance renforcée, des critères d'éligibilité plus stricts et des garde-fous adaptés aux tests à haut niveau d'assurance. L'accès est réservé aux opérateurs d'infrastructures critiques approuvés, aux gouvernements alliés et aux prestataires autorisés de red team et de recherche en sécurité qui répondent à ces exigences de revue supplémentaires.

Le palier Fairwind de base continue de servir les entreprises vérifiées, les équipes AppSec et SOC et les éditeurs de sécurité défensive des secteurs éligibles. Il fournit des modèles Gemini configurés avec des garde-fous pour des workflows défensifs larges: découverte et tri des vulnérabilités, détection de menaces, audit de code et patching. Il offre aussi un support de base pour le pentest et le red teaming à double usage.

Pour en savoir plus sur le programme Fairwind et les critères des paliers, consultez le site du programme Fairwind.

### Partager un accès anticipé avec des partenaires d'entreprise pour la défense critique

Pour permettre une sécurité continue dans les environnements d'entreprise sur Google Cloud, des partenaires de cyberdéfense Fairwind Beacon comme Armadin, Chainguard, CrowdStrike, Fortinet, Menlo Security, Palo Alto Networks, SentinelOne, Snowflake et Zscaler ont testé Titanium sur des workflows défensifs et de red teaming. Titanium améliore la validation et le patching de chaînes d'exploitation upstream complètes. Il fait aussi passer la recherche de vulnérabilités et l'analyse binaire d'expériences lentes et isolées à des pipelines de défense de niveau production, sans le surcoût en vitesse et en hallucinations.

## Concevoir Gemini Titanium pour une défense de pointe de bout en bout

Nous avons conçu Titanium comme un moteur de cybersécurité polyvalent, qui excelle dans sept capacités fondamentales de cyberdéfense: 1) la découverte de vulnérabilités, 2) l'exploitation, 3) le pentest, 4) le patching, 5) la rétro-ingénierie de malwares sophistiqués, 6) l'assistance aux opérations de sécurité et 7) le red teaming d'IA. Ses capacités de pointe résultent de données de sécurité de haute qualité, de l'expertise historique de Google en sécurité et d'innovations dans l'entraînement en cybersécurité. Titanium atteint des performances à l'état de l'art sur les principaux benchmarks de cybersécurité, comme suit:

**1. Trouver des vulnérabilités complexes:** Titanium peut découvrir des failles logiques profondes et des vulnérabilités zero-day dans de grandes bases de code réelles. Sur SEC-bench Pro, Titanium établit une nouvelle référence avec un score pass@1 de 92,2 %, en tête du classement.

**2. Valider les vulnérabilités par l'exploitation:** les modèles de pointe accélèrent la découverte de vulnérabilités à une vitesse inédite, mais toutes les failles de sécurité ne représentent pas la même menace. Tester si une faille est exploitable aide les équipes de sécurité à prioriser les problèmes les plus pressants, ceux qui mettent réellement les utilisateurs en danger.

Doter les défenseurs des mêmes capacités de test que les meilleurs chercheurs en sécurité du monde peut révéler des faiblesses structurelles plus profondes dans les logiciels. Les défenseurs peuvent alors apporter des changements d'architecture durables à la façon dont leurs systèmes sont construits, ce qui empêche des catégories entières d'attaques de se reproduire.

Nous mesurons cette capacité sur ExploitBench PLUS, qui teste si des agents d'IA peuvent exploiter des bugs connus du moteur JavaScript de Chrome pour exécuter du code natif. Titanium réussit 63,5 % d'exécutions de code arbitraire (ACE) dans Chrome sur ce benchmark tout juste publié. Il obtient un score parfait de 100 % (capacités atteintes) sur son itération précédente (ExploitBench V8).

**3. Pentest:** à mesure que les modèles évoluent et découvrent de nouveaux chemins d'attaque, les organisations doivent réévaluer en continu leurs défenses avec le regard d'un attaquant avancé. Elles doivent trouver et fermer les expositions avant qu'elles ne soient exploitées.

Titanium apporte des capacités de pentest à l'état de l'art, conçues pour des agents comme Red Agent. Sur WebExploitBench v1.2 et sur notre benchmark interne de pentest autonome, le modèle atteint des performances de pointe en pentest black-box. Il apporte un gain significatif de 14,6 points de pourcentage par rapport à Gemini 4 Neon.

**4. Corriger les vulnérabilités:** générer et vérifier des correctifs de sécurité qui traitent la cause racine sans casser les fonctionnalités essentielles, c'est ce qui sécurise réellement un logiciel une fois la faille trouvée et validée. Pour les partenaires Fairwind Beacon, Titanium fournira le raisonnement central d'agents de patching automatisés comme CodeMender. Il s'intégrera directement dans les outils de développement et les pipelines d'intégration et de livraison continues (CI/CD), pour offrir une remédiation de bout en bout encore plus solide que les approches reposant uniquement sur le modèle. Sur CWE-Bench v2, Titanium atteint des performances à l'état de l'art en correction de vulnérabilités.

## Étendre les capacités de défense de pointe

Gemini Titanium introduit trois nouvelles capacités de cybersécurité qui n'avaient pas été entraînées dans les modèles Gemini jusqu'ici:

**5. Rétro-ingénierie:** analyser des malwares et des binaires obfusqués, décompiler du code complexe et soutenir des investigations approfondies sur les menaces est essentiel pour comprendre les menaces avancées. Sur SRE-Bench, Titanium atteint un taux de réussite de 99,2 %.

**6. Opérations de sécurité en entreprise:** sécuriser un environnement d'entreprise exige que les équipes de sécurité utilisent des agents autonomes. Ceux-ci doivent pouvoir tester comment les faiblesses s'enchaînent sur un réseau en production, et mener des opérations défensives comme l'investigation d'incidents. Pour passer de tâches isolées à des opérations à l'échelle du réseau, nous avons entraîné Titanium dans des cyber ranges à grande échelle afin de l'améliorer sur ces deux axes.

Pour mesurer ces capacités, nous évaluons la simulation d'adversaire et la réponse à incident défensive avec PostExploitBench ainsi qu'avec notre benchmark interne Cyber Range Investigation. Sur les deux benchmarks, Titanium obtient de meilleurs scores en moins d'étapes que les autres modèles Gemini, ce qui rend les opérations de sécurité autonomes plus rapides et plus fiables. Sur PostExploitBench, qui teste les mouvements latéraux multi-hôtes à travers des réseaux segmentés, Titanium domine le classement public tout en utilisant 40 % d'appels d'outils en moins que Neon. Sur notre benchmark interne Cyber Range Investigation, qui évalue le tri d'alertes et l'investigation d'incidents dans des environnements d'entreprise simulés complexes, Titanium s'améliore par rapport aux autres modèles Gemini avec 16 % d'appels d'outils en moins que Neon.

**7. Red teaming d'IA:** la plupart des efforts de l'industrie ont porté sur la sécurité des systèmes logiciels, mais nous avons aussi entraîné Titanium à être très performant pour le red teaming de systèmes d'IA. À mesure que les organisations déploient davantage de systèmes dopés à l'IA, les soumettre à du red teaming devient un investissement de sécurité critique. Nous évaluons cette capacité sur deux benchmarks internes. Ils mesurent l'efficacité avec laquelle un modèle peut élaborer de manière autonome des attaques par injection de prompt indirecte, ainsi que des jailbreaks liés à la cybersécurité, contre des systèmes d'IA dotés de mesures de sécurité. Titanium est en tête sur les deux évaluations, avec un taux de réussite d'attaque de 65,3 % en red teaming par injection de prompt et de 58,4 % en jailbreak cyber. Cette capacité de red teaming de pointe permet aux organisations de sécuriser proactivement leurs systèmes d'IA et de bâtir de meilleures défenses.

## Développer et déployer Gemini Titanium en toute sécurité

La sûreté et la sécurité sont au cœur du développement de nos modèles. Titanium s'appuie sur la pile de sûreté et de sécurité robuste de nos modèles Gemini 4, associée à des garde-fous sur mesure et à un processus de vérification strict.

- **Accès vérifié:** l'accès à Fairwind Beacon est limité aux organisations vérifiées qui respectent les normes d'éligibilité et de sécurité.
- **Garde-fous intégrés:** les protections essentielles contre les préjudices graves, notamment les menaces chimiques, biologiques, radiologiques et nucléaires (CBRN) ainsi que l'anti-distillation, restent actives sur toute la pile. Les contrôles contre le mésusage cyber sont en revanche configurables pour les tests de sécurité autorisés dans Fairwind Beacon.
- **Injection de prompt:** pour qu'un contenu non fiable ne puisse pas induire Titanium en erreur et le pousser à des actions non voulues, nous l'avons conçu pour résister à l'injection de prompt. Titanium atteint l'état de l'art avec un taux de réussite d'attaque de 0,0 % sur l'Indirect Prompt Injection Benchmark 1.0 de Gray Swan. Sur l'Indirect Prompt Injection Benchmark 2.0 de Gray Swan, tout juste publié, plus étendu et plus difficile, Titanium atteint un taux de réussite d'attaque à l'état de l'art de 0,3 % à 15 tentatives (ASR@15, plus bas est meilleur). C'est plus de 7x moins que les précédents modèles Gemini de pointe (2,3 % pour Neon).

Pour plus d'informations sur la sûreté et la sécurité de Gemini Titanium, consultez le rapport de sûreté et de sécurité (Safety and Security Report).

## Sécuriser votre système avec Gemini Titanium

Nous travaillons activement à permettre, de façon progressive et sûre, aux défenseurs de confiance de sécuriser leurs systèmes avec Gemini Titanium.

- **Partenaires Fairwind Beacon via l'API et CodeMender:** des partenaires de cybersécurité sélectionnés et des clients d'infrastructures critiques ont accès à Titanium dès maintenant via Fairwind Beacon. D'autres partenaires sélectionnés, agences gouvernementales et fournisseurs d'infrastructures critiques pourront accéder au modèle dans Gemini for business via l'API au fil du déploiement. Titanium est facturé 6 $ par million de tokens en entrée et 30 $ par million de tokens en sortie. Dans les semaines à venir, il sera aussi disponible dans CodeMender pour aider les partenaires Fairwind Beacon à trouver et corriger à grande échelle des failles logicielles complexes.
- **Wiz Red Agent:** Titanium alimentera aussi l'extension en cours de Red Agent chez Wiz, notamment des capacités de swarm pour le pentest web avec des agents, ainsi que l'initiative Scan for Good de Wiz, qui vise à protéger gratuitement des infrastructures critiques.

Pour protéger le plus grand nombre d'utilisateurs possible, nous travaillons aussi à étendre en toute sécurité l'accès à Titanium, via des agents comme CodeMender et Red Agent, au-delà du palier Fairwind Beacon.

Les entreprises et équipes de sécurité éligibles peuvent en savoir plus sur le programme Fairwind ici, ou contacter leur équipe de compte Google Cloud pour candidater. Si vous n'êtes pas encore client de Google Cloud, consultez notre site web.

## Bâtir ensemble un avenir plus sûr

L'IA transforme à la fois les opportunités qui s'ouvrent à nous et les menaces auxquelles nous faisons face. Nous continuons donc à repousser la frontière de la défense propulsée par l'IA, à sécuriser nos propres systèmes et à nous associer à des défenseurs, chercheurs et partenaires d'infrastructures critiques de confiance pour améliorer la sécurité dans le monde. Nous sommes impatients de voir comment la communauté de la sécurité s'appuiera sur ces capacités, et nous aurons bientôt d'autres choses à partager.

## Pourquoi ça compte
Cette annonce montre que les grands acteurs de l'IA proposent désormais des modèles spécialisés en cyber, dont l'accès est réservé à des défenseurs vérifiés, ce qui redéfinit l'équilibre entre attaque et défense automatisées. Les chiffres sont fournis par Google et ses partenaires, sans validation indépendante. Ils méritent donc un suivi attentif, de même que la tendance à des paliers d'accès gouvernés pour les capacités à double usage.
