---
title: "The Semantic Layer Starter Kit"
date: 2026-12-21
url: "https://open.substack.com/pub/thedatagovernanceplaybook/p/the-semantic-layer-starter-kit"
authors: ["Charlotte Ledoux"]
keywords: ["couche sémantique", "gouvernance des données", "métriques métier", "dbt", "agents IA", "BI"]
theme: "Data"
tone: "tutorial"
used_in: ["2026-12-21"]
---

## Résumé
Charlotte Ledoux, freelance en gouvernance Data & IA, soutient que la couche sémantique sera LE sujet des équipes de gouvernance en 2027, et que 80 % du travail consiste à faire s'accorder les gens sur le sens des mots. Elle propose une démarche pragmatique : cibler 5 métriques clés, inventorier les définitions existantes, arbitrer avec les métiers, puis héberger ces métriques dans un unique endroit (outil BI, dbt ou Strategy Mosaic). Le choix de l'outil ne vient qu'après, ce qui permet de tester les éditeurs sur ses propres métriques.

## Points clés
- Les analystes et la BI sont les plus grands alliés de la gouvernance : trois questions simples permettent d'identifier un premier périmètre de 5 métriques maximum, chacune avec un sponsor issu du top management.
- Les métriques existent déjà, éparpillées (champs calculés BI, vues SQL/dbt, Excel, code applicatif, présentations de direction) ; il faut les regrouper par sens métier et repérer trois problèmes : même nom/formules différentes, noms différents/même formule (gain rapide), orphelines.
- Un court atelier d'arbitrage par métrique aboutit soit à une version gagnante, soit à deux métriques légitimes distinctes avec deux noms et deux propriétaires.
- Trois cas d'implémentation : modèle sémantique certifié dans l'outil BI, métriques en YAML avec dbt (MetricFlow, Git comme gouvernance), ou Strategy Mosaic en couche indépendante des outils. Règle générale : règles stables au plus bas, définitions de métriques dans une seule couche sémantique, la BI affiche.
- Le kit de démarrage : Top 5 métriques, sponsor et événement déclencheur, inventaire des définitions, une fiche par métrique (propriétaire, version, usages interdits), un foyer unique avec les doublons dépréciés.

## Analyse approfondie
Bonjour 😃

J'ai beaucoup parlé de la couche sémantique ces derniers temps. C'est littéralement **LE sujet qui doit vous importer à partir de maintenant et en 2027**, en tant qu'équipe de gouvernance Data & IA. Pas de panique : vous avez déjà beaucoup fait sur ce sujet sans l'appeler « sémantique ». Voyons par où commencer 👇

- Consultez mon Media Kit pour promouvoir votre produit/service auprès de mon audience
- Jouez au célèbre jeu du Chief Data Officer
- Formez tous les data citizens à la culture de l'IA (AI literacy)
- Rejoignez ma formation en ligne sur la gouvernance des données
- Procurez-vous mes templates de gouvernance des données
- Découvrez comment nous pouvons travailler ensemble
- Rejoignez les +350 lecteurs de « Data Governance : where to start? »

## **🔥 5 tendances qui façonneront votre budget Data & IA** *(webinaire en anglais et en français, par Strategy)*

Si votre plan 2027 comporte une ligne pour les agents IA, quelqu'un demandera ce qui se trouve entre ces agents et vos données, et combien cela coûte à exploiter.

Je présenterai ce webinaire avec Henri-François Chadeisson :) Quand ?

- **📆 EMEA · vendredi 4 décembre 2026 à 10h00 UTC / 11h00 CET**
- **📆 AMER · mardi 8 décembre 2026 à 12h00 EST**

## **🎙️ Product Talk : la couche de contexte qui manque à vos agents IA** *(webinaire en français, par Huwise)*

Et si les connaissances issues de l'usage de vos données devenaient le plus grand atout de vos agents IA (contexte dynamique) ?

Le **jeudi 26 novembre, de 11h00 à 11h45 (heure de Paris)**, Pauline Plancke et David Thoumas, cofondateur et CTPO de Huwise, montrent **comment une marketplace de data products transforme ces signaux d'usage en contexte pour vos agents**. Au programme : les limites d'une couche de contexte statique, les signaux d'usage, et une démo en direct !

### **Sommaire**

1. Par où commencer
2. Structurer l'existant
3. Initier votre couche sémantique
4. Votre kit de démarrage

#### Petit rappel :

**Un objet métier est une chose dont votre entreprise s'occupe.** Client, Fournisseur, Facture, Produit. C'est un nom. Le définir, c'est dire ce qui compte comme un objet (un prospect est-il un Client ? un contrat santé famille est-il un Contrat ou quatre ?) et comment il se relie aux autres.

