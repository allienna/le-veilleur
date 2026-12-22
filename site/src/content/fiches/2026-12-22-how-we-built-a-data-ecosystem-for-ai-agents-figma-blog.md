---
title: "How We Built a Data Ecosystem for AI Agents | Figma Blog"
date: 2026-12-22
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.figma.com%2Fblog%2Fhow-we-built-a-data-ecosystem-for-ai-agents%2F%3Futm_source=tldrdata/1/010001a2984e434e-1208d5e7-3216-45a9-8a4c-0a8351a58598-000000/pD5AWMOi9XLy81Fh8S-gWnLoH8u4LXV_unQeP_6ip04=452"
keywords: ["agents IA", "contexte métier", "Data OS", "compétences d'agents", "visualisation de données", "gouvernance"]
theme: "Data"
tone: "news"
used_in: ["2026-12-22"]
---

## Résumé
Figma a conçu Data OS, un dépôt Git partagé qui regroupe le contexte métier et les « skills » de ses agents IA pour la data science. Sans ce contexte (bonnes tables, définition des métriques, fuseau horaire des DAU), les modèles devinent et produisent des résultats subtilement faux. Data OS repose sur trois éléments: une hiérarchie personnel/équipe/organisation, un processus de gouvernance pour partager le contexte, et des pointeurs vers les sources canoniques afin d'éviter la duplication. Une skill de visualisation fondée sur une approche actor-critic, avec un critic construit en premier à partir de plus de 500 exemples, montre l'efficacité de la méthode. Elle aurait fait gagner plus de 12 heures de travail à une personne.

## Points clés
- Data OS est un dépôt Git à trois niveaux (personnel, équipe, organisation). Un fichier agents.md demande aux agents de consulter ces niveaux dans cet ordre.
- Le partage de contexte ou de skills passe par une gouvernance: durabilité, absence de doublon, absence de données sensibles, propriétaire et ID d'actif explicites. Un agent fait la vérification, puis un membre de l'équipe approuve.
- Les pointeurs, gérés dans des registres, renvoient vers les sources canoniques (semantic layer, dépôts, docs, Slack). Ils évitent les copies, les accès mal maîtrisés et les références périmées.
- La skill de visualisation emploie un schéma actor-critic. Le critic a été construit en premier à partir de plus de 500 exemples de bon et de mauvais design, puis il a servi à améliorer l'actor en boucle autonome.
- Le jugement et la narration restent humains: l'agent exécute et livre les données brutes et des observations de base.
- Dans l'enquête menée auprès de l'équipe pilote, près de 6 répondants sur 10 utilisent Data OS pour sauvegarder et rappeler du contexte, et plus de la moitié pour la visualisation et le reporting.

## Analyse approfondie
**Comment nous avons construit un écosystème de données pour les agents IA**

Voici comment nous entourons nos agents de contexte et de skills pour la data science, afin de les rendre plus utiles et plus fiables pour notre équipe.

Chez Figma, nous utilisons l'IA dans chaque partie de notre stack data. En chemin, nous avons rencontré un problème bien connu: sans contexte métier suffisant, les modèles n'arrivent pas au bon résultat. Ce contexte comprend les bonnes tables à utiliser pour certaines requêtes, ou l'interprétation appropriée de certaines métriques. Si nous comptons les utilisateurs actifs quotidiens, quel fuseau horaire utilise-t-on pour déterminer la fin d'une journée? Sans contexte, les modèles devinent et donnent des résultats subtilement incorrects ou incohérents.

Laisser chaque data scientist décider quel contexte fournir, et quand, entraînerait beaucoup de travail supplémentaire et de la fragmentation. Nous voulions plutôt une solution plus scalable: un système de partage de contexte à l'échelle de toute notre organisation data, que nous pourrions maintenir et enrichir sur le long terme, et auquel tous nos outils d'IA accéderaient automatiquement.

