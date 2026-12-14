---
title: "Domain-Driven Design (DDD) Demystified"
date: 2026-12-14
url: "https://open.substack.com/pub/bytebytego/p/domain-driven-design-ddd-demystified-182?utm_source=multiple-personal-recommendations-email&utm_medium=email&token=eyJ1c2VyX2lkIjo0NzU1OTI2MjgsInBvc3RfaWQiOjIyODc3NzEyNiwiaWF0IjoxNzk3MTgyOTQwLCJleHAiOjE3OTk3NzQ5NDAsImlzcyI6InB1Yi04MTcxMzIiLCJzdWIiOiJwb3N0LXJlYWN0aW9uIn0.cDiTlUX_GdQa42UvKKuQ6_hLoAK0ExdonArJm3DR-Ns"
keywords: ["Domain-Driven Design", "Bounded Context", "Aggregates", "Ubiquitous Language", "microservices", "modélisation métier"]
theme: "Software"
tone: "tutorial"
used_in: ["2026-12-14"]
---

## Résumé
L'article présente le Domain-Driven Design (DDD) comme une discipline de modélisation qui place le domaine métier, et non le schéma de base de données ni le framework du moment, au centre des décisions de conception. Il passe en revue les concepts clés (Bounded Contexts, Ubiquitous Language, Aggregates, Entities et Value Objects, Domain Events, Repositories), puis les cas où le DDD est pertinent ou excessif. Il liste ensuite sept pièges courants et précise que le DDD et les microservices sont deux sujets distincts: le DDD vient d'abord, les services ensuite.

## Points clés
- Les logiciels échouent souvent à cause d'un problème de modélisation, c'est-à-dire d'un décalage avec le métier, plutôt qu'à cause d'erreurs de code ou d'outillage.
- Un Bounded Context est une frontière sémantique: un terme comme « Customer » ou « Invoice » n'a de sens précis qu'à l'intérieur de son contexte. Les Context Maps (Shared Kernel, Customer/Supplier, Anti-Corruption Layer) décrivent leurs relations.
- L'Ubiquitous Language est un vocabulaire partagé entre métier et développeurs, présent dans les noms de classes, les méthodes et les événements. Il évolue avec le domaine.
- Les Aggregates sont des frontières de cohérence autour d'une racine unique. Il faut les garder petits et utiliser des Domain Events pour la cohérence à terme (eventual consistency) entre eux.
- Le DDD vaut le coup quand le domaine a de la profondeur, de l'ambiguïté et évolue souvent. Il est excessif pour du CRUD simple.
- Un Bounded Context n'est pas un microservice. On modélise d'abord, puis on décide du déploiement. Un monolithe modulaire est un bon point de départ.

## Analyse approfondie
*Note: cette section est une restitution française détaillée et fidèle à la structure de l'article. Elle est condensée et reformulée, ce n'est pas une traduction mot à mot.*

### Introduction
La plupart des logiciels ne cassent pas à cause d'erreurs de syntaxe ou d'une logique if-else défaillante. Ils cassent parce que les équipes perdent le fil du problème métier à résoudre. Les systèmes s'emmêlent d'hypothèses techniques qui vieillissent mal, des fonctionnalités sont codées sans réflexion de conception, et chaque nouvelle exigence ajoute des problèmes. Le plus souvent, ce n'est pas un problème d'outillage mais de modélisation.

Le DDD s'y attaque directement. C'est une façon de concevoir le logiciel qui garde le domaine métier au centre, plutôt que le schéma de base de données ou le dernier framework. Il exige une collaboration approfondie entre ingénieurs et experts du domaine tout au long du projet, et pas seulement un recueil de besoins initial perdu dans des tickets Jira. Il fournit vocabulaire, patterns et frontières pour modéliser des systèmes complexes sans se noyer dans la complexité accidentelle.

Le DDD n'est pas une solution miracle: il ne génère pas de code et ne répare pas par magie un monolithe legacy. Il apporte en revanche de la clarté sur ce que le système doit faire et sur les endroits où il peut changer.

Il est particulièrement utile quand:
- le domaine est non trivial et évolue constamment (finance, santé, logistique, grandes marketplaces);
- plusieurs équipes travaillent sur des parties qui se recoupent;
- le code doit refléter le comportement du monde réel plutôt que des constructions techniques abstraites.

