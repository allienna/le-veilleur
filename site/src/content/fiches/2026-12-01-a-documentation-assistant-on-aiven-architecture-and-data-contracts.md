---
title: "A documentation assistant on Aiven: architecture and data contracts"
date: 2026-12-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Faiven.io%2Fblog%2Fdocumentation-assistant-architecture-data-contracts%3Futm_source=tldrdata/1/010001a22c28abbb-c29c9120-d268-4970-a5dc-b8f486f1e8ca-000000/r9CaTimqfsLvB8LU2nREmnPCaHuBuBh_W6wEEg7POXo=452"
keywords: ["RAG", "Kafka", "pgvector", "OpenSearch", "data contracts", "architecture de données"]
theme: "Data"
tone: "tutorial"
used_in: ["2026-12-01"]
---

## Résumé
Cet article (Partie 1 d'une série de trois sur Aiven) détaille l'architecture d'un assistant documentaire capable de répondre à des questions sur Kafka, PostgreSQL et OpenSearch, en combinant la documentation officielle d'Aiven et celle des projets open source sous-jacents. Le défi central est que ces deux sources de documentation peuvent être toutes deux correctes mais contradictoires (ex. éditer un fichier de config vs. passer par l'API managée) ce qui impose de taguer chaque passage avec son autorité (`platform` vs `upstream`) et d'arbitrer explicitement les conflits. L'architecture repose entièrement sur des services managés Aiven (Kafka, Connect, PostgreSQL/pgvector, OpenSearch, Valkey, AI Gateway, ClickHouse, Grafana) reliés par seulement quatre petits programmes maison (fetcher, worker d'embedding, API, évaluateur). L'auteur insiste sur le fait que chaque choix risqué a été testé concrètement (ex. écriture de vecteurs via Kafka Connect, cache sémantique) plutôt que supposé.

## Points clés
- La plateforme combine documentation Aiven et documentation upstream ; chaque passage indexé porte un champ `source_authority` (`platform` ou `upstream`) car les deux versions peuvent être correctes mais inapplicables à un contexte managé.
- L'indexation passe entièrement par des connecteurs Kafka Connect managés (JDBC sink vers pgvector, sink OpenSearch) : aucun code d'indexation personnalisé n'a été nécessaire après tests.
- La recherche hybride (vecteur + mots-clés, fusionnés par reciprocal rank fusion) améliore la pertinence, mais seul un quota par source (3 passages platform + 3 upstream) garantit qu'un document "platform" pertinent ne soit pas noyé par des résultats upstream proches sémantiquement.
- Un cache sémantique de réponses a été testé puis abandonné : une question au sens opposé ("supprimer des partitions" vs "ajouter des partitions") s'est révélée plus proche en distance d'embedding (0,122) que le vrai paraphrase (0,145), rendant le cache sémantique dangereux.
- Le petit modèle d'embedding (encodeur, BAAI/bge-small-en-v1.5, tourne sur CPU) est possédé et versionné strictement, tandis que le grand modèle génératif (décodeur) est simplement loué via l'Aiven AI Gateway, compatible OpenAI.
- Quatre topics Kafka (`documents.raw`, `chunks.embedded`, `inference.results`, `eval.scores`) constituent les contrats de données de tout le système, rejouables et découplés entre indexation et réponse.

## Analyse approfondie

### Ce que l'on construit
L'objectif est un assistant support répondant aux questions sur l'exploitation d'Apache Kafka®, PostgreSQL® et OpenSearch® sur Aiven, en s'appuyant à la fois sur la documentation propre à Aiven et sur la documentation amont de chaque projet open source. Le mélange des deux est ce qui rend le problème intéressant : demander comment modifier `max_connections` sur PostgreSQL, le manuel amont répond "éditez `postgresql.conf` ou utilisez `ALTER SYSTEM` puis redémarrez" — correct en soi, mais sur un service managé l'utilisateur n'a pas accès à ce fichier, et la bonne réponse est de passer par la configuration avancée du service — également correcte. Un assistant qui choisit la mauvaise source envoie l'utilisateur chercher un fichier qui n'existe pas pour lui.

Trois exemples typiques de ces paires contradictoires-mais-correctes :

| Question | Doc amont (upstream) | Doc Aiven (platform) |
|---|---|---|
| Modifier un paramètre PostgreSQL | Éditer `postgresql.conf` ou `ALTER SYSTEM` | Le régler dans la configuration avancée du service |
| Ajouter des partitions à un topic Kafka | Lancer `kafka-topics.sh --alter` sur un broker | Utiliser la console, l'API ou Terraform |
| Obtenir les droits superuser PostgreSQL | Se connecter avec un rôle superuser | `avnadmin` est un rôle admin, pas superuser |

Le design doit donc répondre à une exigence absente d'un tutoriel RAG classique : chaque passage doit porter sa provenance, et le système doit s'en servir lorsque deux passages se contredisent. Ce champ, appelé `source_authority`, prend deux valeurs : `platform` et `upstream`, et apparaît dans tous les schémas de données.

### L'architecture en un diagramme
Trois flux distincts composent le système :

- **Indexation, en batch** : un fetcher clone les dépôts de documentation et publie un événement par page. Un worker découpe chaque page en chunks, les encode en vecteurs, puis publie le résultat. Kafka Connect écrit ensuite chaque chunk dans PostgreSQL et dans OpenSearch. Rien n'est urgent ici : un retard d'une heure ne gêne personne.
- **Réponse, en ligne** : une question arrive à l'API, qui l'encode, interroge les deux bases, fusionne les résultats, construit un prompt et appelle un décodeur via l'Aiven AI Gateway. Un utilisateur attend, donc chaque milliseconde compte.
- **Observation, en continu** : chaque réponse génère un événement de trace (question, passages utilisés, temps de traitement, nombre de tokens). Ces événements atterrissent dans ClickHouse®, lu par Grafana®. Une petite tâche note un échantillon de réponses et publie ces scores au même endroit.

Les deux premiers flux ne s'appellent jamais directement : ils ne partagent que les bases de données. Cette séparation justifie la présence d'un cluster Kafka au centre de l'architecture.

### Service par service, et pourquoi pas plus simple

**Apache Kafka, avec Schema Registry.** On pourrait indexer sans lui, avec un script qui lit la doc et écrit directement en base — cela fonctionne le premier jour. Mais dès que la taille des chunks ou le modèle d'embedding changent, il faut tout rejouer depuis le clone Git. En conservant les pages dans un topic, une réindexation se résume à un consumer qui relit depuis l'offset zéro. Le topic impose aussi un contrat entre étapes : le fetcher ignore qui lit ses événements, le worker ignore qui les a écrits. Les topics "diskless" d'Aiven, conçus pour les flux à très fort débit, n'apportent rien ici puisqu'un corpus documentaire ne représente que quelques milliers d'événements.

**Notre code, sur Aiven Runtime.** Quatre petits programmes :
- le **fetcher** : clone les dépôts de documentation, convertit chaque page en texte brut (le manuel PostgreSQL est livré en SGML et nécessite sa propre conversion), calcule un hash du contenu et enregistre la licence ;
- le **worker de découpage et d'embedding** : héberge l'encodeur ;
- l'**API** : répond aux questions ;
- l'**évaluateur** : note les réponses après coup.

Pourquoi pas un connecteur source Kafka Connect pour les dépôts Git ? Aucun n'existe en version managée, et en développer un sur mesure impliquerait de le packager et de le déployer soi-même. Une tâche de soixante lignes est plus simple à lire, exécuter et expliquer.

**Kafka Connect pour l'indexation.** C'était le doute principal, donc le premier point testé. Le sink JDBC managé peut-il écrire un vecteur dans pgvector sans code personnalisé ? Oui, avec une astuce détaillée dans la section sur les contrats de données. Le sink OpenSearch managé peut-il écrire dans un champ `knn_vector` ? Oui, sous une condition d'ordre de création. Résultat : aucun code d'indexation personnalisé n'est nécessaire. Une version antérieure de ce design prévoyait un worker "indexeur" dédié ; les tests l'ont rendu superflu.

**PostgreSQL avec pgvector, et OpenSearch.** Deux bases pour les mêmes chunks, car chacune excelle dans un domaine différent : pgvector trouve les passages sémantiquement proches de la question, OpenSearch trouve les passages contenant les mêmes chaînes exactes (comme `kafka-topics.sh` ou un code d'erreur), ce que les embeddings gèrent mal. Pourquoi ne pas tout faire avec un seul moteur ? OpenSearch sait faire les deux recherches lui-même, et le fait bien — cela a aussi été testé. Les deux bases sont conservées car la plupart des équipes ont déjà leurs données applicatives dans PostgreSQL, et parce que la Partie 2 comparera les deux configurations avec des chiffres à l'appui.

**Valkey™.** Un cache de réponses à correspondance exacte, et un limiteur de débit. Rien de plus, pour une raison détaillée plus bas.

**Aiven AI Gateway.** Le décodeur est la seule brique non hébergée en interne. La gateway expose un point de terminaison de complétion de chat compatible OpenAI, donc l'API lui parle avec un client standard. Au moment de la rédaction, la gateway est en accès anticipé ; en son absence, tout point de terminaison compatible OpenAI fait l'affaire, y compris un Ollama local en développement.

**ClickHouse et Grafana.** Les événements de trace sont en append-only, larges, interrogés par plage temporelle et agrégation — un cas d'usage typiquement colonnaire. Aiven for ClickHouse lit le topic via son intégration Kafka et une vue matérialisée, donc là non plus aucun consumer à écrire.

### Deux moteurs, quatre recherches
Quand une question arrive, l'API envoie ses mots à OpenSearch et son vecteur à PostgreSQL. Chaque moteur est interrogé deux fois : une fois filtré sur `source_authority = platform`, une fois sur `upstream`. Cela produit quatre petites listes de résultats, fusionnées ensuite par reciprocal rank fusion (RRF) : un passage gagne `1 / (60 + rang)` pour chaque liste où il apparaît, et les scores s'additionnent. Un passage deuxième dans la liste par mots-clés et troisième dans la liste vectorielle obtient 1/62 + 1/63. Seuls les rangs comptent, ce qui évite de devoir comparer des échelles incompatibles (un score BM25 de 14,2 et une similarité cosinus de 0,88 n'ont aucune échelle commune).

Dernière étape : le quota. L'API retient les trois meilleurs passages "platform" et les trois meilleurs passages "upstream" — des valeurs de départ que la Partie 2 affinera.

Pourquoi un quota si la fusion classe déjà tout ? Parce que sans lui, sur un corpus de test de vingt passages, une recherche vectorielle pour la question "comment ajouter des partitions à un topic Kafka" renvoie d'abord trois passages upstream, tous centrés sur `kafka-topics.sh` — le passage Aiven pertinent pour un utilisateur du service managé n'apparaît pas dans le top 3. Ajouter la recherche par mots-clés et la fusion n'a rien changé : le passage "platform" restait troisième. Il n'est remonté qu'avec un filtrage par source. D'où la conclusion centrale de l'article : la recherche hybride améliore la pertinence, mais seul le quota règle la question d'autorité — un meilleur algorithme de classement ne peut pas savoir que, pour cet utilisateur sur cette plateforme, un document correct doit primer sur un autre document également correct ; il faut le lui indiquer explicitement.

Le prompt termine le travail : les passages "platform" sont placés en premier, chaque passage est étiqueté avec sa source, et l'instruction est explicite — en cas de désaccord, le passage "platform" l'emporte, et la réponse doit préciser que la méthode upstream existe mais ne s'applique pas ici.

### Deux modèles, deux traitements différents
La plateforme utilise deux modèles, traités très différemment.

**L'encodeur est possédé.** Il s'agit de `BAAI/bge-small-en-v1.5` : 384 dimensions, environ 130 Mo, exécuté sur CPU via ONNX. Aiven Runtime n'a pas de GPU aujourd'hui, et ce modèle n'en a pas besoin. Il est présent à deux endroits : dans le worker pour l'indexation, et dans l'API pour les questions — ce doit être strictement le même modèle des deux côtés, car des vecteurs issus de deux encodeurs différents ne sont pas comparables, et la recherche renverrait des résultats absurdes sans la moindre erreur visible. Chaque chunk stocke donc sa `model_version`, et l'API refuse de démarrer si la version indexée diffère de la sienne. Une contrainte additionnelle : ce modèle lit au maximum 512 tokens et tronque silencieusement le reste ; la taille des chunks est donc comptée avec le tokenizer de l'encodeur, jamais celui du décodeur.

**Le décodeur est loué.** La génération passe par l'AI Gateway : on envoie un prompt, on reçoit des tokens. Aucun poids à stocker, aucun GPU à trouver, et changer de modèle revient à changer une valeur de configuration.

L'auteur juge cette répartition saine : la partie qui définit l'index, et dont le changement forcerait une réindexation complète, reste sous contrôle direct ; la partie coûteuse à exécuter et qui s'améliore régulièrement reste facilement remplaçable.

### Le cache, et le piège rencontré
Le plan initial prévoyait un cache sémantique : encoder la question entrante, chercher une question similaire déjà répondue, et retourner cette réponse sans relancer de génération. Valkey 9 dispose d'une recherche vectorielle, la fonctionnalité était donc immédiatement disponible — elle a été testée.

Avec la question "Comment ajouter des partitions à un topic Kafka ?" déjà en cache, trois nouvelles questions ont été envoyées :
- "Comment augmenter le nombre de partitions d'un topic existant ?" est un vrai paraphrase. Sa distance à la question en cache est de 0,145 : elle devrait être servie depuis le cache.
- "Comment supprimer des partitions d'un topic Kafka ?" obtient une distance de 0,122 — plus proche que le paraphrase — alors que la réponse est l'inverse : Kafka ne permet pas de réduire le nombre de partitions d'un topic. Un "hit" de cache ici indiquerait à l'utilisateur comment faire quelque chose d'impossible.

Fixer le seuil à 0,15 sert les deux questions ; le fixer à 0,10 n'en sert aucune. Aucune valeur ne les distingue, car un embedding capture le sujet d'une phrase, et "ajouter" contre "supprimer" n'est qu'un seul mot dans une phrase par ailleurs identique.

Valkey conserve donc un cache strict à correspondance exacte. La clé combine la question normalisée, la version du modèle et celle du corpus, ce qui vide le cache automatiquement à chaque réindexation : moins de hits, mais aucun erroné.

### Contrats de données
Quatre topics portent toute l'information :

| Topic | Clé | Un événement représente | Écrit par |
|---|---|---|---|
| `documents.raw` | `doc_id` | une page de documentation, en texte | fetcher |
| `chunks.embedded` | `chunk_id` | un chunk et son vecteur | worker de découpage/embedding |
| `inference.results` | `request_id` | une question répondue | API |
| `eval.scores` | `request_id` | une réponse notée | évaluateur |

**Un chunk** est l'événement consommé par les deux sinks, donc le contrat le plus critique. Trois champs méritent une attention particulière : `token_count` est accompagné du nom de son `tokenizer` (encodeur et décodeur comptent le même texte différemment) ; `content_hash` permet au fetcher d'ignorer les pages inchangées ; et le vecteur voyage sous forme de texte, ce qui amène à la table PostgreSQL.

**La table PostgreSQL.** Le sink JDBC connaît les entiers et les chaînes, pas le type `vector`. Plutôt que de lutter contre le connecteur, la conversion est confiée à une colonne générée par la base de données : le sink écrit `embedding_txt`, PostgreSQL remplit `embedding`. Dans les tests, chaque ligne obtenue comptait bien 384 dimensions et une norme de 1,000. Le sink fonctionne en mode upsert sur `chunk_id` : en rejouant un chunk modifié, le nombre de lignes de la table est resté constant et le vecteur a bien été recalculé. Un index par autorité est créé, puisque chaque recherche est filtrée sur ce champ.

**L'index OpenSearch.** Une règle stricte : créer l'index avant le connecteur. Si le connecteur le crée lui-même, le mapping est deviné et le champ embedding devient un simple tableau de flottants inutilisable par une requête k-NN. L'index porte le nom du topic, et la clé du message devient l'identifiant du document, si bien qu'une relecture écrase les documents existants sans les dupliquer. Le retriever n'utilise que BM25 ici ; le vecteur y est indexé aussi, car cela coûte peu et permet la comparaison prévue en Partie 2. Il a été vérifié que les scores k-NN d'OpenSearch correspondent aux valeurs cosinus de PostgreSQL à la troisième décimale, dans le même ordre : mêmes données, deux moteurs, même résultat — la comparaison sera donc équitable.

**Un événement de trace**, un par réponse, écrit par l'API après le dernier token. Les champs encore à zéro sont des emplacements réservés que la Partie 2 remplira de mesures réelles. `conflict` indique si les passages retenus proviennent des deux sources pour un même produit, et `authority_used` enregistre le côté suivi par la réponse — ces deux champs alimentent le panneau de tableau de bord le plus utile : la fréquence des désaccords entre sources et la décision prise par l'assistant. `lang` permet d'apprendre quelles langues les utilisateurs emploient réellement avant toute décision sur le support multilingue.

Dans ClickHouse, une table utilisant le moteur Kafka lit le topic, et une vue matérialisée copie les lignes dans une table `ReplicatedMergeTree` ordonnée par le temps ; une seconde vue conserve des agrégats par minute pour les tableaux de bord. Un point de vigilance : les tests ont utilisé des messages JSON portant leur propre schéma, requis par le sink JDBC dans ce mode ; la cible reste des schémas enregistrés dans le Schema Registry, bascule que la Partie 2 effectuera en vérifiant que les deux sinks continuent de fonctionner.

### Ce qui a été écarté
- **Un cache de réponses sémantique** : testé, et jugé non sûr (voir ci-dessus).
- **Le fine-tuning du décodeur** : l'assistant a besoin de faits qui changent à chaque version de la documentation ; la recherche documentaire se met à jour en quelques minutes quand une page change, alors qu'un modèle affiné nécessiterait un nouvel entraînement et ne pourrait toujours pas citer sa source.
- **Un routeur de langue devant l'encodeur** : le corpus et la série sont en anglais ; si les traces révèlent une part significative d'autres langues, la solution sera un encodeur multilingue et une réindexation, rendue peu coûteuse par l'usage des topics.
- **Tout faire reposer sur OpenSearch seul** : un choix valide, peut-être le bon pour d'autres cas d'usage ; il reste dans la série comme référence à battre.
- **Une génération asynchrone via un topic** : une version précédente mettait les requêtes en file dans Kafka avec un worker appelant le modèle ; avec un point de terminaison hébergé qui diffuse les tokens en flux, l'API l'appelle désormais directement, et Kafka ne gère plus que ce qui se passe avant et après la réponse.

### Vers la Partie 2
La conception est posée sur le papier et ses points les plus risqués ont été testés. Ce qui manque encore ne peut s'apprendre qu'en exécutant le système : le débit de chunks que l'encodeur traite par seconde sur un petit plan Runtime, le temps pris par chaque étape pour répondre à une question, si le quota de trois-plus-trois est le bon réglage, et si deux moteurs de recherche valent mieux qu'un. La Partie 2 déploiera l'ensemble pas à pas et apportera des chiffres à chacune de ces questions.

## Pourquoi ça compte
Cet article illustre de façon concrète et testée les arbitrages réels d'un système RAG en production multi-sources (gestion de l'autorité des sources, limites de la recherche hybride, dangers d'un cache sémantique), ce qui en fait une référence utile pour quiconque conçoit un assistant documentaire combinant plusieurs référentiels de vérité potentiellement contradictoires.
