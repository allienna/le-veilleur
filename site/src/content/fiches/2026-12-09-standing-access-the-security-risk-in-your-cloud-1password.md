---
title: "Standing Access: The Security Risk in Your Cloud | 1Password"
date: 2026-12-09
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2F1password.com%2Fresources%2Fstanding-access-security-risk%3Futm_source=tldr%26utm_medium=paid_newsletter%26utm_campaign=2026q3_unifiedaccess_bl_standing-access-security-risk_sa%26utm_content=newsletter_it_120826_header_why_standing_access%26utm_term=2026-12-08_tldr_it/1/010001a255d14088-d4773c84-90cd-4616-b8cd-e4bdcf9147d8-000000/QNyelhhaGj7SX18_W7LdqjaKkukAx1tPGI56zWe5fD4=452"
keywords: ["accès permanent", "zero standing privileges", "IAM", "accès juste-à-temps", "identités machine", "cloud"]
theme: "Sécurité"
tone: "opinion"
used_in: ["2026-12-09"]
---

## Résumé
L'article de 1Password expose le problème des « standing access » (accès permanents) dans le cloud : des permissions accordées pour une tâche ponctuelle (migration, contrat, correctif) qui ne sont jamais révoquées et s'accumulent au fil du temps. Ce phénomène, amplifié par la multiplication des identités machine et des agents IA, crée un « Access-Trust Gap » que les revues d'accès périodiques classiques ne parviennent plus à combler. La solution proposée est le principe de « zero standing privileges » (ZSP), combinant accès juste-à-temps et juste-suffisant, que 1Password opérationnalise via son produit Privileged Access.

## Points clés
- Les accès accordés pour une tâche temporaire (migration, contrat court, correctif) survivent souvent des mois, voire des années, après la fin du besoin.
- Selon Gartner, 94 % des organisations ont constaté une hausse des identités machine, rarement auditées.
- Gartner prévoit que d'ici 2029, plus de 50 % des cyberattaques réussies contre des agents IA exploiteront des failles de contrôle d'accès plutôt que des vulnérabilités techniques classiques.
- Les revues d'accès périodiques et les processus « joiner-mover-leaver » sont conçus pour des environnements qui changent peu, alors que le cloud et les conteneurs évoluent quotidiennement.
- Le modèle « zero standing privileges » (ZSP) repose sur quatre piliers : demande d'accès à la volée, approbation pour les actions sensibles, expiration automatique des privilèges, et journalisation de chaque élévation.
- L'accès juste-à-temps (quand) et l'accès juste-suffisant (combien) réduisent la fenêtre d'exposition et l'impact potentiel d'une identité compromise.

## Analyse approfondie
La plupart des violations ne commencent pas par un exploit sophistiqué. Elles commencent par un accès que personne n'a jamais supprimé.

Faites une revue d'accès sur n'importe quel environnement cloud, et le même schéma se répète : des comptes datant de deux ans, des comptes de service qui ont survécu à leur finalité, et des rôles IAM que personne ne sait expliquer. Chacun a été accordé pour une bonne raison, qu'il s'agisse d'une migration, d'un contrat de courte durée ou d'une correction ponctuelle. Six mois plus tard, le rôle IAM existe toujours, avec les mêmes permissions.

L'individu, l'équipe ou l'organisation n'avait pas l'intention de créer un privilège permanent. L'équipe avait besoin d'un accès pour une tâche spécifique, mais cet accès a survécu au travail. Le même schéma apparaît lorsqu'un prestataire change de rôle, qu'un compte de service survit à un projet, ou qu'un compte de base de données reste actif après la fin d'une migration.

### L'accès qui survit au travail

Cet accès résiduel, c'est l'accès permanent (« standing access »), et c'est l'une des voies les plus fiables dont dispose un attaquant dans sa boîte à outils. Un identifiant volé devient plus dangereux lorsque l'identité derrière lui détient déjà de larges privilèges disponibles en permanence.

L'accès permanent devient particulièrement difficile à gérer lorsque les équipes répartissent leur infrastructure entre AWS, Kubernetes, des bases de données et d'autres systèmes. Chaque environnement a ses propres rôles, politiques, comptes et processus de revue. Un projet crée un nouvel accès. Un changement d'équipe crée une autre exception. Une migration d'environnement crée un autre ensemble de permissions à réconcilier.