Le DDD est indifférent à l'architecture, monolithique ou microservices. Ce qui compte, c'est que le modèle reflète les règles et le langage du domaine et puisse évoluer sans risque. L'article explore les idées centrales (Bounded Contexts, Aggregates, Ubiquitous Language), leur articulation en pratique, et les situations où le DDD brille ou échoue.

### Qu'est-ce que le Domain-Driven Design ?
Le DDD n'est pas un framework: il ne fournit ni templates ni composants prêts à l'emploi. C'est une manière de penser la construction de logiciels alignés sur les problèmes métier, c'est-à-dire sur la logique, les règles, les contraintes et le langage du monde réel. Le « design » ne concerne ni les maquettes ni l'UI, mais la forme du modèle central, qui doit refléter le modèle mental des experts du domaine. L'objectif est simple, même si l'exécution ne l'est pas: faire correspondre la structure du logiciel à celle du domaine.

Eric Evans, qui a formalisé le DDD dans son livre de 2003, estime que le cœur du logiciel n'est ni l'infrastructure ni la réutilisation de code, mais le modèle du domaine, qu'il faut distiller, affiner et protéger à mesure que le système grandit.

Le DDD vise trois résultats essentiels:
- **Un alignement profond entre développeurs et experts du domaine.** Le système ne se comporte correctement que si tous s'accordent sur ce que « correct » signifie, dans les conversations comme dans le code.
- **Une séparation nette des responsabilités.** Les règles métier doivent être isolées du code de liaison, de l'infrastructure et des détails de livraison.
- **Des frontières explicites entre les parties du domaine.** Tout ne tient pas dans un seul modèle géant. Les zones du système suivent souvent des règles, des workflows et des termes différents, et le DDD rend ces différences explicites.

Cela ne réserve pas le DDD aux grandes équipes. Même un petit code gagne à séparer les responsabilités et à employer un langage précis. Sa vraie puissance apparaît quand la complexité explose, que la logique métier se superpose, que les workflows traversent les équipes et que chaque changement a un fort impact.

### Bounded Contexts
Tout grand système devient un champ de bataille sémantique. Une équipe dit « Customer » pour un abonné payant, une autre pour toute personne ayant un profil, même sans achat. Les deux ont techniquement raison, mais chacune a dangereusement tort dans le mauvais contexte.

Un Bounded Context définit où un modèle de domaine s'applique et où il ne s'applique pas. C'est une frontière sémantique (pas seulement un module de code ou un service) à l'intérieur de laquelle termes, règles et logique ont du sens. En dehors, plus rien n'est garanti.

L'erreur classique est de croire qu'un modèle unifié passera à l'échelle sur tout le système. Quand la complexité croît, le métier se fracture en sous-domaines, chacun avec son langage, ses processus et ses particularités. Étirer un modèle sur tous mène à des abstractions enchevêtrées, des hypothèses qui fuient et des cas limites sans fin. Le DDD traite donc chaque sous-domaine comme un Bounded Context:
- Dans un contexte de paiement, une « Invoice » peut être immuable et liée aux règles fiscales.
- Dans un contexte de support client, la même « Invoice » peut être modifiable, annulable, et servir surtout à suivre l'historique des échanges.
- Dans un CRM, « Customer » désigne un prospect potentiel; en facturation, quelqu'un qui a signé un contrat.

Chaque modèle peut (et doit) évoluer indépendamment, tant que les points d'intégration sont clairement définis.

#### Comment repérer un Bounded Context ?
Ils émergent souvent naturellement de:
- **Frontières d'équipes:** des équipes différentes possèdent des workflows ou produits différents.
- **Définitions incohérentes:** un même terme signifie des choses différentes selon l'endroit.
- **Friction d'intégration:** des API nécessitant des couches de traduction ou de mapping.
- **Cycles de release indépendants:** des parties du système changent à des rythmes différents.

