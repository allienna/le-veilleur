---
title: "Bitter Lesson-proof primitives for trustworthy AI agents"
date: 2026-12-26
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fpydantic.dev%2Farticles%2Ftrustworthy-agent-primitives%3Futm_source=tldrai/1/010001a2ad9eed92-81220597-cd28-4dcf-a0b0-39f235a7a0c0-000000/ZvqnAlLG_K7dHymh6JE-tgldOpAt92dFSMsJmJBx97I=452"
canonical_url: "https://pydantic.dev/articles/trustworthy-agent-primitives"
keywords: ["harnais d'agent", "injection de prompt", "provenance et autorité", "fiabilité des agents", "Pydantic AI", "systèmes multi-agents"]
theme: "IA"
tone: "opinion"
used_in: ["2026-12-26"]
---

## Résumé
À l'occasion de la version 1.0 de Pydantic AI Harness et de son agent en terminal Pax, ce billet de l'équipe Pydantic soutient qu'avec des modèles plus capables, le rôle principal du harnais devient de garantir que l'agent se fait une image exacte du monde. Cela suppose un historique de messages qui respecte qui a parlé, avec quelle autorité et à quel moment. L'équipe dit avoir trouvé, dans des harnais, SDK et proxys, des traductions qui suppriment, rétrogradent ou déplacent des messages système. Elle présente de nouvelles primitives de Pydantic AI qui attachent une source et une autorité (opérateur, utilisateur ou aucune) aux contenus injectés.

## Points clés
- La « Bitter Lesson » (les méthodes générales finissent par dépasser le savoir codé à la main) atteindrait les harnais : selon l'étude Freehand de Microsoft, un harnais très minimal l'emporte avec les modèles de pointe, mais pas avec les modèles plus modestes.
- La fiabilité d'un agent dépend du modèle et de son contexte, donc de la façon dont le harnais construit l'historique.
- Des couches de traduction transforment des messages système en texte utilisateur, les abandonnent ou les remontent en tête de conversation.
- Skills, serveurs MCP ou données utilisateur placés dans les instructions système héritent par défaut de l'autorité de l'opérateur.
- Pydantic AI propose des parties typées avec `source` et `authority`, des champs d'autorité sur MCP, Skills et espaces de travail, et un état d'agent réévalué à chaque étape.

## Analyse approfondie

