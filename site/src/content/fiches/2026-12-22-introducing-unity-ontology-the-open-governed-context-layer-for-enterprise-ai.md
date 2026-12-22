---
title: "Introducing Unity Ontology: the open, governed context layer for enterprise AI"
date: 2026-12-22
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.databricks.com%2Fblog%2Fintroducing-unity-ontology-open-governed-context-layer-enterprise-ai%3Futm_source=tldrdata/1/010001a2984e434e-1208d5e7-3216-45a9-8a4c-0a8351a58598-000000/tro6d5CxXvLJAMeAA_P1SyoJXOFUzH70pZcGaXKfmIc=452"
authors: ["Databricks"]
keywords: ["Unity Ontology", "couche de contexte", "gouvernance", "agents IA", "MCP", "Unity Catalog"]
theme: "Data"
tone: "news"
used_in: ["2026-12-22"]
---

## Résumé
Databricks présente Unity Ontology, qui fait évoluer Genie Ontology en une couche de contexte ouverte et gouvernée pour l'IA d'entreprise. Elle est intégrée à Unity Catalog. Selon Databricks, le problème de l'IA en entreprise n'est pas l'intelligence des modèles mais le manque de contexte métier. Ce contexte se fragmente aujourd'hui en silos propres à chaque agent. Tout agent compatible MCP peut interroger l'ontologie et y contribuer. Elle repose sur les mêmes permissions que les données et s'appuie sur des standards ouverts (RDF, OWL). Une première implémentation open source est publiée sur une branche d'Unity Catalog OSS.

## Points clés
- Dans un benchmark d'entreprise construit avec Turing, Genie, alimenté par Genie Ontology, répond correctement à 91 % des questions métier. Deux agents frontier obtiennent 45 % et 58 %, avec plus de deux fois plus de tokens.
- Les silos de contexte deviennent les nouveaux silos de données. Selon le Databricks AI Index, 75 % des entreprises utilisent au moins deux modèles ou harnais d'agents, et 50 % en utilisent trois ou plus. Les définitions divergent d'un agent à l'autre.
- Le contexte doit être ouvert (portable via OWL et RDF, utilisable par tout agent) et gouverné. Unity Ontology vit donc dans Unity Catalog, avec les mêmes domaines, tags et contrôles d'accès que les données.
- Les serveurs MCP d'Unity Ontology permettent aux agents de récupérer des connaissances (`ontology_search`), de donner du feedback (`ontology_submit_feedback`) et de proposer de nouvelles Pages en brouillon (`ontology_create_page`). Ontology Manager est désormais en disponibilité générale.
- Unity Search et Unity Gateway complètent le dispositif : recherche de contenu avec respect des permissions, puis gouvernance, audit et garde-fous pour les connexions MCP en direct.
- Une Ontology Management API permet de gérer l'ontologie « as code ». L'import et l'export couvrent RDF, OWL, OKF et bientôt Ossie. Une version open source initiale est disponible.

## Analyse approfondie
# Présentation d'Unity Ontology : la couche de contexte ouverte et gouvernée pour l'IA d'entreprise

Le véritable manque de l'IA en entreprise n'est pas l'intelligence des modèles, c'est le contexte métier. Les modèles savent raisonner, écrire du code et orchestrer des workflows, mais ils continuent de deviner le fonctionnement réel de votre entreprise. Avec le bon contexte, la différence est spectaculaire : cette année, Genie, alimenté par Genie Ontology, a répondu correctement à 91 % des questions métier dans un benchmark d'entreprise construit avec Turing, contre 45 % et 58 % pour deux agents frontier de premier plan, tout en utilisant moins de la moitié des tokens.

Mais les silos de contexte sont en train de devenir les nouveaux silos de données. D'après le Databricks AI Index, 75 % des entreprises utilisent déjà au moins deux modèles d'IA ou harnais d'agents, et 50 % en utilisent trois ou plus. Des solutions de contexte ponctuelles sont apparues dans bon nombre de ces piles d'applications et d'agents. Le contexte métier s'accumule donc de façon indépendante dans les instructions d'agents, les skills, les mémoires, les modèles sémantiques et les intégrations MCP point à point. Un terme comme « client actif » finit par être défini différemment selon l'agent interrogé, et une correction faite à un endroit n'atteint jamais les autres. Il en résulte des réponses incohérentes, des tâches plus longues, des tokens dépensés à réapprendre ce que l'entreprise sait déjà, et un nouveau risque de gouvernance. Le contexte fonctionne ; il doit maintenant fonctionner partout.

