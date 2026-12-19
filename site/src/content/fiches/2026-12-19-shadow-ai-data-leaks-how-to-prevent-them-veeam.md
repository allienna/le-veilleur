---
title: "Shadow AI Data Leaks & How to Prevent Them | Veeam"
date: 2026-12-19
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.veeam.com%2Fblog%2Fshadow-ai-data-leaks-and-how-to-prevent-them.html%3Futm_source=tldrit/1/010001a289504bd3-7ad1df0c-5b1a-4dfa-a537-e5665d2575d7-000000/Uz7-kjTapvfn0dv9WcU3D4DWfGjvytuKI6Ine0ywLhQ=452"
authors: ["Veeam"]
keywords: ["shadow AI", "fuite de données", "DSPM", "DLP", "agents IA", "gouvernance des données"]
theme: "Sécurité"
tone: "opinion"
used_in: ["2026-12-19"]
---

## Résumé
Le shadow AI, c'est-à-dire l'usage d'outils, d'applications ou d'agents IA avec des données d'entreprise sans validation de l'IT ou de la sécurité, est quasi universel. Il provoque des fuites que les outils DLP, réseau et endpoint, conçus avant l'IA générative, ne savent pas détecter (trafic HTTPS chiffré, domaines de confiance, copier-coller). Veeam soutient que le playbook habituel (découvrir, classifier, bloquer, inspecter) ne suffit pas, car il n'agit qu'au moment de l'usage. Il recommande de gouverner les données elles-mêmes, en production comme dans les sauvegardes, via le DSPM, avant qu'une IA ne puisse les atteindre. L'article est publié par un éditeur qui promeut ses propres produits.

## Points clés
- 95 % des organisations savent que leurs employés utilisent des outils IA non approuvés. Selon l'étude IBM 2025, une organisation sur cinq a subi une brèche liée au shadow AI, et seules 37 % ont des politiques pour gérer l'IA ou détecter le shadow AI.
- Les organisations très exposées au shadow AI ont payé en moyenne 670 000 $ de plus par brèche.
- Trois angles morts expliquent la difficulté de détection : le trafic navigateur chiffré, les domaines de confiance (IA embarquée dans des SaaS approuvés) et le presse-papiers.
- Le playbook standard (découvrir, classifier, bloquer, inspecter) agit au moment de la soumission. Il ne dit rien des données sensibles que les agents ou l'IA embarquée peuvent atteindre directement.
- Le cadre proposé est : découvrir et classifier, gouverner les accès (agents et comptes de service inclus), inspecter ce qui atteint l'IA, puis récupérer proprement. Seuls 40 % des responsables sont très confiants dans leur capacité à isoler et annuler précisément une défaillance d'IA agentique.
- Le DSPM, associé aux sauvegardes (acquisition de Securiti AI par Veeam), permet de couvrir production et backups.

## Analyse approfondie
## **Points clés à retenir**

- Le shadow AI fait fuiter des données sensibles dans le travail quotidien, par exemple en collant des notes de réunion dans un chatbot, sur des canaux que la plupart des outils DLP, réseau et endpoint n'ont jamais été conçus pour inspecter.
- Une organisation sur cinq interrogée dans l'étude 2025 d'IBM sur les brèches a fait remonter une brèche jusqu'au shadow AI, et les organisations où le shadow AI est très présent ont payé en moyenne 670 000 $ de plus par brèche.
- Découvrir et bloquer les applications IA non autorisées est le minimum syndical. Cela contrôle quels outils les gens utilisent, pas quelles données sensibles un outil ou un agent IA peut atteindre.
- Pour colmater la fuite, il faut découvrir, classifier et gouverner les données sensibles dans les systèmes de production et les sauvegardes avant que tout système d'IA n'y touche.

Quelque part dans votre organisation, en ce moment même, quelqu'un colle une liste de clients dans un chatbot pour la mettre au propre. Cette personne n'est pas imprudente : elle essaie simplement d'avancer plus vite dans sa journée.