L'objectif n'est pas de découper en microservices (un détail d'implémentation), mais de tracer des lignes autour du sens: dans ce contexte, ces règles s'appliquent, et on ne laisse pas les hypothèses extérieures s'infiltrer.

#### Context Maps
Une fois les contextes identifiés, comment communiquent-ils ? La Context Map est un diagramme ou modèle de haut niveau montrant les relations entre contextes: comment ils s'intègrent, qui dépend de qui, et quels patterns gouvernent ces interactions. Patterns courants:
- **Shared Kernel:** deux contextes partagent explicitement un sous-ensemble du modèle.
- **Customer/Supplier:** un contexte dépend fortement du modèle d'un autre (amont/aval).
- **Anti-Corruption Layer (ACL):** un contexte protège son modèle en traduisant les données d'un autre, empêchant les hypothèses extérieures de contaminer sa logique.

Ces relations aident les équipes à négocier les frontières, définir les API et éviter que les décisions d'un modèle ne se propagent à tout le système.

### Ubiquitous Language
Le code ne vit pas dans le vide: il vit dans les réunions, sur les tableaux blancs, dans les fils Slack et les post-mortems nocturnes. Trop souvent, le langage de ces lieux ne correspond pas au code. Le métier parle de « clients », le code de « users », la table de « accounts ». Tout le monde acquiesce jusqu'à ce qu'un bug passe parce que le système n'a pas fait ce que le métier attendait. L'Ubiquitous Language comble cet écart.

Il s'agit d'un vocabulaire partagé par toute l'équipe (experts du domaine, développeurs, testeurs, analystes) pour que les conversations sur le système emploient les mêmes termes que le code. Ce n'est pas seulement mieux nommer les variables: c'est créer un langage vivant reflétant le fonctionnement du domaine, puis l'inscrire directement dans le modèle. Dans le code, cela donne:
- des noms de classes correspondant aux concepts métier: Booking, Invoice, Shipment;
- des méthodes reflétant les actions du domaine: cancel(), reschedule(), approve();
- des événements décrivant des faits métier: OrderPlaced, InventoryDepleted, AccountSuspended.

Ce langage est le modèle et évolue avec le domaine: quand le métier découvre de nouvelles règles, affine sa terminologie ou abandonne d'anciennes idées, le langage du code doit suivre.

#### Pourquoi c'est important
Un langage cohérent facilite la lecture, mais surtout aligne les modèles mentaux:
- les développeurs comprennent ce que le métier entend par « régler une facture »;
- les product managers peuvent suivre une revue de code et reconnaître les termes;
- les nouveaux ingénieurs montent en compétence plus vite car le modèle est transparent, pas enfoui sous des abstractions techniques.

Quand le langage dérive (le « client » de la spec devient CustomerDTO dans le code et « user » dans l'UI), des fissures apparaissent dans la compréhension. Elles s'élargissent jusqu'à ce que les développeurs n'osent plus rien modifier par peur des effets de bord.

#### Ce n'est pas qu'une question de nommage
Il est tentant d'y voir une convention de nommage, mais c'est un processus collaboratif entre développeurs et experts, qui pose des questions comme:
- Quelle différence entre une « draft order » et une « pending order » ?
- Quand une « reservation » devient-elle une « booking » ?
- Un « shipment » est-il un conteneur ou l'acte de livraison ?

L'Ubiquitous Language échoue quand il est imposé de haut en bas ou incohérent entre contextes. Le langage évolue; le traiter comme statique est une erreur.

### Aggregates
Il est tentant de traiter un modèle de domaine comme un schéma relationnel où tout est lié à tout. Dans les systèmes réels, cela s'effondre vite: on change une chose, dix autres cassent; on charge une entité, le système hydrate plusieurs objets liés; les transactions gonflent, la cohérence devient fragile et les performances plongent. Les Aggregates règlent cela, non en supprimant les relations, mais en les contenant.

Un Aggregate est une frontière de cohérence à l'intérieur d'un Bounded Context: un groupe d'objets du domaine traités comme une unité lors des modifications. Chaque Aggregate a une seule entité racine, par laquelle passent toutes les modifications. Tout ce qui est extérieur ne peut le référencer que par l'identifiant de la racine.

#### Pourquoi les Aggregates comptent
Ils permettent de:
- **Protéger les invariants:** des règles comme « une réservation ne peut être confirmée sans paiement » ou « le total d'une commande doit correspondre à ses lignes » vivent dans l'Aggregate et sont appliquées transactionnellement.
- **Contrôler les transactions:** seule la racine traite les commandes qui modifient l'état, ce qui garde la portée transactionnelle étroite et évite les mises à jour partielles incohérentes.
- **Simplifier le raisonnement:** avec des Aggregates bien conçus, on comprend d'un coup d'œil ce qui est permis, ce qui ne l'est pas et quels effets de bord attendre.

Exemple e-commerce:
- Un Aggregate Order peut contenir LineItems, ShippingDetails et BillingInfo.
- Order est la racine. Aucun autre service ou classe ne manipule directement les LineItems: il faut passer par Order.addItem() ou Order.removeItem().
- Si la règle est « une commande ne peut être expédiée tant qu'elle n'est pas payée », cette logique appartient à l'Aggregate Order, pas éparpillée dans des services ou l'UI.

#### Compromis et pression de conception
Les Aggregates fonctionnent mieux quand ils sont petits, ciblés et autonomes. Il est facile de sur-modéliser et de créer des Aggregates massifs, ce qui entraîne:
- de la contention de verrous en base quand trop de mises à jour se font dans une grande frontière transactionnelle;
- des performances dégradées quand un Aggregate est long à charger ou sauvegarder;
- un couplage fort entre concepts sans rapport mais connectés.

Il faut modéliser les Aggregates autour des besoins de cohérence, pas seulement des relations. Si deux entités n'ont pas besoin d'être mises à jour dans la même transaction pour préserver la justesse métier, elles appartiennent probablement à des Aggregates distincts. Quelques repères:
- concevoir les Aggregates pour qu'ils se chargent et se sauvegardent vite;
- garder les invariants à l'intérieur de la frontière;
- utiliser des Domain Events pour communiquer entre Aggregates quand l'eventual consistency est acceptable.

### Entities et Value Objects
Tout n'a pas besoin d'une identité. Certaines choses doivent être suivies dans le temps (commandes, utilisateurs, expéditions); d'autres n'ont de sens que par leurs propriétés (une adresse, un montant, une plage de dates). Les confondre produit des modèles gonflés, fragiles et difficiles à raisonner. Le DDD tranche: les Entities ont une identité, les Value Objects ont un sens.

#### Entities: ce qui persiste et évolue
Une Entity est tout ce qui nécessite une identité constante dans le temps, même si ses attributs changent. Un User peut changer d'email, de mot de passe ou de pays, c'est toujours le même utilisateur. L'identité, souvent un ID unique ou une clé primaire, est ce qui compte. Caractéristiques:
- elles ont un cycle de vie (création, mise à jour, archivage, suppression);
- elles sont souvent référencées ailleurs dans le système;
- elles peuvent contenir d'autres objets (dont des Value Objects) mais restent le gardien des modifications.

En pratique: Customer, Order, Invoice, Product, et tout objet à auditer, suivre ou référencer entre contextes. Le trait clé est la persistance de l'identité, pas seulement du stockage.

#### Value Objects: définis par leurs attributs
Un Value Object est immuable et jetable. Il a du sens par ce qu'il est, pas par qui il est. Un objet Money (montant et devise) en est l'exemple parfait: deux Money(100, USD) sont équivalents, inutile de les suivre séparément. Caractéristiques:
- ils sont immuables;
- sans identité propre, deux instances de mêmes valeurs sont interchangeables;
- ils peuvent être librement créés, copiés ou jetés;
- ils conviennent aux mesures, coordonnées, paramètres ou concepts comme DateRange, Address, Email, PhoneNumber.

L'immuabilité n'est pas une affaire de pureté: elle évite les mutations accidentelles et simplifie le débogage. Il n'y a pas de « dans quel état était-il hier » avec un Value Object.

#### Pièges courants
Bien faire cette distinction rend les modèles plus légers, expressifs et maintenables. Pièges:
- **Sur-identification:** donner un ID à tout « au cas où » provoque une inflation d'objets et brise l'encapsulation.
- **Value Objects mutables partagés:** faire circuler une Address mutable entre plusieurs Aggregates garantit presque des problèmes d'intégrité.
- **Entity bloat:** mettre tous les concepts liés dans une seule Entity au lieu de modéliser proprement des Values donne des objets géants, difficiles à tester.

### Domain Events
La plupart des systèmes n'échouent pas parce qu'un service tombe, mais parce qu'un événement important s'est produit sans que personne ne le remarque: un client a acheté mais le service d'expédition n'a pas été informé; un paiement a échoué mais la commande est restée en suspens; un utilisateur a changé de formule mais les feature flags n'ont pas basculé. Ce ne sont pas des pannes d'infrastructure mais des échecs de coordination: le domaine a changé et le reste du système l'ignore. Les Domain Events répondent à cela.

Un Domain Event capture un fait métier significatif, déjà survenu, exprimé au passé, et important pour d'autres parties du système. Ce n'est ni une commande, ni une notification, ni un sujet d'infrastructure: c'est la documentation de faits issus du comportement du domaine.

Ils permettent de réagir sans couplage. Au lieu de coder en dur que le service A appelle le service B, on émet « OrderPlaced »; tout service intéressé (facturation, inventaire, marketing) peut s'abonner et agir selon ses propres règles.

#### Ce qui fait un Domain Event
Tout événement n'en est pas un: une ligne de log comme « Retrying connection to Redis » ou « Email queued » n'en est pas. Un vrai Domain Event doit:
- refléter un changement métier (PaymentReceived, ShipmentDelayed, UserVerified);
- être nommé au passé: c'est arrivé et le système ne peut l'annuler;
- être levé par le modèle de domaine, pas par l'infrastructure ou du code de liaison;
- résulter souvent d'un changement d'état d'un Aggregate.

Ces événements vivent dans le modèle, pas à la périphérie, et émergent de comportements: passer une commande, annuler une réservation, confirmer un booking.

#### Concevoir pour le changement
Ils facilitent l'extension sans toucher au code existant. Pour envoyer un email de suivi à la fin de l'onboarding, nul besoin de modifier le service d'inscription: il suffit de s'abonner à UserOnboarded. Mais il y a des compromis:
- l'ordre et le timing ne sont pas garantis dans les systèmes distribués;
- les échecs des consommateurs ne doivent pas affecter le producteur, d'où l'importance des patterns de résilience;
- l'évolution de schéma doit être gérée avec soin: une fois les événements en circulation, changer leur forme devient risqué.

### Repositories
Tout modèle de domaine a besoin de données, mais aussi d'être protégé des ORM, des bases de données, des couches HTTP et de tout ce qui n'appartient pas à la logique métier centrale. Sans cela, le modèle se pollue: les Entities portent des annotations de librairies de persistance, les Value Objects épousent les schémas de tables, les Aggregates exposent getters et setters pour satisfaire une API de repository. Les Repositories évitent cela.

Un Repository fournit une interface de type collection vers les Aggregate Roots, en abstrayant leur chargement, sauvegarde et requêtage. Ce n'est pas que du CRUD: il s'agit de garder le modèle propre et libre de préoccupations d'infrastructure, pour qu'il évolue selon les besoins métier et non les limites de la base. Concrètement, le domaine dit « j'ai besoin de cette Order pour appliquer une remise », et le Repository la livre sans exposer comment les données sont arrivées.

Les Repositories doivent:
- n'opérer que sur des Aggregate Roots, sans jamais renvoyer d'arbres partiels ni d'entités internes;
- refléter l'Ubiquitous Language, avec des termes du domaine pour les requêtes;
- isoler le domaine des détails de persistance (SQL, Mongo ou appel d'API, il ne doit pas le savoir).

#### Ce que les Repositories ne sont pas
- Ce ne sont pas des « data access layers » génériques: un GenericRepository<T> semble DRY mais efface le sens métier et encourage une pensée CRUD.
- Ce ne sont pas des fourre-tout d'infrastructure: y entasser query builders, cache et retry en fait des god objects.
- Ce ne sont pas des services: ils n'orchestrent pas les cas d'usage, ils fournissent les Aggregates pour que les cas d'usage exécutent la logique métier.

Ils fonctionnent bien quand ils sont fins, ciblés et alignés sur le langage, mais deviennent brouillons quand l'Aggregate est trop gros et lent à charger, que le modèle de persistance diverge du modèle de domaine, ou que les besoins de requêtes deviennent complexes et ne collent plus aux accès par Aggregate. Il vaut alors mieux introduire des modèles côté lecture (query-side) pour le reporting et garder les Repositories dédiés à l'exécution des cas d'usage.

### Quand utiliser (ou non) le DDD ?
Le DDD n'est pas un réglage par défaut, pas l'équivalent architectural de « utiliser le contrôle de version » ou « écrire des tests unitaires ». C'est une approche puissante pour un type précis de problème; sans ces problèmes, il devient de la sur-conception. L'enjeu est de savoir quand il est nécessaire. Il rapporte quand le domaine a de la profondeur, de l'ambiguïté et du changement:
- **Profondeur:** la logique métier est stratifiée, nuancée, et ne se réduit pas à du CRUD (moteurs de tarification configurables, évaluation de politiques, traitement de sinistres).
- **Ambiguïté:** différentes parties du système définissent différemment les mêmes concepts (ventes et support n'entendent pas « customer » pareil; finance et opérations divergent sur « cancel »). Le DDD apporte la clarté via Bounded Contexts et Ubiquitous Language.
- **Changement:** les règles métier évoluent souvent (fonctionnalités, cas limites, régulations, pivots produit) et le modèle doit s'adapter sans s'effondrer.

Tous les systèmes n'exigent pas cette rigueur. Certains domaines sont simples et le restent:
- une UI de gestion de contenu avec rôles basiques et dépôt de documents;
- un dashboard d'administration interne adossé à une base CRUD unique;
- un pipeline d'ingestion de données avec peu de règles;
- un outil d'automatisation ponctuel autour d'appels d'API externes.

Ici, ajouter aggregates, domain events et context maps est du overkill: le modèle s'alourdit sans s'éclaircir, et les équipes passent plus de temps à concevoir des abstractions qu'à livrer.

### Pièges courants du DDD
Sur le papier, le DDD semble élégant. Mais avec les échéances, le legacy et la dynamique d'équipe, les choses dérapent souvent, non parce que le DDD est défaillant, mais parce qu'on applique mal ses principes sans en comprendre les compromis.

**1 - Traiter le DDD comme un pattern d'architecture.** Ce n'est ni une architecture en couches ni un template de microservices, mais une discipline de modélisation. Les équipes l'utilisent comme un nouveau design pattern, ce qui donne des modèles pleins de jargon sans sens. Symptômes: « on a créé des aggregates pour tout » (même sans invariants), « on a découpé en microservices parce que Bounded Contexts = microservices », « on a fait de l'event sourcing et du CQRS parce que ça fait partie du DDD, non ? ». Le DDD ne prescrit pas d'infrastructure: il commence par comprendre le domaine en profondeur.

**2 - Sur-ingénierie dans les domaines simples.** Pas besoin d'aggregates, de value objects ni même d'entities pour une fonctionnalité CRUD sans règle métier. Le piège est d'appliquer le DDD partout au lieu de concentrer l'effort sur les parties complexes, d'où une livraison plus lente, des développeurs frustrés et un modèle gonflé qui n'explique pas mieux qu'un simple script.

**3 - Mal comprendre les Bounded Contexts.** Le terme sonne architectural, mais il est conceptuel: ce sont des frontières sémantiques, pas des couches techniques. Les confondre avec des microservices, modules ou unités de déploiement est courant. Un Bounded Context ne signifie pas « mettre ce code dans un nouveau repo »: à l'intérieur de la frontière, termes, modèles et règles sont cohérents; à l'extérieur, non.

**4 - Oublier l'Ubiquitous Language.** Le DDD perd son impact quand les équipes cessent de faire évoluer le langage. Si les ingénieurs emploient d'autres termes que le métier, ou si le modèle dérive vers des abstractions génériques (DataModel, Manager, Handler), l'essence du DDD est perdue. Un langage sain vit dans les noms de classes et méthodes, les diagrammes et discussions, les pull requests et tests, les specs produit et les échanges avec les experts. Quand le langage ne reflète plus la réalité, le modèle ne reflète plus le domaine.

**5 - Ignorer le domaine.** Des équipes disent faire du DDD en s'engageant à peine avec le domaine. Symptômes: aucune implication des parties prenantes ou experts métier, règles du domaine codées dans des tableurs et non dans le code, modèles bâtis sur des hypothèses ou du devinage technique. Sans vraie collaboration, le « modèle de domaine » se déconnecte du fonctionnement du métier.

**6 - Utiliser les événements pour contourner la conception.** Les Domain Events sont puissants mais ne dispensent pas de modéliser. Émettre des dizaines d'événements de partout sans comprendre ce qui se passe mène au chaos. Ils doivent émerger d'un comportement bien modélisé et refléter des faits importants pour le domaine, pas du bruit système ou de la logique de liaison.

**7 - Construire des « frameworks DDD ».** Abstraire le DDD en « moteur de domaine » réutilisable ou framework généraliste se retourne généralement contre soi. Le DDD n'est pas un outillage générique mais l'adaptation de modèles à un domaine précis. Dès que l'abstraction va trop loin, le domaine devient flou et les règles perdent leur netteté.

### DDD et microservices: liés mais distincts
Au fil des dernières années, le DDD a été emporté par la vague de hype des microservices, ce qui se comprend: les deux promeuvent modularité, autonomie et frontières claires. Mais les assimiler crée plus de confusion que de clarté. Le DDD n'est pas à propos des microservices, et les microservices n'ont pas besoin du DDD pour être efficaces. Le DDD apporte une structure sémantique, les microservices une indépendance de déploiement: ce sont des préoccupations orthogonales. L'un traite de ce que le système signifie, l'autre de comment il s'exécute. Les confondre produit de mauvais résultats: de minuscules services aux modèles sans sens, des aggregates surdimensionnés fourrés dans des endpoints REST, et des équipes qui divisent leur code en plusieurs repos avant d'avoir défini un seul Bounded Context.

#### Le DDD peut guider les frontières des microservices
Bien fait, le DDD fournit la carte de la conception des microservices: les Bounded Contexts peuvent délimiter les services, l'Ubiquitous Language aligne le modèle interne de chaque service sur son domaine, et les Context Maps décrivent les patterns d'intégration (comment les services communiquent, qui dépend de qui, comment les équipes collaborent ou restent isolées). Mais l'ordre compte: DDD d'abord, microservices ensuite; sinon l'architecture dépasse le modèle.

Les startups et équipes en croissance gagnent souvent à utiliser le DDD dans un monolithe modulaire (plusieurs Bounded Contexts dans une seule unité déployable), ce qui permet un développement rapide tout en gardant une séparation propre. Si l'échelle opérationnelle l'exige, ces contextes peuvent être extraits en services selon les mêmes lignes.

### Synthèse
Points d'apprentissage de l'article:
- La plupart des systèmes échouent non à cause de mauvais code, mais parce que le logiciel s'éloigne des besoins métier; le DDD les garde alignés.
- Le DDD modélise le logiciel autour de la logique du domaine, par la collaboration et le langage, et pas seulement par l'abstraction technique.
- Les Bounded Contexts définissent où un modèle s'applique, évitent la confusion sémantique et isolent la complexité.
- L'Ubiquitous Language garantit que tous parlent la même langue dans le code et les conversations, réduisant malentendus et erreurs.
- Les Aggregates protègent les invariants métier en regroupant les objets sous une racine unique avec des frontières de cohérence claires.
- Les Entities modélisent l'identité dans le temps, les Value Objects représentent des concepts par leur structure et leur immuabilité; bien les distinguer garde le modèle propre.
- Les Domain Events capturent des faits métier significatifs et permettent à des systèmes découplés de réagir sans intégration serrée.
- Les Repositories abstraient l'accès aux données des Aggregates et gardent la persistance hors du modèle.
- Le DDD prospère dans les domaines aux règles riches et changeantes (finance, logistique, plateformes SaaS multi-équipes).
- Il est excessif pour les systèmes simples et statiques: à utiliser quand la complexité justifie l'effort de modélisation.
- Pièges courants: sur-ingénierie, mauvais usage de la terminologie, absence de collaboration avec le métier, application du DDD comme une checklist technique.
- DDD et microservices sont différents: utiliser le DDD pour définir des frontières pertinentes, puis décider si des services doivent suivre.

## Pourquoi ça compte
Cet article offre une base de référence claire pour décider quand le DDD vaut son coût, et pour éviter les confusions fréquentes avec les microservices ou l'event sourcing. Il est utile à une veille sur l'architecture logicielle, notamment pour arbitrer entre monolithe modulaire et services distribués.