**Construire une ontologie partagée à l'échelle de l'entreprise devient l'investissement en IA le plus important qu'une entreprise puisse faire.** Une ontologie horizontale garantit une meilleure précision de l'IA et des coûts en tokens réduits. Elle établit aussi un cadre unifié pour sécuriser et gouverner ensemble le contexte et les données. Un mauvais contexte peut être aussi nuisible aux agents que de mauvaises données, et fuiter du contexte présente le même risque métier que fuiter les données elles-mêmes.

**Nous pensons que la couche de contexte pour l'IA doit être ouverte et gouvernée**, et que ces deux qualités ne sont pas contradictoires. Ouverte, parce que le contexte, comme les données, appartient au client : il doit se connecter à toutes les données, fonctionner avec tous les agents et rester portable grâce à des standards ouverts comme OWL et RDF. Gouvernée, parce que le contexte n'est digne de confiance que s'il est sécurisé aussi solidement que les données qu'il décrit. Les outils de contexte autonomes se trouvent en dehors de votre catalogue, ce qui oblige les équipes à dupliquer domaines, tags et permissions, au risque de dérives lorsque les données changent. En travaillant avec nos clients, nous sommes parvenus à une conviction ferme : le contexte métier doit résider dans le même catalogue que vos données et votre IA, ancré dans les mêmes domaines, tags gouvernés et contrôles d'accès, plutôt que greffé de l'extérieur. Le lakehouse a prouvé que les données pouvaient être à la fois ouvertes et gouvernées à grande échelle. Il est temps d'en faire autant pour le contexte.

Aujourd'hui, nous présentons Unity Ontology, qui fait évoluer Genie Ontology en une couche de contexte ouverte et gouvernée que chaque entreprise peut posséder. Intégrée à Unity Catalog, qui unifie la gouvernance ouverte des tables, des données non structurées et des actifs d'IA, Unity Ontology place la connaissance métier modélisée (Domains, Pages et Metric Views), ainsi que des Ontology Snippets appris automatiquement, dans le même catalogue que tout ce qu'ils décrivent. L'accès reste ainsi aligné sur les permissions existantes des actifs. Unity Ontology est à la fois ouverte et open source, et prend en charge des standards familiers, de sorte que chaque agent de votre organisation partage une compréhension unique et en amélioration continue de votre activité.

Pour y parvenir, nous introduisons plusieurs nouvelles capacités :

Unity Ontology reprend le principe de Genie Ontology : une ontologie construite automatiquement, gouvernée avec les données et utilisée par tous les agents. L'essentiel de ses connaissances est appris automatiquement à partir des données de l'entreprise et de la façon dont les personnes et les agents les utilisent, notamment les requêtes qu'ils exécutent et les artefacts qu'ils créent. Cela s'étend aux documents, applications et systèmes qui capturent le fonctionnement de votre activité. Les équipes complètent ces connaissances apprises en gouvernant les concepts les plus importants, comme le chiffre d'affaires ou le client actif, à l'aide des Domains, Pages, Metric Views et actifs certifiés d'Unity Catalog. OntoRank évalue l'autorité des connaissances apprises comme gouvernées, en donnant la priorité aux définitions gouvernées tout en sélectionnant le contexte le plus pertinent pour la question de chaque agent.

Ontology Manager, **désormais en disponibilité générale**, est le plan de contrôle pour construire, gouverner et améliorer en continu votre ontologie. Il offre aux experts métier et aux context engineers une vue unique de ce que l'ontologie sait et de la manière dont les agents utilisent ces connaissances dans l'entreprise. Les équipes peuvent travailler avec des agents pour enrichir l'ontologie tout en gardant le contrôle sur ce qui devient connaissance gouvernée. Les enseignements tirés de l'activité des agents aident les équipes à identifier et à prioriser les lacunes de connaissance importantes. Les métriques d'usage leur permettent de comprendre l'impact de l'ontologie sur l'ensemble de l'activité. Parmi les capacités clés :

À mesure que l'ontologie grandit, la responsabilité (stewardship) peut être déléguée par domaine. Les experts qui connaissent le mieux chaque secteur de l'activité deviennent responsables de ses connaissances. Les organisations peuvent ainsi faire évoluer le développement et la gouvernance de leur ontologie sans dépendre d'une équipe centrale.

