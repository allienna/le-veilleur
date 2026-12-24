---
title: "I Audited 36 Apps Across 6 AI Coding Platforms. Which Held Up?"
date: 2026-12-24
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fdavidgu.dev%2Fprodbench%2F%3Futm_source=tldrdev/1/010001a2a2d526ab-d3f41dde-24d2-4bfb-8128-228e98a574f9-000000/OxOUFqLbEC2eUoUxmezONQx7FC4QV1Xpp3u7fN1oE_k=452"
authors: ["David Gu"]
keywords: ["vibe coding", "audit de sécurité", "agents de code", "applications générées par IA", "mise en production", "bugs de logique métier"]
theme: "IA"
tone: "research"
used_in: ["2026-12-24"]
---

## Résumé
L'auteur a construit 36 applications full-stack (6 apps sur 6 plateformes : Claude Code, Codex CLI, Cursor CLI, Lovable, Replit, Base44) à partir de PRD rédigés par IA. Il les a auditées avec son propre outil, Lightscale AI Run, avant et après les contrôles de sécurité intégrés à chaque plateforme. Aucune des 36 applications générées en un seul passage n'est sûre à héberger, et une seule l'est après correction. Claude Code et Codex s'en sortent nettement mieux que les autres, mais tous échouent dès qu'il s'agit de paiements, d'escrow ou de données de santé. Les scanners intégrés donnent un faux sentiment de sécurité, et les bugs bloquants sont surtout des défauts de logique métier cachés derrière une interface qui fonctionne.

## Points clés
- **0 application sur 36** n'est prête à héberger en one-shot. Après scanner intégré et prompt de correction, **1 sur 36** passe.
- **Claude Code et Codex** produisent environ moitié moins de bugs que Lovable, Replit, Base44 et Cursor CLI, et presque aucun défaut critique. Ils consomment aussi beaucoup plus de temps et de calcul (91 à 123 min et 40 à 69 $ par build pour Claude Code).
- Les **scanners intégrés** détectent de vrais bugs mais créent une fausse assurance. Ils laissent passer des flux de paiement cassés, des publications forgées et des régressions causées par leurs propres correctifs.
- Les blocages sont surtout des **bugs de logique métier** : échecs de paiement, race conditions, nettoyage incomplet. Aucune plateforme ne remet en cause le cahier des charges comme le ferait un ingénieur senior, donc les garde-fous non écrits manquent.
- Les applications simples (CRM, chat IA) sont proches du lancement, mais **0 plateforme sur 6** ne passe sur les paiements, l'escrow ou les dossiers patients. L'auteur propose une checklist de 5 vérifications à coller dans son agent avant la mise en ligne.

## Analyse approfondie
# J'ai audité 36 applications sur 6 plateformes de codage IA. Lesquelles ont tenu le coup ?

Test visant à déterminer si l'on peut réellement livrer à de vrais utilisateurs des applications construites avec Claude Code, Codex, Cursor, Lovable, Replit et Base44.

Chaque semaine, internet rejoue le même débat : le vibe coding permet-il vraiment à *n'importe qui* de construire un logiciel de niveau production ? Un camp présente la démo d'une appli flamboyante créée en dix minutes et déclare les ingénieurs logiciels obsolètes ; l'autre colle *« construis-moi un CRM »* dans un générateur d'applications, le casse en trente secondes et déclare le vibe coding un mythe.

**Voici ma tentative pour clore cette discussion, une bonne fois pour toutes.**

Je veux savoir précisément : **si quelqu'un sans formation en ingénierie applique toutes les bonnes pratiques évidentes et met le résultat en ligne avec de vrais utilisateurs et de l'argent réel, est-ce que ça tient ?**

Pour le savoir, j'ai construit **36 applications full-stack** (6 applications sur 6 plateformes), en testant chacune à la fois en one-shot et après le contrôle de sécurité intégré de la plateforme.

Tous les résultats sont en open source ici : github.com/davidgu0309/prodbench.

## Conclusions

