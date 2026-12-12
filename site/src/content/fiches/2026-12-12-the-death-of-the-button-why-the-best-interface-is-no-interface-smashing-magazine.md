---
title: "The Death Of The Button: Why The Best Interface Is No Interface — Smashing Magazine"
date: 2026-12-12
url: "https://fdoml.r.a.d.sendibm1.com/mk/cl/f/sh/SMK1E8tHeGSV4JmA00HuREMocYES/3_tjjpxtLEnK"
keywords: ["design d'intention", "interface invisible", "UI générative", "agents IA", "UX design", "expérience utilisateur"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-12"]
---

## Résumé
L'article soutient que l'interface graphique fondée sur le point-and-click, avec ses menus, formulaires et entonnoirs de vente, laisse la place à un « Intent-Driven Design ». L'utilisateur y exprime un objectif de haut niveau et des agents IA exécutent les tâches en arrière-plan. Trois produits illustrent cette bascule : Perplexity AI, Vercel v0 et Goblin.tools. L'auteur identifie aussi des risques (illusion de contrôle, effet « boîte noire») et appelle les UX designers à passer de la conception d'interfaces visibles au pilotage d'expériences IA transparentes.

## Points clés
- Le paradigme historique du GUI oblige l'utilisateur à orchestrer chaque micro-étape. L'exemple de l'achat d'un vol en dix étapes illustre ce coût.
- Les exemples cités : Perplexity (recherche synthétisée avec citations), Vercel v0 (génération d'UI à partir d'une description) et Goblin.tools (découpage de tâches pour les personnes neurodivergentes).
- Trois piliers structurent l'approche : des objectifs de haut niveau (langage naturel, contexte), une UI générative créée à la volée et une exécution autonome par des agents IA.
- La sécurité passe de la prévention (pop-ups de confirmation) à la réversibilité : Undo, prompts de révision, journaux d'audit.
- Les risques sont l'illusion de contrôle et la boîte noire. Il faut automatiser le routinier, confirmer explicitement les actions à fort enjeu et rendre visible l'interprétation de l'intention par le système.
- Le succès d'un produit se mesure à sa capacité à résoudre le problème puis à s'effacer, et non plus à l'engagement (temps passé, clics, pages vues).

## Analyse approfondie
*Note : cette section est une restitution condensée et reformulée en français de l'article, et non une traduction intégrale mot à mot.*

### Introduction
Depuis la commercialisation de l'interface graphique (Xerox Star, puis Macintosh), les logiciels reposent sur le point-and-click. Pour réserver un voyage, acheter des chaussures ou se renseigner sur un symptôme, il faut traverser un labyrinthe de menus, de curseurs, de formulaires multi-étapes, de bandeaux de cookies et d'onglets. On passe plus de temps à gérer le logiciel qu'à atteindre son objectif.

Grâce à l'IA et aux grands modèles de langage, une nouvelle génération d'outils web met en avant l'**Intent-Driven Design**. Ces outils captent un objectif humain de haut niveau et font le travail fastidieux en silence. L'idée prolonge des concepts anciens de l'IHM : « The Best Interface Is No Interface » de Golden Krishna et la conception centrée sur l'humain de Don Norman. L'auteur invite les UX designers à réévaluer leur rôle : concevoir moins d'interfaces visibles et davantage d'expériences IA transparentes, guidées par l'intention.

### La mort du processus « en 10 clics »
Acheter un vol en ligne suit une séquence classique :
1. aller sur un agrégateur ou un site de compagnie ;
2. choisir « Aller-retour » dans une liste déroulante ;
3. saisir la ville de départ et attendre l'auto-complétion ;
4. faire de même pour la destination ;
5. naviguer dans un calendrier modal pour choisir les dates ;
6. indiquer passagers et classe ;
7. lancer la recherche et attendre les résultats ;
8. filtrer (prix, escales, horaires, compagnie) ;
9. trier et parcourir des dizaines d'options ;
10. traverser un tunnel de paiement en esquivant les offres de location de voiture et d'assurance.

L'ordinateur y est un conteneur passif de données et l'humain l'orchestrateur qui saisit les paramètres et interprète les résultats. L'approche par intention inverse cette logique. On demande « Que voulez-vous accomplir ? » et l'utilisateur répond par exemple : « Trouve-moi un vol direct pour Chicago le week-end prochain à moins de 300 $, arrivant avant 17 h. » Le logiciel lance la recherche, compare et propose une résolution unique. Les dix clics deviennent une seule intention.

### Trois exemples de plateformes qui remplacent les boutons par l'intention

**1. Perplexity AI : la recherche sans onglets**
Google fonctionnait comme un annuaire : mots-clés, dix liens bleus, et le travail d'assemblage restait à la charge de l'utilisateur (même si Google place désormais du contenu IA en tête).
- *Interaction* : une question complexe en langage naturel, par exemple comparer les trois meilleurs ordinateurs portables économiques pour un étudiant en informatique, autonomie et clavier en tête.
- *Travail invisible* : en quelques secondes, la plateforme parcourt le web, lit de nombreux articles, évalue les spécifications et recoupe les avis.
- *Résultat* : une réponse unique et sur mesure, avec tableaux comparatifs, avantages et inconvénients, et citations en ligne. C'est le résultat de trente clics en un.

**2. Vercel v0 : le design web sans glisser-déposer**
Pendant des années, créer un site passait par des outils visuels comme Figma ou des éditeurs drag-and-drop : dessiner des rectangles, choisir des codes couleur, ajuster des marges, parfois écrire du CSS. v0 permet de tester son générateur d'interface depuis la page d'accueil, sans compte.
- *Interaction* : l'utilisateur décrit son objectif, par exemple un tableau de bord SaaS en mode sombre avec revenu mensuel, utilisateurs actifs et graphique de churn.
- *Travail invisible* : l'IA connaît les principes de mise en page, l'accessibilité, les bibliothèques de composants et le responsive. Elle écrit en temps réel du HTML, du Tailwind CSS et du React.
- *Résultat* : une interface fonctionnelle en quelques secondes. L'outil de design visuel disparaît au profit de l'intention brute.

**3. Goblin.tools : décomposer les tâches écrasantes**
Beaucoup d'outils de productivité demandent de construire manuellement des listes, de déplacer des cartes sur des tableaux Kanban et de fixer des micro-échéances. Goblin.tools est une suite gratuite d'outils IA mono-tâche, pensée pour les personnes neurodivergentes ou submergées, sans inscription ni configuration.
- *Interaction* : dans l'outil **Magic Todo**, on saisit un objectif vague et intimidant, comme « Préparer un entretien d'embauche ».
- *Travail invisible* : le système évalue la charge cognitive de l'objectif et le découpe en sous-tâches, selon le niveau de détail souhaité.
- *Résultat* : une checklist propre et adaptée, sans phase de planification stressante.

### Les piliers du design web piloté par l'intention
Sans menus, barres latérales ni formulaires, comment rester utilisable ? Trois piliers :

| Pilier | Approche UX traditionnelle | Approche pilotée par l'intention |
|---|---|---|
| Entrée utilisateur | Micro-actions (clics, listes, bascules) | Objectifs de haut niveau (langage naturel, contexte, habitudes) |
| État de l'interface | Mises en page statiques, identiques pour tous | UI générative, créée dynamiquement |
| Exécution des tâches | Manuelle, par l'utilisateur | Autonome, par des agents IA en arrière-plan |

**1. Objectifs de haut niveau.** Une interface invisible n'attend pas toujours une commande : elle exploite le contexte pour anticiper. En s'appuyant sur les directives d'Apple (Human Interface Guidelines, design contextuel et ambiant), les systèmes lisent des métadonnées (état de l'appareil, localisation, historique) pour déclencher des actions proactives. Par exemple, une appli de livraison met en avant votre adresse enregistrée et vos plats habituels à 18 h 30 en semaine. Autre exemple : un calendrier repère un e-mail de rendez-vous et propose une carte « Ajouter à l'agenda » en un clic, sans copier-coller.

