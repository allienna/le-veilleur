---
title: "Code Review Metrics for Engineering Managers - PullPro"
date: 2026-12-23
url: "https://elinkc09.newsletter.manager.dev/ss/c/u001.cNLX9Thh6dqbL4R1NV70J2hFOgw6me2D5CJ0SU2Bqj_NL7-0jg2Spdis45Klf15PapVOZfipq9lRB9rVpb1Q26sChadLXcbaUM4vvPLl937O0QXt2rGvtt0Ism7h4uFyd-p8oBBtg03aeA5iP8q-zzo1ZjfsgZ1Coi4aDd-gpVKNnh8Qlt5HH4Bi1fDlGm7LRxSJPHjxUuBYctDS_bPXCdB1Z0Ej4VBHfLm7_FUA6e8xjTrgqS1ALhjlmHIA7YxDwlHngN4qx7tPQcIhWc0mJc3PzfB3oSe9KwN_EeqDfsiW0DNcjBA0ksfeKR0H-iS1/4ws/HmOwYjNbQJmLrdjaXg_tdQ/h8/h001.FkOY67B6mr5Zr8oVCUDnL1TuVl_bUWZP_HcoxMZfdo0"
keywords: ["revue de code", "pull requests", "Slack", "engineering management", "métriques d'ingénierie", "délais de review"]
theme: "Leadership"
tone: "news"
used_in: ["2026-12-23"]
---

## Résumé
Cette page présente PullPro, un outil destiné aux engineering managers. Il fait avancer les revues de code directement dans Slack. Chaque pull request est publiée dans le canal de l'équipe, un reviewer la prend en charge en un clic, et l'outil relance quand elle stagne. Il produit chaque semaine un rapport sur les temps d'attente de review et les merges sans relecture humaine. Il se positionne entre l'app Slack de GitHub, qui se limite aux notifications, et les suites d'analytics comme LinearB ou Swarmia, facturées par développeur, et il est facturé par canal.

## Points clés
- Chaque pull request donne lieu à un seul message Slack, mis à jour au fil de son avancement. Les relances ont lieu pendant les heures de travail et s'arrêtent dès que la PR est approuvée ou qu'elle reçoit une demande de modifications.
- Un rapport hebdomadaire par équipe mesure les temps d'attente de review et les merges sans review humaine. Les approbations par des bots ne comptent pas.
- Les PR sont routées par équipe GitHub, dépôt ou label. Chaque équipe a son propre canal, son rapport et son objectif.
- Les managers n'ont pas besoin de compte GitHub. Une personne avec des droits admin connecte l'organisation GitHub une seule fois.
- Les rapports montrent les chiffres d'équipe par défaut. Les chiffres individuels sont optionnels, canal par canal, et toute l'équipe voit le même rapport.
- Le positionnement se veut intermédiaire : pas un dashboard de plus, une tarification par canal et non par développeur.

## Analyse approfondie
Pour les engineering managers

# Gardez les revues de chaque équipe en mouvement, directement dans Slack

Chaque pull request est envoyée dans le canal de l'équipe, un reviewer la prend en charge en un clic, et PullPro relance quand elle stagne.

## Votre équipe livre plus de code que jamais. Quelle part de ce code est mergée sans relecture humaine ?

Chaque équipe reçoit chaque semaine un rapport Slack sur les temps d'attente de review et les merges sans relecture. Les approbations de bots ne comptent pas. Comment nous comptons →

## Comment les revues avancent

PullPro publie chaque pull request une fois que ses checks obligatoires sont passés. Comment réduire le temps de code review →

### Un message par pull request

Le message se met à jour au fur et à mesure que la pull request progresse, au lieu d'envoyer une nouvelle notification à chaque événement.

### Des rappels qui s'arrêtent

Les relances sont envoyées pendant les heures de travail et cessent dès que la pull request est approuvée ou qu'elle a reçu une demande de modifications.

## Conçu pour la façon de travailler des managers

### Un canal par équipe

Routez les pull requests par équipe GitHub, dépôt ou label. Chaque équipe dispose de son propre canal, de son rapport et de son objectif.

### Aucun login GitHub pour vous

Une personne disposant des droits admin connecte une fois votre organisation GitHub. Ensuite, tout ce dont vous avez besoin se trouve dans Slack. Comment fonctionne la configuration

### D'abord les chiffres d'équipe

Les rapports affichent par défaut les chiffres de l'équipe. Les chiffres par personne sont optionnels, canal par canal, et toute l'équipe voit le même rapport.

## Pas un dashboard de plus

L'app Slack de GitHub envoie des notifications, mais elle ne peut pas vous dire si les reviews s'accélèrent. Les suites d'analytics comme LinearB et Swarmia vont plus loin, avec une tarification par développeur, dans un dashboard que quelqu'un doit penser à ouvrir. PullPro se situe entre les deux : il fait avancer les reviews et en rend compte là où votre équipe travaille déjà, avec une tarification par canal.

## Questions de managers

- Non. Une fois votre organisation GitHub connectée, leurs pull requests sont automatiquement comptabilisées dans le rapport de l'équipe. Toute personne qui lie son compte GitHub reçoit en plus des DM pour les demandes de review, les checks en échec et les mentions.
- Tout ce que PullPro publie dans un canal, à partir du jour de la connexion. Nous n'importons pas automatiquement l'historique plus ancien, donc vos premiers rapports servent de référence. Les brouillons (drafts) comptent une fois qu'ils sont prêts pour la review. Vous voulez inclure vos pull requests antérieures ? Écrivez à [email protected] et nous verrons ce que nous pouvons rétro-alimenter (backfill).
- Elles sont marquées pour suppression immédiatement et effacées définitivement après 14 jours. Si vous réinstallez avant cette échéance, tout est toujours là.

## Pourquoi ça compte
Avec l'explosion du code produit (notamment assisté par IA), le goulot d'étranglement se déplace vers la review, et la part de merges sans relecture humaine devient un indicateur de gouvernance à suivre. Cette page, de nature commerciale, montre comment le marché des outils de productivité d'ingénierie se segmente, entre notifications simples et suites d'analytics coûteuses.
