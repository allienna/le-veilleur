---
title: "Amazon Athena powered by DuckDB, now available in preview - AWS"
date: 2026-12-07
url: "https://substack.com/redirect/36673027-5e4e-48f6-9c4a-d2d02537a7e2?j=eyJ1IjoiN3Y1bG1jIn0.HlvPOGYPdVknSYzEK1JIj6IFkAFn8zuyjtfU9Mbft9Q"
keywords: ["Athena", "DuckDB", "requêtes analytiques", "Apache Iceberg", "Apache Arrow", "AWS"]
theme: "Data"
tone: "news"
used_in: ["2026-12-07"]
---

## Résumé
AWS lance en préversion « Amazon Athena powered by DuckDB », une version d'Athena intégrant le moteur analytique open-source DuckDB. Cette nouvelle option promet des requêtes jusqu'à 2x plus rapides et jusqu'à 50% moins coûteuses sur de gros volumes de données par rapport à Athena version 3. Elle introduit aussi une API de streaming basée sur Apache Arrow (via un driver ADBC), une extension DuckDB permettant de prototyper des requêtes en local avant de les exécuter à l'échelle sur Athena, ainsi que le support des tables Apache Iceberg v3.

## Points clés
- Performances annoncées : requêtes jusqu'à 2x plus rapides et coûts réduits de jusqu'à 50% sur de larges jeux de données, par rapport à Athena v3.
- Nouvelle API de streaming compatible Apache Arrow avec un driver ADBC (Arrow Database Connectivity), permettant un flux de résultats direct vers les outils de data science sans étape de conversion.
- Nouvelle extension DuckDB pour Athena : développement local des requêtes SQL puis exécution à l'échelle sur Athena.
- Support ajouté des tables Apache Iceberg v3.
- Cas d'usage mis en avant pour les agents IA, qui effectuent souvent de nombreuses requêtes exploratoires avant de répondre à une question.
- Préversion disponible dans 5 régions AWS : US East (Virginie du Nord), US East (Ohio), US West (Oregon), Europe (Irlande) et Asie-Pacifique (Tokyo).

## Analyse approfondie
# Amazon Athena propulsé par DuckDB, désormais disponible en préversion

Amazon Athena propulsé par DuckDB, désormais en préversion, apporte la rapidité et la simplicité de DuckDB, la base de données analytique open-source, au service de requêtes serverless et entièrement géré d'Athena. Les requêtes s'exécutent désormais jusqu'à 2 fois plus vite et coûtent jusqu'à 50% moins cher sur de grands jeux de données, par rapport à Athena version 3. Athena peut répartir une seule requête sur de nombreux nœuds, renvoyant des résultats en quelques secondes sur des dizaines de téraoctets de données.

Les agents IA exécutent souvent de nombreuses requêtes exploratoires avant de répondre à une seule question. Avec Athena propulsé par DuckDB, ces requêtes s'exécutent plus rapidement et coûtent moins cher, ce qui permet aux agents d'obtenir des réponses plus tôt. Les agents et applications peuvent désormais interagir avec Athena via Apache Arrow, en utilisant la nouvelle API de streaming et le driver Arrow Database Connectivity (ADBC), afin que les résultats soient transmis directement en flux vers les outils de data science au fur et à mesure de leur arrivée, sans étape de conversion supplémentaire. Autre nouveauté : l'extension DuckDB pour Athena, une extension open-source qui permet aux utilisateurs de construire du SQL dans DuckDB sur leur ordinateur portable, puis d'exécuter ces requêtes sur Athena lorsqu'ils ont besoin de monter en échelle. Avec l'extension DuckDB, les data engineers peuvent prototyper des transformations de données en local, puis les déployer sur Athena sous forme de requêtes SQL évolutives, au lieu de répartir le travail entre plusieurs requêtes ou de le déplacer vers une autre solution. De plus, Athena propulsé par DuckDB ajoute le support des tables Apache Iceberg v3, permettant aux utilisateurs d'interroger les mêmes données Iceberg qu'ils utilisent à travers leurs autres outils analytiques.

Pour démarrer, rendez-vous dans la console Athena et créez un workgroup ou basculez un workgroup existant vers DuckDB, ou exécutez des requêtes depuis Amazon SageMaker Unified Studio, l'extension DuckDB pour Athena, l'AWS CLI et les SDKs, ou les drivers JDBC, ODBC et ADBC. La préversion est disponible dans les régions US East (Virginie du Nord), US East (Ohio), US West (Oregon), Europe (Irlande) et Asie-Pacifique (Tokyo). Pour en savoir plus, consultez la page produit Amazon Athena et le guide utilisateur Athena.

## Pourquoi ça compte
Cette intégration illustre la tendance des cloud providers à adopter des moteurs analytiques open-source performants (DuckDB) pour accélérer les requêtes et réduire les coûts, tout en renforçant l'interopérabilité avec l'écosystème data moderne (Arrow, Iceberg) — un signal à suivre pour les équipes data qui évaluent leurs stacks analytiques serverless.
