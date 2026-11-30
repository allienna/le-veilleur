---
title: "Diskless Kafka, explained"
date: 2026-11-30
url: "https://substack.com/redirect/ba08c047-9236-4dd0-a9bd-b15d7aa244ef?j=eyJ1IjoiN3Y1bG1jIn0.HlvPOGYPdVknSYzEK1JIj6IFkAFn8zuyjtfU9Mbft9Q"
keywords: ["Kafka", "diskless", "stockage objet", "streaming", "architecture distribuée"]
theme: "Data"
tone: "research"
used_in: ["2026-11-30"]
---

## Résumé
L'article explique le concept de « diskless Kafka », une architecture où les topics sont écrits directement sur du stockage objet plutôt que sur des disques de broker répliqués, ce qui réduit le trafic de réplication inter-zones au prix d'une latence de production accrue. Il recense sept implémentations existantes ou en cours de conception (Apache Kafka via des KIP, Aiven/Inkless, KafScale, AutoMQ, WarpStream, Redpanda, StreamNative/Ursa, Nisshi/Tansu) qui abordent chacune différemment la coordination des offsets, le stockage et la tolérance aux pannes. Un « Kafka Simulator » permet de visualiser et comparer concrètement le fonctionnement de ces sept systèmes.

## Points clés
- Le modèle « diskless » supprime la réplication inter-zones (coûteuse dans le cloud) en écrivant directement sur du stockage objet, au prix d'une latence de production plus élevée.
- Apache Kafka formalise cette évolution via les KIP-1150, KIP-1163 et KIP-1164.
- Sept implémentations sont comparées : Inkless (Aiven), KafScale, AutoMQ, WarpStream (Confluent), Redpanda (Cloud Topics), Ursa for Kafka (StreamNative) et Nisshi/ex-Tansu (Solace).
- Les approches diffèrent sur la façon d'attribuer les offsets : etcd lease (KafScale), KRaft (AutoMQ), plan de contrôle propriétaire (WarpStream), Raft (Redpanda), Oxia (Ursa), ou moteur de stockage lui-même (Nisshi via PostgreSQL/S3).
- Un simulateur interactif permet de rejouer le chemin d'écriture, les lectures, les pannes et le trafic inter-zones pour chacun des sept systèmes.

## Analyse approfondie
Un topic Kafka « diskless » est écrit directement sur un stockage objet plutôt que sur des disques de broker répliqués. Cela élimine le trafic de réplication entre zones — qui, dans le cloud, peut coûter plus cher que les brokers eux-mêmes — mais cela a un coût en termes de latence de production (produce latency). Apache Kafka conçoit cette approche dans les KIP-1150, KIP-1163 et KIP-1164, et le Kafka Simulator exécute cette conception dans ses scénarios diskless. Aiven fait tourner aujourd'hui sa propre version dans Inkless, un fork open source qui conserve le batch coordinator dans PostgreSQL. KafScale, un broker open source écrit en Go qui parle le protocole Kafka, applique la même idée avec un broker par partition détenant un bail (lease) etcd. AutoMQ, un fork open source de Kafka, conserve un leader par partition et place le write-ahead log (WAL) de chaque broker dans S3, le contrôleur KRaft étant placé hors du chemin d'acquittement (ack path). WarpStream, un système propriétaire compatible Kafka de Confluent, fait tourner des Agents sans état dans votre compte, qui écrivent des fichiers dans votre bucket et les valident auprès d'un plan de contrôle qu'il héberge. Redpanda, un broker compatible Kafka qui n'est pas un fork de Kafka, conserve un groupe Raft par partition dans Cloud Topics et y réplique de petits marqueurs (placeholders), tandis que les données elles-mêmes partent vers le stockage objet dans des objets qui mélangent plusieurs partitions. Ursa for Kafka de StreamNative, un fork de Kafka 4.2+, conserve les topics diskless et les topics sur disque au sein d'un même cluster : sur un topic diskless, les brokers envoient des objets WAL qui mélangent les partitions, et Oxia attribue les offsets au moment du commit. Nisshi (anciennement Tansu), un broker open source écrit en Rust et désormais détenu par Solace, ne conserve aucune donnée sur ses brokers : chaque broker sert chaque partition, et c'est le moteur de stockage — PostgreSQL ou S3 — qui ordonne lui-même les écritures. Le simulateur fait tourner les sept systèmes.

Les pages de ce site répondent aux mêmes questions, dans le même ordre : le chemin d'écriture jusqu'à l'acquittement (ack), l'origine de la latence, qui attribue les offsets, comment fonctionnent les lectures, ce qui se passe en cas de défaillance, quel trafic inter-zones subsiste et lequel disparaît, et quelles fonctionnalités de Kafka sont supportées. Chaque fait renvoie à sa source, et chaque étape correspond à une image (frame) d'un scénario du simulateur que l'on peut ouvrir. D'autres implémentations de fournisseurs suivront au fur et à mesure que le simulateur les modélisera.

## Pourquoi ça compte
Le « diskless Kafka » est en train de devenir un axe majeur d'évolution de l'écosystème streaming pour réduire les coûts cloud, et cette fiche offre une cartographie claire des approches concurrentes (Apache Kafka, Aiven, Confluent, Redpanda, StreamNative, Solace) à suivre pour quiconque évalue une infrastructure de streaming de données.
