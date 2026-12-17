---
title: "Understanding the limits of Python function inspection"
date: 2026-12-17
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fdhruvahuja.me%2Fposts%2Fpython-function-inspection%2F%3Futm_source=tldrdev/1/010001a27ec8c14b-56b9ed4c-e4f5-4e89-aa36-107a27b00cc1-000000/XwSlRBvmntwiy_fBb3Zg_r31AHBXbAEro77dGFxISS8=452"
authors: ["Dhruv Ahuja"]
keywords: ["Python", "analyse statique", "AST", "sandbox", "agents IA", "sécurité du code"]
theme: "Software"
tone: "research"
used_in: ["2026-12-17"]
---

## Résumé
L'auteur construit un petit « policy checker » qui inspecte le code source d'une fonction Python, par exemple un appel d'outil d'agent, pour vérifier qu'elle n'appelle pas de fonctions interdites comme `os.listdir`, directement ou via d'autres fonctions. Il s'appuie sur `inspect.getsource`, l'AST et la résolution de noms via `__globals__`, puis rend le contrôle récursif. Il montre ensuite les limites de l'approche : alias, imports locaux, fonctions natives sans source, rebinding de globales, propriétés qui exécutent du code et `exec`. Un résultat `APPROVED` ne prouve donc pas que la fonction est sûre. Pour de vrais cas d'usage, mieux vaut une isolation au niveau VM, des contrôles à l'exécution ou un REPL restreint.

## Points clés
- Le checker extrait les noeuds `Call` de l'AST d'une fonction, compare les chemins complets (`os.listdir`) à un ensemble restreint, puis suit récursivement les fonctions appelées après les avoir résolues via `__globals__` et les builtins.
- Quatre résultats sont possibles : `APPROVED`, `BLOCKED`, `UNRESOLVED` (cible introuvable ou source illisible) et `SKIPPED` (non appelable ou classe).
- La résolution échoue sur les imports locaux avec alias, les arguments callables, `self.method()` et les fonctions natives (C) sans source Python. Un simple alias (`scan = os.listdir`) suffit à contourner la comparaison de chaînes.
- L'analyse statique ne voit pas ce qui s'exécute réellement : rebinding d'une globale avant l'appel, code exécuté par un accès d'attribut (property), opérateurs, itération, ou `exec(code)` avec une chaîne fournie à l'exécution.
- `APPROVED` signifie seulement que les vérifications implémentées sont allées au bout. Les pistes plus robustes sont le wrapping des appels à l'exécution ou un REPL Python restreint.

## Analyse approfondie
*Jusqu'où peut-on aller avec un simple vérificateur de politique qui parcourt le code source d'une fonction Python pour déterminer si elle peut être exécutée sans danger ?*

J'ai récemment lu des articles sur les sandboxes d'agents et la façon dont elles empêchent l'exécution de code indésirable. Elles reposent surtout sur une isolation logique au niveau de la VM, et les développeurs peuvent aussi construire des environnements REPL Python restreints, qui n'exposent qu'un petit sous-ensemble de fonctions et de modules Python.

Je me suis demandé si je pouvais construire quelque chose de plus simple encore : un vérificateur de politique (« policy checker ») qui analyse une fonction Python, par exemple un appel d'outil d'agent, et la compare à une liste d'appels interdits pour déterminer si elle peut être exécutée en toute sécurité.

Imaginons une politique qui interdit `os.listdir`. Mon vérificateur pourrait-il déterminer si la fonction « cible » effectue cet appel interdit, directement ou via un autre appel de fonction ?

Ayant déjà touché un peu à la métaprogrammation Python, je savais que cette approche aurait ses limites, car on ne peut pas réellement empêcher la modification dynamique du code ni l'exécution de code à l'exécution dans ce langage. Ce que j'ignorais, c'était à quelle vitesse j'allais les atteindre. Et c'est là que résidait le plaisir (et peut-être la douleur).

Voici l'investigation derrière ce vérificateur : l'inspection du code source, les arbres de syntaxe abstraite, les règles de résolution de noms de Python, et les cas limites que j'ai laissés non résolus.

### Comprendre l'arbre syntaxique

Un arbre de syntaxe abstraite (AST) représente la structure du code source : affectations, noms, appels, opérateurs et toutes les autres constructions du langage.

