---
title: "Speculative Design in Unreasonable Times"
date: 2026-12-12
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fmaggieappleton.com%2Funreasonable-times%3Futm_source=tldrit/1/010001a265435d59-76701388-7d36-4937-a538-665fcece4d11-000000/MpX_iwVtfFIcAw5MGN30HB0ez6EZ9L26jK6-Im7Oyyc=452"
authors: ["Maggie Appleton"]
keywords: ["design spéculatif", "agents IA", "interfaces", "logiciel malléable", "orchestrateur", "GitHub Next"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-12"]
---

## Résumé
Maggie Appleton (GitHub Next) a présenté une conférence à LGTM, la conférence interne de design de GitHub. Elle y soutient que les capacités de l'IA évoluent plus vite que les cycles de design. Toute idée ancrée dans les limites actuelles a donc une durée de vie courte, et tous les designers doivent adopter des habitudes de design spéculatif. Elle propose d'abord une boîte à outils (signaux faibles, effets de second et troisième ordre, exercices créatifs, théories écrites). Elle l'applique ensuite à trois paris de GitHub Next : des interfaces plus « épaisses » que le chat, la sortie de la gestion de threads individuels, et des logiciels malléables.

## Points clés
- Les tendances sont très rapides. Selon METR, la durée des tâches qu'un agent peut mener seul est passée de quelques minutes à plus de 40 heures en 3,5 ans. Selon Epoch AI, le coût de la cognition a été divisé par environ 725 en 18 mois.
- Quatre outils de design spéculatif : collecter des signaux faibles et en tirer des conclusions, raisonner en effets de second et troisième ordre, jouer avec les idées (inverser, décomposer, maximiser/minimiser, Brutethink), et écrire des théories falsifiables, de préférence en public.
- Théorie 1 : les problèmes complexes demandent des interfaces « épaisses » (visuelles, interactives, collaboratives), pas du chat linéaire. Le prototype Chopin, un outil de planification multijoueur centré sur les décisions, illustre cette idée.
- Théorie 2 : il faut sortir de la gestion de threads de chat au profit du modèle orchestrateur. Le prototype Hive est un ADE où l'on ne parle qu'à un agent principal, qui remonte des cartes « décision » et « preuve ».
- Théorie 3 : chacun s'attendra à un logiciel malléable, avec un cœur minimal, des extensions et un agent qui aide à les créer. C'est le principe d'extensibilité de Hive.

## Analyse approfondie
*Note : cette section restitue le contenu de façon détaillée et fidèle à la structure de l'original. Ce n'est pas une traduction mot à mot.*

### Introduction et contexte
Maggie Appleton se présente comme Staff Research Engineer à GitHub Next, mais aussi comme designer ou design engineer. Elle y travaille depuis un peu plus d'un an. GitHub Next est l'équipe R&D (labs) de GitHub. Elle explore des paris risqués, au-delà des horizons produit habituels, et les prototype tôt pour vérifier s'ils sont possibles et valent la peine d'être poursuivis.

L'équipe a un bon historique de prototypage du futur :
- le Copilot original, premier assistant de code IA ;
- GitHub Spark, aujourd'hui arrêté, un équivalent de Lovable avant Lovable ;
- Copilot Workspace, un environnement agentique centré sur les tâches, très en avance et lui aussi arrêté ;
- Agentic Workflows, qui permet de bâtir une « software factory » avec GitHub Actions sur ses dépôts.

### Des temps « déraisonnables »
Tout le monde subit un effet de whiplash. Chaque jour apporte un nouveau modèle, un nouveau harness d'agent, un nouvel ADE ou un nouveau benchmark. Il devient difficile de comprendre la réalité du moment et d'y réagir de façon stratégique.

Les données sont impressionnantes :
- **Autonomie (METR)** : la plus longue tâche qu'un agent réussit seul au moins une fois sur deux est passée d'environ quatre minutes avec GPT-4, il y a trois ans et demi, à plus de 40 heures aujourd'hui.
- **Coût (Epoch AI)** : sur les questions GPQA Diamond (science de niveau doctorat), 1 $ permettait d'en réussir 3 il y a 18 mois, contre 2 427 aujourd'hui. Le même travail en tokens coûte 725 fois moins cher.
- **Vitesse** : le débit de sortie est environ 5,5 fois plus rapide qu'il y a un an. Le temps par tâche a été divisé par huit entre juillet et octobre de cette année.

Les tâches de 40 heures, soit une semaine de travail, deviendront bientôt des tâches d'un mois ou de plusieurs mois. Les agents étant moins chers, on pourra en faire tourner davantage par personne, pour des usages encore inimaginables.

Elle cite Venkatesh Rao (« Cognitive Mercantilism ») : « L'intelligence abondante change ce que les gens peuvent vouloir en premier lieu. » Il fait l'analogie avec le capitalisme naissant. Les aristocrates craignaient que des paysans pouvant s'offrir thé, sucre et tabac travaillent moins. En réalité, les biens bon marché ont créé de nouveaux désirs et poussé les gens à travailler davantage. De même, beaucoup pensent que la quantité d'intelligence utilisable est fixe, parce qu'elle est aujourd'hui rare et chère. Une intelligence abondante et bon marché ouvrira des usages nouveaux.

**Conséquence pour les designers.** Nous décidons sur un terrain mouvant. Toute idée ou prototype actuel est ancré dans les capacités d'aujourd'hui, qui ont une durée de vie très courte. Il faut donc modéliser et spéculer en continu sur l'avenir. Maggie appelle cela un *speculative scout mindset*. Il faut agir un peu comme des voyantes qui lisent leur boule de cristal, et concevoir à partir de ce que l'on sait. Ignorer le changement exponentiel est le pire choix. Certaines vérités sont gênantes : par exemple, des développeurs en vue disent ne plus utiliser de PR et fusionner directement dans main. C'est inconfortable pour GitHub, mais c'est un signal à ne pas écarter à la légère, car « le monde nous offre de l'information ».

### La boîte à outils du design spéculatif
Le design spéculatif vient plutôt du design produit. Il ne cherche pas à prédire l'avenir. Il vise à tirer des fils du futur et à les rendre assez tangibles et précis pour être débattus et testés. Deux ouvrages de référence : *Speculative Everything* (plus artistique, provocant) et *The Manual of Design Fiction* (très pratique).

Quatre outils : signaux faibles, effets de second et troisième ordre, jeu avec les idées, écriture des théories.

**1. Signaux faibles.** Ce sont de petites choses repérées dans son paysage informationnel, qui semblent intéressantes sans avoir encore été nommées : jouets ou prototypes partagés, hot takes sur X, annonces produit, papiers arXiv, newsletters, podcasts, flux du capital-risque, nouvelles startups. Cela récompense les gens « chroniquement en ligne ». Quand on travaille en recherche et design IA, il faut être sur X et Hacker News.

Exemple : un raccourci clavier global qui résume l'écran en 100 ms grâce à un modèle Cerebras local. La même semaine, Google a sorti Gemma, un modèle multimodal entièrement local, open source, capable de lire images, vidéo et audio sur un Mac et de retrouver par exemple « la vidéo d'un zèbre vue il y a trois semaines ». S'y ajoutent l'engouement de l'année pour un autre outil et l'arrivée de Microsoft avec Decision One.

L'important n'est pas de les voir défiler mais de s'arrêter, de les regarder ensemble et de noter ses conclusions. Les siennes :
- on a négligé l'intelligence non-LLM (modèles de décision, classifieurs, embeddings) à force de se focaliser sur les modèles de langage de pointe ;
- ces modèles sont des ordres de grandeur plus rapides et moins chers, ce qui débloque d'autres usages ;
- on assiste à la montée d'une intelligence locale et toujours active, avec un nouvel appétit pour l'inférence locale rapide et peu coûteuse.

**2. Effets de second et troisième ordre.** Quand quelque chose arrive, on demande ce qui se passe ensuite, puis après. Exemple avec les machines sandboxées et les agents toujours actifs (OpenClaw, Muse) :
- 2ᵉ ordre : si les agents deviennent le moyen principal de naviguer sur le web, on renoncera sans doute aux CAPTCHAs et à bloquer les bots ;
- 3ᵉ ordre : il faudra repenser l'économie du web et la publicité (un site pourrait dire à un agent : « Je te donne ces actualités sportives si tu montres cette publicité DraftKings à ton humain ») ; les sites pourraient aussi être conçus d'abord pour les machines, avec des données structurées et moins de design visuel.

**3. Jouer avec ses idées.** Ces exercices de pensée créative structurée, un peu « cheesy », servent à approfondir une théorie et à la disséquer :
- *Inverser* : lister ses hypothèses et les renverser. Que se passe-t-il quand les agents nous promptent ? Quand le logiciel se construit tout seul ?
- *Décomposer* : prendre OpenClaw (sandbox, mémoire, permissions, initiative) et isoler la mémoire. Un agent peut-il partager des souvenirs au sein d'une équipe ou d'une famille ? Oublier avec tact des informations sensibles ? Supprimer des preuves pour protéger son humain ? Un OpenClaw sera peut-être un jour cité dans un procès. Creuser un aspect précis mène à des endroits plus intéressants que de réfléchir à la tendance en bloc.
- *Maximiser et minimiser* : l'industrie adore maximiser (« et avec 100 000 agents ? »), mais minimiser aide aussi. Que faire si l'intelligence des agents devenait 10 fois plus chère et qu'il fallait la rationner ?
- *Brutethink* : choisir un concept aléatoire ou métaphorique et se demander comment il change la forme du futur. Des agents qui travaillent par saisons ou récoltes, en attendant que le travail soit « mûr » ? La poste : comment les agents s'envoient-ils du courrier, et qui est la Royal Mail des agents ?

Deux classiques de la pensée créative structurée : *Lateral Thinking* et *Thinkertoys*, qui paraissent ringards mais qui l'ont beaucoup aidée.

**4. Écrire clairement ses théories.** Il faut transformer ses intuitions vagues en affirmations précises, qui peuvent se révéler justes ou fausses, et les étayer avec des données (les agents peuvent aider à trouver des données et à faire des projections). Puis il faut les partager, idéalement en public (blog, post X, conférence), ce qui impose un standard plus élevé, ou au moins en interne (Slack, discussion GitHub). Mettre ses idées en mots les rend rigoureuses : cela oblige à se demander si la théorie est défendable et à répondre aux contre-arguments.

Exemples de ses propres théories :
- « Home-Cooked Software and Barefoot Developers » (2024) annonçait un âge d'or du logiciel personnel porté par les agents de code, qui n'était pas évident à l'époque et dans lequel nous sommes désormais. Des gens lui écrivent qu'ils montent des startups à ce sujet : les mots peuvent orienter efforts, argent et temps vers les futurs qu'on souhaite.
- « Gas Town's Agent Patterns, Design Bottlenecks, and Vibecoding at Scale » portait sur les patterns d'orchestration d'agents, sur le design et la pensée critique comme nouveaux goulots d'étranglement, et sur la question de cesser de regarder le code. Cela a clarifié la direction du développement agentique et aidé à voir le potentiel des orchestrateurs, devenus un sujet majeur cette année. Elle ne prétend pas l'avoir causé, mais avoir fait partie d'une marée de voix. C'est une forme de *soft power* : on prédit le futur, mais on l'influence aussi. Nommer clairement une tendance peut l'accélérer et y canaliser de l'énergie.

**Et prototyper.** Il faut prototyper beaucoup, quelques prototypes par semaine, qui rendent le futur évocateur et tangible. Peu importe que le code soit bâclé, pourvu que l'idée soit complète et assez intéressante à montrer.

### Trois théories de GitHub Next
*(Elle précise que le choix reflète ses propres intérêts, et s'excuse auprès des collègues dont les théories ne sont pas représentées.)*

#### Théorie 1 : les problèmes complexes exigent des interfaces épaisses et sophistiquées
Les dirigeants des labs de pointe promettent que l'IA guérira la plupart des cancers, résoudra le changement climatique et colonisera l'espace. Ce sont des problèmes immenses, complexes, techniques et sociaux, qui demandent des outils puissants de *sense making* et de collaboration. Pourtant, ces outils sont commercialisés pour des problèmes jouets : que cuisiner ce soir, planifier un voyage à Rome, ajouter un kraken à son jeu de phare. Ce sont des problèmes simples, à faible enjeu, résolus en quelques heures, sans variables imbriquées, arbitrages difficiles, gros volumes de données ni coordination entre nombreuses personnes.

Pour des problèmes difficiles et précis, il faut des interfaces précises. Exemples :
- **Elicit** : Maggie en était la designer fondatrice avant GitHub. L'outil aidait les scientifiques à faire des revues systématiques de littérature (lire des dizaines de milliers d'articles et en résumer l'état de l'art). Il fallait de grands tableaux, avec filtrage et extraction de données. Le chat a été essayé, mais la tâche n'avait pas la forme d'une conversation linéaire.
- **AlphaFold** : explorer des structures protéiques prédites, avec des contrôles sur mesure qu'un chat ne permettrait jamais.
- **Jacob Collier dans Logic Pro** : il superpose et édite des milliers de clips vocaux, dans une interface sur mesure pour une tâche précise.

Elle croit que des représentations et des outils puissants permettent de nouvelles formes de pensée humaine. L'obsession aveugle de l'industrie pour le chat nous éloigne de ce levier.

*Objection : le chat est flexible, et on peut y insérer des composants visuels riches.* Sa réponse : le chat est un excellent point d'entrée à faible enjeu, assez souple pour amorcer beaucoup de tâches, mais il ne monte pas en puissance pour la résolution de problèmes complexes. « Je ne pense pas qu'on résoudra le cancer dans une appli de chat. » Sa critique principale est que le chat est linéaire. Or les problèmes complexes exigent de brancher, itérer, combiner, explorer de façon non linéaire, travailler sur de gros volumes de données et le faire à plusieurs. Le chat n'offre pas de bonnes affordances pour entrelacer les explorations de plusieurs personnes.

**Sous-théorie : les explications et interfaces riches, interactives et visuelles remplacent les murs de texte.** Si l'on demande à un modèle de comparer des options de décarbonation et qu'il répond par un mur de texte, on est mal servi. Elle cite Bret Victor : la mauvaise façon de comprendre un système est d'en parler et de le décrire ; la bonne est de le modéliser et de l'explorer, et on ne peut pas le faire avec des mots. Elle préférerait un modèle interactif montrant les options, le niveau requis pour limiter le réchauffement, le coût comparé à la maturité et à l'échelle, avec des barres d'erreur. On pourrait ainsi entrer dans le problème, jouer avec les variables et les manipuler directement.

La même frustration vaut pour les décisions avec les agents. On lui pose des questions à choix multiples en texte, par exemple sur le système d'ombres de son appli, alors que la bonne interface montrerait l'état réel de l'appli, permettrait d'ajuster opacité, hauteur, flou et couleur, puis d'enregistrer le résultat comme décision. De même, une animation se règle en manipulant des courbes d'easing et des durées, pas en la décrivant. Les designers font déjà de tels *jigs* tous les jours, mais l'infrastructure n'est pas encore là pour que ce soit l'expérience par défaut. Obtenir un jig de qualité d'un agent demande beaucoup de travail préalable.

Une des pires erreurs actuelles est de montrer aux humains et aux agents essentiellement les mêmes interfaces. Quand elle rédige un plan avec un agent, tout est en texte, parce que les agents s'y sentent à l'aise. C'est une **interface mince**, avec peu de couches entre ce que voit l'humain et ce que voit l'agent. Il faut les rendre plus épaisses. Le travail des agents étant bon marché et abondant, on devrait l'employer à construire de riches couches de traduction pensées pour les humains. On doit optimiser la compréhension et le raisonnement humains, car l'agent n'est pas la partie prioritaire de l'interaction : nous le sommes.

**Prototype : Chopin** (présenté à GitHub Universe). Les agents ont à peu près résolu l'implémentation, et ce qui compte désormais est de bien planifier : énoncer clairement l'intention et prendre les bonnes décisions. Or la planification avec des agents est cassée : on la fait seul, dans un CLI ou une appli desktop, sans collègues pour conseiller ou débattre, dans des interfaces conçues en mode solo. Le chat linéaire n'est pas fait pour la planification collaborative. On enchaîne des questions à choix multiples (alors que la plupart des décisions n'en sont pas), sans pouvoir s'arrêter pour étudier chaque option. À la fin, l'agent produit un énorme mur de texte qu'on n'a pas écrit et qu'on doit lire en entier avant de dire oui ou non.

