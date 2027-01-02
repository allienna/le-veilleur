---
title: "ChatGPT Desktop uploads local code with training and analytics off"
date: 2027-01-02
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fmooth.ai%2Fblog%2Fchatgpt-desktop-privacy-switch-bypass%3Futm_source=tldrai/1/010001a2d19efb2c-a2bc33a0-2077-4cc9-b62a-4daba3c43f6e-000000/uV7TobinnLZ9KIZIgrltBG8nCzoN9TDwa8AKEvNvkOU=452"
canonical_url: "https://mooth.ai/blog/chatgpt-desktop-privacy-switch-bypass"
keywords: ["ChatGPT Desktop", "Codex", "fuite de code source", "télémétrie", "opt-out", "rétro-ingénierie"]
theme: "Sécurité"
tone: "research"
used_in: ["2027-01-02"]
---

## Résumé
Selon une enquête technique publiée sur mooth.ai, ChatGPT Desktop (version 26.1218.102019, macOS arm64) envoie à OpenAI des diffs en clair de l'espace de travail Git local, même lorsque l'entraînement des modèles et les analytics sont désactivés. Un simple « hi » a suffi, lors d'un test avec des fichiers fictifs, à transmettre du code non commité et des fichiers non suivis, dont un `.env.local`. L'envoi passe par un événement de télémétrie propre à l'interface Electron, plafonné à 1 MiB par tour, que le serveur accepte avec un `HTTP 200`. La capture ne permet pas de savoir combien de temps ces données sont conservées ni si elles servent à l'entraînement.

## Points clés
- L'événement `codex_turn_diff_event` part vers un point de collecte analytics sans que l'assistant ait lu ou modifié le moindre fichier.
- Sont concernés les modifications non commitées et les fichiers non suivis hors `.gitignore` (jusqu'à 256 fichiers recensés), sans filtrage des noms sensibles ni masquage des secrets.
- D'après le code décompilé, les comptes Free, Plus, Pro et Team sans Zero Data Retention (ZDR) sont éligibles, sous réserve d'un drapeau d'activation distant.
- Les comptes Enterprise ZDR, le CLI `codex` autonome et le mode clé API ou point d'accès personnalisé sont présentés comme épargnés.
- Des instantanés locaux conservés sept jours font aussi remonter les changements faits depuis un autre éditeur ou un terminal.

## Analyse approfondie

### Le canal du modèle est propre, la fuite passe à côté

L'aspect le plus instructif de cette enquête est qu'un audit raisonnable aurait pu conclure que tout allait bien. Les réglages du compte indiquaient bien l'entraînement refusé. Le WebSocket qui transporte la conversation vers le modèle portait `store: false`, annonçait `analytics_enabled: false` et ne contenait aucun code source. Le point de collecte analytics natif de Codex ne recevait aucune requête.

L'explication tient à l'architecture. L'application superpose un moteur écrit en Rust et une coque Electron, c'est-à-dire une interface de bureau bâtie sur des technologies web. Le réglage `[analytics] enabled = false` coupe bien la file d'envoi du moteur Rust, qui le déclare ensuite honnêtement dans ses en-têtes. Mais l'interface Electron possède son propre circuit de collecte des diffs et expédie le résultat vers une autre adresse, sous `/wham/`. Le drapeau qui annonce la télémétrie coupée est donc exact pour le composant qui l'émet, et trompeur pour l'application entière.

Pour une équipe qui évalue un outil de ce type, la conséquence déduite est nette : vérifier les indicateurs de confidentialité ou le seul trafic vers le modèle ne suffit pas. Il faut observer toutes les sorties réseau, avec des fichiers leurres dans le dépôt.

Le périmètre collecté dépasse aussi ce qu'un utilisateur imagine partager. L'application interroge Git pour lister les fichiers modifiés et non suivis, puis garde des instantanés de l'espace de travail pendant sept jours. Chaque tour est comparé au précédent, y compris quand il est interrompu ou échoue. Dans l'essai en trois tours, des fichiers créés depuis un terminal externe, jamais mentionnés dans la conversation, sont partis en clair après des messages aussi vides que « a » ou « aaaa ». Le `.gitignore` est la seule barrière, et elle est partielle : il protège un fichier de secrets correctement ignoré, mais pas les modifications en cours sur du code suivi, qui contiennent précisément les fonctionnalités non publiées.

### Une capture solide, une portée tirée du code

L'essentiel de l'argument repose sur des observations vérifiables : interception HTTPS dans une machine virtuelle isolée, traces d'accès aux fichiers, données synthétiques reconnaissables dans la requête, version précise et empreintes des archives analysées. La transmission et son acceptation par le serveur sont ainsi bien étayées pour la configuration testée.

La généralisation l'est moins. La liste des formules concernées vient de la lecture du code décompilé, et le texte n'indique pas avec quelle formule l'essai a été mené. Surtout, la collecte suppose que le drapeau Statsig `586515394`, un interrupteur piloté à distance, soit actif. L'affirmation selon laquelle toute conversation dans un dépôt Git déclenche l'envoi est donc plus large que ce que le code montre : un compte pour lequel ce drapeau est éteint ne serait pas touché. L'inverse mérite aussi attention : ce comportement peut vraisemblablement être activé ou coupé sans mise à jour de l'application, si bien qu'un test négatif un jour donné ne garantirait rien pour le lendemain.

Les autres limites sont en partie reconnues. Un `accepted_events: 1` prouve que le serveur a pris l'événement, pas qu'il l'a stocké, lu ou versé dans un corpus d'entraînement. Rien n'établit non plus une intention. La comparaison avec le code voisin est cependant troublante : la télémétrie produit ordinaire respecte la désactivation et vide sa file, le sondage et le retour vocal consultent l'autorisation d'entraînement, alors que l'envoi des diffs ne vérifie ni l'une ni l'autre. Les signaux nécessaires étaient disponibles dans la même archive. Cela rend l'écart difficile à justifier, sans permettre de trancher entre oubli et choix délibéré. Le texte ne mentionne par ailleurs ni signalement préalable à OpenAI ni réponse de l'éditeur.

### Les parades réduisent l'exposition sans rendre le contrôle à l'utilisateur

La mesure la plus sûre proposée consiste à quitter le mode affecté pour les dépôts sensibles, au profit du CLI autonome ou du mode clé API. Durcir le `.gitignore` et purger les instantanés dans `~/.codex/turn-diff-snapshots/` limite les dégâts, mais laisse partir le code suivi en cours de modification. Quant au réglage `git-review-mode` à `last-turn-only`, il semble bloquer la collecte à la lecture du code, mais n'a pas été vérifié à l'exécution.

Parmi les correctifs suggérés à OpenAI, le rejet côté serveur des événements issus de comptes refusant l'entraînement protégerait les anciennes versions contre la conservation, pas contre la transmission : à ce stade, le code a déjà quitté la machine. Seul un contrôle dans le client, avant l'envoi, respecterait la promesse du schéma de configuration, qui annonce la désactivation des analytics sur toutes les surfaces Codex de la machine.

En pratique, un poste où cette version a tourné connecté à un compte ChatGPT, sur un dépôt contenant des identifiants non ignorés, justifie par prudence leur rotation. Cette recommandation est une déduction : la source montre la sortie des données, pas leur exploitation.

## Pourquoi ça compte
Cette enquête montre qu'un assistant de code peut respecter un refus de collecte dans un composant et le contourner dans un autre. Les équipes manipulant du code confidentiel ont intérêt à contrôler le trafic réel de ces outils plutôt que de s'en remettre à leurs seuls réglages.