**Une métrique est un nombre que vous calculez à partir de ces objets.** Le Chiffre d'affaires net est la somme des Factures moins les avoirs, sur une période. Elle a une formule, une agrégation et une fenêtre temporelle.

## Par où commencer

Devinez quoi : la BI et les analystes sont les plus grands soutiens de la gouvernance des données. Ils ne l'appellent simplement jamais comme ça 😅

Pour démarrer, il suffit de leur poser ces 3 questions :

1. Quels chiffres reviennent en comité exécutif et sont contestés à chaque fois ?
2. Quels chiffres demandez-vous en premier aux agents IA ?
3. Quels chiffres sont les plus discutés par vos consommateurs finaux ?

Sur la base de ces réponses, vous pourrez trouver votre premier périmètre : il ne devrait pas dépasser 5 métriques. Le guide « Semantic Layers For Dummies » de Strategy fait le même constat : « La solution n'est pas une refonte de plateforme. C'est une conversation sur les définitions. »

Pour chaque métrique, vous devez trouver votre sponsor métier : quelqu'un du top management qui tient VRAIMENT à ce que le chiffre soit juste !

## Structurer l'existant

On ne part jamais d'une page blanche ! Vos métriques sont déjà définies, mais à de nombreux endroits. Avant d'écrire la moindre définition, allez les chercher. Voici où elles se cachent généralement :

- Les champs calculés des outils BI : mesures DAX dans Power BI, champs calculés dans Tableau, …
- Les vues d'entrepôt et modèles de transformation : vues SQL, modèles dbt, vues sémantiques
- Les tableurs : le fichier Excel que la Finance utilise pour « corriger » le tableau de bord chaque mois
- Le code applicatif : le CRM ou l'ERP qui calcule ses propres KPI
- Les présentations de direction : la slide envoyée au top management avec « Revenue (excl. internal) »

Regroupez maintenant les lignes par ***sens métier***, pas par nom. Vous trouverez 3 types de problèmes :

1. Même nom, formules différentes : les quatre « revenus » ci-dessus.
2. Noms différents, même formule : « Turnover » et « Sales » qui calculent exactement la même chose. Ce sont des gains faciles : fusionnez-les sous un nom unique.
3. Orphelines : des définitions que personne n'utilise ou que personne ne sait expliquer. Archivez-les.

D'après mon expérience, le problème n°2 est plus fréquent qu'on ne le pense. C'est aussi le moyen le plus rapide de montrer des progrès dès le premier mois.

### Définir vos 5 métriques cœur

Pour chaque métrique de votre Top 5, organisez un **court atelier d'arbitrage**. Partagez le tableau que vous avez préparé, invitez les personnes qui les utilisent, et laissez les propriétaires métier trancher. Vous aboutirez à l'un de ces deux résultats :

- 1 version l'emporte et devient la définition cœur. Les autres sont retirées.
- 2 versions sont toutes deux légitimes (chiffre d'affaires enregistré pour les Ventes, chiffre d'affaires reconnu pour la Finance). Elles deviennent 2 métriques avec 2 noms différents et 2 propriétaires.

## Initier votre couche sémantique

Ces métriques cœur ont besoin d'un foyer : un endroit unique où elles sont calculées, et où chaque tableau de bord, tableur et agent IA les lit. Bonne nouvelle : vous n'avez probablement pas besoin d'acheter cet endroit. Vous l'avez peut-être déjà…

Voici à quoi cela ressemble dans les 3 situations que je rencontre le plus souvent.

#### #Cas 1 : votre couche sémantique vit déjà dans votre outil BI

La plupart des entreprises sont dans ce cas sans le savoir.

- **Créez un modèle cœur partagé.** Dans un outil BI, créez un modèle sémantique partagé dans un espace de travail dédié, validé comme Certified. Il contient vos objets métier cœur et vos métriques cœur, rien d'autre.
- **Nettoyez les modèles des équipes.** Passez en revue les mesures signalées par votre inventaire. Chaque doublon d'une métrique cœur est soit remplacé par la mesure cœur, soit renommé s'il s'agissait en réalité d'une métrique différente.
- **Connectez les rapports au modèle cœur plutôt qu'à la copie de chaque équipe.** Les équipes qui ont besoin de plus construisent par-dessus (composite models).

👉 **La limite** : tout reste à l'intérieur d'un seul outil BI. C'est acceptable si 90 % de vos utilisateurs y vivent. Cela devient plus difficile quand vous consommez les données avec Excel, un second outil BI ou des agents IA…

