---
title: "Why open source repos are closing pull requests"
date: 2026-12-30
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fflaviocopes.com%2Fissues-only%2F%3Futm_source=tldrnewsletter/1/010001a2c18c2ae1-dc587b01-78ee-4fbd-a0c3-e65edad52c5f-000000/Pc-dckHAtZnU0vxq6Sy96yt1xgpYO0wB0fH0Kfjil_I=452"
canonical_url: "https://flaviocopes.com/issues-only/"
authors: ["Flavio Copes"]
keywords: ["open source", "pull requests", "agents de code", "mainteneurs", "triage", "contributions générées par IA"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-30"]
---

## Résumé
Flavio Copes observe un renversement dans l'open source : après le « PRs welcome », certains dépôts désactivent les pull requests et n'acceptent plus que des issues. La cause avancée est que produire une mauvaise pull request ne coûte presque plus rien, alors que l'écarter sans risque reste cher ; le projet Go a ainsi vu les contributions occasionnelles tripler en trois mois et leur taux de fusion tomber d'environ 60 % à 30 %. L'auteur juge la mesure légitime pour un dépôt submergé, mais pas universelle, car elle déplace le bruit vers les issues et reporte tout le travail de correction sur le mainteneur.

## Points clés
- Le filtre naturel qu'était l'effort d'écrire un patch a disparu pour les contributions de faible qualité, pas pour les bonnes.
- Avec un agent déjà réglé sur les conventions du projet, relire le diff d'un inconnu peut prendre plus de temps que produire soi-même le correctif.
- Le flux « issues uniquement » enchaîne triage automatisé, validation humaine, puis pull request ouverte par l'agent du mainteneur.
- Fermer les pull requests n'arrête pas les scanners, pénalise les bugs propres à un environnement et prive les nouveaux venus d'un moyen de gagner la confiance.
- Au contributeur, l'auteur recommande d'ouvrir une issue avec un script minimal qui reproduit le problème.

## Analyse approfondie

### C'est le rejet qui coûte, plus que l'écriture

L'observation la plus fine du billet porte sur une asymétrie que le seul volume n'explique pas. L'exemple est celui d'un bot qui injecte des millions d'espaces dans un champ de saisie, provoque une erreur 500 et propose un correctif. Le cas est absurde, personne ne l'a sans doute rencontré en production, mais on ne peut pas le fermer d'un coup d'œil : il peut cacher une vraie faille mémoire ou de sécurité. Il faut examiner le comportement du parseur, vérifier que la limite proposée ne bloque aucun utilisateur légitime et que le chemin normal ne ralentit pas. L'auteur du bot y a passé à peine une minute.

Les chiffres de Go donnent l'échelle. Trois fois plus de contributions occasionnelles, avec un taux de fusion divisé par deux, représentent environ cinq fois plus de changements non fusionnés à trier. Ce calcul est cohérent, mais il ne vaut que pour les contributions occasionnelles d'un projet très visible, et un changement non fusionné n'est pas forcément un déchet. C'est la seule mesure du billet ; le reste relève du raisonnement et de l'opinion, présentés comme tels.

Le second argument est moins intuitif. Accepter le code d'autrui économisait autrefois des heures de saisie. Cette économie disparaît si le mainteneur dispose d'un agent de code (un assistant capable de lire le dépôt et d'écrire le patch) nourri des règles et conventions du projet. Le diff de l'inconnu, produit par un modèle non identifié et sans ces règles, devient alors trois cents lignes à recadrer en plusieurs allers-retours. L'issue bien décrite vaut mieux que le code, qui se régénère sur place. L'argument est plausible, mais le billet ne le chiffre pas : ni temps de relecture comparé, ni qualité des correctifs ainsi produits.

Le 5 décembre, [Video.js annonçait justement la fermeture de ses pull requests externes](https://allienne.fr/le-veilleur/fiches/2026-12-05-why-we-re-closing-pull-requests-on-video-js-video-js-open-source-video-player/) pour confier le code à ses propres agents, tout en reconnaissant que certaines contributions extérieures avaient été réellement utiles. La pratique décrite existe donc bien dans un projet réel, et son prix n'est pas nul.

### Un script de reproduction prouve un comportement, pas un besoin

L'auteur voit lui-même la faille principale : un script capable d'ouvrir vingt pull requests spéculatives peut ouvrir vingt issues, et plus facilement, puisqu'il n'a plus de tests à faire passer. L'onglet Issues n'est pas un refuge. Le 8 décembre, [un portrait du mainteneur de SQLite](https://allienne.fr/le-veilleur/fiches/2026-12-08-the-last-human-release-of-sqlite-hackernoon/) faisait état de jusqu'à une quarantaine de rapports de bugs par jour, en grande partie générés par IA, avec beaucoup de faux positifs à trier quand même. La charge peut donc arriver sans la moindre pull request. La parade envisagée, un agent de triage qui estime si le bug vient d'un usage réel ou d'un scanner, ressemble, de l'aveu de l'auteur, à une course aux armements.

Le remède proposé aux contributeurs est un script d'une dizaine de lignes qui échoue sur la version courante : le mainteneur l'exécute en quelques secondes et l'ajoute à sa suite de tests. C'est un bon filtre contre les bugs imaginaires. On peut toutefois en déduire une limite que le billet ne relève pas : le cas des millions d'espaces passerait ce filtre sans difficulté, et un agent sait aussi écrire un tel script. La reproduction établit que le défaut existe, pas que quelqu'un en souffre. La demande d'expliquer ce que l'on essayait de faire, que l'auteur ajoute à celle du script, devient dès lors la partie la plus discriminante. Et un script envoyé par un inconnu reste du code à lire avant de le lancer.

### Fermer la porte suppose de pouvoir tout réparer soi-même

Le flux « issues uniquement » transfère au mainteneur l'implémentation de chaque correctif validé, avec le temps et le budget d'agents que cela implique. Une équipe de framework financée peut planifier des triages et lancer un agent par issue approuvée. La personne qui maintient seule un paquet populaire le week-end laisserait, elle, un bug attendre des mois alors qu'un utilisateur tient déjà le correctif de deux lignes. Les bugs liés à un environnement précis (système de fichiers Windows, ancienne base de données, combinaison rare de dépendances) aggravent le problème : seul l'utilisateur peut vérifier qu'un correctif marche chez lui.

Reste la relève. Sans pull requests, un nouveau venu ne peut plus construire sa réputation par le code. L'auteur suggère que la confiance pourrait se gagner plus tôt, par des rapports précis et de l'aide dans les issues, sans dire comment un bon rapporteur deviendrait un bon relecteur ou mainteneur. L'idée reste à l'état d'hypothèse.

La conclusion est conditionnelle : avec deux pull requests par mois venant de vrais utilisateurs, il n'y a rien à verrouiller. Entre ouverture totale et fermeture, le billet évoque le rejet à vue des diffs d'IA non vérifiés. Le 17 décembre, [la politique de Go précisait une telle voie](https://allienne.fr/le-veilleur/fiches/2026-12-17-go-contributions-in-the-llm-era/) : pull requests maintenues, mais relecture préalable par le contributeur, capacité à expliquer chaque ligne, justification de l'importance du correctif, fermeture sans revue à défaut. Ce choix montre que le même afflux n'impose pas de couper le canal. Il demande en revanche de juger si les règles ont été respectées, ce que la désactivation des pull requests évite. Pour un projet qui hésite, la question utile est donc de savoir où part réellement le temps de revue, et qui écrira les correctifs une fois la porte fermée.

## Pourquoi ça compte
Quand le code devient bon marché, la contribution rare est le problème réel, bien décrit et reproductible, ce qui remet en cause le modèle de collaboration hérité de l'open source. Le sujet concerne toute équipe qui dépend de bibliothèques tenues par peu de personnes, car la façon d'y faire corriger un bug est en train de changer.