C'est pourquoi nous avons développé ce que nous appelons Data OS, un système partagé de contexte métier, de skills et de workflows pour nos agents IA. Il agrège une énorme quantité de contexte qui serait autrement dispersé à différents endroits, voire jamais consigné: une bizarrerie piégeuse (« gotcha »), des notes sur une source de données, ou la manière d'éviter toute une catégorie de modes de défaillance. Comme Data OS inclut aussi des skills d'agents, chacun peut ajouter une skill et la mettre à disposition du reste de l'équipe. Grâce aux skills partagées, des tâches comme la visualisation de données deviennent plus prévisibles, tandis que le data scientist reste aux commandes.

Nous expliquons ici comment Data OS gère le contexte et les skills, comment il soutient des workflows clés comme la visualisation de données, et quels ont été les résultats dans notre équipe.

### Le contexte

Le contexte est l'ingrédient secret qui permet aux agents IA de mener à bien de gros travaux de bout en bout, sans intervention manuelle. Avec Data OS, notre approche consiste à rendre la capture du contexte aussi simple que possible, puis à l'appliquer en coulisses partout où il est utile.

Data OS est structuré comme un dépôt Git comportant plusieurs répertoires: un répertoire personnel pour chaque data scientist, un répertoire pour chaque équipe et un répertoire pour toute l'organisation. Dans un fichier agents.md, les agents IA de chaque data scientist reçoivent pour consigne de chercher le contexte pertinent d'abord dans le répertoire personnel, puis dans celui de l'équipe, puis dans celui de l'organisation.

Dans le répertoire personnel, les utilisateurs peuvent enregistrer du contexte simplement en demandant à leur agent de « se souvenir » de quelque chose. Par exemple:

- Des méthodes pour déterminer si une table qui semblait figée et mal mise à jour fonctionnait en réalité correctement
- Les bonnes sources de vérité pour les données de référence analytiques
- Le bon format pour les documents de conception technique

Toutes les machines et devbox sous le contrôle du data scientist ont accès au répertoire personnel. C'est utile pour les personnes qui disposent de plusieurs machines distantes et d'une machine locale: on retient une fois, et c'est disponible partout. C'est un espace personnel que chacun utilise comme il le souhaite.

Mais que faire si quelqu'un veut partager un élément de contexte plus largement? Supposons qu'une table de données soit en cours de dépréciation et que toute l'équipe doive éviter de l'utiliser dans ses requêtes. Un data scientist peut demander à son agent de partager ce contexte, avec son équipe immédiate, une autre équipe ou tous les data scientists de Figma. Le contexte est alors déplacé vers un nouveau fichier Markdown au bon endroit. Auparavant, il doit toutefois passer par un processus de gouvernance qui vérifie:

1. Est-il prêt à être partagé? Le contexte doit être durable et utile de façon répétée.
2. Fait-il doublon avec quelque chose déjà partagé avec les mêmes personnes?
3. Peut-on le partager sans risque, ou contient-il des éléments sensibles?
4. A-t-il un propriétaire individuel explicite, une équipe responsable et un identifiant d'actif (asset ID)? Sinon, nous en créons un.

Tous ces contrôles sont d'abord exécutés par un agent IA, puis approuvés par un membre de l'équipe. Ces garde-fous garantissent que le contexte crée une vraie valeur pour l'équipe et qu'il reste traçable sur le long terme.

### Les skills

*(Encart lié: les data scientists de Figma créent souvent des skills sur mesure. Du partage de vos meilleures idées à l'apprentissage des prompts de référence de votre équipe, voici ce que les skills débloquent dans l'agent Figma. Article associé: « Got skills? Make the Figma agent a better collaborator ».)*

Les skills partagées passent par le même processus de gouvernance que le contexte partagé: un agent vérifie l'utilité de la skill, les doublons potentiels, la sensibilité et la présence de métadonnées correctes. La seule différence est que, pour les skills, l'agent consigne aussi quels prompts doivent (ou ne doivent pas) l'activer. L'utilisateur peut également inclure des evals pour s'assurer que la sortie de la skill est correcte.

Une fois qu'une skill est partagée, les agents y accèdent automatiquement via Data OS chaque fois qu'on leur demande une tâche pertinente. Ainsi, les utilisateurs n'ont pas à se tenir constamment informés de ce qui est ajouté.

### Les pointeurs