La partie intéressante de cet arbre ressemble à ceci :

```
Call
├── func: Attribute
│   ├── value: Name("os")
│   └── attr: "listdir"
└── args: [Constant(".")]
```

Le noeud `Call` nous indique que cette expression appelle quelque chose. Son champ `func` contient l'expression utilisée pour trouver l'objet appelable. Ici, c'est le nom `os` suivi de l'attribut `listdir`. La représentation en noeuds sépare l'expression de l'argument `"."`.

Cela nous donne assez d'informations pour comprendre comment l'appel a été écrit. En revanche, nous n'avons pas suivi l'expression `os.listdir` jusqu'à son origine, ni regardé à l'intérieur de son code source. L'AST nous a fourni une représentation du source ; reste à déterminer ce que ces références signifient.

Parcourir l'AST suffit pour les cas triviaux, mais suivre les références de fonctions devient central pour le vérificateur dès qu'on considère les fonctions auxiliaires (helpers), les imports et les alias de fonctions.

### Extraire le code source d'une fonction et ses appels

`getsource`, du module `inspect`, récupère le source d'une référence de fonction vivante en conservant son indentation. Il faut d'abord dédenter ce code avant de le passer à `ast.parse`.

Une fois l'arbre obtenu, on peut parcourir ses noeuds et collecter ceux qui représentent des appels explicites. L'étape d'extraction fonctionne à peu près ainsi, la gestion des imports étant omise de ce petit exemple.

`node.func` est la partie qui représente l'expression appelée, et c'est celle qui nous intéresse. La passer à `ast.unparse` nous donne une chaîne contenant le code Python de cette expression, comme `"os.listdir"`. Cela gère aussi les chaînes d'attributs plus longues telles que `os.path.join`, dont la structure contient plusieurs noeuds `Attribute` imbriqués.

Considérons maintenant notre exemple initial : une fonction `tool` qui retourne `os.listdir(".")`. Le mapping extrait contient une entrée `"os.listdir"`. Cette chaîne figurant dans notre ensemble restreint, le vérificateur peut légitimement renvoyer un résultat `BLOCKED`.

Par ailleurs, si la fonction fait un `from os import listdir` dans son corps, elle peut ensuite appeler `listdir()` sans mentionner le nom du module. Capturer les noeuds `Import` et `ImportFrom` de l'AST de la fonction nous permet de repérer cet import local, même si notre ensemble restreint contient le chemin complet (`os.listdir`). Conserver les chemins complets aide aussi à distinguer une fonction locale, disons un `exit` qui arrête un listener, d'un `sys.exit` au niveau du programme.

Avec cela, notre vérificateur peut faire correspondre une expression d'appel directe à un nom restreint. C'est notre référence de base.

### Suivre les appels vers d'autres fonctions

Déplaçons maintenant l'appel à `os.listdir` hors de `tool` vers une fonction séparée, `helper` (`tool` ne fait alors plus que retourner `helper()`).

Si l'on exécute `extract_calls(tool)` maintenant, la seule clé du mapping est `"helper"`. Comme `"helper"` n'est pas dans notre ensemble restreint, notre vérificateur marquerait `tool` comme `APPROVED` si l'on s'arrêtait là.

Un visiteur AST récursif comme `ast.NodeVisitor` (via sa méthode `generic_visit`) peut sembler tentant, puisqu'il parcourt déjà l'arbre récursivement. Mais comme il ne visite que les noeuds enfants d'un seul arbre, il n'irait jamais au-delà de la définition du noeud pour aller chercher le source d'un noeud `Call`.

Pour inspecter `helper`, il faut passer de la chaîne `"helper"` dans l'AST de `tool` à l'objet fonction vivant `helper`. Une fois cette référence en main, on peut obtenir son source, préparer l'arbre et relancer exactement les mêmes vérifications.

### Comprendre à quoi un appel se réfère réellement

Pour passer d'un noeud d'appel à sa cible, il faut chercher à quoi ce nom renvoie dans la portée de la fonction elle-même. Python donne accès à l'espace de noms global de la fonction via son dictionnaire `__globals__` (par exemple, `tool.__globals__` est le dictionnaire global du module de `tool`).