L'ampleur du problème est facile à sous-estimer. Selon Gartner, « 94 % des organisations ont constaté une augmentation des identités machine » (Source : Gartner, Investor Opportunities for IAM and AI Agents, novembre 2025). La plupart des équipes ne révisent jamais la majorité de ces identités, et une part croissante d'entre elles détient bien plus de privilèges qu'aucune tâche ne l'exige.

Les agents IA font encore monter les enjeux. Gartner prévoit que « d'ici 2029, plus de 50 % des cyberattaques réussies contre des agents IA exploiteront des failles de contrôle d'accès plutôt que des vulnérabilités traditionnelles » (Source : Gartner, Emerging Tech Impact Radar: AI Cybersecurity Ecosystem, octobre 2025). Chaque agent que vous déployez hérite d'un accès comme le ferait une personne, et le conserve généralement bien plus longtemps qu'il ne le devrait.

### Pourquoi les revues périodiques ne suivent plus le rythme

Les contrôles traditionnels ne peuvent plus suivre le rythme. Les revues d'accès périodiques et les processus d'arrivée-mutation-départ (joiner-mover-leaver) supposent un environnement qui change quelques fois par an. Ils demandent aux équipes de sécurité de reconstituer les accès après qu'ils existent déjà, souvent à travers plusieurs systèmes et propriétaires. L'infrastructure cloud et les environnements de conteneurs peuvent changer quotidiennement. Le résultat est un « Access-Trust Gap » (écart de confiance sur les accès) qui s'élargit : la distance entre les accès que vous avez accordés et les accès que vous pouvez réellement voir et contrôler.

Combler cet écart exige de changer l'état par défaut de l'accès privilégié. Les équipes de sécurité doivent découvrir les permissions existantes, réduire l'accès à ce que chaque tâche requiert, et supprimer les privilèges lorsque le travail se termine. C'est le principe du « zero standing privileges » (zéro privilège permanent), qui devient rapidement la référence pour sécuriser les infrastructures cloud et hybrides.

Le ZSP élimine l'accès privilégié permanent. Au lieu de privilèges qui restent inutilisés mais disponibles :

1. L'accès est demandé au moment du besoin
2. Des approbations peuvent être exigées pour les actions sensibles
3. Les privilèges expirent automatiquement
4. Chaque élévation est journalisée et attribuable

Ensemble, ces mesures réduisent considérablement la surface d'attaque et diminuent le risque de mésusage, accidentel comme intentionnel.

### Construire l'accès autour de la tâche

L'accès juste-à-temps (just-in-time) et l'accès juste-suffisant (just-enough) constituent les deux contrôles qui rendent ce modèle applicable en pratique.

L'accès juste-à-temps détermine quand un privilège existe. Un utilisateur, un compte de service ou un agent reçoit un accès lorsque la tâche l'exige, plutôt que de conserver le privilège entre deux tâches.

L'accès juste-suffisant détermine quelle quantité d'autorité la tâche reçoit. Un ingénieur peut avoir besoin de la permission de redémarrer un seul service, sans avoir besoin d'un accès administrateur sur l'ensemble de l'environnement de production. Un pipeline de déploiement peut avoir besoin d'un accès à une seule base de données, sans avoir besoin d'un accès à toutes les bases de données.

Ensemble, ces contrôles réduisent la fenêtre d'exposition et limitent l'impact potentiel d'une identité compromise. Ils offrent également aux équipes de sécurité une décision de politique plus claire. La question devient précise : qui a besoin d'un accès, à quelle ressource, pour quelle tâche, et pendant combien de temps ?

### Rendre chaque demande explicable

1Password Privileged Access remplace l'accès permanent par des privilèges juste-à-temps et juste-suffisants, créés au moment de la demande, limités à la tâche, et retirés automatiquement une fois le travail terminé.

L'accès permanent est un risque qu'on peut voir venir, et un problème qu'on peut concevoir pour l'éliminer. Le guide pratique de 1Password explique pourquoi l'accès permanent persiste, à quoi ressemble le zéro privilège permanent en pratique, et comment réduire le risque de violation sans ralentir l'ingénierie.

## Pourquoi ça compte
Avec la multiplication des comptes de service, des rôles IAM et désormais des agents IA autonomes, la gestion des accès permanents devient un angle mort critique pour toute équipe sécurité ou plateforme ; cet article (bien qu'issu d'un éditeur commercial) pose clairement le cadre ZSP/JIT/JEA qui structure déjà les feuilles de route IAM pour 2026-2029.