Pour en savoir plus sur Ontology Manager, lisez le billet de blog associé.

Un aspect central de la proposition de valeur d'une couche de contexte agentique est qu'elle s'améliore constamment. Nous avons conçu Unity Ontology pour tirer parti de chaque interaction qu'un agent a avec elle. Tout agent compatible MCP, des assistants généralistes comme Claude et ChatGPT aux agents intégrés dans des applications métier ou construits par vos propres équipes, peut désormais s'appuyer sur Unity Ontology **et y contribuer en retour** ce qu'il apprend. Plus les agents utilisent l'ontologie, plus elle devient riche et utile.

Les nouveaux serveurs MCP Ontology exposent des outils pour récupérer des connaissances comme pour y contribuer. Tout agent peut ainsi non seulement récupérer les connaissances modélisées et apprises de l'ontologie pour améliorer sa précision, mais aussi fournir du feedback, déposer et corriger de nouvelles informations. Un responsable marketing qui utilise ChatGPT ou Genie peut donc partager la même définition des « utilisateurs actifs » que l'ingénieur produit qui utilise Claude Code. Il peut aussi enrichir la compréhension de la définition des étapes de leads marketing pour l'équipe produit, simplement en utilisant l'agent de son choix.

Prenons un analyste financier qui utilise un agent sur mesure pour répondre à la question : « Quelle était la net revenue retention en EMEA le trimestre dernier ? »

`ontology_search` renvoie les résultats OntoRank les plus pertinents, dont une Page documentant la définition approuvée de la net revenue retention par la Finance, un Snippet qui renvoie à la Metric View adéquate pour calculer la NRR, et un Snippet expliquant comment filtrer correctement sur l'EMEA. `ontology_submit_feedback` permet de signaler quelles connaissances ont été utilisées et leur utilité, ce qui aide les experts métier à comprendre sur quoi les agents s'appuient. `ontology_create_page` permet de consigner une nouvelle connaissance sous forme de Page en brouillon, que le steward de la Finance relira et publiera.
Au cours d'une seule conversation, l'agent a bénéficié des connaissances métier existantes et y a contribué. Plutôt que de s'accumuler dans des agents individuels, la connaissance métier s'accumule dans l'ontologie, **ce qui la rend plus riche et plus précieuse pour chaque agent à mesure qu'elle est utilisée**.

Pour un exemple plus détaillé, consultez la documentation des outils MCP d'Unity Ontology.

Unity Ontology capture et infère la connaissance métier à partir de données structurées et non structurées, à l'intérieur comme à l'extérieur de Databricks, et donne aux agents une compréhension partagée des définitions, règles et relations métier. Mais les agents ont souvent besoin d'aller plus loin, en retrouvant et en lisant les documents, wikis et tickets sous-jacents dans des applications comme Google Drive, SharePoint, Confluence et Jira. Se connecter à chacun de ces systèmes individuellement via MCP ajoute de la latence, augmente la consommation de tokens et risque de manquer des informations pertinentes dans des systèmes que l'agent ne sait pas qu'il doit interroger.

**Unity Search** (anciennement Genie Search) indexe le contenu de l'entreprise avec ses permissions d'origine. Grâce aux outils Unity Search et Unity Ontology disponibles via MCP, tout agent peut trouver rapidement et efficacement les connaissances métier pertinentes et le contenu source sous-jacent, tout en respectant les permissions de l'utilisateur. Lorsque les agents doivent récupérer des informations en temps réel ou agir dans les applications sources, **Unity Gateway** gouverne les connexions MCP en direct avec une visibilité centralisée, de l'audit et des garde-fous à l'exécution. Ensemble, ces capacités donnent à chaque agent à la fois une compréhension gouvernée du fonctionnement de votre entreprise et un accès gouverné aux systèmes où le travail se fait.

Les couches de contexte et outils sémantiques autonomes introduisent un nouveau défi de gouvernance. Lorsque le contexte métier est géré séparément des données qu'il décrit, les organisations doivent maintenir des permissions et des politiques distinctes, ce qui accroît le risque que des agents exposent des connaissances métier sensibles. Unity Ontology est intégrée directement à Unity Catalog, qui unifie la gouvernance des données structurées et non structurées et des actifs d'IA, offrant aux entreprises un socle unique pour gouverner à la fois leurs données et les connaissances métier qui en dérivent.