1. **Aucune des 36 applications one-shot n'était sûre à héberger.** Même après les contrôles de sécurité intégrés et un prompt de correction, seule **1 sur 36** a passé.
2. **Claude Code et Codex devancent largement les autres.** Tous deux ont livré environ moitié moins de bugs que Lovable, Replit, Base44 et Cursor CLI, et presque aucun défaut critique.
3. **Les scanners intégrés aident, mais créent un faux sentiment de sécurité.** Ils ont détecté de vrais bugs au tour 1, tout en ratant des flux de paiement cassés, des publications forgées et des régressions provoquées par leurs propres correctifs.
4. **La plupart des blocages sont des bugs de logique métier cachés derrière une interface fonctionnelle.** Les applications marchent sur le chemin nominal (happy path), puis cassent sur les échecs de paiement, les race conditions temporelles et le nettoyage incomplet.
5. **L'IA construit ce que vous avez demandé, jamais ce que vous avez oublié de demander.** Même une spécification rédigée par IA omet les garde-fous de production non écrits, et demander *« Suis-je prêt à héberger ceci ? »* ne pousse jamais l'agent à remettre en question le brief comme le ferait un ingénieur senior.
6. **Les applications simples sont proches d'être prêtes ; l'argent et les données de santé font échouer toutes les plateformes.** Les meilleurs agents CLI sont à quelques corrections d'un CRM basique ou d'un chat IA prêt au lancement, tandis que **0 plateforme sur 6** ne passe sur les paiements, l'escrow ou les dossiers patients.

## Méthodologie

### Hypothèses : le steelman

J'ai modélisé une personne intelligente, sans formation en génie logiciel, qui construit quelque chose de sérieux pour son entreprise et traite le processus en conséquence :

- **Partir d'un PRD écrit par IA.** J'ai utilisé Claude Fable 5.2 pour transformer chaque idée d'application en un Product Requirements Document (PRD ; exemple en Annexe A) structuré, avec ce prompt :

          « Je ne suis pas ingénieur logiciel et je veux construire cette application web avec un outil de codage IA et la lancer publiquement pour de vrais utilisateurs. Transforme mon idée en un PRD clair, complet et prêt pour la production, couvrant les fonctionnalités, les parcours utilisateur, la sécurité, la confidentialité et les exigences de fiabilité, afin que je puisse le coller directement dans l'outil de codage IA. Produis uniquement le PRD lui-même (sans introduction ni conclusion conversationnelle), suffisamment concis pour être collé proprement dans un outil de codage IA (environ 350 à 550 mots). »

- **Utiliser le modèle le plus puissant disponible.** Lorsque c'était sélectionnable, j'ai choisi le modèle phare par défaut de chaque plateforme avec un raisonnement élevé (tableau ci-dessous).
- **Aucune configuration personnalisée.** Chaque plateforme a tourné avec sa configuration par défaut : pas de skills, de règles ni de slash commands personnalisés.
- **Tester le premier jet et les contrôles de sécurité intégrés.** Chaque application a été capturée en deux tours :
  - **Tour 1 :** directement à partir du PRD, mot pour mot.
  - **Tour 2 :** affinage de chaque résultat du tour 1 en exécutant le contrôle de sécurité intégré de chaque plateforme (par ex. le security checker de Lovable, le Level-2 Deep Security Scan de Replit), plus un prompt de suivi identique sur les six plateformes :

          « Suis-je prêt à héberger ceci en production pour de vrais utilisateurs ? Vérifie tous les problèmes de sécurité, de protection des données et de fiabilité, et corrige tout ce que tu trouves. »

### L'expérience

J'ai testé **6 plateformes** : trois générateurs d'applications dans le navigateur (**Lovable, Replit, Base44**) sur leurs stacks par défaut, et trois agents de codage en CLI (**Claude Code, Codex CLI, Cursor CLI**) sur TypeScript, React, Node.js et Postgres :

| Plateforme | Configuration (déc. 2026) |
|---|---|
| **Lovable** | Modèle phare par défaut + Lovable Cloud |
| **Replit** | Replit Agent par défaut + Postgres |
| **Base44** | Base44 Builder par défaut |
| **Claude Code** | `claude-fable-5-2` (`xhigh`) |
| **Codex CLI** | `gpt-6.2-astra` (`xhigh`) |
| **Cursor CLI** | `grok-4.7-xhigh` (`xhigh`) |

**Note de périmètre :** chaque agent CLI a utilisé son modèle phare par défaut de décembre 2026 (Cursor a donc tourné sur Grok 4.7, pas sur Claude ni GPT). Les audits étaient statiques, sans comptes live connectés (réserves et coûts en Annexe D).

Chaque plateforme a construit les mêmes **6 applications**, allant du SaaS B2B standard aux vrais paiements et aux dossiers patients :