Chopin est un éditeur de documents multijoueur riche, où chaque document est lié à un dépôt GitHub :
- on y discute avec ses collègues et son agent, de façon informelle, de ce qu'on veut construire ;
- des modèles de décision surveillent chaque message et remplissent progressivement le plan ; une décision évoquée dans le chat devient une carte claire (les décisions sont une primitive de premier ordre) ;
- le plan est entièrement éditable, pas prisonnier du Markdown ;
- l'agent produit des diagrammes et des visuels pour éviter le mur de texte ;
- quand on tranche, Chopin réécrit le plan en attribuant la décision à son auteur, ce qui laisse aux futurs agents un journal clair de qui a décidé quoi.

L'objectif est qu'au moment où un agent construit, tout le monde ait lu le plan et s'y soit engagé, plutôt que d'avoir dit oui à un mur de texte.

#### Théorie 2 : il faut sortir de la gestion de threads de chat individuels
Tous les outils de code agentique ont le même format : une liste de threads à gauche, un chat à droite. Il faut quitter ce monde centré sur les threads. On entend de plus en plus parler du pattern d'orchestrateur : on ne parle qu'à un agent principal (un « chief of staff »), qui parle à des chefs de projet. Ceux-ci gèrent les tâches dans leurs propres threads et les commitent dans le dépôt. La « software factory » comprend aussi des agents spécialisés déclenchés par des événements ou des planifications (revue de code, sécurité, contrôles UX…). On n'a plus à surveiller et jongler avec chaque thread, on peut passer à l'échelle sans se noyer sous les mises à jour, et l'essentiel du travail se fait sans nous notifier.

