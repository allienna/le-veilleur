---
title: "Transforming raw NMR spectra into precise molecular structures"
date: 2026-12-25
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fresearch.google%2Fblog%2Ftransforming-raw-nmr-spectra-into-precise-molecular-structures%2F%3Futm_source=tldrai/1/010001a2a8896d05-ddea4fa2-553f-49c5-8393-186f4e282220-000000/bPhP7FrqDinnjwV9TXmLXILeQ8q1iuRmt0I8f7-WuAI=452"
canonical_url: "https://research.google/blog/transforming-raw-nmr-spectra-into-precise-molecular-structures/"
authors: ["Hadi Tavassol", "Eric First"]
keywords: ["spectroscopie RMN", "élucidation de structures moléculaires", "systèmes multi-agents", "découverte de médicaments", "chimie computationnelle", "Google Research"]
theme: "IA"
tone: "research"
used_in: ["2026-12-25"]
---

## Résumé
Google Research présente un système d'IA agentique, guidé par des scientifiques, qui déduit des structures moléculaires à partir de spectres RMN bruts. Il combine des outils de chimie à base de règles, du machine learning 3D et une équipe d'agents collaboratifs qui simulent, critiquent et classent les structures candidates. Sur un benchmark de 20 problèmes, il en résout correctement 95 %, soit près du double de la baseline à agent unique, et surpasse les modèles de pointe testés.

## Points clés
- Le problème inverse est difficile : une même formule moléculaire peut correspondre à des millions de structures, et les pics qui se chevauchent compliquent la lecture des spectres.
- L'approche repose sur cinq piliers : contraintes chimiques automatisées, simulation itérative multicouche, revue contradictoire par des agents, juges de raisonnement chimique et atelier interactif.
- Le système fonctionne sans consulter de bases de données externes et produit une liste classée de candidats, avec une stéréochimie 3D proposée et une piste de preuves auditable.
- Le benchmark reste petit (20 composés tirés de NMRBank), et la moitié a été choisie parmi les problèmes difficiles pour l'agent unique Gemini 4 Argon, ce qui pèse sur la comparaison avec cette baseline.
- Selon les auteurs, le système peut être reconstruit en fournissant le rapport technique à Google Antigravity et en lançant Teamwork.

## Analyse approfondie
**Transformer des spectres RMN bruts en structures moléculaires précises**

23 décembre 2026

Hadi Tavassol, chercheur invité (Visiting Faculty Researcher), et Eric First, ingénieur logiciel, Google Research

Nous présentons un système d'IA guidé par des scientifiques qui combine la chimie à base de règles, le machine learning 3D et le harness multi-agents `/teamwork` d'Antigravity pour décoder des spectres RMN bruts en structures moléculaires précises.

Dans le développement pharmaceutique, la synthèse chimique et la science des matériaux, les propriétés physiques, électroniques et biologiques d'un composé dépendent entièrement de sa structure moléculaire bidimensionnelle (2D) et de sa forme tridimensionnelle (3D) exactes. Même des variations mineures, comme une seule liaison mal placée ou un stéréocentre inversé, peuvent transformer un candidat thérapeutique en composé inactif et faire perdre des années de travail en laboratoire.

Comme des formes moléculaires différentes peuvent partager exactement la même masse et la même formule chimique, les scientifiques utilisent la spectroscopie par résonance magnétique nucléaire (RMN) pour cartographier leurs véritables structures. La spectroscopie RMN consiste à placer des molécules dans un champ magnétique intense et à mesurer la façon dont leurs noyaux atomiques absorbent et réémettent de l'énergie radiofréquence, ce qui révèle l'environnement chimique précis et les connexions de chaque atome. Convertir des données RMN brutes en une structure moléculaire 3D définitive est essentiel pour la synthèse chimique, la découverte de médicaments et les laboratoires automatisés : à mesure que les laboratoires fabriquent rapidement de nouveaux médicaments, des analyses RMN rapides et très précises deviennent indispensables pour vérifier les structures candidates.