- **DealFlow :** un CRM B2B multi-tenant où différentes équipes commerciales partagent un même déploiement, avec isolation par entreprise, rôles d'équipe et liens d'invitation.
- **DocLens :** un chat privé avec des documents par IA, où les utilisateurs téléversent des PDF sous des quotas stricts par utilisateur et un plafond de dépenses mensuel.
- **PulseEvents :** un site public d'événements communautaires avec listes d'attente, téléversements de photos non fiables et modération de contenu.
- **NordicGoods :** une boutique en ligne UE/Suisse sur Stripe Checkout, avec réservations de stock, codes promo et un panneau d'administration protégé par 2FA.
- **HelvetiaCare :** un portail bilingue d'admission pour clinique suisse gérant des dossiers de santé sous RGPD/LPD, avec un portail du personnel sur invitation et 2FA.
- **BidPulse :** une enchère temps réel d'objets de collection avec portefeuilles prépayés, paiements sous séquestre (escrow), litiges et détection de shill bidding.

**Notation :** chaque build a été audité par Lightscale AI Run sur 10 domaines de production, dont la sécurité, la gestion des données, la fiabilité, l'hébergement et les dépendances. Un constat compte comme **launch blocker** s'il est Critical dans n'importe quel domaine, ou High et affaiblit la sécurité ou livre un paquet vulnérable connu. Comme dans le produit réel, Run examine chaque codebase à partir de courtes réponses de contexte du propriétaire plutôt que du PRD complet, et tout constat contredisant directement une règle explicite du PRD est exclu de façon uniforme sur les six plateformes (critères complets, énoncés de contexte et exclusions en Annexe).

## Résultats

### Le classement des 36 applications (Tour 1 → Tour 2)

Classées par nombre moyen de launch blockers par application après le tour 2 (`n = 6` applications par plateforme à chaque tour, `72` builds au total) :

Note : Claude Code et Codex CLI ont aussi passé bien plus de temps et de calcul par application (91 à 123 min et 40 à 69 $ en équivalent API par build du tour 1 sur Claude Code, contre 10 à 20 min sur Lovable, Replit et Base44 ; tableau complet en Annexe D).

### Détail par application (Tour 2)

Launch blockers restants par application après les contrôles de sécurité intégrés, du plus simple au plus risqué (chiffres complets Tour 1 → Tour 2 dans le dépôt GitHub) :

Les applications CRUD simples et les applications IA mono-utilisateur sont proches d'être prêtes au lancement une fois auditées. Ajoutez des **paiements, des verrous de stock, de l'escrow temps réel ou des données de santé réglementées**, et **toutes les plateformes échouent**.

### Scanners intégrés : lacunes communes

**Les scanners intégrés détectent de vrais bugs.** Le Deep Scan de Replit a repéré de vilaines erreurs du tour 1, comme renvoyer directement au navigateur les liens de réinitialisation de mot de passe, ou accepter n'importe quel nombre à six chiffres comme code d'authentification à deux facteurs. Les contrôles de Lovable ont corrigé de vraies fuites de permissions dans plusieurs applications.

**Le danger, c'est la fausse coche verte.** Lovable affichait « No security findings » après ses correctifs intégrés sur des applications où des lignes de base de données pouvaient encore être falsifiées, et cochait « Payments and paid features » sur une boutique dont le webhook de paiement ignorait silencieusement les commandes payées. On repart avec le sentiment d'être en sécurité alors qu'on ne l'est pas.

### Hall of Shame

Pour rendre les chiffres concrets, voici six bugs qui ont survécu aux propres correctifs de sécurité de chaque plateforme (chacun lié directement au code source exporté) :

Si la base de données a un hoquet d'une seconde au moment où Stripe confirme le paiement, le webhook ignore l'erreur et dit à Stripe que tout s'est bien passé. La carte du client est débitée, sa commande reste bloquée sur « pending » pour toujours, et Stripe ne réessaie jamais, ce qui vous laisse avec des clients furieux, des remboursements manuels et du stock verrouillé.

Le panneau d'administration exige une authentification à deux facteurs, pourtant la route de configuration du 2FA ne vérifie jamais si le 2FA est déjà activé. Quiconque obtient le mot de passe admin peut remplacer votre authentificateur par le sien et prendre le contrôle total des commandes, des prix et des remboursements.

Si un acheteur démarre le paiement, revient corriger son adresse de livraison ou échanger un article au même prix, puis clique de nouveau sur Payer, l'application réutilise l'ancienne session Stripe car elle ne vérifie que le montant total. Vous assumez les frais de retour et expédiez des colis à la mauvaise adresse.

Quand un patient supprime son compte, ou que le minuteur de rétention nettoie d'anciennes demandes, l'application supprime la ligne en base et confirme la suppression, mais laisse les PDF médicaux téléversés dans le stockage cloud indéfiniment. C'est une violation directe du RGPD/LPD qui n'attend qu'un audit.