Le shadow AI est l'utilisation d'outils, d'applications ou d'agents IA avec des données d'entreprise, sans l'approbation ni la supervision des équipes IT et sécurité. Le problème est quasi universel. Le rapport Data & AI Trust Gap de Veeam a constaté que 95 % des organisations savent que leurs employés utilisent des outils IA non approuvés, et les dégâts apparaissent déjà dans les données d'incidents. Dans le Cost of a Data Breach Report 2025 d'IBM, une organisation sur cinq a signalé une brèche due au shadow AI, et seules 37 % ont des politiques pour gérer l'IA ou détecter le shadow AI.

Blâmer les employés passe à côté du sujet. Les outils DLP, réseau et endpoint que la plupart des équipes de sécurité exploitent ont été conçus avant l'IA générative, et ils n'ont aucune notion de fenêtre de prompt ni d'événement de collage dans un navigateur. Des données sensibles peuvent donc sortir par un comportement qui ressemble à du travail ordinaire.

La suite explique pourquoi cette fuite est si difficile à repérer, où s'arrête le playbook standard et comment combler l'écart.

## Qu'est-ce que le shadow AI ?

Le shadow AI recouvre tout usage de l'IA qui échappe à la revue de l'IT et de la sécurité alors que des données d'entreprise sont en jeu. Il se propage vite pour une raison simple : les outils sont utiles, souvent gratuits, et à un onglet de navigateur de distance. Personne ne crée un ticket pour essayer un chatbot, et comme seules 25 % des organisations donnent à tous leurs employés l'accès à des outils IA approuvés, les outils non approuvés comblent le vide.

Le shadow AI prend généralement l'une de ces trois formes :

- **Outils grand public non autorisés :** chatbots publics, assistants d'écriture IA et extensions de navigateur adoptés par les employés de leur propre initiative, souvent avec des comptes personnels.
- **IA embarquée dans des applications approuvées :** des plateformes SaaS déjà validées qui ont discrètement ajouté des assistants IA ou des fonctions d'agents, parfois activés par défaut.
- **Agents IA et plugins :** des outils qui se connectent aux systèmes internes et récupèrent, résument ou exploitent des données sans qu'un humain tape un prompt.

La troisième forme mérite le plus d'attention. Un agent disposant d'un large accès peut atteindre bien plus de données que n'en collerait jamais un employé.

### Shadow AI vs shadow IT

On confond souvent les deux, mais le risque fonctionne différemment. Le shadow IT concerne des applications ou appareils non autorisés qui se connectent à votre environnement ; les équipes de sécurité traquent donc les installations, les domaines inconnus et le matériel pirate. Avec le shadow AI, le risque est que des données sensibles sortent par un comportement qui ressemble à de la productivité ordinaire : coller des notes, téléverser un tableur ou poser une question. C'est pourquoi le playbook du shadow IT ne couvre qu'une partie du problème, et pourquoi il faut déplacer le focus de l'application vers la donnée.

## Pourquoi les fuites de données par shadow AI sont difficiles à détecter

Le shadow AI est difficile à détecter parce que la plupart des outils de sécurité ont été conçus pour surveiller des fichiers, des domaines et des appareils, alors que le shadow AI fait circuler les données dans des conversations. Un prompt n'est que du texte dans une fenêtre de navigateur, et pour un outil réseau ou endpoint, il ressemble rarement à un transfert de données.

Trois angles morts font l'essentiel des dégâts :

- **Trafic navigateur chiffré :** une session avec un chatbot public ressemble à une navigation HTTPS ordinaire, donc l'inspection réseau n'a rien à signaler. Même quand des contrôles d'accès bloquent un outil sur les appareils de l'entreprise, les employés peuvent passer sur un téléphone ou un ordinateur personnel et continuer.
- **Domaines de confiance :** quand une application SaaS approuvée ajoute de l'IA embarquée, les requêtes passent par un domaine que vous avez déjà autorisé. Aucune alerte d'application non autorisée ne se déclenche, car sur le papier rien n'est non autorisé.
- **Le presse-papiers :** une grande partie des fuites par shadow AI passe par le copier-coller plutôt que par des téléversements de fichiers. Le DLP historique a été réglé pour attraper les pièces jointes et les transferts de fichiers, pas un paragraphe de données clients déposé dans une zone de prompt. C'est pourquoi les outils endpoint plus récents, conçus pour le shadow AI, surveillent spécifiquement l'activité du presse-papiers.

