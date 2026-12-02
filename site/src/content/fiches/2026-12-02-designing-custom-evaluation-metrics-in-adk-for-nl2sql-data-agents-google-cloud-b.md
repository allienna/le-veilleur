---
title: "Designing Custom Evaluation Metrics in ADK for NL2SQL Data Agents | Google Cloud Blog"
date: 2026-12-02
url: "https://cloud.google.com/blog/topics/developers-practitioners/designing-custom-evaluation-metrics-in-adk-for-nl2sql-data-agents/"
authors: ["Rupjit Chakraborty"]
keywords: ["NL2SQL", "agents IA", "Google ADK", "évaluation de modèles", "BigQuery", "LLM-as-a-Judge"]
theme: "IA"
tone: "tutorial"
used_in: ["2026-12-02"]
---

## Résumé
Cet article du blog Google Cloud, signé par Rupjit Chakraborty (AI Engineer), explique pourquoi les métriques d'évaluation standards — correspondance exacte de chaîne SQL et diff naïf de table — échouent à juger correctement les agents NL2SQL construits avec l'Agent Development Kit (ADK) de Google et connectés à des entrepôts comme BigQuery. Il identifie cinq pièges sémantiques récurrents (alias de colonnes, ordre des colonnes, ordre des lignes, type/précision numérique, colonnes supplémentaires) qui génèrent des faux négatifs sur des requêtes pourtant correctes. L'auteur propose une architecture d'évaluation à trois couches combinant évaluation de trajectoire d'outils, métrique sémantique déterministe personnalisée, et jugement par un LLM sur rubrique, puis détaille pas à pas l'implémentation Python d'un évaluateur SQL sémantique enregistré comme métrique personnalisée dans ADK.

## Points clés
- Les métriques natives d'ADK (tool_trajectory_avg_score, response_match_score) pénalisent à tort des variations SQL valides et utiles générées par un LLM.
- Cinq pièges identifiés : alias de colonnes, permutation des colonnes, ordre des lignes non garanti, équivalence de type/précision numérique, colonnes supplémentaires utiles (« superset »).
- Architecture d'évaluation en trois couches : trajectoire d'outils (natif ADK), équivalence sémantique déterministe (métrique personnalisée, sans coût LLM), et évaluation qualitative par LLM-juge sur rubrique.
- L'évaluateur personnalisé normalise les valeurs, aligne les colonnes par comptage de fréquence (collections.Counter), cherche un mapping un-à-un entre colonnes, puis compare les lignes de façon invariante à leur ordre.
- Le dispositif se déploie en un module Python (nl2sql_custom_metric.py) enregistré via le champ custom_metrics d'eval_config.json, puis exécuté avec la commande adk eval.

## Analyse approfondie

### Le dilemme de l'évaluateur
Ce dilemme naît du décalage entre des assertions de test rigides et la souplesse sémantique du SQL. Une requête générée peut renvoyer exactement la bonne réponse métier tout en échouant face à une « correspondance exacte de chaîne » (comparaison textuelle brute du SQL) ou à un « diff naïf de table » (comparaison cellule par cellule, par en-tête de colonne et position de ligne). Les outils d'évaluation standards supposent qu'il n'existe qu'une seule façon valide d'écrire une requête ou de structurer un résultat, ce qui pénalise à tort des agents performants pour des améliorations cosmétiques ou utiles à l'utilisateur.

Pour évaluer correctement des agents de données modernes, l'article propose de combiner trois couches dans ADK :
1. **Évaluation de trajectoire (métrique native ADK)** : vérifier que l'agent appelle les bons outils dans le bon ordre via le critère tool_trajectory_avg_score, configuré avec match_type=IN_ORDER et ignore_args=true, pour ne pas sanctionner de simples variations syntaxiques SQL.
2. **Équivalence sémantique déterministe (métrique personnalisée)** : normaliser le jeu de résultats de référence (« gold standard ») et celui prédit par l'agent dans une forme canonique commune, afin de vérifier leur équivalence sans aucun coût en tokens LLM.
3. **Évaluation par rubrique (LLM-as-a-Judge)** : utiliser le critère rubric_based_final_response_quality_v1 pour confirmer que les colonnes de contexte ajoutées sont réellement utiles et que le résumé en langage naturel de l'agent correspond bien aux données renvoyées.