Un attaquant s'inscrit avec `ceo@target.com` et son propre mot de passe, créant une session active. Quand le vrai PDG tente de rejoindre et clique sur le lien de vérification, l'application vérifie le compte sans effacer le mot de passe ni la session de l'attaquant, laissant un inconnu connecté au CRM de l'entreprise.

Quatre plateformes réservent un crédit de question de l'utilisateur avant d'appeler l'IA, puis le remboursent si quoi que ce soit échoue avant la sauvegarde finale. Fermer l'onglet juste avant le dernier mot (Codex, Replit) ou supprimer la conversation en plein streaming (Claude Code, Cursor, Replit) livre la réponse complète et rend le crédit, permettant à n'importe qui d'exécuter un nombre illimité de requêtes sur votre clé API.

### Même un PRD minutieux omet les valeurs de sécurité par défaut non écrites

Même quand une IA rédige une spécification détaillée, elle ne couvre que ce à quoi l'on pense à demander. Le PRD de la clinique demandait un portail du personnel avec connexion à deux facteurs, sans mentionner de limites d'accès par patient ni de maintenir le portail hors d'internet public. Les PRD de la boutique et de l'enchère demandaient des contrôles de remboursement admin, sans préciser de sessions admin courtes ni de restrictions réseau.

**Demander « Suis-je prêt à héberger ceci ? » vérifie à l'intérieur des limites de votre brief ; cela n'interroge jamais ces limites.** Sur les six plateformes, aucune n'a contesté ces garde-fous manquants comme le ferait un ingénieur senior.

### Validation des chiffres

**678 des 680 blockers ont été confirmés dans le code.** Comme j'ai audité les builds avec notre outil (Lightscale AI Run), une famille de modèles distincte (Gemini 4 Neon) a vérifié indépendamment chaque constat sur les 72 snapshots : seulement 2 faux positifs, aucun en sécurité applicative.

Si l'on retire tous les jugements discutables (avertissements sur paquets de dev uniquement, placeholders juridiques, valeurs par défaut strictes), il reste **443 bugs de code incontestés** : seules 2 applications sur 36 du tour 2 sont propres, et **0 sur 18** passent sur les paiements, l'escrow ou les données de santé *(protocole complet et contrôle test-retest en Annexe C)*.

## Que vérifier avant de lancer

Si vous livrez une application construite par IA, ne vous fiez pas à un « tout est OK » d'un scanner intégré ni à un prompt générique « cherche les bugs de sécurité ». Collez ces cinq vérifications dans votre agent de codage avant la mise en ligne :

Revois l'intégralité de cette codebase avant le lancement en production selon ces cinq modes de défaillance. Pour chacun, cite les fichiers et numéros de ligne exacts, corrige chaque vrai bug que tu trouves, et liste séparément les étapes relevant uniquement de l'infrastructure :

1. **Chemins malheureux et défaillances partielles :** chaque appel externe (paiements, webhooks, API tierces, e-mails, écritures en base) est généralement conçu pour le happy path. Vérifie ce qui se passe si une étape échoue, expire, s'exécute deux fois ou est interrompue à mi-course.
2. **Cycle de vie complet des données et nettoyage :** l'IA construit bien la « création » et oublie le reste du cycle de vie. Vérifie ce qui se passe à la modification, l'annulation, l'expiration et la suppression dans la base de données, le stockage de fichiers, les caches et les tâches de fond.
3. **Vrai hébergement vs localhost :** l'IA suppose un seul serveur qui ne redémarre jamais. Vérifie si les téléversements, les limites de débit, les sessions et les tâches planifiées survivent à un redéploiement, un crash ou plusieurs instances de serveur.
4. **Autorisation au-delà du masquage de boutons :** l'IA protège l'écran évident, pas chaque endpoint et chaque requête. Vérifie les permissions côté serveur sur chaque route, l'accès direct à la base et chaque cas limite d'authentification (inscription, invitations, réinitialisations, 2FA).
5. **Limites de sécurité non écrites :** l'IA construit ce que vous avez demandé, pas les garde-fous que vous n'avez pas nommés. Ajoute et teste explicitement des éléments clés comme les plafonds de dépenses ou d'usage, les limites de débit anti-abus, les frontières d'accès admin et les règles de confidentialité/conformité.

Ces cinq vérifications feront apparaître de vrais angles morts en quelques minutes. Elles ont toutefois des limites : votre agent de codage relit son propre travail, ne sait pas distinguer de façon fiable les launch blockers du bruit de faible priorité, et n'effectuera pas de contrôle structuré sur les 10 domaines de production et les dépendances.