Pour notre vérificateur, c'est la partie « résolution » du travail. Il cherche une fonction appelée comme `"helper"` dans les globales de la fonction cible, puis dans ses builtins. Mais il vérifie d'abord si ce nom correspond à une liaison locale ou à une fermeture (closure), et dans ce cas il saute la résolution, car ces cas doivent être traités séparément : chercher dans les globales pourrait renvoyer le mauvais objet.

Pour les appels au format `module.fonction`, il procède de la gauche vers la droite. Pour résoudre `os.path.join`, il trouve d'abord `os`, puis `path`, puis `join` :

```
Attribute: os.path.join
├── value: Attribute: os.path
│   ├── value: Name("os")    -> globals["os"]             (module)
│   └── attr: "path"         -> os.__dict__["path"]       (module)
└── attr: "join"             -> os.path.__dict__["join"]  (callable)
```

**Note**

Pour limiter la portée de cette expérience, j'ai laissé non résolus les attributs d'objets arbitraires, car y accéder peut déclencher des comportements propres, ce qui, dans une vraie application Python, peut ouvrir une boîte de Pandore.

#### Résoudre les noms et les attributs de modules

Une fois le code standard et les messages d'erreur retirés, le coeur du résolveur fonctionne à peu près ainsi :

- Pour un appel de fonction normal : si le nom est une variable locale ou une variable de fermeture, on renvoie une erreur (non résolu). Sinon, on le cherche dans les globales, puis dans les builtins ; s'il est trouvé, on renvoie l'objet ; sinon, une erreur.
- Pour un appel de style `module.fonction` : on résout d'abord la base (le module), puis on cherche l'attribut dans le `__dict__` du module, en renvoyant une erreur si la base n'est pas un module ou si l'attribut est introuvable.
- Dans tous les autres cas, on renvoie une erreur de résolution.

#### Rendre `sandbox` récursif

Une fois qu'on peut retransformer un noeud d'appel en référence vivante, on peut brancher cette fonctionnalité dans la vérification principale pour rendre le vérificateur récursif. Après que les vérifications directes de noms et d'imports ont réussi sur une fonction, on boucle sur chaque appel restant, on résout sa cible et on repasse cette référence à notre fonction principale, `sandbox`.

Le déroulé de `sandbox` est le suivant :