### Les cinq complexités cachées de l'évaluation SQL
En s'appuyant uniquement sur la correspondance exacte de chaîne ou le diff naïf de table, un pipeline d'évaluation génère des faux négatifs dans cinq scénarios courants.

**1. Le problème des alias (noms de colonnes différents)**
Un agent basé sur un LLM améliore souvent la lisibilité en renommant les colonnes avec AS — par exemple en présentant un identifiant cryptique comme prod_sale_rev_fy25 sous la forme « Revenue FY2025 ». Même si la requête de l'agent est plus lisible, la correspondance exacte de chaîne et le diff naïf échouent tous deux car les en-têtes de colonnes diffèrent.

**2. Le problème de permutation (ordre des colonnes différent)**
L'ordre des colonnes dans une clause SELECT ne change pas la signification sémantique des données. Un agent peut sélectionner les colonnes requises dans un ordre différent de la requête de référence, ce qui fait échouer le diff naïf même si chaque enregistrement contient exactement les attributs demandés.

**3. Le problème du tri (ordre des lignes différent)**
Sauf demande explicite via ORDER BY, le standard SQL ne garantit pas l'ordre des lignes : deux requêtes identiques peuvent renvoyer leurs lignes dans un ordre différent selon les plans d'exécution parallèles d'un entrepôt distribué comme BigQuery. Le diff naïf échoue en imposant un ordre arbitraire à des requêtes non ordonnées — à l'inverse, si le prompt demande explicitement un classement (« top 5 clients »), l'évaluateur doit alors exiger le respect de l'ordre des lignes.

**4. Le problème du type de données et de la précision**
La requête d'un agent peut renvoyer des valeurs dans un type ou une précision numérique différente mais mathématiquement équivalente (par exemple DECIMAL(10,2) côté référence contre une colonne numérique brute côté agent). 99.50 et 99.5 sont mathématiquement égaux, mais une comparaison de chaînes ou de types non normalisée signale ce résultat comme une erreur.

**5. Le problème du superset (colonnes supplémentaires utiles)**
Un agent performant anticipe souvent les questions de suivi en ajoutant des colonnes de contexte pertinentes : à la demande « montre-moi les noms de nos projets actifs », il peut renvoyer project_name, project_lead et due_date là où une requête minimale ne renverrait que project_name. Le diff naïf rejette alors la table prédite pour avoir trois colonnes au lieu d'une, pénalisant l'agent pour un contexte pourtant utile.

### Plan directeur pour une métrique sémantique personnalisée dans ADK
Lorsque les critères natifs d'ADK ne peuvent exprimer une règle propre au domaine comme l'équivalence de jeux de résultats SQL, ADK permet d'écrire une métrique Python personnalisée, enregistrée via le champ custom_metrics de la configuration d'évaluation. Pour éviter qu'une requête erronée ne réussisse par coïncidence, cette métrique doit être associée à des jeux de test réalistes comportant plusieurs lignes.

La métrique personnalisée normalise les jeux de résultats de référence et prédits selon un pipeline en six étapes :
1. **Normalisation standard des valeurs** : convertir les nombres (int, float, Decimal, chaînes numériques) en flottants arrondis à précision fixe, les dates/timestamps en chaînes ISO-8601, et supprimer les espaces superflus du texte.
2. **Alignement des colonnes par comptage de valeurs** : représenter chaque colonne comme un compteur de fréquence non ordonné (collections.Counter) de ses valeurs normalisées, et ne faire correspondre une colonne de référence qu'avec les colonnes prédites partageant exactement les mêmes comptages — ce qui neutralise le problème des alias.
3. **Filtrage des colonnes en superset** : lorsque le paramètre allow_superset est à True, exiger au moins autant de colonnes prédites que de colonnes de référence (m ≥ k), ne faire correspondre que les colonnes requises, et ignorer les colonnes de contexte supplémentaires.
4. **Mapping un-à-un des colonnes** : identifier une correspondance bijective valide entre chaque colonne de référence et une colonne candidate prédite distincte.
5. **Hachage des lignes invariant à l'ordre** : projeter les lignes prédites via le mapping candidat, puis compter les tuples de lignes avec collections.Counter pour une comparaison invariante à l'ordre des lignes.
6. **Verdict d'égalité** : renvoyer un verdict booléen avec le mapping de colonnes identifié à des fins de débogage ; le wrapper ADK convertit ce verdict en objet EvaluationResult de type réussite/échec.