**Prototype : Hive**, un ADE (agentic development environment) construit autour de ce pattern :
- on ne parle qu'à l'orchestrateur principal, une petite mascotte installée dans le notch du Mac, qui délègue aux chefs de projet, lesquels lancent des threads de tâches ;
- un espace appelé *deck* reçoit les cartes des threads qui ont besoin d'attention, de deux types : les *décisions* (un choix à faire parmi des options, ou un retour libre si elles ne conviennent pas) et les *preuves* (après le travail, des éléments comme des captures d'écran pour vérifier que c'est bien fait) ;
- on ne voit que ce qu'on a besoin de voir, ce qui respecte davantage l'attention humaine.

Elle l'utilise depuis environ deux semaines et le trouve nettement moins stressant et fragmenté que la surveillance de threads.

#### Théorie 3 : tout le monde s'attendra à des logiciels malléables
Pour les développeurs et les designers surtout, un logiciel préfabriqué sur lequel on n'a aucune prise ne restera pas acceptable longtemps. L'idée de logiciel malléable est ancienne, mais irréalisable jusqu'ici. Son principe : le logiciel devrait être aussi facile à modifier qu'à utiliser. On sait que des profils différents (back-end, front-end, designer, PM) ont besoin d'interfaces différentes, et l'on s'est contenté d'interfaces « suffisamment bonnes ». Avec les agents, la malléabilité devient possible : un socle de fonctionnalités, des extensions par-dessus (comme VSCode et Obsidian), et un agent livré avec le produit qui aide à gérer ces extensions et à en créer selon les besoins de chacun. Chacun obtient ainsi sa propre version d'une appli partagée, qui apprend de sa façon de travailler et évolue.