Le schéma est structurel. Les outils DLP, réseau et endpoint ont été conçus pour les lieux où les données vivaient autrefois, et le shadow AI vit ailleurs. Ajouter un filtre de plus en périphérie réduit l'écart, mais ne peut pas le combler à lui seul.

## Le playbook standard du shadow AI (et ses limites)

La plupart des recommandations sur le shadow AI aboutissent au même playbook en quatre étapes :

1. **Découvrir** quelles applications IA sont utilisées sur votre réseau, vos navigateurs et vos intégrations SaaS.
2. **Classifier** chacune comme autorisée, non autorisée ou pas encore examinée.
3. **Bloquer ou restreindre** les applications non autorisées.
4. **Inspecter** les prompts, téléversements et collages pour les usages que vous autorisez.

Toute équipe de sécurité a besoin de ces contrôles, et notre guide sur la détection et la gouvernance du shadow AI explique comment les mettre en place. Les quatre étapes sont cadrées sur le moment de l'usage, c'est-à-dire l'instant où quelqu'un tape, colle ou téléverse.

Cela laisse sans réponse une question en amont : les données sensibles qu'un outil ou un agent IA pourrait toucher ont-elles seulement été découvertes et classifiées au départ ? Le playbook suppose qu'une personne soumet sciemment des données, mais les agents et l'IA embarquée ne fonctionnent pas ainsi.

|  | **Contrôles standard du shadow AI** | **Gouvernance au niveau des données** |
|---|---|---|
| **Ce qui est surveillé** | Les applications IA et le moment de la soumission | Où vivent les données sensibles et qui ou quoi peut y accéder |
| **Quand ça agit** | Au moment du prompt, du collage ou du téléversement | Avant qu'un outil ou un agent IA n'atteigne les données |
| **IA embarquée dans des applications approuvées** | Souvent manquée, car le trafic passe par des domaines de confiance | Dans le périmètre, car la gouvernance suit la donnée |
| **Agents IA** | Limité, sans prompt à inspecter | Dans le périmètre, y compris les permissions des agents et comptes de service |
| **Copies de sauvegarde** | Hors périmètre | Dans le périmètre, comme les données de production |
| **Résultat** | Signale les fuites quand elles se produisent | Réduit la quantité de données sensibles exposées dès le départ |

## L'angle mort : gouverner la donnée avant qu'elle n'atteigne un outil IA

Presque aucune défense contre le shadow AI ne demande si les données sensibles présentes dans les bases de production, les applications SaaS, le stockage cloud ou les copies de sauvegarde ont été découvertes, classifiées ou gouvernées avant qu'un système d'IA puisse les atteindre.

Répondre à cette question devient plus urgent à mesure que l'IA passe du chat aux agents. Un agent connecté aux systèmes internes n'a pas besoin que quelqu'un colle des données dans une fenêtre de prompt : il peut extraire directement des enregistrements sensibles si le patrimoine de données sous-jacent n'est pas gouverné. Dans une étude Veeam menée en EMEA, 70 % des responsables IT, data et sécurité admettent que des workflows d'IA automatisés interagissent avec des données d'entreprise sensibles sans supervision complète.

### Où se place le DSPM

Le Data Security Posture Management (DSPM) est la couche conçue pour ce problème. Il découvre et classifie en continu les données sensibles dans les environnements cloud, SaaS et on-premises, puis montre qui et quoi peut y accéder, y compris les agents IA et les comptes de service. Au lieu d'attendre que des données sensibles apparaissent dans un prompt, le DSPM vous dit où se trouve déjà votre exposition.

Veeam ajoute une pièce supplémentaire : les sauvegardes. Avec son acquisition de Securiti AI, finalisée en décembre 2025, Veeam a réuni le DSPM et la résilience des données dans la DataAI Command Platform. La découverte et la classification des données sensibles peuvent ainsi couvrir ensemble les systèmes de production et les copies de sauvegarde. Les sauvegardes contiennent souvent des années d'enregistrements sensibles, donc les laisser hors de la gouvernance crée un angle mort à part entière. Securiti AI a aussi été nommé Leader et Fast Mover dans le GigaOm DSPM Radar 2026.

## Un cadre pratique : découvrir, gouverner, inspecter, récupérer

Gardez le playbook standard, puis entourez-le d'une séquence centrée sur la donnée. Voici la version complète :

