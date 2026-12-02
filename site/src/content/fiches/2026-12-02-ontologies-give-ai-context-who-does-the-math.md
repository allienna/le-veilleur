---
title: "Ontologies Give AI Context. Who Does the Math?"
date: 2026-12-02
url: "https://click.dataelixir.com/zlu77zpr2whnh74qe8zfphwwqn23wh6hn0nx2/z2hghnhegqm3kgaph0/aHR0cHM6Ly9iaXQubHkvNGo2WU9JVA=="
authors: ["Dave Mariani", "Mark Palmer", "Keith Belanger"]
keywords: ["ontologies", "couche sémantique", "intelligence artificielle", "gouvernance des données", "déterminisme", "plateforme data"]
theme: "Data"
tone: "news"
used_in: ["2026-12-02"]
---

## Résumé
Cette annonce de webinaire présente une session organisée par AtScale le 16 décembre 2026, consacrée à la manière dont une couche sémantique universelle peut structurer le contexte métier nécessaire pour que l'IA produise des réponses fiables sur des données d'entreprise. L'argument central est que si des acteurs comme Snowflake, Databricks, Microsoft et dbt investissent dans le contexte (ontologies), encore faut-il un moteur capable de calculer les réponses de façon cohérente et reproductible, que la question vienne d'un agent IA ou d'un rapport Power BI. Les intervenants s'appuient sur les travaux de benchmark BIRD-Interact d'AtScale, qui comparent une IA générant du SQL directement sur les tables versus une IA passant par un modèle sémantique et un moteur de calcul dédiés.

## Points clés
- Le contexte métier (tables, définitions) est nécessaire mais insuffisant : il faut aussi un moteur de calcul déterministe pour obtenir des résultats fiables.
- AtScale propose une couche sémantique universelle qui s'appuie sur la plateforme de données déjà en place (Snowflake, Databricks, etc.).
- Le benchmark BIRD-Interact compare la génération de SQL par IA directement sur les tables versus via un modèle sémantique.
- Objectif affiché : obtenir le même résultat partout, qu'on interroge un agent IA ou Excel, avec les mêmes définitions, filtres et contexte de sécurité.
- Proposition de tester les réponses de l'IA par régression contre du SQL de référence, pour détecter la dérive quand modèles, prompts ou définitions changent.
- La sécurité au niveau ligne et colonne est présentée comme appliquée à chaque définition.

## Analyse approfondie
Bibliothèque de ressources : WEBINAIRE

# Les ontologies donnent du contexte à l'IA. Qui fait les calculs ?

Snowflake, Databricks, Microsoft et dbt investissent tous dans des moyens de donner à l'IA un contexte métier plus riche. C'est une bonne nouvelle pour quiconque déploie de l'IA sur des données d'entreprise. Savoir ce que signifie chaque table et où elle se trouve est la première étape vers une bonne réponse.

**16 décembre 2026 | 14h (heure de l'Est) / 11h (heure du Pacifique) (60 minutes)**

Il faut encore un moteur pour faire les calculs. L'IA doit calculer chaque réponse de la même manière à chaque fois, que la question vienne d'un agent ou d'un rapport Power BI. C'est difficile quand la logique est dispersée entre modèles de BI, classeurs Excel et la tête des experts métier.

Dans ce webinaire, Dave Mariani et Mark Palmer d'AtScale rejoignent Keith Belanger pour montrer comment une couche sémantique universelle s'appuie sur la plateforme de données que vous avez déjà adoptée. Elle transforme le contexte de cette plateforme en réponses que l'on peut reproduire et justifier. Ils s'appuieront sur les travaux d'AtScale autour du benchmark BIRD-Interact, qui a comparé une IA écrivant du SQL directement sur les tables de la base de données à une IA travaillant via le modèle sémantique et le moteur de calcul d'AtScale. L'IA peut être probabiliste dans la façon dont elle trouve la donnée. Elle doit être déterministe quand elle fait le calcul.

**Points clés à retenir**

1. **Réduire l'éparpillement sémantique.** Combiner la sémantique de la plateforme et les ontologies avec les tableaux de bord, les feuilles de calcul, les schémas et les connaissances des experts métier en un seul ensemble réutilisable de définitions métier.
2. **Obtenir le même chiffre partout.** Observer un moteur déterministe gérer les calculs complexes, des ratios à chaque niveau aux fenêtres glissantes. À définitions, données, filtres et contexte de sécurité identiques, il renvoie la même réponse qu'on interroge via un agent ou via Excel.
3. **Mesurer jusqu'où on peut faire confiance à l'IA.** Exécuter les réponses de l'IA comme un test de régression par rapport à du SQL de référence (« gold-standard »). Noter chaque métrique au fil du temps pour détecter la dérive quand les modèles, les prompts ou les définitions changent, avec une sécurité au niveau ligne et colonne appliquée à chaque définition.

## Pourquoi ça compte
Ce texte illustre une tendance de fond dans la stack data/IA d'entreprise : le passage du « donner du contexte à l'IA » (ontologies, catalogues) au « garantir la fiabilité du calcul » (couches sémantiques déterministes), un enjeu clé pour la fiabilité des agents IA sur des données métier.