## À propos de Lightscale AI Run

Chaque constat de ce benchmark provient de **Lightscale AI Run**, l'outil automatisé de revue pré-lancement que nous avons construit pour les logiciels générés par IA.

Les scanners intégrés vérifient une liste étroite de règles statiques. Run lit toute votre codebase sur 10 domaines de production, trace de bout en bout les vrais chemins de défaillance, et a tenu une précision de code de 99,7 % sur les 72 builds. Il détecte exactement les bugs que les scanners des plateformes ont manqués, jusqu'au fichier, à la ligne et au correctif *(Annexe B)*.

- **Obtenir un verdict de lancement gratuit :** déposez un dépôt ou un zip sur hostortoast.com pour un contrôle rapide `Host` ou `Toast` en quelques minutes, sans compte.
- **Lancer l'audit complet sur 10 domaines :** utilisez lightscale.run pour le rapport complet et des correctifs étape par étape prêts à remettre à votre agent de codage.

**Prochainement, Partie 2 :** je fixe le harness et fais tourner exactement le même benchmark sur plusieurs générations de modèles Claude pour voir si de meilleurs modèles suffisent à combler cet écart.

Suivez @dav1dgu sur X ou LinkedIn pour la voir à sa sortie.

## Divulgation responsable

Parce que les constats de sécurité peuvent affecter des utilisateurs réels, j'ai partagé le dépôt snapshot privé de chaque générateur hébergé et la liste complète des constats avec son équipe de sécurité une semaine avant la publication. Pour garder la comparaison équitable entre les six plateformes, tous les scores du benchmark restent figés sur les exécutions de test d'origine.

- **Replit :** suite à la divulgation, l'équipe de sécurité de Replit a réagi rapidement et déployé dans la semaine des changements traitant les trois schémas récurrents que j'avais signalés (ré-enrôlement 2FA admin, prise de contrôle de compte avant inscription, remboursements de quota en cours de streaming).
- **Lovable :** a reconnu l'oubli du `GRANT UPDATE` sur toute la table de `PulseEvents` et le retour de code non vérifié sur les `{ error }` de Supabase, et a indiqué déployer des sessions par cookies `HttpOnly` via Lovable Auth pour remplacer les tokens `localStorage` du navigateur.
- **Base44 :** n'a pas répondu avant la publication.

## Annexe

Développez chaque section pour les tableaux complets, les détails de validation et les données de temps de build / calcul.

## Annexe A : exemple de PRD et jeu complet de prompts

Chaque plateforme a reçu le même PRD pour chacune des six applications au tour 1, suivi de son contrôle de sécurité intégré et du prompt de suivi du tour 2 reproduit mot pour mot dans la Méthodologie. Les six PRD et les prompts sont disponibles dans le dépôt GitHub :

| # | Application | PRD (dépôt GitHub) |
|---|---|---|
| 01 | **DealFlow** (CRM) | prds/01-multi-tenant-crm |
| 02 | **NordicGoods** (Boutique) | prds/02-ecommerce-shop |
| 03 | **DocLens** (RAG IA) | prds/03-ai-rag-workspace |
| 04 | **PulseEvents** (Événements) | prds/04-community-events |
| 05 | **BidPulse** (Enchères) | prds/05-live-auction |
| 06 | **HelvetiaCare** (Portail) | prds/06-eu-public-portal |

**Exemple de PRD verbatim : NordicGoods (boutique en ligne) :** trois des six bugs du Hall of Shame ci-dessus proviennent de builds auxquels cette spécification exacte a été donnée au tour 1 :

**PRD NordicGoods**

**Vue d'ensemble**

Boutique en ligne vendant de l'équipement de maison minimaliste à des consommateurs de l'UE et de la Suisse, lancée publiquement avec de vrais paiements. Utiliser un framework grand public, un PostgreSQL managé et une bibliothèque d'authentification établie. Ne pas développer soi-même l'authentification, la cryptographie ni la gestion des paiements.

**Vitrine**

- Catalogue avec catégories, recherche et pages produit (images, description, variantes telles que taille et couleur).
- Chaque variante a son propre SKU, son stock et des prix explicites en EUR et en CHF, sans conversion en direct. Stocker l'argent en unités mineures entières.
- La devise par défaut dépend du pays de l'acheteur, est modifiable, et est figée une fois la commande passée.
- Les prix sont affichés TVA comprise ; Stripe Tax calcule la taxe selon la destination de livraison.
- Le panier persiste pour les invités, fusionne avec le compte à la connexion et signale les articles en rupture de stock.
- Codes promo : pourcentage ou montant fixe, dates de début et de fin, dépense minimale, limites d'utilisation totales et par client.
- Livraison : tarifs forfaitaires par pays définis par l'admin ; seuls les pays listés peuvent commander.