**Un seul modèle de gouvernance, toujours synchronisé avec vos données.** Les Domains, Pages et Metric Views sont gouvernés directement dans Unity Catalog avec les mêmes constructions que le reste de votre patrimoine data et IA. Par exemple, le domaine Finance que vous avez créé pour organiser des tables, Metric Views et tableaux de bord est le même domaine qui organise les Pages et Ontology Snippets de la Finance, avec le même modèle de stewardship délégué. Les Ontology Snippets appris héritent des permissions des actifs sous-jacents dont ils proviennent. Chaque requête est évaluée par rapport aux droits d'accès de l'utilisateur appelant : si un utilisateur perd l'accès à une table, un tableau de bord ou un document, ses agents cessent immédiatement de voir le contexte qui en est dérivé.

**Chaque élément de contexte est traçable jusqu'à sa source.** Unity Ontology préserve la provenance des connaissances qu'elle renvoie, qu'il s'agisse de Pages gouvernées, de définitions de métriques ou d'Ontology Snippets appris. Les experts métier peuvent inspecter les sources sous-jacentes pour vérifier les connaissances utilisées par les agents et déterminer si elles doivent être corrigées ou affinées.

**L'accès des agents est contrôlé de façon centralisée.** Avec Unity Gateway, les équipes de sécurité et de conformité contrôlent quels agents et modèles peuvent se connecter à l'ontologie, appliquent des garde-fous et des politiques à l'exécution, et suivent l'usage et les coûts. Les entreprises disposent ainsi d'un cadre de gouvernance unique pour les données, l'IA et le contexte métier.

Le contexte métier devient l'un des actifs les plus précieux de l'entreprise. Lorsque cette connaissance est enfermée dans des agents individuels ou des systèmes propriétaires, adopter de nouveaux modèles ou outils peut obliger à en reconstruire une grande partie. Unity Ontology est conçue pour que votre contexte métier reste le vôtre, quels que soient les agents, modèles ou applications que vous choisissez.

Tout agent compatible MCP peut se connecter à Unity Ontology, et les équipes peuvent accéder par programmation aux connaissances modélisées via l'Ontology Management API. La prise en charge de l'import et de l'export dans des standards et formats ouverts, dont RDF, OWL, OKF et Ossie (bientôt disponible), permet aux organisations de capitaliser sur leurs investissements existants dans les knowledge graphs et de rendre les connaissances de leur ontologie disponibles pour d'autres systèmes.

Pour les équipes qui préfèrent gérer leur ontologie comme du code, l'Ontology Management API leur permet d'appliquer les mêmes pratiques de développement et de gouvernance que pour les données : rédaction assistée par agent, gestion de versions, revue et pipelines de déploiement. Les équipes peuvent gérer par programmation les Domains et leurs actifs, rédiger des Pages et publier des brouillons, importer des glossaires métier en masse et gérer les permissions de stewardship. Une équipe Finance, par exemple, peut maintenir ses définitions de métriques dans un dépôt versionné, relire les changements via des pull requests et déployer indépendamment les mises à jour approuvées via ses pipelines existants.

L'exemple suivant montre comment une équipe Finance peut utiliser l'API pour créer une Page en brouillon à partir d'une définition de métrique maintenue sous gestion de versions.

```
from databricks.sdk import WorkspaceClient
from pathlib import Path
import requests
w = WorkspaceClient()
# Create a draft Page from a source-controlled definition
requests.post(
    f"{w.config.host}/api/2.0/knowledge/pages",
    headers=w.config.authenticate(),
    json={
        "domain": "domains/<finance-domain-id>",
        "display_name": "Net Revenue Retention",
        "synonyms": ["NRR"],
        "body": Path("metrics/nrr.md").read_text(),
        "state": "DRAFT"
    }
).raise_for_status()
```

En 2024, nous avons ouvert le code d'Unity Catalog parce que les formats de table ouverts ne suffisaient pas à empêcher les jardins clos. Aujourd'hui, le même basculement se produit avec le contexte d'entreprise : les standards ouverts comptent, mais la couche de contexte elle-même doit être ouverte. Unity Catalog étant le seul catalogue open source qui unifie la gouvernance des données structurées, des données non structurées et des actifs d'IA, il fournit le socle dont a besoin une couche de contexte d'entreprise ouverte.

