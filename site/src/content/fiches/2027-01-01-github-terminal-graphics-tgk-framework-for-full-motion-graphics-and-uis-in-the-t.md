---
title: "GitHub - terminal-graphics/tgk: Framework for full motion graphics and UIs in the terminal (also over SSH!) ✨"
date: 2027-01-01
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fgithub.com%2Fterminal-graphics%2Ftgk%3Futm_source=tldrnewsletter/1/010001a2cbd28134-c9f253cf-67a0-4648-abe0-c7caf724a461-000000/t60quOcK4BVjLbEr-9CkoTnptZuVmqUPk-jesMlY4k8=452"
canonical_url: "https://github.com/terminal-graphics/tgk"
keywords: ["terminal", "protocole graphique Kitty", "Rust", "Ladybird", "SSH", "WebGL"]
theme: "Software"
tone: "tutorial"
used_in: ["2027-01-01"]
---

## Résumé
tgk est un framework sous licence MIT qui affiche dans le terminal des pages web interactives, des surfaces WebGL, des graphiques et des images, en local, via SSH ou dans tmux, à condition que le terminal gère le protocole graphique Kitty. Il se présente sous deux formes : l'outil en ligne de commande `tg` et une bibliothèque Rust pour construire ses propres applications. Le projet annonce 60 FPS en résolution Retina sur une puce M1 et 50 à 60 FPS sur une liaison SSH à 30 Mbit/s pour des pages, cartes et tableaux de bord animés.

## Points clés
- Le rendu web, WebGL, SVG et des graphiques Apache ECharts passe par le moteur de navigateur Ladybird, exécuté dans un processus séparé.
- La bibliothèque Rust gère le terminal, les entrées clavier et souris et le transport des images ; on peut y brancher Ladybird, un rendu GPU avec wgpu ou ses propres pixels.
- La fluidité repose sur l'envoi des seules zones modifiées, des noyaux de calcul vectorisés et le choix automatique du transport le plus rapide.
- Des paquets précompilés sont décrits pour macOS (arm64) et Linux (x86_64).
- La compilation depuis les sources affiche les PNG sans dépendance, mais exige de construire l'hôte Ladybird pour le web, les graphiques et les autres formats d'image.

## Analyse approfondie
### Le terminal devient un écran, le navigateur reste derrière
La singularité de tgk est de ne pas imiter des graphiques avec des caractères. Il envoie de vraies images matricielles au terminal grâce au Terminal Graphics Protocol, dit protocole Kitty : des séquences d'échappement qui permettent à un programme de transmettre des pixels que l'émulateur place dans sa grille de texte. Le terminal n'interprète ni HTML ni WebGL. Tout est calculé ailleurs, puis expédié sous forme d'images, tandis que les frappes et les mouvements de souris font le chemin inverse.

Cet « ailleurs » est, pour le web, un processus hôte écrit en C++ qui embarque Ladybird, un moteur de navigateur indépendant. Les images arrivent dans le moteur de présentation Rust par un tampon circulaire en mémoire partagée, et les événements repartent par un protocole binaire sur socket. Ce découpage explique l'étendue des formats pris en charge : une fois un navigateur dans la boucle, une page, un SVG ou un graphique ECharts sont le même problème.

Côté usage, la forme la plus parlante est le tube Unix. Une configuration JSON envoyée à `tg chart` produit un graphique directement dans l'historique du terminal, et `--live` l'anime à partir d'un flux de lignes JSON. La commande `tg serve` expose le rendu à des programmes externes, et la génération de SVG à la volée est explicitement destinée aux agents de code. On en déduit un débouché plausible : montrer un diagramme ou une courbe là où l'agent travaille déjà, sans ouvrir de navigateur à côté.

Le choix de Ladybird a un revers que la page de présentation n'aborde pas. Il s'agit d'un moteur jeune, et rien n'y dit quelle part du web réel `tg web` affiche correctement. Ouvrir une URL arbitraire revient aussi à exécuter du contenu non maîtrisé : le processus séparé est mentionné comme élément d'architecture, sans description d'un bac à sable. Avant d'en faire un navigateur d'appoint sur un serveur, ce point mérite d'être vérifié.