- On obtient le nom de la cible. Les classes n'ont souvent pas de méthode `__name__` ; le repli sur le type fournit le nom réel de la classe.
- Si l'entrée n'est pas appelable ou est une classe, on renvoie `SKIPPED`.
- On déballe les instances de classes appelables vers leur méthode `__call__`.
- On tente de lire et parser le source. Beaucoup de bibliothèques standard ou d'extensions natives en C n'ont pas de source disponible en Python : on renvoie alors `UNRESOLVED`.
- On extrait de l'arbre les mappings de noeuds d'appel et les entrées de fonctions importées.
- On bloque l'exécution si l'on trouve des correspondances exactes de noms dans les fonctions restreintes.
- (Les vérifications d'imports locaux sont tronquées par souci de brièveté.)
- Pour chaque appel restant, on résout la cible ; si elle est introuvable, on renvoie `UNRESOLVED`. On vérifie ensuite récursivement le code de cette fonction appelée à la recherche d'appels non résolus ou bloqués.
- Si rien n'a déclenché de sortie, on renvoie `APPROVED`.

Prenons notre exemple avec `helper`. Au premier passage, l'intersection donne un ensemble vide, donc `sandbox(tool)` résout `helper` et appelle `sandbox(helper)`.

On exécute exactement la même vérification, mais cette fois `"os.listdir"` est une clé de `called_funcs_map`. `sandbox(helper)` renvoie `BLOCKED`, et `sandbox(tool)` remonte ce résultat.

Cette boucle introduit aussi deux nouveaux résultats de politique en plus de `APPROVED` et `BLOCKED` :

- **`UNRESOLVED`** signifie que le vérificateur n'a pas pu terminer l'inspection d'un appel, soit parce que le résolveur n'a pas trouvé de référence cible, soit parce que `parse_function_source` n'a pas pu lire le source Python de la cible.
- **`SKIPPED`** est renvoyé à l'entrée de `sandbox` lorsque l'entrée n'est pas appelable ou est une classe, puisque nous n'inspectons que les fonctions et les méthodes.

On peut remarquer que la boucle ne sort prématurément que sur `BLOCKED` et `UNRESOLVED`, laissant tout échec plus profond remonter directement. `SKIPPED` est ignoré, ce qui signifie qu'une fonction parente peut quand même être `APPROVED` alors qu'un constructeur de classe à l'intérieur n'a pas été inspecté.

### Là où la résolution basée sur le source s'effondre

Parce que notre vérificateur ne résout que les globales de module, les builtins et les attributs de modules (et qu'il a besoin du source Python de tout ce dans quoi il descend), il aboutit à `UNRESOLVED` pour deux raisons très différentes : des noms qu'il ne peut pas résoudre, et des cibles qu'il résout *effectivement* mais dont il ne peut pas lire le source.

#### Quand on ne peut pas résoudre un nom

Prenons deux fonctions : `from_local_import`, qui fait `from os import listdir as scan` puis retourne `scan(...)`, et `from_argument`, qui reçoit un paramètre `operation` et retourne `operation(...)`.

Les deux déclenchent notre garde `co_varnames` et renvoient `UNRESOLVED`, mais pour des raisons différentes.

- Dans `from_local_import`, la liaison `from os import listdir as scan` est bien présente dans l'AST. Prendre en charge les alias d'imports locaux est simplement du travail de POC inachevé de ma part.
- Dans `from_argument`, l'AST ne nous donne que le nom du paramètre `operation` ; l'objet appelable réel vient de l'appelant à l'exécution.

On se heurte à un mur semblable avec les appels d'instance comme `self.helper()`. Passer directement une méthode liée (bound method) à `sandbox` fonctionne bien, car on peut inspecter la fonction sous-jacente. En revanche, à l'intérieur du corps d'une fonction, on ne sait pas ce que contiennent `self` ou un autre objet sans résoudre ses attributs d'instance.

#### Quand on a l'objet appelable mais pas son source

Même lorsque le résolveur trouve l'objet exact, l'inspection récursive se heurte à un autre mur. Un simple alias suffit à berner notre vérificateur : on définit `scan = os.listdir` au niveau du module, puis `tool` retourne `scan(".")`.

Notre vérification par chaînes cherche `"os.listdir"` et ne trouve rien, puisque le libellé de l'appel est désormais `"scan"`. `resolve_called_function` résout bien `scan` directement vers `os.listdir` dans `tool.__globals__`, mais ce POC ne compare pas les objets résolus à `RESTRICTED_FUNCS` : il se contente de renvoyer `os.listdir` à `sandbox`. Comme `os.listdir` est une fonction native C sans source Python, `inspect.getsource` lève un `TypeError`, et l'on obtient `UNRESOLVED` au lieu de `BLOCKED`.

On pourrait corriger cet alias précis en comparant les objets résolus à un ensemble restreint avant d'essayer de lire leur source, ce qui bloquerait `os.listdir` sans avoir besoin de ses entrailles. Mais la récursion basée sur le source bute toujours sur tout objet appelable natif ou compilé : contrairement à `helper()`, il n'y a pas de corps Python à inspecter.

### Ce que voit le vérificateur et ce qui s'exécute réellement

#### Rebinder une globale à l'intérieur de `tool`

Même lorsqu'on résout proprement un nom et qu'on dispose du source Python complet, `__globals__` ne nous dit que ce vers quoi ce nom pointe *au moment de l'inspection*. Rien n'empêche la fonction de modifier cette liaison avant de faire l'appel.

Dans l'exemple, une globale `selected` pointe d'abord vers `allowed`, et `tool` déclare `global selected`, l'affecte à `blocked`, puis l'appelle. Avant l'exécution de `tool`, `tool.__globals__["selected"]` pointe vers `allowed`, donc `sandbox(tool)` inspecte `allowed` et renvoie `APPROVED`. À l'exécution, `tool` rebinde `selected` vers `blocked` juste avant de l'appeler.

Si l'on relance maintenant `sandbox(tool)`, comme on a déclaré `selected` en `global`, il pointe toujours vers `blocked` même après le retour de `tool`. Cette fois, notre vérificateur inspecte `blocked`, trouve l'appel à `os.listdir` et renvoie `BLOCKED`, alors que nous n'avons pas modifié une seule ligne de `tool`.

Un analyseur statique plus malin pourrait suivre une simple réaffectation comme celle-ci, ce que notre POC trivial ne fait pas. Pour moi, le problème plus large est que l'état partagé, comme les globales, n'est pas figé, et que détenir une référence à l'objet fonction ne garantit pas que les noms qu'il contient pointeront vers les mêmes objets à l'exécution.

#### Quand la lecture d'un attribut exécute du code

Plus encore, Python peut exécuter du code via des opérations qui ne sont pas des appels explicites, et notre vérificateur, qui ne cherche que des noeuds `ast.Call`, les manque complètement.

Par exemple, une classe dont la propriété `files` (property) appelle `os.listdir(".")`, et un `tool` qui retourne `report.files`. Pour `ast.walk`, `report.files` est une recherche d'attribut, pas un noeud `Call`. L'extracteur ne trouve aucun appel dans `tool`, donc le vérificateur renvoie `APPROVED` en manquant totalement l'appel `os.listdir(".")` caché dans le getter de la propriété.

Le modèle de données de Python crée le même angle mort pour les opérateurs, l'itération et l'accès personnalisé aux attributs. C'est aussi pourquoi notre résolveur ne regardait plus haut que dans les entrées `__dict__` des modules au lieu d'appeler `getattr` sur des objets arbitraires : toucher un attribut pendant l'inspection peut finir par exécuter du code utilisateur.

#### Passer du code à `exec`

Considérons maintenant `exec("os.listdir('.')")`. Notre extracteur repère l'appel à `exec`, mais `"os.listdir('.')"` n'est qu'une chaîne dans cet AST. On pourrait passer cette chaîne à `ast.parse` et relever aussi l'appel à `os.listdir`.

Mais supposons que `tool` accepte un argument `code` et appelle `exec(code)`. On retombe sur le problème rencontré plus tôt avec `from_argument` : en regardant `tool` seul, on ne sait pas ce que l'appelant va passer.

Dans les deux cas, notre vérificateur tente de récupérer le source de `exec` et renvoie `UNRESOLVED`, puisque c'est un builtin. On pourrait ajouter `"exec"` à `RESTRICTED_FUNCS` si l'on voulait bloquer `exec` purement et simplement.

### Alors, que signifie réellement une approbation ? (et pourquoi je me suis arrêté là)

Dans ce POC, un résultat `APPROVED` ne signifie pas qu'une fonction est sûre à exécuter. Il indique seulement que les vérifications implémentées sont allées jusqu'au bout sans rencontrer d'appel `BLOCKED` ou `UNRESOLVED`. Les constructeurs de classes ignorés, les globales rebindées et les recherches d'attributs implicites comme `report.files` passent tous simplement à travers notre vérificateur.

En cherchant des solutions alternatives, j'ai appris que je pouvais :

- essayer de déplacer ces vérifications à l'exécution, en enveloppant les sites d'appel pour inspecter les objets appelables vers lesquels une expression s'évalue réellement, ou bien,
- développer mon propre REPL qui ne fournit qu'un sous-ensemble des fonctionnalités de Python. C'est particulièrement utile pour faire exécuter à des agents IA des appels d'outils ou des scripts arbitraires.

L'une comme l'autre aurait demandé un investissement de temps considérable, et j'avais appris ce que je voulais de cet exercice. J'ai donc décidé de m'arrêter ici plutôt que de plonger dans le terrier de lapin vers lequel ces approches mènent assurément.

Certaines des pièces manquantes ne sont que du travail de POC inachevé : alias d'imports locaux, fermetures (closures), et comparaison des objets résolus à un ensemble restreint plutôt que de noms sous forme de chaînes. D'autres sont des limites inhérentes à l'inspection d'une seule fonction avant son exécution, où l'information nécessaire pour savoir ce qui va s'exécuter n'existe tout simplement pas encore.

Si vous souhaitez aller plus loin dans la lecture et la transformation d'AST Python, consultez le tutoriel pratique d'Alex Hall sur les AST, qui m'a été immensément utile pour mettre un pied dans la porte et lever quelques doutes fondamentaux.

## Pourquoi ça compte
Alors que les agents IA exécutent de plus en plus d'appels d'outils et de code généré, cette étude montre concrètement pourquoi une validation statique du source Python ne peut pas garantir la sécurité d'exécution. Elle plaide pour des défenses en profondeur : isolation VM, contrôles à l'exécution ou REPL restreints.