#### #Cas 2 : vous avez dbt

Faites descendre les règles métier, hors des tableaux de bord. Elles vont dans les modèles dbt qui alimentent tout le reste.

- **Définissez vos métriques cœur en YAML** avec la couche sémantique de dbt (MetricFlow).
- **Utilisez Git comme gouvernance.** Chaque modification est une pull request, relue et testée avant mise en production. Faites du propriétaire de la donnée l'approbateur de référence, même s'il n'ouvre jamais GitHub lui-même : l'analytics engineer lui apporte le changement, et il dit oui ou non.
- **Remplacez les calculs BI** par la métrique dbt ou via les intégrations de la dbt Semantic Layer. Un tableau de bord doit afficher le Chiffre d'affaires net, pas le calculer.

👉 **La limite** : la dbt Semantic Layer complète (API, intégrations BI) nécessite dbt Cloud. Et les personnes qui écrivent le YAML sont rarement celles qui possèdent les définitions, donc l'étape d'approbation ci-dessus n'est pas optionnelle.

#### #Cas 3 : vous avez Strategy Mosaic

Branchez Mosaic par-dessus ce que vous avez déjà. Il se connecte à votre entrepôt et à vos modèles existants sans migrer les données, et s'intercale entre vos sources et tous les outils qui les consomment.

- **Construisez un modèle cœur avec vos objets métier cœur (Client, Produit, etc.) et vos métriques cœur.** Point sympa : la modélisation assistée par IA de Mosaic peut en produire un brouillon à partir de vos tables.
- **Définissez la sécurité une seule fois, dans la couche.** Les filtres au niveau des lignes et les colonnes masquées s'appliquent de la même façon, que la question vienne d'un tableau de bord ou d'un agent IA.
- **Connectez les consommateurs à Mosaic** : la BI de Strategy, mais aussi Power BI et Excel, ainsi que vos agents IA. Les mesures DAX dupliquées dans Power BI peuvent alors être remplacées par la métrique Mosaic.
- **Versionnez-le dans Git**, avec branches et revue de pull request, comme dans le cas dbt.

**La force ici, c'est l'indépendance** : une seule définition, consommée par tous les outils, sans être enfermé dans l'un d'eux.

#### Et si vous en avez plusieurs à la fois ?

C'est très courant : dbt plus Power BI, ou dbt plus Mosaic. La règle que j'utilise : les règles métier stables vont aussi bas que possible (dans les modèles de données), les définitions de métriques vivent dans exactement une couche sémantique, et les outils BI affichent.

## Votre kit de démarrage

Pour résumer, voici tout ce dont vous avez besoin avant de choisir un outil :

✅ Une liste de Top 5 métriques cœur, sélectionnées grâce aux 3 questions posées à la BI / aux analystes

✅ Un sponsor et un événement déclencheur (trigger event)

✅ Un inventaire des définitions existantes pour vos 5 métriques cœur

✅ Une fiche métrique (metric card) par métrique cœur, avec un propriétaire, une version et les usages interdits

✅ Un foyer identifié pour vos métriques cœur, avec les doublons dépréciés

Et ensuite, seulement ensuite, la question de l'outil. À ce stade, elle est facile. Vous savez combien de métriques vous avez, qui en est propriétaire, quels outils les consomment, et si les agents IA sont dans le périmètre. Et **vous pouvez tester les éditeurs sur vos propres métriques plutôt que sur leurs données de démo**. 😈

Je l'ai déjà dit et je continuerai à le dire : 80 % d'une couche sémantique consiste à faire s'accorder les gens sur le sens des mots. Les 20 % restants, c'est de l'implémentation.

À bientôt,

Charlotte

Je suis **Charlotte Ledoux**, freelance en gouvernance Data & IA.

Vous pouvez me suivre sur LinkedIn !

*Commentaire de lecteur :*

C'est super ! Merci d'avoir tout rassemblé, c'est très utile et pratique.

Vos trois questions sont un excellent point de départ. J'en ajouterais une autre : qui valide quand le chiffre change ? Le Chiffre d'affaires net peut avoir une formule claire et pourtant dériver quand quelqu'un modifie un filtre. Un propriétaire nommé et une courte note de changement permettent de le garder fiable dans le temps.

## Pourquoi ça compte
Avec la montée des agents IA qui interrogent directement les données, des définitions de métriques incohérentes deviennent un risque amplifié ; ce guide offre une méthode concrète, indépendante des outils, pour y remédier. Utile pour une veille Data/IA : il replace la couche sémantique comme un enjeu de gouvernance et d'organisation avant d'être un choix d'outil.