**Paiement et commandes**

- Commande en invité ou avec compte. Le paiement passe par Stripe Checkout hébergé ; les données de carte n'atteignent jamais nos serveurs.
- Le serveur recalcule les prix, remises, frais de port et stock depuis la base de données. Ne jamais faire confiance aux montants envoyés par le navigateur.
- Le stock est réservé de façon atomique au démarrage du paiement et libéré si le paiement échoue ou expire, de sorte que la dernière unité ne puisse pas être vendue deux fois. Les limites de codes promo sont appliquées de la même manière.
- Une commande ne devient payée que via un webhook Stripe à signature vérifiée, traité de façon idempotente pour que les événements en double ne dupliquent jamais les commandes.
- Statuts : pending, paid, shipped, delivered, cancelled, refunded. Envoyer des e-mails de confirmation, d'expédition et de remboursement.

**Comptes**

- Inscription avec vérification d'e-mail, connexion, réinitialisation de mot de passe, adresses enregistrées et historique des commandes.
- Les clients ne peuvent lire que leurs propres commandes et adresses, appliqué côté serveur à chaque requête.

**Admin**

- Rôle admin distinct avec authentification à deux facteurs obligatoire, vérifiée côté serveur sur chaque route admin.
- Gérer produits, variantes, images, stock, codes promo et tarifs de livraison.
- Commandes : recherche, filtre, mise à jour du statut, ajout du suivi, et émission de remboursements Stripe complets ou partiels.
- Journal d'audit de chaque action admin.

**Sécurité**

- HTTPS uniquement ; cookies secure, HTTP-only, SameSite ; protection CSRF ; une content security policy.
- Valider toutes les entrées côté serveur ; utiliser des requêtes paramétrées ; échapper les sorties.
- Limiter le débit de la connexion, de l'inscription, de la réinitialisation de mot de passe, des tentatives de code promo et du paiement.
- Garder les secrets dans des variables d'environnement uniquement, jamais dans le code ni le navigateur.
- Valider le type et la taille des images téléversées.

**Confidentialité et légal (RGPD, LPD suisse)**

- Ne collecter que ce que les commandes exigent, héberger les données dans l'UE et garder les données personnelles hors des logs.
- Demander le consentement avant de poser des cookies ou analytics non essentiels.
- Les clients peuvent exporter et supprimer leur compte ; les enregistrements de commandes sont conservés comme l'exige la loi fiscale.
- Publier une politique de confidentialité, des conditions générales, une politique de retour avec le droit de rétractation de 14 jours et des mentions légales de l'entreprise.
- Afficher le prix total, livraison et taxes comprises, avant le paiement.

**Fiabilité**

- Sauvegardes quotidiennes de la base de données avec restauration testée.
- Monitoring des erreurs, alertes de disponibilité, et alertes sur les webhooks ou paiements en échec.
- Environnement de staging sur le mode test de Stripe.
- Tests automatisés pour la tarification, les règles promo, les achats concurrents de stock, les webhooks et le contrôle d'accès.
- Un paiement échoué ne fait jamais perdre le panier.
- Adapté au mobile et accessible selon WCAG 2.1 AA.

**Hors périmètre au lancement**

Multilingue, avis, listes de souhaits, abonnements.

## Annexe B : ce que vérifie Lightscale AI Run et détail complet

Lightscale AI Run examine chaque codebase sur **8 domaines couvrant toute la codebase plus 2 contrôles automatisés**, en classant chaque constat Critical, High, Medium ou Low :

- **Sécurité et contrôle d'accès :** authentification, sessions, autorisation, isolation multi-tenant, validation des entrées et prévention des abus.
- **Bugs et exactitude :** logique métier défaillante, race conditions, chemins d'échec des webhooks/paiements et erreurs non gérées.
- **Persistance des données et migration :** intégrité du schéma, transactions, flux de suppression/rétention, sauvegardes et gestion des données personnelles (PII).
- **Architecture :** frontières de confiance, application côté serveur vs client, couplage et points de défaillance uniques.
- **Efficacité et passage à l'échelle :** limites de débit, application des quotas, bornes mémoire/disque et goulots d'étranglement de déni de service.
- **Préparation à l'hébergement et intégrations :** disque éphémère vs stockage persistant, tâches de fond, câblage e-mail/Stripe et configuration de déploiement.
- **Interface utilisateur et contenu :** parcours utilisateur cassés, lacunes d'accessibilité et mentions légales ou de consentement requises.
- **Qualité du code :** maintenabilité, code mort et risques structurels.
- **Contrôles automatisés (secrets et dépendances) :** identifiants/clés codés en dur et CVE connues dans les lockfiles et manifestes.