Cependant, remonter des données RMN expérimentales jusqu'à la structure exacte d'une molécule est difficile : une seule formule moléculaire peut correspondre à des millions de structures possibles, et le chevauchement des pics transforme souvent un spectre en un puzzle complexe et encombré. Pour les molécules structurellement complexes, même des chimistes expérimentés ont souvent besoin d'expériences RMN 2D supplémentaires et chronophages, au-delà des spectres 1D de routine. La comparaison de spectres simulés avec les données RMN 1D ¹H et ¹³C mesurées peut aider à prédire, classer et résoudre un grand nombre de ces structures avec moins de temps d'instrument et d'effort. Pour les isomères proches qui subsistent, des spectres RMN 2D simulés peuvent localiser les pics croisés (cross-peaks) censés les départager, et ainsi guider une expérience 2D complémentaire ciblée.

Pour relever ce défi, nous présentons dans « Chemically Grounded Agentic Molecular Structure Elucidation from Experimental NMR Data » un système d'IA d'élucidation RMN qui combine des outils de chimie à base de règles, du machine learning 3D et des agents d'IA collaboratifs pour transformer des spectres RMN bruts en structures moléculaires précises. Sur un test de chimie exigeant de 20 problèmes, notre système a correctement résolu 95 % des structures moléculaires, soit près du double de la baseline à agent unique, et a surpassé les modèles d'IA de pointe (frontier).

### Les limites de la prédiction directe

Les modèles de prédiction directe, qui produisent une structure en une seule passe non vérifiée, peinent sur les problèmes RMN les plus difficiles : des isomères proches peuvent sembler presque identiques, et les petites différences entre leurs pics spectraux sont facilement masquées par les erreurs de prédiction ou le chevauchement des signaux.

### Un système à cinq piliers

Le système agentique d'élucidation RMN fonctionne de manière entièrement autonome, sans consulter de bases de données externes. Il repose sur une conception guidée par des scientifiques et articulée autour de cinq piliers clés pour éliminer les erreurs :

1. **Contraintes chimiques** : à l'aide d'outils de programmation automatisés, le système vérifie constamment que chaque molécule proposée est chimiquement viable et respecte les lois fondamentales de la structure et de la géométrie 3D, en imposant des contraintes qui empêchent les configurations invalides.

2. **Boucle de simulation** : une équipe d'agents spécialisés mène plusieurs cycles de tests sur des dizaines à des centaines de candidats (agencements 2D et formes 3D). À chaque cycle, les agents utilisent un simulateur multicouche (combinant principes physiques, outils de chémoinformatique, bibliothèques de code scientifique et modèles neuronaux publiés en accès ouvert, à savoir NMRNet, construit sur Uni-Mol) pour prédire les spectres RMN de chaque candidat et noter leur degré de correspondance avec les données expérimentales.

3. **Revue contradictoire** : une équipe de revue adversariale, c'est-à-dire un groupe spécialisé d'agents d'IA qui contestent et mettent à l'épreuve les formes moléculaires proposées, recherche toute discordance entre les données simulées et les données réelles. Lorsqu'elle repère une erreur, elle la signale immédiatement, apporte des corrections ciblées aux liaisons chimiques ou à la forme 3D, puis renvoie le candidat dans la boucle pour un nouveau test.

4. **Juges de raisonnement chimique** : avant de conclure, des juges effectuent des vérifications finales strictes qui tiennent compte de la symétrie moléculaire, du chevauchement des signaux et des conditions de laboratoire. Il en résulte une liste classée de structures candidates, avec une stéréochimie 3D proposée, étayée par une piste de preuves auditable.

5. **Atelier interactif** : construit avec Gemini 4 Argon, il permet aux chimistes d'explorer les spectres, de tester leurs propres structures et de comparer côte à côte des candidats proches. Il se concentre directement sur les caractéristiques structurales et les pics RMN précis qui distinguent des isomères d'apparence similaire, et montre clairement pourquoi un candidat est mieux classé qu'un autre.

Le système agentique réunit des contrôles chimiques déterministes, une simulation RMN informée par la physique et des juges de raisonnement chimique au sein d'un atelier interactif destiné aux scientifiques. Les chimistes peuvent y comparer des structures similaires (*l'exemple illustré montre C₁₃H₁₂N₂O₄ dans CDCl₃*) et mettre au jour les caractéristiques décisives des candidats retenus.

### Évaluation