### Ce qui reste au harnais
Le harnais est la couche logicielle entre le modèle et le monde : instructions, outils, boucle d'exécution, gestion du contexte. Le billet part d'une concession forte de la part d'un éditeur de harnais : les choix figés à l'avance (prompts directifs, outils imposés, compaction à seuil) aident les modèles faibles et brident les meilleurs. Freehand ne donne au modèle qu'un shell, sa propre mémoire et un compteur. Le billet cite l'étude, qui le dit meilleur, moins cher et plus rapide que les harnais officiels avec les modèles de pointe, sans reproduire de chiffres. Le 30 juillet, [Daniel Miessler proposait une ligne de partage voisine](https://allienne.fr/le-veilleur/fiches/2026-07-30-the-answer-to-the-harness-question/) : les consignes sur la manière de faire se périment, le contexte sur ce que l'on veut prend de la valeur. Pydantic ajoute un troisième élément qui survivrait à l'érosion : la fidélité de la transcription.

L'argument est le suivant. Un modèle traite différemment un texte selon qu'il vient de l'opérateur, de l'utilisateur ou d'un résultat d'outil, considéré comme une donnée non fiable. Si une page web arrive comme une phrase de l'utilisateur, l'injection de prompt devient triviale. Si une consigne de l'opérateur arrive comme un texte utilisateur, un message ultérieur peut l'annuler. L'ordre compte aussi : le modèle suppose que chaque message a été écrit en connaissance des précédents. Réécrire le début de l'historique fausse ce qui était su à quel moment et invalide le cache de préfixe. D'où la préférence pour un historique en ajout seul.

### Les balises, un bricolage à plusieurs étages
Les API n'ont longtemps permis d'ajouter en cours de route que des messages utilisateur. Les harnais y ont glissé des balises comme `<system>`, puis ont prévenu le modèle qu'il devait les croire, puis ont dû marquer les balises contrefaites venant d'un utilisateur ou d'un outil. Les messages système en milieu de conversation, introduits par les grands laboratoires à partir du début de l'été, règlent une partie du problème. Ils manquent encore chez de nombreux proxys, fournisseurs d'inférence et modèles anciens. Il n'existe toujours aucune forme native pour une donnée sans autorité qui ne soit pas un résultat d'outil, comme le message d'un autre agent ou l'alerte d'un moniteur.

Les défauts relevés sont concrets : rétrogradation silencieuse en texte utilisateur, suppression pure, ou remontée en tête. Ce dernier cas est illustré par un exemple présenté comme hypothétique : après cinq réponses en néerlandais, une consigne « parle espagnol » fondue dans les instructions initiales risque d'être ignorée, le modèle prolongeant le motif. La recommandation est nette : une passerelle incapable de traduire sans perte devrait renvoyer une erreur. Le billet propose aussi de traiter ces défauts comme des vulnérabilités à divulgation responsable, tout en reconnaissant que personne ne le fait encore, Pydantic compris.

### Des primitives plutôt que de la discipline
La réponse consiste à ne plus écrire les balises à la main. Le développeur déclare la source et l'autorité, et le SDK choisit la meilleure représentation pour le modèle visé. Une skill ou un fichier `mcp.json` chargé depuis un espace de travail peu fiable voit son autorité plafonnée. Le cas typique est un SaaS où les clients branchent leurs propres serveurs MCP : sans précaution, leurs descriptions d'outils pèsent autant que les règles de l'éditeur. De même, un nom d'utilisateur modifiable inséré dans le prompt système devient un vecteur d'injection.

Le problème n'est pas théorique. Le 9 juillet, [la faille GitLost montrait un agent de GitHub qui obéissait au contenu d'une issue](https://allienne.fr/le-veilleur/fiches/2026-07-09-gitlost-tricking-githubs-ai-agent-into-leaking-repos/) et publiait le contenu d'un dépôt privé, faute de frontière de confiance. Déduction à garder en tête : un étiquetage correct réduit ce risque sans le supprimer, car l'autorité reste une information que le modèle interprète, pas un contrôle d'accès. Les permissions des outils et le bac à sable restent nécessaires.

### Ce que vaut la démonstration
Le raisonnement sur les mécanismes est précis et vérifiable par quiconque inspecte les requêtes envoyées à une API. Les preuves le sont moins. Le texte ne nomme pas les produits fautifs, ne chiffre ni leur nombre ni la fréquence des défauts, et ne décrit pas de protocole de test. Il indique seulement que la plupart des problèmes à solution claire ont été vite corrigés et que certaines traductions dégradées persistent. L'affirmation que les agents bâtis sur cette pile seraient les plus fiables est un discours d'éditeur : aucune mesure comparative avant et après les primitives n'est fournie.

La portabilité sur tout modèle mérite la même prudence. Le 5 mai, [Nicolas Bustamante soutenait que les modèles sont post-entraînés pour un harnais précis](https://allienne.fr/le-veilleur/fiches/2026-05-05-model-harness-fit-bustamante/) et qu'une approche agnostique dégrade leurs performances. Une abstraction commune peut donc transmettre correctement l'autorité sans garantir que chaque modèle la respecte aussi bien.

Enfin, la provenance ne dit rien de la véracité d'un contenu. Les règles de « contamination » (bloquer un outil dès qu'une donnée externe est entrée dans le contexte) et le graphe de provenance sont des pistes envisagées, non des fonctions annoncées comme livrées. La surveillance d'organisations de centaines d'agents reste ouverte, comme l'admet le billet, qui cite un chiffre d'OpenAI parlant : sur les décisions jugées les plus importantes, les chercheurs n'identifiaient ce que leur agent avait fait que dans 51 % des cas, contre 33 % au hasard.

Pour une équipe, trois vérifications en découlent, quel que soit le SDK : lister tout ce qui entre dans le prompt système et qui peut le modifier, tester ce que chaque proxy fait réellement d'un message système en cours de conversation, et garder l'historique en ajout seul.

## Pourquoi ça compte
Le billet déplace une partie de la sécurité des agents vers la plomberie des messages, rarement auditée alors qu'elle peut changer l'autorité d'une consigne sans provoquer d'erreur. Toute équipe qui empile harnais, passerelle et fournisseur de modèle a intérêt à le vérifier, même sans adopter Pydantic AI.