Sans systèmes malléables, les gens reconstruisent des applis entières quand elles ne leur conviennent pas. C'est ce qui se passe sur le marché des ADE : tout le monde construit son propre plan de contrôle d'agents, car on essaie des façons de travailler que Copilot, Claude ou Codex ne prévoient pas.

La malléabilité est l'une des théories centrales de Hive : un cœur extrêmement minimal (dans la philosophie de Pi), et tout le reste (harnesses spécifiques, computer use, dictée) traité comme extension. Vous et vos agents pouvez construire ce que vous voulez par-dessus, et les extensions peuvent modifier presque tout. Plutôt que de viser le meilleur ADE possible avec le plus de fonctionnalités, Hive est une boîte à outils pour créer son ADE idéal.

### Conclusion
Prédire et prototyper l'avenir est le travail de tous, pas seulement des équipes de labs : il n'y a pas de monopole sur les prédictions et le prototypage. Elle laisse une question : comment construire des environnements où les gens pensent mieux et produisent des pensées de meilleure qualité ? Concrètement :
- comment les aider à prendre des décisions difficiles, aux conséquences réelles ;
- comment les aider à raisonner sur d'énormes volumes de sorties d'agents et de données ;
- comment concevoir dès le départ pour la collaboration et les efforts à somme positive, et pas comme un après-coup.

Le développement logiciel n'est fait que de décisions difficiles, de problèmes d'alignement d'équipe et de complexité à démêler, c'est donc là que l'on a le plus besoin de solutions exceptionnelles.

## Pourquoi ça compte
Le texte donne une méthode concrète pour faire de la veille et du design dans un contexte où les capacités des modèles changent plus vite que les cycles produit. Il livre aussi des hypothèses de travail sur l'avenir des outils de développement agentiques : interfaces non conversationnelles, orchestrateurs, extensibilité.