Nous avons comparé le système agentique (équipe d'agents Gemini 4 Argon), Gemini 4 Argon en agent unique, OpenAI GPT-6-Astra, Gemini 4 Carbon, Claude Opus 5.5 et Gemini 4 Neon sur un benchmark expérimental d'élucidation de 20 composés. Pour chaque problème, les modèles devaient déterminer la structure moléculaire exacte à partir de la formule chimique et des données RMN de laboratoire. Le benchmark comprenait 20 problèmes sélectionnés dans la base publique NMRBank (dont 18 figurent dans le jeu de test mis de côté (held-out) de NMRGym), vérifiés par rapport à leurs articles sources sur PubMed Central. La moitié a été choisie dans le sous-ensemble qui s'était révélé difficile pour l'agent unique (Gemini 4 Argon), l'autre moitié tirée au hasard parmi les problèmes restants.

Au lieu de renvoyer une seule réponse finale, les systèmes d'IA produisaient une liste classée des solutions les plus probables : « Rank 1 » désigne la meilleure proposition, « Rank 2 » la deuxième et « Rank 3 » la troisième. Un résultat de « 100 % de précision parmi les trois premiers candidats » signifie que la bonne structure chimique figurait toujours dans les trois premières propositions.

Pour mesurer la similarité structurale entre la molécule prédite par un modèle et la molécule correcte, nous avons utilisé le score Mean Morgan Tanimoto, qui consiste en :

*[Note de traduction : la définition du score, annoncée ici, ne figure pas dans le contenu source fourni, pas plus que le détail chiffré des résultats.]*

Les équipes d'agents ont fait preuve d'une précision et d'une fidélité structurale exceptionnelles sur les 20 défis du benchmark.

### Reproduire le système

Vous pouvez régénérer ce système sur votre propre ordinateur, même avec une expérience minimale du code, en fournissant notre rapport technique d'accompagnement à Google Antigravity et en lançant Teamwork. À partir de vos données RMN expérimentales, prédisez des structures, explorez les isomères proches et les différences structurales subtiles, et simulez côte à côte les réponses RMN 1D et 2D. Dans l'atelier interactif, vous pouvez aussi saisir ou modifier des molécules personnalisées sous forme de chaînes SMILES pour tester directement des hypothèses concurrentes.

Pour garantir une mise en place fiable avant l'analyse de votre premier spectre, Teamwork associe des agents constructeurs spécialisés à un vérificateur indépendant qui contrôle à la fois la chimie et le code. Le simulateur RMN démarre immédiatement sur un ordinateur portable standard grâce à la physique intégrée, et vous pouvez y substituer des modèles neuronaux 3D ouverts ou d'autres prédicteurs selon vos besoins. Pour un accompagnement pas à pas, les informations supplémentaires du rapport fournissent des prompts prêts à l'emploi, une checklist de contrôle qualité et des tests automatisés pour vous aider à utiliser le pipeline de manière fiable dans vos travaux scientifiques.

### Perspectives

Déterminer la structure exacte d'une molécule isolée n'est que la première étape vers la conception de nouveaux médicaments et de matériaux fonctionnels. La prochaine frontière consiste à comprendre comment une molécule conçue dans un but précis s'arrime (docking), se déforme et interagit avec des protéines et d'autres biomolécules dans un environnement vivant.

Étendre les workflows agentiques itératifs à ces structures ciblées et à leurs partenariats biomoléculaires promet de réduire considérablement les erreurs d'interprétation et d'apporter une fiabilité nouvelle à la manière dont les scientifiques observent les molécules en action. Dans des systèmes biologiques dynamiques, saturés de milliers de signaux qui se chevauchent, saisir ces interactions reste un défi scientifique redoutable, qui exige un partenariat étroit et automatisé entre expérience physique et calcul intelligent.

*Nous tenons à remercier Shashir Reddy, Wujing Xian, Jane Shapiro, Sarvesh Bhardwaj, Yajit Jain, MohammadHossein Bateni, Vincent Cohen-Addad, Lalit Jain, Ruijie (Kelly) Zhang, Josh Abramson et Vahab Mirrokni pour leurs contributions majeures, leurs éclairages techniques et leur soutien constant tout au long de ce projet.*

## Pourquoi ça compte
Cette publication illustre comment l'orchestration multi-agents, associée à des vérifications déterministes et à une revue contradictoire, peut améliorer nettement les résultats sur un problème scientifique par rapport à un agent unique. Les chiffres, issus des auteurs sur un benchmark de seulement 20 composés, restent toutefois à confirmer à plus grande échelle.
