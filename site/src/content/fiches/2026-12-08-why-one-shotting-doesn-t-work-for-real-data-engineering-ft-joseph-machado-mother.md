---
title: "Why One-Shotting Doesn't Work for Real Data Engineering ft. Joseph Machado | MotherDuck"
date: 2026-12-08
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fmotherduck.com%2Fblog%2Fwhy-one-shotting-doesnt-work-data-engineering-joseph-machado%2F%3Futm_source=tldrdata/1/010001a250359c17-c46f376b-a692-4574-a6d3-709bdd12aa6e-000000/mLUvwuRVehvbNRNL0nSYeHMuu1yKUWmzIsJwHu_1V4U=452"
authors: ["Joseph Machado"]
keywords: ["data engineering", "IA agentique", "revue de code", "modélisation des données", "spec-driven development", "apprentissage"]
theme: "Data"
tone: "opinion"
used_in: ["2026-12-08"]
---

## Résumé
Cet entretien publié sur le blog de MotherDuck met en scène Joseph Machado, data engineer avec une dizaine d'années d'expérience (LinkedIn, Netflix), aujourd'hui indépendant et formateur via Start Data Engineering. Il y explique pourquoi « one-shotter » un projet avec l'IA ne fonctionne pas en data engineering sans compréhension préalable des fondamentaux, pourquoi la revue de code reste indispensable à l'ère des agents, et pourquoi la modélisation des données demeure le cœur du métier, même quand l'accès aux données devient trivial grâce aux agents connectés via MCP. Il partage aussi son flux de travail personnel (papier, Elixir, DeepSeek/Opus, skill « ponytail ») et ses réflexions sur l'apprentissage, l'addiction au prompting et l'avenir des juniors.

## Points clés
- Le « one-shotting » d'applications complexes via l'IA ne marche pas pour lui : sans connaître l'authentification, le logging, le CDN, l'IA seule ne suffit pas.
- Les dashboards deviennent optionnels : ce qui compte, c'est une modélisation des données propre et des SLA respectés ; le reste (visualisation, accès via MCP) peut être délégué aux agents.
- La revue de code reste le point critique : Joseph lit systématiquement le code généré (sauf l'UI/HTML qu'il déteste), cherche les modes de défaillance et les risques de sprawl de fichiers.
- Il privilégie le papier et la planification manuelle avant de prompter, pour éviter l'« addiction » au prompting et la dérive non contrôlée des agents.
- Il n'adopte pas le Spec-Driven Development de façon systématique : pour les petits projets, il itère directement sans spec figée au départ.
- Il n'optimise pas ses choix de langage pour l'IA (il utilise Elixir pour ses primitives, Python/SQL pour la data), bien qu'il note qu'Elixir semble particulièrement bien généré par les modèles.

## Analyse approfondie

**Apprendre et suivre sa curiosité à l'ère de l'IA**

Joseph a récemment quitté Netflix pour se consacrer à Start Data Engineering et développe sa propre plateforme de cours (un clone de Podia) en Elixir/Phoenix — un choix motivé par les primitives du langage plutôt que par sa compatibilité avec les agents IA. Il explique apprendre toujours par les livres et la documentation (actuellement « Elixir in Action »), en se fixant des défis concrets (encoder une vidéo, implémenter OAuth). Il se dit sceptique devant les démonstrations de « one-shotting » spectaculaire vues sur les réseaux sociaux : sans maîtriser les concepts sous-jacents (auth, logging, hébergement), le résultat ne tient pas.

Sur l'avenir du rôle de data analyst face à Claude ou aux agents : il estime que la création de dashboards devient de moins en moins nécessaire — ce qui compte, ce sont les chiffres et les réponses, pas forcément la visualisation. Ce qui reste non négociable selon lui : une **modélisation des données rigoureuse et des SLA fiables**. Une fois ces bases posées, l'accès aux données peut être démocratisé via MCP, les parties prenantes posant directement leurs questions aux agents.

**Exhaustion, addiction au prompting et discipline de travail**

Interrogé sur l'auto-amélioration récursive de l'IA (RSI), Joseph reste prudent et préfère se concentrer sur sa propre méthode : il travaille par petits incréments, lit la documentation, planifie avant de déléguer à l'IA, puis fait réviser son plan avant implémentation. Il ne pense pas produire des solutions réellement « novatrices » — selon lui, l'essentiel du travail consiste à recombiner des connaissances existantes (il cite Kimball) pour un cas d'usage propre à l'entreprise, la vraie valeur résidant dans l'identification du bon problème à résoudre.

Sur le sort des juniors dans un marché qui ne recrute que des seniors : il reconnaît ne pas avoir de réponse claire pour les 5 à 10 prochaines années. Son conseil : lire des ouvrages de fond (il cite « The Pragmatic Programmer »), construire des projets personnels par curiosité plutôt que pour impressionner, et apprendre en construisant, quitte à multiplier les erreurs de débutant.