**2. UI générative.** Dans le web classique, chacun voit la même mise en page : la même barre de navigation pour un primo-visiteur en quête de support et pour un client qui suit un colis. Selon l'analyse du Nielsen Norman Group sur l'IA comme nouveau paradigme UX, l'informatique passe de l'interaction par commandes à la spécification de résultats. C'est ce qui rend possible la *Generative UI*, où l'interface est produite à la volée selon ce que l'on veut faire à cet instant. v0 en est un exemple. Si l'on souhaite calculer des données financières complexes, l'interface génère un widget de calcul à la demande, puis s'efface une fois l'objectif atteint.

**3. Exécution par des agents IA.** Les interfaces classiques sont obsédées par la prévention et multiplient les confirmations (« Êtes-vous sûr de vouloir supprimer ce fichier ? »). Les interfaces pilotées par l'intention adaptent l'heuristique de Nielsen sur le contrôle de l'utilisateur et la récupération d'erreurs. Le filet de sécurité passe de la prévention à la **réversibilité facile**. Puisque des agents agissent à votre place, les produits privilégient un rollback sans friction : bouton « Annuler » bien visible, prompts de révision (« Raccourcis ce résumé ») et journaux d'audit transparents remplacent les modales intrusives.

### Les risques cachés
Supprimer la friction est libérateur, mais retirer les contrôles visuels pose des défis éthiques et techniques sérieux quand le logiciel agit sur une intention inférée.

