/**
 * The decision tree of the « arbre-outils-data-google-cloud » post: which Google Cloud data product
 * for which need. A question leads to other questions or to a product (`L_` + its key in `products`).
 * Node keys appear in the page's links (#arbre/stock/oltp): renaming one breaks the links already
 * shared on LinkedIn.
 */

export interface Question {
  q: string;
  /** The technical words of the question or of its answers, in plain language. */
  words?: string;
  o: [label: string, next: string][];
}

export interface Product {
  name: string;
  what: string;
  bestFor: string;
  /** One case, in everyday language. */
  example: string;
  instead: string;
  /** The products `instead` names, as written there, with their key: the page links them. */
  alt?: [words: string, key: string][];
  /** Its overview in Google's documentation, after `DOCS`. */
  doc: string;
  /** What readers may type to find it, when its card does not say it. */
  aka?: string;
}

export const ROOT = 'root';

export const questions: Record<string, Question> = {
  root: {
    q: 'Qu’est-ce que tu cherches à faire ?',
    o: [
      ['Stocker des données', 'stock'],
      ['Ingérer ou déplacer des données', 'ing'],
      ['Transformer, traiter', 'proc'],
      ['Orchestrer des pipelines', 'orch'],
      ['Analyser, visualiser', 'ana'],
      ['Gouverner, sécuriser', 'gov'],
      ['Faire du ML ou de l’IA', 'ml'],
    ],
  },
  stock: {
    q: 'Pour quel usage ?',
    o: [
      ['Analyser : du SQL sur de gros volumes', 'olap'],
      ['Faire tourner une application : commandes, comptes, profils', 'oltp'],
      ['Des fichiers ou des objets non structurés', 'L_gcs'],
      ['Un cache en mémoire', 'L_mem'],
    ],
  },
  olap: {
    q: 'Faut-il un format ouvert, lu par plusieurs moteurs (Spark, Trino…) ?',
    words: 'Iceberg : un format de table ouvert, que plusieurs moteurs savent lire et écrire.',
    o: [
      ['Non, BigQuery seul suffit', 'L_bq'],
      ['Oui, des tables Apache Iceberg, un lakehouse', 'L_lake'],
    ],
  },
  oltp: {
    q: 'Un modèle relationnel : des tables, des jointures, du SQL ?',
    o: [
      ['Oui', 'rel'],
      ['Non, du NoSQL', 'nosql'],
    ],
  },
  rel: {
    q: 'Des écritures qui dépassent une seule machine, ou à cohérence forte sur plusieurs régions du monde ?',
    words: 'Cohérence forte : où qu’elle se fasse, une lecture voit toujours la dernière écriture.',
    o: [
      ['Oui, un seul serveur ne suffit pas', 'L_spanner'],
      ['Non, une instance principale suffit, avec des réplicas ailleurs au besoin', 'pg'],
    ],
  },
  pg: {
    q: 'PostgreSQL, avec de fortes exigences : performance, HTAP ou IA dans la base ?',
    words: 'HTAP : lancer des analyses directement sur la base de l’application, sans la recopier.',
    o: [
      ['Oui', 'L_alloy'],
      ['Non, un moteur managé standard : MySQL, PostgreSQL, SQL Server', 'L_sql'],
    ],
  },
  nosql: {
    q: 'Quel profil d’accès ?',
    o: [
      ['Des documents JSON, des apps web ou mobiles, une synchro en temps réel', 'L_fs'],
      ['Un très gros débit, une faible latence, des séries temporelles ou de l’IoT', 'L_bt'],
    ],
  },
  ing: {
    q: 'Quel mode d’ingestion ?',
    words: 'CDC : chaque modification de la base est recopiée aussitôt ailleurs.',
    o: [
      ['Un flux d’événements en temps réel', 'stream'],
      ['La réplication continue (CDC) d’une base vers l’analytique', 'L_ds'],
      ['Un chargement par lots, ou une migration', 'batch'],
    ],
  },
  stream: {
    q: 'Un écosystème Kafka existe-t-il déjà (producteurs, connecteurs) ?',
    o: [
      ['Oui', 'L_kafka'],
      ['Non', 'L_pubsub'],
    ],
  },
  batch: {
    q: 'Quelle source, et vers quelle destination ?',
    o: [
      ['Un SaaS, une base, un entrepôt ou des fichiers, à charger dans BigQuery (Google Ads, Oracle, Snowflake, S3…)', 'L_dts'],
      ['Des fichiers à copier vers Cloud Storage, depuis S3, Azure, un site ou le web', 'files'],
      ['Une base de données à migrer vers Cloud SQL ou AlloyDB', 'L_dms'],
      ['Des sources hétérogènes, sans code', 'L_fusion'],
    ],
  },
  files: {
    q: 'Le réseau permet-il de transférer le volume dans un délai acceptable ?',
    o: [
      ['Oui, ou les fichiers sont déjà dans un autre cloud', 'L_sts'],
      ['Non : des centaines de To sur site, plus d’une semaine d’envoi', 'L_ta'],
    ],
  },
  proc: {
    q: 'D’où pars-tu ?',
    o: [
      ['Les données sont déjà dans BigQuery, transformations en SQL (ELT)', 'elt'],
      ['Du code Spark ou Hadoop existant', 'L_spark'],
      ['Un nouveau pipeline, batch ou streaming', 'newpipe'],
      ['Une équipe qui ne code pas, des sources hors de BigQuery', 'L_fusion'],
    ],
  },
  elt: {
    q: 'Un traitement en continu, sur un flux ?',
    o: [
      ['Non, du batch ou de l’incrémental', 'L_dataform'],
      ['Oui, du SQL en continu', 'L_cq'],
    ],
  },
  newpipe: {
    q: 'Du streaming exigeant, ou une équipe sans expérience de Spark ?',
    words: 'Fenêtrage : calculer par tranches de temps. État : se souvenir des événements passés. Exactly-once : chaque événement compte une seule fois.',
    o: [
      ['Oui : fenêtrage, état, exactly-once, ou pas de Spark dans l’équipe', 'L_dataflow'],
      ['Non, surtout du batch, et l’équipe maîtrise Spark ou PySpark', 'L_spark'],
    ],
  },
  orch: {
    q: 'Que faut-il orchestrer ?',
    words: 'DAG : des tâches qui s’enchaînent selon leurs dépendances.',
    o: [
      ['Des DAG complexes, sur plusieurs systèmes (Airflow)', 'L_composer'],
      ['Un enchaînement d’API ou de services serverless', 'L_workflows'],
      ['Seulement du SQL dans BigQuery', 'L_dataform'],
      ['Un simple déclenchement planifié', 'L_sched'],
    ],
  },
  ana: {
    q: 'Qui consomme, et comment ?',
    words: 'Couche sémantique : une seule définition de chaque indicateur, la même pour tous.',
    o: [
      ['Des analystes, en SQL ou en notebooks', 'L_bqstudio'],
      ['Des tableaux de bord rapides, en libre-service', 'L_lstudio'],
      ['Une BI d’entreprise gouvernée, une couche sémantique, de l’analytique embarquée', 'L_looker'],
      ['Des questions en langage naturel', 'L_ca'],
    ],
  },
  gov: {
    q: 'Quel enjeu ?',
    words: 'Dé-identifier : masquer ou remplacer ce qui permet de reconnaître une personne.',
    o: [
      ['Catalogue, lignage, qualité, glossaire métier', 'L_kc'],
      ['Détecter des données sensibles et les dé-identifier', 'L_sdp'],
      ['Partager des données avec d’autres équipes ou organisations', 'L_share'],
      ['Contrôler l’accès par colonne ou par ligne, masquer selon le lecteur', 'L_fgac'],
    ],
  },
  ml: {
    q: 'Quel besoin ?',
    words: 'RAG : l’IA cherche d’abord dans tes documents, puis répond. MLOps : industrialiser les modèles, de l’entraînement au suivi.',
    o: [
      ['Des modèles ou des LLM appelés en SQL, sur des données BigQuery', 'L_bqml'],
      ['Construire une application ou un agent IA, des modèles sur mesure, du MLOps', 'L_vertex'],
      ['Chercher par le sens, faire répondre une IA à partir de documents (RAG)', 'vec'],
    ],
  },
  vec: {
    q: 'Où vivent les données ?',
    o: [
      ['Dans BigQuery, pour de l’analytique ou du batch', 'L_bqvec'],
      ['Dans une base applicative, avec une faible latence', 'L_alloy'],
      ['Dans un index de vecteurs dédié, à très grande échelle', 'L_vvs'],
      ['Dans des documents ou des pages web, sans index à gérer soi-même', 'L_agentsearch'],
    ],
  },
};