### La fluidité s'obtient en évitant d'envoyer des pixels
Un ordre de grandeur, calculé ici, montre la difficulté. Une image non compressée de 1920 × 1080 en RGBA pèse environ 8 Mo, soit près de 500 Mo par seconde à 60 images par seconde. Une liaison à 30 Mbit/s transporte moins de 4 Mo par seconde, plus de cent fois moins. Les chiffres annoncés via SSH ne peuvent donc tenir que si l'essentiel de l'image n'est jamais transmis.

Les mécanismes décrits vont dans ce sens. tgk compare chaque image à une copie de la précédente et ne renvoie que les différences, découpées en tuiles d'environ 256 pixels alignées sur les cellules. Lorsqu'un contenu a seulement bougé, comme au défilement, il demande au terminal de le déplacer lui-même et ne transmet que le reste, en PNG à palette réduite. Quand tout l'écran change, la résolution baisse, puis l'image redevient nette dès que le mouvement cesse. Le débit et la latence mesurés règlent la cadence pour éviter que les images s'accumulent.

En local, le problème est différent : la mémoire partagée évite l'encodage en base64, qui gonfle les données. À défaut, tgk se rabat sur des fichiers temporaires ou des séquences en ligne. Dans tmux, avec `allow-passthrough on`, des caractères Unicode de substitution réservent la place des images pour qu'elles défilent avec le panneau. La conversion des pixels, la correction des couleurs vers Display P3 et la réduction d'échelle passent par des noyaux Rust vectorisés.

L'architecture est cohérente, mais les performances restent des annonces du projet. La page ne précise ni la taille d'affichage, ni la charge processeur, ni le protocole de mesure derrière les 60 FPS ; une documentation de compatibilité consacrée aussi aux performances et une commande `tg bench` permettent toutefois de vérifier sur sa propre configuration. La formulation sur SSH vise le défilement, les cartes et les tableaux de bord animés, des cas favorables à l'envoi partiel. Elle ne permet pas de conclure pour un contenu qui change entièrement à chaque image, comme une vidéo ou une scène 3D en rotation.

Une autre conséquence se déduit du modèle : via SSH, le rendu a lieu sur la machine distante et seul le résultat voyage. Un serveur sans GPU devrait alors supporter le coût d'un navigateur et du WebGL, un cas sur lequel la page ne dit rien. La latence du réseau s'ajoute aussi à chaque interaction, quelle que soit la fréquence d'affichage.

### Une bibliothèque qui prend en charge la plomberie ingrate
Pour les développeurs, l'intérêt durable est sans doute la crate Rust plus que l'outil `tg`. Elle se charge de détecter les capacités du terminal, de passer en mode brut, de restaurer proprement l'état à la sortie, de router clavier, souris et collage, et de superposer du texte net aux graphiques de façon synchronisée. Ce sont les parties fastidieuses et fragiles d'une application de terminal. L'exemple minimal tient en quelques lignes : remplir un tampon de pixels, déclarer la zone modifiée, ouvrir l'application et afficher.

Deux voies sont recommandées : la pile web via Ladybird, pour réutiliser des compétences existantes, ou wgpu, qui fournit à chaque image une texture comme pour une fenêtre classique. Un rendu CPU ou une autre API peut aussi pousser ses pixels.

La portée a une limite nette : tout dépend de la prise en charge du protocole Kitty par l'émulateur utilisé. Une équipe qui envisage un tableau de bord interne dans le terminal ne maîtrise pas forcément le poste de chacun. `tg doctor` permet de le contrôler avant tout développement, et il faut prévoir une solution de repli, par exemple l'export PNG que proposent `tg chart` et `tg web`.

## Pourquoi ça compte
tgk montre qu'un terminal compatible peut servir de surface d'affichage à des interfaces web et GPU, y compris à distance, ce qui intéresse les outils d'exploitation et les agents de code. C'est un projet à essayer en vérifiant sur son propre parc la compatibilité, les performances et l'isolation du contenu web.