**L'illusion de contrôle.** Quand un site décide à votre place, il peut sembler condescendant ou intrusif. Le groupe HCI de Stanford souligne que l'automatisation doit respecter des limites claires pour éviter la frustration. Le Center for Humane Technology rappelle aussi qu'il faut se garder des valeurs par défaut manipulatrices. Le bon équilibre est d'**automatiser l'exécution routinière, mais de demander explicitement confirmation pour les actions à fort enjeu** : transactions financières, publication de contenu public, modification des paramètres de confidentialité.

**Le problème de la boîte noire.** Dans une UI classique, un résultat inattendu se diagnostique souvent (mauvais filtre coché, date erronée). Avec une interface pilotée par l'intention, le dépannage est plus difficile. Le Guidebook PAIR (People + AI Research) de Google recommande des boucles de feedback transparentes. Le système doit énoncer son interprétation (« Recherche de vols directs vers Chicago à moins de 300 $… ») pour que l'utilisateur calibre sa confiance et corrige immédiatement les malentendus.

### Du point de vue de l'UX
L'auteur, UX designer, est curieux de voir comment la pratique évolue avec l'IA. Il juge essentiel de réexaminer les fondements du métier. En maîtrisant des patterns émergents (retours ambiants, prompts en ligne, indicateurs d'état IA transparents), on peut garder des outils sans écran et pilotés par des agents intuitifs, éthiques et centrés sur l'humain.

### Conclusion
Le but ultime est que le meilleur design soit l'absence de design. Pendant des décennies, l'industrie a mesuré le succès par l'engagement : temps passé, taux de clic, pages vues par session. Les sites étaient conçus pour maximiser l'interaction. La philosophie de Golden Krishna, proche du mouvement « Time Well Spent » du Center for Humane Technology, renverse ces métriques. Le critère devient : **ce logiciel a-t-il résolu efficacement le problème, puis s'est-il écarté du chemin de l'utilisateur ?** Les applications web seront bientôt jugées non sur la beauté de leurs interfaces, mais sur leur capacité à les rendre obsolètes. L'avenir du web n'est pas plus d'interaction, mais une **complétion fluide et invisible**.

## Pourquoi ça compte
Cet article décrit un changement de paradigme que les équipes produit et design doivent anticiper : des interfaces génératives et des agents qui agissent, avec de nouveaux enjeux de confiance, de réversibilité et de transparence. Il donne aussi des repères concrets (Perplexity, v0, Goblin.tools et les cadres NN/g, PAIR et Apple HIG) pour suivre cette évolution.
