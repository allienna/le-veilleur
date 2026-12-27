---
title: "Why I Prefer Typed Languages for AI Coding"
date: 2026-12-24
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fjonathannen.com%2Ftyped-languages-for-ai-coding%2F%3Futm_source=tldrnewsletter/1/010001a2a2ad6c21-70c9578b-6585-4c38-aa69-363843ebe637-000000/a3pmnMxPwXCLYG_dUkmAr4057cvvEc7VPmMcXkuRI2c=452"
authors: ["Jonathan Nen"]
keywords: ["langages typés", "TypeScript", "codage assisté par IA", "agents", "Rust"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-24"]
---

## Résumé
L'auteur explique pourquoi il préfère les langages typés, en particulier TypeScript, pour le codage avec des agents IA. Les types offrent de la structure et des interfaces qui permettent à l'humain de garder la main sur l'architecture macro, de contenir le comportement des agents et de relire rapidement les changements via les signatures. Il avance trois raisons pratiques : une boucle de feedback courte, des signatures qui informent l'agent suivant, et des refactorings plus sûrs. Il s'appuie sur les chiffres de GitHub montrant que les développeurs travaillant avec des agents gravitent vers des langages dont la sortie est facile à vérifier.

## Points clés
- Les types apportent *structure* et *interfaces*, qui comptent encore pour les grandes bases de code malgré l'approche de la « Software Singularity ».
- Les interfaces délimitent le comportement des agents ; les changements de types sont le premier endroit où l'auteur regarde lors d'une revue directe.
- Trois raisons concrètes : boucle courte (`tsc` en hook avant le push), types comme briefing pour le prochain agent, refactorings plus sûrs (le compilateur liste tous les points d'appel).
- L'IA de codage se concentre sur cinq langages : TypeScript, Python, JavaScript, Rust et Go ; Rust a doublé ses contributeurs en un an.
- Pour l'auteur, TypeScript est le compromis idéal : assez strict pour que les interfaces aient du sens, et très présent dans les données d'entraînement.

## Analyse approfondie
Je préfère les langages typés pour le codage avec l'IA. Je me tourne souvent vers TypeScript pour dégrossir ce dont j'ai besoin<sup>[1]</sup>.

Cela va à l'encontre de *Views of the Same Thing*. J'y plaçais les types dans une liste avec les specs, les tests et la documentation, et j'affirmais que, pour un agent, toute vue qui reformule une autre représente un « pur risque de dérive » (*drift*).

Sous cet angle, les types sont une autre expression de la « chose » et sont donc soumis à la même dérive. À première lecture, je me contredis donc moi-même.

Ce que les types permettent, ce sont de la *structure* et des *interfaces*. Même si nous approchons de la Software Singularity, je pense qu'il nous reste encore du chemin avant que la structure de votre base de code cesse d'avoir de l'importance. Surtout pour les bases de code plus volumineuses.

Tout comme mes convictions sur les agents et la structure des répertoires, les types aident à piloter le macro : la manière dont la base de code doit être structurée.

Les interfaces fournissent des frontières dans lesquelles on peut contenir le comportement des agents. Elles servent aussi de raccourci. Les changements de types sont généralement le premier endroit que je regarde lorsqu'une revue directe est justifiée. On peut en apprendre beaucoup à partir des changements de signatures, d'autant plus lorsqu'il s'agit de signatures formelles et structurées. C'est le même levier qu'un schéma de sortie, qui « oriente le modèle autant que le parseur ».

Autrement dit : les types sont un levier pour l'humain dans la boucle (*human in the loop*). C'est ainsi que je comprends ce que les agents construisent, et comment je les oriente.

Voici quelques raisons plus précises :

1. **C'est une boucle courte.** `tsc` s'exécute dans un hook avant qu'un agent puisse pousser son code, de sorte qu'une erreur de type est corrigée avant même qu'il y ait une PR.
2. **Les types briefent l'agent suivant.** Une signature indique ce qu'une fonction prend en entrée, et l'agent n'a pas à errer dans la base de code pour le découvrir. Ce sont des repères (*breadcrumbs*) qui peuvent rendre les agents beaucoup plus efficaces.
3. **Les refactorings sont plus sûrs.** Si l'on change une signature, le compilateur liste tous les points d'appel, ce qui compte d'autant plus aujourd'hui que le refactoring est devenu une boucle à part entière.

À l'heure actuelle, le codage par IA semble focalisé sur cinq langages : TypeScript, Python, JavaScript, Rust et Go<sup>[2]</sup>. Les trois premiers sont les plus utilisés sur GitHub, dans cet ordre. Rust a doublé son nombre de contributeurs en un an. Selon la lecture que GitHub fait de ses propres chiffres, les personnes qui travaillent avec des agents « gravitent vers les langages dont la sortie de l'agent est plus facile à vérifier »<sup>[3]</sup>.

Rust représente l'extrémité la plus stricte. L'an dernier, j'ai fait écrire quelque chose en Rust par Claude Code. Rust a été un excellent cas de test pour le *vibe-coding*. Je le connaissais assez pour travailler avec, mais je n'étais pas expert et je ne chipotais pas sur chaque ligne. C'était plutôt libérateur.

Pour moi, TypeScript est probablement le juste milieu, et c'est pourquoi je m'y tourne. Il est assez strict pour qu'une interface ait un sens. C'est le langage le plus utilisé sur GitHub, donc l'agent en a vu beaucoup.

## Pourquoi ça compte
Le choix du langage devient un levier de pilotage et de vérification des agents de code, pas seulement une question de préférence. Cette réflexion éclaire les arbitrages de stack pour les équipes qui industrialisent le développement assisté par IA.