Tous les savoirs et toutes les skills ne peuvent pas être gouvernés par Data OS. Le contexte des agents vit souvent dans d'autres sources de données de confiance: dépôts Git, plateformes d'expérimentation, Google Docs, Notion, etc. Par exemple, nous pouvons stocker les skills de gestion d'une base de données dans le même dépôt que le code de cette base. Les agents peuvent aussi avoir besoin de consulter des conversations importantes dans Slack.

Indépendamment de Data OS, Figma maintient une semantic layer qui décrit un large éventail de jeux de données, utilisés par de nombreux processus d'analyse métier. De même que nous ne voulons pas de doublons de skills ou de contexte dans Data OS, nous ne voulons pas y avoir de copies de données qui vivent dans la semantic layer. La duplication rend flou le choix de la source de vérité canonique et complique le maintien des restrictions d'accès.

Nous évitons la duplication grâce aux pointeurs, c'est-à-dire des liens vers une source canonique que Data OS suit. Lorsqu'un agent trouve une référence externe utile et durable, il ajoute un pointeur dans Data OS. Nous maintenons des registres de pointeurs (par équipe et à l'échelle de l'organisation). Chaque entrée comporte un ID unique, une description, des tags de sujet, une méthode d'accès et un chemin. En enregistrant et en gérant explicitement les pointeurs, nous sommes sûrs qu'ils sont tous activement suivis. Cela aide à prévenir des modes de défaillance courants, comme des pointeurs devenus obsolètes.

Data OS considère les pointeurs comme des sources de vérité de premier rang. Les agents qui utilisent Data OS suivent les pointeurs vers des skills situées dans d'autres dépôts lorsque c'est approprié, et récupèrent des données dans des documents et des bases grâce aux pointeurs aussi facilement que depuis le contexte stocké dans Data OS.

### La visualisation de données

Techniquement, il existe une skill de visualisation de données centrale que les utilisateurs ou les agents peuvent invoquer, et cette skill appelle en coulisses d'autres sous-skills selon le cas d'usage. Par exemple, nous avons une skill `hex-to-figjam` qui récupère ou recrée fidèlement des graphiques Hex et les place dans FigJam. Nous avons aussi des skills distinctes d'actor et de critic.

La visualisation de données est au cœur de presque tout ce que font les data scientists. Toute information finit par s'intégrer à un récit, et une conception de l'information claire et soignée est essentielle. Mais une grande partie de ce travail est fastidieuse pour des data scientists qui ne sont pas forcément designers.

Data OS inclut un ensemble de skills pour créer des visualisations convaincantes dans un large éventail de cas d'usage, sans remplacer la réflexion ni le jugement du data scientist. Ces skills s'appuient sur notre expertise interne d'entreprise de design. Elles sont aussi étroitement liées aux outils propres à Figma, qui offrent un excellent canevas pour prendre la production de l'IA et l'affiner avec la créativité humaine.

Ces skills permettent aux agents de créer:

- **Des graphiques ponctuels dans Figma Design.** Les sorties peuvent adopter de nombreux styles visuels, du simple et clair au très accrocheur. L'agent examine visuellement chaque sortie pour s'assurer que le design est bien composé, qu'il utilise correctement les éléments visuels et qu'il fait bon usage de l'espace et de la couleur.
- **Des organigrammes (flow charts) dans FigJam.** L'agent examine le design pour vérifier la bonne fluidité narrative, la cohérence des couleurs et l'absence d'erreurs évidentes comme des éléments qui se chevauchent.
- **De grands rapports complets dans FigJam et Figma Slides.** L'agent retravaille tous les éléments visuels pour les fondre en un seul rapport au style visuel cohérent, même s'ils proviennent de sources distinctes.

Ces skills permettent aussi de pointer un agent vers un design simple créé par un data scientist ou un designer, et de mettre automatiquement à jour des centaines de graphiques dans le même style.