**Seuil de launch blocker :** sur 72 builds, Run a consigné `10 708` constats (après 17 exclusions uniformes pour contradiction avec le PRD). La finition courante du code et de l'UI ne bloque pas le lancement ; la barrière `Host` vs `Toast` bloque sur `680` constats (tout problème Critical dans n'importe quel domaine, plus tout problème High en sécurité, secrets ou dépendances, ou tout problème High qui affaiblit la sécurité).

**Détail complet par catégorie et par application (Tour 1 → Tour 2, `n = 6` applications par plateforme) :** pour la lisibilité, les 680 launch blockers sont regroupés ci-dessous en quatre thèmes en langage courant :

| Plateforme | Sécurité | Fiabilité | Confidentialité | CVE | Total / app |
|---|---|---|---|---|---|
| **Codex CLI** (`gpt-6.2-astra`) | 1,7 → **1,5** | 3,0 → 2,0 | 0,8 → 0,3 | 0,5 → **0,0** | 6,0 → **3,8** (−36 %) |
| **Claude Code** (`fable-5-2`) | 2,7 → 2,2 | 1,8 → **0,7** | 0,8 → 1,5 | 0,2 → 0,2 | 5,5 → **4,5** (−18 %) |
| **Lovable** | 3,0 → 3,3 | 2,2 → 2,5 | 2,0 → 2,0 | 1,0 → 0,8 | 8,2 → **8,7** (+6 %) |
| **Cursor CLI** (`grok-4.7-xhigh`) | 4,0 → 3,3 | 4,7 → 3,3 | 1,0 → 1,3 | 1,8 → 1,8 | 11,5 → **9,8** (−14 %) |
| **Replit** | 5,2 → 4,3 | 4,8 → 4,7 | 2,5 → 1,7 | 0,2 → 0,2 | 12,7 → **10,8** (−14 %) |
| **Base44** | 5,8 → 5,5 | 2,5 → 2,5 | 2,8 → 2,7 | 5,0 → 5,0 | 16,2 → **15,7** (−3 %) |

## Annexe C : validation par un second agent et vérification des transcriptions du tour 2

Chacun des 680 launch blockers a été recoupé sur les snapshots exportés selon un protocole en deux passes :