Aujourd'hui, nous publions une première implémentation open source d'Unity Ontology sur une branche d'Unity Catalog OSS. Cette version initiale comprend :

Nous n'avons pas publié Unity Ontology comme projet autonome, et c'est délibéré. Une ontologie ouverte séparée du catalogue recréerait le problème que nous cherchons à résoudre : un contexte gouverné séparément des données. La livrer dans Unity Catalog OSS garantit que la version open source bénéficie du même modèle de gouvernance « define-once » que la version managée.

Ensemble, Unity Catalog OSS et Unity Ontology placent données, IA et contexte d'entreprise sous un même modèle de gouvernance ouvert. Chaque organisation garde ainsi le plein contrôle de ses connaissances métier, sans vendor lock-in.

Si vous utilisez Genie Ontology aujourd'hui, vous construisez déjà votre Unity Ontology. Vos Ontology Snippets, Metric Views, Domains et Pages existants sont conservés, et Genie continue d'utiliser les mêmes connaissances.

Nous avons hâte de voir comment Unity Ontology aide chaque agent de votre entreprise à travailler à partir d'une compréhension gouvernée et commune de votre activité. Ce n'est qu'un début, et nous avons beaucoup d'autres évolutions prévues pour Unity Ontology dans les mois à venir.

### FAQ

**Qu'est-ce qu'Unity Ontology ?** Unity Ontology est la couche de contexte ouverte et gouvernée pour l'IA d'entreprise, intégrée à Unity Catalog. Elle donne à chaque agent une compréhension commune de votre activité. Elle combine les connaissances apprises automatiquement à partir de vos données et de leur usage avec des définitions que vos équipes gouvernent, comme les Domains, Pages et Metric Views. Comme elle vit dans le même catalogue que vos données, le contexte est sécurisé avec les mêmes permissions.

**Que devient mon Genie Ontology existant ?** Genie Ontology devient Unity Ontology, et vos connaissances existantes sont conservées. Vos Ontology Snippets, Metric Views, Domains et Pages restent en place, et Genie continue d'utiliser les mêmes connaissances. La différence est que ces connaissances sont désormais disponibles pour tout agent compatible MCP, et pas seulement pour Genie.

**Des agents autres que Genie peuvent-ils utiliser Unity Ontology ?** Oui, tout agent compatible MCP peut utiliser Unity Ontology via les outils MCP d'Unity Ontology. Cela inclut des assistants généralistes comme Claude et ChatGPT et les agents que vos équipes construisent elles-mêmes. Les agents peuvent récupérer du contexte gouverné et y contribuer en soumettant du feedback et en rédigeant de nouvelles Pages que les experts métier relisent. Pour l'accès programmatique, les équipes peuvent utiliser l'Ontology Management API.

**Comment Unity Ontology sécurise-t-elle le contexte métier ?** Unity Ontology est gouvernée dans Unity Catalog avec les mêmes domaines, tags et permissions que vos données. Les Ontology Snippets appris héritent des permissions des actifs dont ils proviennent, et chaque requête est vérifiée par rapport aux droits d'accès de l'utilisateur appelant. Si un utilisateur perd l'accès à une table, un tableau de bord ou un document, ses agents cessent de voir le contexte qui en est dérivé. Avec Unity Gateway, les équipes de sécurité peuvent aussi contrôler quels agents et modèles se connectent à l'ontologie.

**Unity Ontology est-elle open source ?** Oui, une première implémentation open source d'Unity Ontology est disponible sur une branche d'Unity Catalog OSS. Elle comprend le modèle de données et les API centrales de l'ontologie, des API d'ingestion en masse par connecteurs, les outils MCP Ontology et une interface Ontology Manager légère. Unity Ontology prend aussi en charge l'import et l'export dans des standards ouverts, dont RDF, OWL, OKF et Ossie (bientôt disponible).

## Pourquoi ça compte
La fragmentation du contexte entre agents devient un enjeu de gouvernance et de coût (tokens) à mesure que les entreprises multiplient modèles et agents. L'approche de Databricks, qui rattache le contexte au catalogue de données et s'appuie sur MCP et des standards ouverts, indique où se joue la concurrence autour des couches sémantiques et de contexte. Le texte reste un billet éditeur : les chiffres du benchmark sont à prendre avec recul.