Enfin, on peut ajouter des narrations pour contextualiser les données, par exemple des commentaires sur les tendances et les actions à entreprendre. Point crucial: ces enseignements viennent du data scientist, pas de l'IA. Quand un data scientist demande à un agent de préparer un rapport, celui-ci renvoie les données brutes et des observations de base dans le chat de l'agent, et s'en remet au data scientist pour le récit et le point de vue final. Les humains assument les décisions de jugement, tandis que l'agent se charge de l'exécution: transformer cette direction en rapport abouti.

### L'approche actor-critic

En concevant notre skill centrale de visualisation, notre objectif principal était que les sorties soient immédiatement utiles. Elles n'avaient pas besoin d'être parfaites, mais devaient éviter les défauts habituels des visualisations générées par IA: mauvaise structure narrative visuelle, lignes et sections qui se chevauchent, composition globalement bâclée.

Une **approche actor-critic** est une technique empruntée à l'apprentissage par renforcement, qui combine deux composants: un actor, qui décide des actions à entreprendre, et un critic, qui évalue la qualité de ces actions. Le critic fournit un retour qui aide l'actor à améliorer sa prise de décision au fil du temps.

Pour y répondre, quel que soit le cas d'usage, la skill centrale de visualisation emploie toujours une approche actor-critic. Elle appelle d'abord une skill actor qui indique à l'agent comment créer des artefacts visuels tels que graphiques, diagrammes et rapports. Elle appelle ensuite une skill critic qui indique à l'agent comment les examiner. L'agent juge les artefacts selon un large éventail de critères, notamment l'intégrité des données, l'efficacité du message, la hiérarchie et la composition, la typographie, l'accessibilité, etc.

Point crucial, nous avons construit la skill critic en premier. Nous avons rassemblé un corpus de plus de 500 exemples de bon et de mauvais design, incluant des travaux publiés dans le domaine du design d'information et des compilations de design internes. Nous avons ensuite demandé à un agent de construire la skill critic en trouvant un ensemble de règles capables de séparer de façon fiable le bon design du mauvais, sur tous les axes importants que nous avions identifiés, avec l'aide d'un guidage humain.

Lorsque cette skill a été validée par des testeurs humains, nous l'avons utilisée pour construire la skill actor. Nous avons chargé notre agent IA de créer une skill produisant des designs Figma pour un large éventail de cas d'usage, puis nous avons fait passer chaque sortie devant le critic. Le critic portait un jugement sur la qualité de chaque sortie. Chaque fois qu'il relevait des problèmes, nous demandions à notre agent de mettre à jour la skill actor pour ne plus commettre ce type d'erreur. Cela s'est poursuivi dans une boucle autonome, jusqu'à ce que les sorties de l'actor reçoivent systématiquement des retours très positifs du critic.

Cette méthode s'est révélée très efficace: nous avons constaté que les agents IA modernes réussissent très bien des projets ambitieux, tant qu'ils disposent d'un bon moyen de vérifier la qualité de leur travail. Ici, la skill critic a joué le rôle de fonction objectif. Si cette skill a demandé beaucoup de temps et d'efforts, le reste du processus a été direct. Nous prévoyons de reproduire cette approche pour construire d'autres skills.

### Résultats

Aujourd'hui, les data scientists, ingénieurs, analystes et chercheurs de Figma utilisent Data OS pour travailler plus efficacement.

Nous avons récemment interrogé l'équipe data qui a piloté Data OS: près de six répondants sur dix déclarent l'utiliser pour enregistrer et rappeler du contexte, et plus de la moitié pour la visualisation et le reporting. Les utilisateurs de la skill de visualisation de données notent qu'elle leur épargne énormément d'efforts répétitifs; un data scientist a observé qu'un seul usage peut économiser plus de 12 heures de travail.

Chez Figma, nous soignons les petits détails et tenons à partager de belles choses, même en interne. Utilisée correctement, l'IA peut accélérer ce processus, amplifier le goût humain et relever le niveau plancher de la qualité artisanale.

## Pourquoi ça compte
Ce retour d'expérience montre comment industrialiser le contexte métier des agents IA: un dépôt versionné, une gouvernance légère et des pointeurs vers des sources canoniques. La méthode « critic d'abord » est un modèle réutilisable pour fiabiliser des skills d'agents, et elle intéresse toute équipe data qui déploie des agents.