Il critique la mise en scène des réseaux sociaux (« tout le monde dit avoir construit un système ultra complexe en un jour — n'y croyez pas ») et préfère lire des livres ou construire ses propres projets plutôt que consommer du contenu qui, selon lui, ne lui apporte rien de durable. Il compare le prompting répété à une mécanique addictive proche du scroll infini : la gratification immédiate d'un résultat qui « marche » pousse à ne plus réfléchir. Pour s'en protéger, il écrit ses tâches à la main sur papier avant de prompter, et s'arrête dès que l'objectif fixé est atteint, sans accepter les suggestions de l'agent pour « aller plus loin ».

**Pourquoi la revue de code reste indispensable**

Même avec des modèles très performants, Joseph continue de relire systématiquement le code produit — à l'exception du HTML/UI, qu'il avoue détester regarder, ce qui peut vite se traduire par des dizaines de fichiers accumulés sans supervision. Sa méthode de revue repose sur la compréhension des fondamentaux (dans son cas, la documentation d'Elixir), la capacité à repérer des modes de défaillance, et surtout à savoir quand arrêter la revue (« knowing when to stop is also kind of crucial »). Il mentionne en parallèle la pratique de Maggie Appleton (GitHub Next), qui esquisse sur papier avant de laisser l'agent construire — une discipline similaire à la sienne.

Sur le Spec-Driven Development (SDD), il adopte une position pragmatique : il ne part pas systématiquement d'une spécification écrite, car il ne sait souvent pas à l'avance à quoi ressemblera le résultat final pour un petit projet ou pipeline SQL simple ; il préfère itérer directement avec l'IA. Il relit toujours le code généré, vérifie la sécurité des routes, et reste vigilant sur la tendance des agents à ne pas couvrir tous les cas d'erreur ou à introduire une complexité inutile.

Sur son outillage personnel : il utilise un skill nommé « ponytail », conçu pour inciter l'agent à produire du code minimal et condensé (« le meilleur code est celui que vous n'avez jamais écrit »). Sa pile technique actuelle associe un modèle type Pi avec OpenCode Zen, ce skill, et des snippets personnalisés — une configuration volontairement simple mais extensible. Il utilise aussi des notebooks Marimo, dont les agents comprennent les variables, ainsi que des notes papier et Neovim en mode Org pour conserver une trace de sa pensée, qu'il juge évolutive dans le temps (ce qu'il pensait il y a trois ans n'est plus ce qu'il pense aujourd'hui).

Un point de vigilance récurrent dans sa revue : le risque de dispersion excessive du code en de nombreux fichiers quand on laisse l'agent itérer sans contrôle — un signal qu'il considère comme une alerte nécessitant refactor.

**Modèles utilisés, sémantique et choix de langage**

Sur le choix du modèle, Joseph alterne entre les derniers modèles Opus et DeepSeek, ce dernier pour son coût et sa rapidité, sans percevoir de différence déterminante dans ses résultats — argument qu'il relie au fait qu'il reste impliqué à chaque étape du processus, ce qui réduit l'impact du choix du modèle.

Sur le retour en grâce de la couche sémantique (ontologies, catalogues de données) : il relativise selon la taille de l'entreprise — un simple fichier Excel suffit pour une petite structure, des commentaires de colonnes avec un service de métadonnées pour une structure moyenne, et un véritable catalogue de données avec vérifications PII et métriques (dbt metrics, Apache Ossie/Open Semantic Interchange) pour les grandes entreprises. Il cite les systèmes internes construits chez Netflix et LinkedIn, comparables à LookML, pour définir dimensions et métriques.

Sur les langages, il reste attaché à Python et SQL pour la data engineering, et à Elixir pour le développement web (grâce à son modèle d'acteurs et OTP, léger et performant pour l'asynchrone). Il ne choisit pas un langage parce que l'IA le génère bien, mais reconnaît qu'Elixir semble particulièrement bien supporté par les modèles — un constat qu'il relie à un article du créateur d'Elixir sur les raisons pour lesquelles ce langage convient bien aux agents (immutabilité, lisibilité, documentation, stabilité, feedback rapide, faible complexité opérationnelle, introspection). Sur Rust, il comprend l'intérêt pour les traitements intensifs en CPU, mais ne l'adopterait que si le gain de performance (par exemple pour un moteur de traitement façon Polars) justifiait l'investissement d'apprentissage ; pour son usage web actuel, ce n'est pas nécessaire.

**Conclusion de l'entretien**

En repensant à ses années chez Netflix (avant la généralisation des boucles agentiques, où l'IA assistait déjà la revue mais toujours avec supervision humaine), Joseph note qu'il est plus facile de « pousser » des décisions dans une petite entreprise (au prix de quelques erreurs) que dans une grande structure où la recherche de consensus freine l'exécution — il relie cette réflexion au livre « Managing Oneself » de Peter Drucker. Il conclut sur une note mesurée : il évite le discours alarmiste autour de l'IA, estimant qu'il y a aussi beaucoup de positif, à condition de garder en tête pour qui et pourquoi on construit quelque chose — sans quoi, selon lui, on ne produit que du désordre.

## Pourquoi ça compte
Ce témoignage de praticien nuance le discours ambiant sur l'autonomie des agents IA en data engineering : il rappelle que la modélisation des données et la revue de code restent les compétences différenciantes, et illustre des pratiques concrètes (planification papier, SDD sélectif, choix de langage indépendant de l'IA) utiles pour calibrer l'adoption de l'IA en ingénierie de données.