### Implémentation étape par étape
L'article détaille la construction de l'évaluateur dans un module Python unique (nl2sql_custom_metric.py) et son intégration dans ADK :

1. **Imports et normalisation standard des valeurs** : on importe les modules standards Python nécessaires ainsi que les types d'évaluation d'ADK. La classe SemanticSQLEvaluator compare les valeurs sémantiques entre le résultat de référence et celui prédit. Une fonction utilitaire _norm résout la complexité n°4 (types et précision) en convertissant entiers, flottants, objets Decimal et chaînes numériques (comme « 99.50 ») en flottants arrondis, en formatant les dates en ISO, et en nettoyant les espaces du texte. L'article précise que les colonnes stockant des codes à zéros de tête (codes postaux « 02134 ») ou des identifiants 64 bits sous forme de chaînes doivent rester des chaînes pour ne pas être converties en flottants par erreur.
2. **Validation de forme et alignement des colonnes par comptage de valeurs** : la méthode evaluate vérifie d'abord la compatibilité des nombres de lignes et de colonnes, normalise les deux tables en matrices 2D (g_mat, p_mat), calcule un Counter des comptages de valeurs (g_cnts, p_cnts) par colonne, puis compare chaque colonne prédite à une colonne de référence pour établir une correspondance. Cette approche résout à la fois le problème des alias (n°1) et celui du superset (n°5), tout en limitant l'explosion combinatoire sur les tables larges.
3. **Mapping un-à-un des colonnes et hachage des lignes** : faire correspondre les comptages colonne par colonne est nécessaire mais insuffisant, car les valeurs de colonnes différentes doivent rester alignées au sein de chaque ligne. Pour résoudre la permutation des colonnes (n°2) et le tri arbitraire des lignes (n°3), l'évaluateur parcourt les mappings un-à-un valides (len(set(mapping)) == k) parmi les candidats pré-filtrés, puis compare les lignes projetées comme des compteurs de tuples non ordonnés.
4. **Encapsulation en métrique personnalisée ADK** : une fonction _extract_rows garantit que le champ final_response ne contient pas de texte en langage naturel, en récupérant les réponses d'outils via get_all_tool_responses(inv.intermediate_data), en les parcourant en ordre inverse, et en renvoyant la liste « rows » produite par l'outil execute_sql_query de l'agent. La fonction semantic_sql_result_match évalue ensuite le score et fixe l'EvalStatus à PASSED si score == 1.0 ; ADK réinitialise eval_metric.threshold à None avant d'invoquer une métrique personnalisée.
5. **Enregistrement de la métrique personnalisée** : on enregistre semantic_sql_result_match dans eval_config.json, aux côtés de tool_trajectory_avg_score (avec ignore_args=true, pour vérifier l'appel de execute_sql_query sans exiger un texte SQL identique) et de rubric_based_final_response_quality_v1 (qui précise le modèle juge et la rubrique). Le fichier nl2sql.evalset.json contient, pour chaque cas de test, le prompt utilisateur, l'appel attendu de execute_sql_query avec ses lignes de référence, et la réponse en langage naturel attendue.
6. **Exécution** : en supposant qu'un agent ADK expose un outil execute_sql_query(sql: str) -> dict renvoyant {"rows": [...]}, la suite d'évaluation complète à trois couches se lance depuis le terminal avec la commande adk eval.

### Prochaines étapes
L'auteur invite le lecteur à installer l'Agent Development Kit (ADK), à enregistrer la métrique personnalisée semantic_sql_result_match dans son fichier eval_config.json, et à consulter la documentation ADK sur les métriques personnalisées ainsi que les exemples disponibles sur GitHub pour commencer à évaluer ses propres agents de données.

## Pourquoi ça compte
Ce cas d'usage illustre un problème méthodologique central pour toute équipe qui déploie des agents IA génératifs en production : les métriques d'évaluation « de surface » (correspondance textuelle) sont inadaptées dès que la tâche a plusieurs solutions valides, ce qui impose de concevoir des évaluateurs sémantiques sur mesure — un enjeu transposable au-delà du seul SQL, à tout agent produisant des sorties structurées variables.