export const DOCS = 'https://docs.cloud.google.com/';

export const products: Record<string, Product> = {
  bq: {
    name: 'BigQuery',
    what: 'Entrepôt serverless, stockage et calcul séparés, SQL standard, facturé à la requête ou en capacité (slots).',
    bestFor: 'Data warehouse, analytique à grande échelle, BI.',
    example: 'Comparer trois ans de ventes en une requête.',
    instead: 'Cloud Storage et des tables externes si les données restent brutes.',
    alt: [['Cloud Storage', 'gcs']],
    doc: 'bigquery/docs/introduction',
    aka: 'data warehouse entrepôt de données csv',
  },
  lake: {
    name: 'BigQuery et Lakehouse (ex-BigLake, tables Iceberg)',
    what: 'Des tables Apache Iceberg gérées sur Cloud Storage, lisibles depuis BigQuery, Spark ou d’autres moteurs, avec la gouvernance de BigQuery.',
    bestFor: 'Lakehouse ouvert, plusieurs moteurs, plusieurs clouds.',
    example: 'Lire les mêmes tables depuis BigQuery et depuis Spark.',
    instead: 'BigQuery seul si un moteur suffit.',
    alt: [['BigQuery', 'bq']],
    doc: 'lakehouse/docs/introduction',
    aka: 'iceberg data lakehouse delta',
  },
  spanner: {
    name: 'Spanner',
    what: 'Base relationnelle distribuée, cohérence forte, montée en charge horizontale quasi illimitée, SLA jusqu’à 99,999 %.',
    bestFor: 'Systèmes critiques mondiaux : paiement, stocks, jeu en ligne.',
    example: 'Débiter un compte depuis deux continents sans jamais se tromper de solde.',
    instead: 'AlloyDB si une seule instance principale suffit pour les écritures.',
    alt: [['AlloyDB', 'alloy']],
    doc: 'spanner/docs',
    aka: 'base mondiale distribuée',
  },
  alloy: {
    name: 'AlloyDB for PostgreSQL',
    what: 'Compatible PostgreSQL, avec un moteur colonnaire pour l’analytique, des fonctions d’IA et des vecteurs dans la base.',
    bestFor: 'Applications PostgreSQL exigeantes, HTAP, RAG au plus près de l’application.',
    example: 'Une application PostgreSQL très chargée, qu’on interroge aussi pour des analyses.',
    instead: 'Cloud SQL pour PostgreSQL si le besoin est standard, recherche vectorielle comprise.',
    alt: [['Cloud SQL', 'sql']],
    doc: 'alloydb/docs/overview',
    aka: 'postgres pgvector rag chatbot',
  },
  sql: {
    name: 'Cloud SQL',
    what: 'MySQL, PostgreSQL ou SQL Server managés : sauvegardes, haute disponibilité, réplicas.',
    bestFor: 'Applications classiques, reprise d’une base existante telle quelle.',
    example: 'Les commandes d’un site e-commerce.',
    instead: 'AlloyDB quand PostgreSQL devient le goulot. Pour garder Oracle tel quel, Oracle Database@Google Cloud.',
    alt: [['AlloyDB', 'alloy']],
    doc: 'sql/docs/introduction',
    aka: 'mysql postgres postgresql sqlserver oracle',
  },
  fs: {
    name: 'Firestore',
    what: 'Base documentaire serverless, synchro en temps réel et mode hors ligne pour les clients web et mobiles.',
    bestFor: 'Backends d’applications, profils, catalogues.',
    example: 'Les profils et les messages d’une application mobile.',
    instead: 'Bigtable pour des accès par clé à très haut débit.',
    alt: [['Bigtable', 'bt']],
    doc: 'firestore/native/docs/overview',
    aka: 'mongodb firebase nosql json',
  },
  bt: {
    name: 'Bigtable',
    what: 'NoSQL en colonnes larges, des millions d’opérations par seconde à quelques millisecondes, compatible avec l’API HBase.',
    bestFor: 'IoT, séries temporelles, adtech, features de ML.',
    example: 'Les relevés de millions de capteurs, seconde par seconde.',
    instead: 'Firestore pour des documents, des transactions ou une synchro avec les clients.',
    alt: [['Firestore', 'fs']],
    doc: 'bigtable/docs/overview',
    aka: 'hbase cassandra nosql clé valeur capteurs',
  },
  gcs: {
    name: 'Cloud Storage',
    what: 'Stockage objet ; classes Standard, Nearline, Coldline et Archive (ou Autoclass) selon la fréquence d’accès.',
    bestFor: 'Data lake brut, sauvegardes, médias, fichiers d’échange.',
    example: 'Garder des images, des exports CSV ou des sauvegardes.',
    instead: 'Lakehouse pour exposer ces fichiers comme des tables.',
    alt: [['Lakehouse', 'lake']],
    doc: 'storage/docs/introduction',
    aka: 'bucket s3 csv excel pdf archive',
  },
  mem: {
    name: 'Memorystore',
    what: 'Valkey ou Redis managés. Memcached est déprécié, avec un arrêt annoncé le 31 janvier 2029.',
    bestFor: 'Cache, sessions, classements.',
    example: 'Garder les sessions des visiteurs pour ne pas relire la base à chaque page.',
    instead: '—',
    doc: 'memorystore/docs',
    aka: 'redis valkey memcached',
  },
  ds: {
    name: 'Datastream',
    what: 'Réplication (CDC) serverless depuis MySQL, PostgreSQL, Oracle, SQL Server, MongoDB, Spanner ou Salesforce, vers BigQuery ou Cloud Storage.',
    bestFor: 'Suivre une base opérationnelle côté analytique, en quasi temps réel.',
    example: 'Voir dans BigQuery une commande quelques instants après son passage en base.',
    instead: 'Database Migration Service pour une migration ponctuelle.',
    alt: [['Database Migration Service', 'dms']],
    doc: 'datastream/docs/overview',
    aka: 'cdc réplication copier oracle',
  },
  kafka: {
    name: 'Managed Service for Apache Kafka',
    what: 'Des clusters Kafka managés, compatibles avec les clients et les connecteurs existants.',
    bestFor: 'Reprendre un existant Kafka sans rien réécrire.',
    example: 'Déplacer vers Google Cloud des applications qui parlent déjà à Kafka.',
    instead: 'Pub/Sub pour un nouveau projet sans attache à Kafka.',
    alt: [['Pub/Sub', 'pubsub']],
    doc: 'managed-service-for-apache-kafka/docs/overview',
    aka: 'confluent streaming file d’attente',
  },
  pubsub: {
    name: 'Pub/Sub',
    what: 'Messagerie serverless mondiale, qui s’adapte seule à la charge, avec des abonnements qui écrivent directement dans BigQuery ou Cloud Storage.',
    bestFor: 'Ingestion d’événements, découplage de services.',
    example: 'Recevoir les clics d’un site et les transmettre à plusieurs services.',
    instead: 'Managed Service for Apache Kafka si l’écosystème est déjà Kafka.',
    alt: [['Managed Service for Apache Kafka', 'kafka']],
    doc: 'pubsub/docs/overview',
    aka: 'pubsub file d’attente messages queue streaming',
  },
  dts: {
    name: 'BigQuery Data Transfer Service',
    what: 'Des chargements planifiés et managés vers BigQuery, depuis des SaaS, des bases (Oracle, MySQL, PostgreSQL), des entrepôts comme Snowflake ou des fichiers S3 et Azure.',
    bestFor: 'Alimenter BigQuery régulièrement, sans code.',
    example: 'Recopier chaque nuit une base Oracle ou les chiffres de Google Ads.',
    instead: 'Datastream pour suivre une base en continu, Cloud Data Fusion si le connecteur manque.',
    alt: [['Datastream', 'ds'], ['Cloud Data Fusion', 'fusion']],
    doc: 'bigquery/docs/dts-introduction',
    aka: 'copier base chaque nuit csv excel import',
  },
  sts: {
    name: 'Storage Transfer Service',
    what: 'Des transferts managés vers Cloud Storage depuis S3, Azure, le web ou un site, planifiables et incrémentaux.',
    bestFor: 'Déplacer des fichiers en volume, synchroniser des buckets.',
    example: 'Copier un bucket S3 vers Cloud Storage chaque semaine.',
    instead: 'Transfer Appliance si le réseau ne suit pas, la commande gcloud storage en dessous de 1 To.',
    alt: [['Transfer Appliance', 'ta']],
    doc: 'storage-transfer/docs/overview',
    aka: 'aws copier fichiers bucket',
  },
  ta: {
    name: 'Transfer Appliance',
    what: 'Un boîtier livré sur site, rempli, puis renvoyé à Google.',
    bestFor: 'Migrations hors ligne, de centaines de To à plusieurs Po.',
    example: 'Vider les baies d’un centre de données mal relié à Internet.',
    instead: 'Storage Transfer Service sinon.',
    alt: [['Storage Transfer Service', 'sts']],
    doc: 'transfer-appliance/docs/4.0/overview',
    aka: 'déménagement disque physique',
  },
  dms: {
    name: 'Database Migration Service',
    what: 'Migration de bases (MySQL, PostgreSQL, SQL Server, Oracle) vers Cloud SQL ou AlloyDB, avec réplication continue jusqu’à la bascule.',
    bestFor: 'Migrer avec un arrêt de service minimal.',
    example: 'Passer une base MySQL d’un serveur maison à Cloud SQL.',
    instead: 'Datastream pour une réplication analytique qui dure.',
    alt: [['Datastream', 'ds']],
    doc: 'database-migration/docs/overview',
    aka: 'mysql postgres déplacer migrer',
  },
  fusion: {
    name: 'Cloud Data Fusion',
    what: 'ETL et ELT visuels, nombreux connecteurs, exécution sur Spark.',
    bestFor: 'Équipes d’intégration sans code, sources hétérogènes.',
    example: 'Croiser un ERP et des fichiers en reliant des blocs à l’écran.',
    instead: 'Dataform si tout est déjà dans BigQuery, ou la préparation de données de BigQuery pour rester sans code.',
    alt: [['Dataform', 'dataform']],
    doc: 'data-fusion/docs/concepts/overview',
    aka: 'cdap no-code nocode glisser',
  },
  dataform: {
    name: 'Dataform',
    what: 'Des transformations SQL versionnées dans BigQuery : Git, dépendances, tests, planification.',
    bestFor: 'ELT dans BigQuery, l’équivalent natif de dbt.',
    example: 'Construire chaque nuit les tables de ventes à partir des tables brutes.',
    instead: 'dbt sur BigQuery si l’équipe l’utilise déjà.',
    doc: 'dataform/docs/overview',
    aka: 'dbt sqlx elt',
  },
  cq: {
    name: 'BigQuery continuous queries',
    what: 'Des requêtes SQL qui tournent en continu sur les données qui arrivent et exportent vers Pub/Sub, Bigtable, Spanner ou BigQuery. Il faut une réservation Enterprise ou Enterprise Plus.',
    bestFor: 'Enrichir ou alerter en temps réel, en SQL simple.',
    example: 'Prévenir dès qu’un paiement suspect arrive dans une table.',
    instead: 'Dataflow pour de l’état ou du fenêtrage complexe.',
    alt: [['Dataflow', 'dataflow']],
    doc: 'bigquery/docs/continuous-queries-introduction',
    aka: 'streaming alerte temps réel',
  },
  spark: {
    name: 'Managed Service for Apache Spark',
    what: 'Le nouveau nom de Dataproc et de Serverless for Apache Spark : Spark en serverless ou sur cluster.',
    bestFor: 'Migrations Hadoop ou Spark, PySpark, data science à l’échelle.',
    example: 'Reprendre des traitements PySpark écrits pour un cluster Hadoop.',
    instead: 'Dataflow pour un nouveau pipeline de streaming.',
    alt: [['Dataflow', 'dataflow']],
    doc: 'managed-spark/docs',
    aka: 'hadoop pyspark hive databricks',
  },
  dataflow: {
    name: 'Dataflow',
    what: 'Apache Beam en serverless : le même code pour le batch et le streaming, exactly-once, templates.',
    bestFor: 'Pipelines de streaming, ETL complexes, portabilité.',
    example: 'Compter les clics d’un site par tranche de cinq minutes.',
    instead: 'Managed Service for Apache Spark si l’équipe pense Spark d’abord.',
    alt: [['Managed Service for Apache Spark', 'spark']],
    doc: 'dataflow/docs/overview',
    aka: 'beam fenêtre streaming clics temps réel',
  },
  composer: {
    name: 'Managed Service for Apache Airflow (ex-Cloud Composer)',
    what: 'Apache Airflow managé : des DAG en Python, des centaines d’opérateurs, le suivi des exécutions.',
    bestFor: 'Orchestrer des pipelines data qui touchent plusieurs services.',
    example: 'Attendre un fichier, lancer Spark, puis charger BigQuery et prévenir l’équipe.',
    instead: 'Workflows s’il y a peu d’étapes et pas d’Airflow.',
    alt: [['Workflows', 'workflows']],
    doc: 'composer/docs/composer-3/composer-overview',
    aka: 'dags planifier planification',
  },
  workflows: {
    name: 'Workflows',
    what: 'Orchestration serverless d’appels HTTP et de services Google Cloud, décrite en YAML, facturée à l’étape.',
    bestFor: 'Enchaînements légers, avec gestion des erreurs et reprises.',
    example: 'Appeler trois API l’une après l’autre, et réessayer si l’une échoue.',
    instead: 'Managed Service for Apache Airflow quand les DAG grossissent.',
    alt: [['Managed Service for Apache Airflow', 'composer']],
    doc: 'workflows/docs/overview',
    aka: 'step functions yaml',
  },
  sched: {
    name: 'Cloud Scheduler',
    what: 'Un cron managé qui appelle une URL HTTP (dont l’API de Workflows), Pub/Sub ou App Engine.',
    bestFor: 'Tâches périodiques simples.',
    example: 'Lancer un service tous les matins à six heures.',
    instead: 'Les requêtes planifiées de BigQuery pour du SQL seul.',
    doc: 'scheduler/docs/overview',
    aka: 'cron planifier planification horaire',
  },
  bqstudio: {
    name: 'BigQuery Studio',
    what: 'Un même espace pour le SQL, les notebooks Python (Colab Enterprise) et Spark, avec Gemini en assistance.',
    bestFor: 'Exploration, analyse ponctuelle, data science.',
    example: 'Chercher pourquoi les ventes ont baissé en mars.',
    instead: '—',
    doc: 'bigquery/docs/query-overview',
    aka: 'notebook jupyter python requête',
  },
  lstudio: {
    name: 'Data Studio (ex-Looker Studio)',
    what: 'Des tableaux de bord en libre-service, gratuits, avec beaucoup de connecteurs.',
    bestFor: 'Reporting rapide, partage simple.',
    example: 'Le tableau de bord hebdomadaire d’une équipe commerciale.',
    instead: 'Looker dès qu’il faut une seule définition de chaque KPI, Connected Sheets pour rester dans un tableur.',
    alt: [['Looker', 'looker']],
    doc: 'data-studio',
    aka: 'dashboard rapport graphique excel google sheets',
  },
  looker: {
    name: 'Looker',
    what: 'BI d’entreprise avec une couche sémantique (LookML), des métriques gouvernées et de l’analytique embarquée.',
    bestFor: 'Des KPI partagés et fiables, de l’analytique dans les produits.',
    example: 'Que la marge veuille dire la même chose dans tous les rapports.',
    instead: 'Data Studio pour des besoins légers.',
    alt: [['Data Studio', 'lstudio']],
    doc: 'looker/docs/intro',
    aka: 'dashboard tableaux de bord power bi tableau kpi indicateur',
  },
  ca: {
    name: 'Conversational Analytics (BigQuery, Looker)',
    what: 'Des agents de données qui répondent en langage naturel, à partir du schéma, des métriques et du contexte métier.',
    bestFor: 'Libre-service pour les métiers qui ne font pas de SQL.',
    example: 'Demander « quelles régions progressent ce mois-ci ? » et obtenir un graphique.',
    instead: 'Looker pour gouverner les KPI en amont.',
    alt: [['Looker', 'looker']],
    doc: 'bigquery/docs/conversational-analytics',
    aka: 'chatbot question ia',
  },
  kc: {
    name: 'Knowledge Catalog',
    what: 'L’ex-Dataplex Universal Catalog : catalogue, glossaire, lignage, profilage et qualité des données. Il remplace Data Catalog.',
    bestFor: 'Gouverner et retrouver les données à l’échelle de l’entreprise.',
    example: 'Retrouver qui a produit une table, et si l’on peut s’y fier.',
    instead: '—',
    doc: 'knowledge-catalog/docs/introduction',
    aka: 'data catalog dataplex métadonnées lineage',
  },
  sdp: {
    name: 'Sensitive Data Protection',
    what: 'Découverte, classification et dé-identification (masquage, tokenisation) des données sensibles.',
    bestFor: 'RGPD, protection des données personnelles.',
    example: 'Repérer les numéros de téléphone oubliés dans des commentaires clients.',
    instead: '—',
    doc: 'sensitive-data-protection/docs/sensitive-data-protection-overview',
    aka: 'dlp gdpr anonymiser pii données personnelles',
  },
  share: {
    name: 'BigQuery sharing (ex-Analytics Hub)',
    what: 'Partage de datasets sans copie, data clean rooms, catalogues internes ou publics.',
    bestFor: 'Data mesh, partage avec des partenaires.',
    example: 'Donner à un partenaire l’accès à une table sans la lui envoyer.',
    instead: '—',
    doc: 'bigquery/docs/analytics-hub-introduction',
    aka: 'analytics hub data mesh clean room',
  },
  fgac: {
    name: 'La sécurité fine de BigQuery',
    what: 'Policy tags sur les colonnes, sécurité au niveau des lignes, masquage dynamique, le tout piloté par IAM.',
    bestFor: 'Ouvrir une même table à des populations différentes.',
    example: 'Montrer les salaires aux RH, et une valeur masquée aux autres.',
    instead: 'Des vues autorisées pour les cas simples.',
    doc: 'bigquery/docs/column-level-security-intro',
    aka: 'droits accès permissions rls',
  },
  bqml: {
    name: 'BigQuery ML et ses fonctions d’IA',
    what: 'Entraîner ou appeler des modèles, dont Gemini, directement en SQL : AI.GENERATE, AI.FORECAST, embeddings…',
    bestFor: 'Du ML sans déplacer les données, pour des analystes SQL.',
    example: 'Prévoir les ventes du mois prochain avec une requête SQL.',
    instead: 'Gemini platform pour des modèles sur mesure.',
    alt: [['Gemini platform', 'vertex']],
    doc: 'bigquery/docs/bqml-introduction',
    aka: 'machine learning prédiction llm gemini',
  },
  vertex: {
    name: 'Gemini platform (ex-Vertex AI)',
    what: 'La plateforme ML et IA complète : entraînement, Model Garden, pipelines, feature store, déploiement, agents.',
    bestFor: 'Data science avancée, MLOps, IA générative en production.',
    example: 'Entraîner un modèle de détection de fraude, le déployer et le surveiller.',
    instead: 'BigQuery ML pour les cas simples.',
    alt: [['BigQuery ML', 'bqml']],
    doc: 'gemini/platform/overview',
    aka: 'machine learning chatbot agent llm model garden',
  },
  bqvec: {
    name: 'La recherche vectorielle de BigQuery',
    what: 'Des index vectoriels et VECTOR_SEARCH en SQL, avec des embeddings générés automatiquement.',
    bestFor: 'RAG analytique, similarité à grande échelle.',
    example: 'Rapprocher des millions de tickets clients qui parlent du même problème.',
    instead: 'AlloyDB quand l’application attend une réponse rapide.',
    alt: [['AlloyDB', 'alloy']],
    doc: 'bigquery/docs/vector-search-intro',
    aka: 'embeddings similarité rag',
  },
  agentsearch: {
    name: 'Agent Search (ex-Vertex AI Search)',
    what: 'Un moteur de recherche managé sur des documents, des sites web ou des données structurées, avec des réponses rédigées par l’IA.',
    bestFor: 'Interroger une base documentaire sans construire ni entretenir d’index.',
    example: 'Un chatbot qui répond à partir de la documentation interne.',
    instead: 'Vector search in Gemini pour maîtriser les embeddings et l’index.',
    alt: [['Vector search in Gemini', 'vvs']],
    doc: 'generative-ai-app-builder/docs',
    aka: 'chatbot rag pdf documents intranet vertex ai search',
  },
  vvs: {
    name: 'Vector search in Gemini (ex-Vertex AI Vector Search)',
    what: 'Recherche vectorielle approchée managée, des milliards de vecteurs, faible latence.',
    bestFor: 'Recommandation, recherche sémantique à très grande échelle.',
    example: 'Proposer des produits qui ressemblent à celui qu’on regarde.',
    instead: 'AlloyDB ou BigQuery, selon où vivent les données.',
    alt: [['AlloyDB', 'alloy'], ['BigQuery', 'bqvec']],
    doc: 'gemini-enterprise-agent-platform/build/vector-search/overview',
    aka: 'embeddings similarité recommandation rag matching engine',
  },
};

export const isProduct = (next: string) => next.startsWith('L_');
export const productOf = (next: string) => products[next.slice(2)];

/** French typography for strings the script writes after the page's own `typeset` has run. */
export const nbsp = (text: string) => text.replace(/ (?=[:;?!»%])/g, '\u00a0');
