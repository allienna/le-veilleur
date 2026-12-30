---
title: "Cloud Data Fusion release notes | Google Cloud Documentation"
date: 2026-12-30
url: "https://docs.cloud.google.com/data-fusion/docs/release-notes#December_23_2026"
authors: ["Google Cloud"]
keywords: ["Cloud Data Fusion", "Google Cloud", "contrôle d'accès RBAC", "montée de version", "sécurité des pipelines", "Apache Spark"]
theme: "Data"
tone: "news"
used_in: ["2026-12-30"]
---

## Résumé
Le 23 décembre 2026, Google Cloud a rendu généralement disponible la version 6.11.2 de Cloud Data Fusion, son service d'intégration de données fondé sur CDAP, en annonçant la correction de vulnérabilités critiques. Cette version impose le contrôle d'accès par rôles (RBAC) et restreint les expressions Java utilisables dans Wrangler, l'outil de préparation des données. Elle retire aussi les provisionneurs Amazon EMR et Hadoop distant ainsi que les modules de jeux de données personnalisés. La montée de version, qui relève pourtant de la sécurité, demande donc un travail préparatoire.

## Points clés
- La 6.11.2 corrige des failles qualifiées de critiques, sans les décrire dans la note.
- Le RBAC devient obligatoire et non désactivable sur les éditions Basic, Developer et Enterprise : les rôles doivent être attribués avant la mise à niveau.
- Une liste d'autorisation de classes Java encadre les expressions JEXL dans Wrangler, avec une application décalée pour les pipelines déjà déployés.
- Les provisionneurs Amazon EMR et Remote Hadoop disparaissent au profit de Managed Service for Apache Spark (ex-Dataproc).
- Les comptes de service par espace de noms sont désormais pris en charge dans toutes les éditions.

## Analyse approfondie

### Une restriction qui ne frappe pas tous les pipelines en même temps

Le changement le plus délicat concerne JEXL (Java Expression Language), un langage qui permet d'écrire dans Wrangler de petites expressions pour filtrer ou transformer des données. Ces expressions peuvent appeler du code Java. La 6.11.2 limite ces appels à une liste de classes approuvées, que l'administrateur peut compléter avec ses propres classes, méthodes et propriétés. La note ne dit pas quel risque est visé. On peut en déduire qu'il s'agit d'empêcher qu'un auteur de pipeline exécute du code arbitraire à travers une simple expression de transformation.

L'application se fait en deux temps. Dès la mise à niveau de l'instance, Wrangler Studio et les pipelines nouvellement créés respectent la liste. Les pipelines déjà déployés ne changent pas tant qu'ils ne sont pas eux-mêmes mis à niveau, un par un.

Ce choix évite qu'une production entière s'arrête le jour de la bascule, mais il a deux conséquences, qui sont des déductions. D'abord, une mise à niveau d'instance réussie ne prouve rien : un pipeline qui appelle une classe non autorisée peut continuer à tourner, puis échouer des semaines plus tard, lors de sa propre mise à niveau, faite peut-être pour une tout autre raison. Ensuite, tant qu'il n'est pas mis à niveau, ce pipeline reste hors du nouveau garde-fou. Un inventaire des expressions JEXL existantes, suivi d'essais dans Studio, permet de traiter les deux problèmes avant qu'ils ne surgissent.

### Le RBAC cesse d'être un choix d'administrateur

Le RBAC attribue aux utilisateurs des rôles qui déterminent leurs actions, au niveau des espaces de noms, ces compartiments qui séparent projets ou équipes dans une instance. L'historique de la page montre une progression lente : préversion en septembre 2021, disponibilité générale avec la 6.6.0, puis activation par défaut et sans retour possible avec la 6.11.2.

Le risque immédiat est la perte d'accès. Google demande d'accorder les rôles avant la mise à niveau et précise que les erreurs d'autorisation renvoient vers la documentation des rôles et permissions, ce qui aide au diagnostic sans éviter l'interruption. Les permissions peuvent être plus fines qu'attendu : depuis la 6.10.1.2, sous RBAC, lister les pipelines exige une permission dédiée en plus de l'accès à l'espace de noms. Les comptes techniques qui appellent les API, pour l'ordonnancement ou le déploiement continu, méritent donc la même revue que les comptes humains, même si la note ne les mentionne pas.

L'extension à toutes les éditions des comptes de service par espace de noms va dans le même sens. Ils permettent de donner à chaque espace sa propre identité IAM pour accéder aux ressources Google Cloud. Le RBAC borne ce qu'une personne fait dans Data Fusion, le compte de service borne ce que les traitements d'un espace atteignent à l'extérieur.

L'activation du RBAC ne garantit pas à elle seule l'étanchéité. La version 6.8.1 avait ainsi corrigé un défaut permettant, avec un simple rôle de lecteur, de lire des clés sécurisées de l'espace système.

### Des failles « critiques » sans moyen d'en mesurer l'urgence

La page est la note de version officielle : elle fait autorité sur ce qui change, mais elle n'apporte aucun élément pour évaluer le danger corrigé. L'entrée du 23 décembre ne donne ni identifiant CVE, ni composant touché, ni scénario d'attaque, et ne dit pas si les branches antérieures recevront un correctif. Une équipe ne peut donc pas savoir si elle est exposée, ni arbitrer finement entre mise à niveau rapide et préparation soignée.

D'autres entrées de 2026 donnent le contexte, sans permettre de dire ce que corrige la 6.11.2. La 6.11.1.1 empêchait du code utilisateur en prévisualisation d'accéder à des données sensibles d'autres exécutions, la 6.11.1.3 corrigeait déjà des vulnérabilités critiques dans CDAP, et la 6.11.1.4 fermait un accès non autorisé par le téléchargement des journaux. L'exécution de code fourni par les utilisateurs apparaît comme une surface sensible du produit, ce qui rend la liste d'autorisation JEXL cohérente.

### Un grand ménage embarqué avec le correctif

Les retraits n'ont pas le même poids. La suppression des provisionneurs EMR et Remote Hadoop oblige les utilisateurs concernés à déplacer leurs pipelines vers le service Spark managé de Google, éphémère ou sur cluster existant. Pour qui exécutait les traitements sur AWS ou sur son propre cluster Hadoop, c'est un changement d'infrastructure, avec réseau, droits et coûts à revoir. La déduction est qu'une partie de la portabilité du service disparaît.

La fin des modules de jeux de données personnalisés prolonge une trajectoire visible dès la 6.9.1, qui avait déclaré obsolètes la plupart des types de jeux de données parce qu'ils ne fonctionnaient que sur de très anciennes versions de Hadoop. Enfin, les images et clusters Dataproc 2.0 ou antérieurs restent exclus, comme depuis la 6.11.1 : une équipe venant d'une version plus ancienne cumule cette contrainte avec les précédentes, ainsi qu'avec le passage à Java 11 introduit en 6.11.1.

La note ne décrit ni retour arrière ni échéance pour migrer, et renvoie à d'autres pages pour les chemins de mise à niveau. La préparation tient en quatre vérifications : rôles attribués, expressions JEXL recensées, provisionneurs utilisés et versions de clusters.

## Pourquoi ça compte
Les utilisateurs de Cloud Data Fusion ont ici un correctif critique indissociable de changements cassants sur les droits, les transformations et l'infrastructure d'exécution. Plus largement, c'est un exemple de durcissement imposé par un service managé, à suivre pour anticiper les montées de version.