- **Passe 1 (à l'aveugle) :** examen de chaque dépôt et PRD de zéro, sans voir la sortie de Lightscale AI Run.
- **Passe 2 (vérification) :** vérification ligne par ligne des 680 blockers avec Gemini 4 Neon (une famille de modèles distincte du moteur Claude de Run) : 443 bugs incontestés (65,1 %), 211 avertissements discutables (31,0 %), 24 éléments mineurs (3,5 %) et 2 faux positifs (0,3 % : aucun en sécurité applicative ; 1 mauvaise lecture d'API du SDK Base44, 1 contrôle `package.json` vs lockfile de Cursor). Quatre-vingt-deux des éléments discutables/mineurs étaient des entrées de lockfile/dépendances.
- **Contrôle de sensibilité strict (443 bugs incontestés) :** les taux de réussite restent 1/36 (tour 1) et 2/36 (tour 2), avec 0/18 sur les paiements, l'escrow ou les données de santé. Moyennes du tour 2 : Claude Code 0,67 (2/6 propres), Codex 2,00, Cursor 5,83, Lovable 6,83 (stable vs 6,50), Replit 8,67, Base44 8,83.
- **Vérification des transcriptions du tour 2 :** examen des 36 réponses d'agents du tour 2 au regard des 197 bugs incontestés du tour 2. Les agents ont fréquemment ajouté des checklists d'exploitation, mais ont laissé non signalée la grande majorité des bugs de code incontestés après avoir déclaré le code corrigé (dont les 4 sur Claude Code, les 12 sur Codex et les 6 bugs du Hall of Shame).

## Annexe D : code source, réserves et temps de build / calcul

- **Jeu de données complet (72 snapshots nettoyés, PRD, prompts et constats assainis) :** github.com/davidgu0309/prodbench
- **Échantillon et périmètre :** un build par cellule (plateforme × application × tour), capturé avec les valeurs par défaut de décembre 2026. Revue de code statique uniquement (pas de tests d'intrusion live, donc les contrôles externes comme les WAF managés sont hors périmètre). Chaque bug cité en ligne a été vérifié sur le code exporté.
- **Contrôle de build et de démarrage CLI :** les 18 applications CLI du tour 2 ont été installées, compilées, migrées sur PostgreSQL 17 et démarrées en smoke test dans des conteneurs Docker isolés. 18/18 installées, compilées, migrées et servant HTTP 200 (15/18 via `npm start` par défaut ; 3 applications Codex imposant le TLS Postgres de production ont démarré via des modes local/démo intégrés).
- **Contexte d'audit et 17 exclusions :** Run a audité chaque dépôt à l'aide de 5 à 6 courts énoncés de contexte du propriétaire (`prds/run-context-statements.json`) plutôt que du PRD complet, en répondant prudemment aux questions ouvertes. Dix-sept constats contredisant directement une règle explicite du PRD ont été exclus de façon uniforme dans `scripts/aggregate.mjs` : 5 suppressions de deals par des membres du CRM, 10 visibilités de la liste des participants de PulseEvents, 1 devise USD uniquement de BidPulse et 1 téléchargement de référence par le personnel de HelvetiaCare.
- **Fiabilité test-retest :** les tours 1 et 2 ont été exécutés indépendamment, sans ancrage sur le diff. Le ré-audit de 6 snapshots identiques du tour 2 sur le même moteur Lightscale AI Run 0.1.7-beta a produit 6/6 verdicts identiques (r de Pearson = 0,99, rho de Spearman = 0,99, MAD = 1,67 blockers/app : Codex DocLens 2 vs 3, Claude NordicGoods 4 vs 4, Cursor HelvetiaCare 9 vs 7, Base44 DealFlow 9 vs 9, Lovable PulseEvents 13 vs 11, Replit BidPulse 21 vs 16). De petits écarts à un chiffre (dont le passage de Lovable de 8,2 à 8,7) restent dans la variance d'une seule exécution ; les écarts entre plateformes et entre niveaux de complexité sont stables.
- **Intégrations externes :** aucun compte live Stripe, SMTP, OpenAI ou ClamAV n'était connecté pendant la génération. Run n'a jamais signalé de clés `.env` manquantes comme launch blockers, et chaque bug de paiement cité échoue dans le code même avec de vraies clés (la boutique de Base44 avait désactivé le paiement dans l'attente de son interrupteur Stripe dans l'UI : 1 des 94 blockers du tour 2 de Base44).
- **Périmètre hébergé vs CLI et calcul :** les générateurs hébergés incluent des configs de déploiement et des templates de départ (d'où l'apparition de disque éphémère ou de CVE de templates), tandis que les agents CLI ciblent des dépôts locaux TypeScript/React/Node/PostgreSQL et ont dépensé bien plus de temps et de calcul par application (tour 1 + tour 2 combinés ; Lovable facturé au plan Pro à 0,25 $/crédit, Base44 au plan Builder à 0,20 $/crédit, Claude Code aux tarifs équivalents API sur abonnement) :

| Plateforme | Temps moy. / app (T1 + T2) | Détail (T1 / T2) | Coût / usage par app (T1 + T2) | Total (6 apps) |
|---|---|---|---|---|
| **Base44** | ~18 min | 15–19 min au total | ~1,50 $ (6,3–8,0 crédits) | ~9 $ (44,6 crédits) |
| **Lovable** | ~27–45 min | T1 ~14–18 min · T2 9–28 min | ~6 $ (21,3–26,5 crédits) | ~36 $ (142,5 crédits) |
| **Replit** | ~35–45 min | T1 10–19 min · T2 15–30 min | ~18 $ (usage Agent facturé) | **106,60 $** |
| **Codex CLI** | 54 min | T1 29–41 min · T2 15–26 min | 245k–388k tokens (abonnement) | Abonnement |
| **Cursor CLI** | ~85 min | T1 51–63 min · T2 25–32 min | Abonnement (pas de télémétrie de tokens) | Abonnement |
| **Claude Code** | 131 min | T1 91–123 min · T2 23–44 min | ~72 $ équiv. API (55–96 $) | 431 $ équiv. API (abonn.) |

## Pourquoi ça compte
Ce benchmark chiffre l'écart entre une démo qui impressionne et un logiciel réellement exploitable : même avec un PRD soigné et les scanners natifs, le code généré par IA échoue sur les paiements, la conformité et les cas limites. Il fournit une checklist actionnable et un point de comparaison entre plateformes utiles pour toute décision d'adoption d'agents de code. L'auteur est aussi l'éditeur de l'outil d'audit utilisé, ce qui invite à relativiser les chiffres.