1. **Découvrir et classifier :** trouvez les données sensibles sur l'ensemble du patrimoine, y compris applications SaaS, stockage cloud, systèmes on-premises et sauvegardes. On ne peut pas tenir les données à distance de l'IA si l'on ignore où elles se trouvent.
2. **Gouverner les accès :** décidez qui et quoi peut atteindre ces données, puis appliquez-le. Cela inclut les agents IA, les plugins et les comptes de service sur lesquels ils tournent, pas seulement les personnes.
3. **Inspecter ce qui atteint l'IA :** maintenez l'inspection des prompts, téléversements et collages pour les outils que vous autorisez. Une fois les deux premières étapes faites, beaucoup moins de données sensibles restent susceptibles de passer entre les mailles.
4. **Récupérer proprement :** prévoyez que quelque chose sera exposé ou modifié malgré tout, et soyez prêt à revenir en arrière avec précision. Dans le rapport Data & AI Trust Gap, seuls 40 % des responsables sont très confiants dans leur capacité à isoler et annuler précisément une défaillance d'IA agentique.

Veeam DataAI Agent Commander, désormais en accès anticipé, montre comment les trois dernières étapes s'articulent. Il détecte les agents cachés et le shadow AI et cartographie les données qu'ils peuvent atteindre. Il inspecte les prompts et les récupérations à la recherche de prompt injection, et permet aux équipes d'annuler chirurgicalement les fichiers précis qu'un agent a modifiés plutôt que de restaurer des systèmes entiers. Voyez où cette couche de récupération s'insère dans une architecture de référence d'IA en entreprise.

Les outils qui ne surveillent que la fenêtre de prompt peuvent vous dire qu'une fuite a eu lieu. Gouverner les données de production et de sauvegarde réduit la quantité de données sensibles exposées au départ. Pour construire cette couche, commencez par le DSPM Architect's Handbook.

## FAQ

### Qu'est-ce que le shadow AI ?

Le shadow AI est l'utilisation d'outils, d'applications ou d'agents IA avec des données d'entreprise sans l'approbation ni la supervision des équipes IT et sécurité. Il comprend les chatbots grand public, les fonctions IA embarquées dans des applications SaaS approuvées et les agents qui accèdent directement aux systèmes internes.

### Le shadow AI est-il la même chose que le shadow IT ?

Non. Le shadow IT concerne des applications ou appareils non autorisés qui se connectent à votre environnement. Le shadow AI concerne des données sensibles qui sortent par un comportement ressemblant à du travail ordinaire, comme coller des notes dans un chatbot, ce qui est bien plus difficile à signaler pour les outils réseau et endpoint.

### Le DLP traditionnel ou les outils de sécurité réseau peuvent-ils détecter le shadow AI ?

Généralement pas seuls. L'activité IA dans le navigateur ressemble à du trafic web chiffré ordinaire, et la plupart des DLP historiques n'ont aucune logique pour lire un prompt conversationnel ou un événement de collage. Les fonctions IA à l'intérieur d'applications approuvées transitent aussi par des domaines que vous jugez déjà fiables.

### Comment prévenir les fuites de données par shadow AI ?

Commencez par découvrir et classifier les données sensibles dans les systèmes de production et les sauvegardes, puis gouvernez qui et quoi peut y accéder, agents IA compris. Continuez à bloquer les applications non autorisées et à inspecter les prompts pour les outils permis. Prévoyez une récupération précise si quelque chose passe à travers.

### En quoi l'approche de Veeam du shadow AI est-elle différente ?

Veeam combine le DSPM issu de son acquisition de Securiti AI avec la résilience des données dans la DataAI Command Platform. Ainsi, la découverte, la classification et la gouvernance couvrent à la fois les données de production et de sauvegarde, et pas seulement le moment où les données atteignent un outil IA.

## Pourquoi ça compte
L'adoption des agents IA et de l'IA embarquée déplace le risque de fuite du prompt humain vers l'accès direct aux données, là où les contrôles DLP et réseau classiques sont aveugles. Pour une veille sécurité, l'article illustre le passage d'une logique centrée sur les applications à une gouvernance centrée sur les données (DSPM). Il reste cependant un contenu d'éditeur, dont les chiffres et l'angle servent ses produits.
