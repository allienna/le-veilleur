---
title: "Announcing TypeScript 7.1 - TypeScript"
date: 2026-12-19
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fdevblogs.microsoft.com%2Ftypescript%2Fannouncing-typescript-7-1%2F%3Futm_source=tldrdev/1/010001a28915b5c2-f2dae1cd-c54f-4309-9161-50cfb33b3b69-000000/yiTtkEdc7gBSRDt0G_BR1w1wk8RGojzyY0-3RQ3MJ7o=452"
authors: ["Daniel Rosenwasser"]
keywords: ["TypeScript 7.1", "content mappers", "API du compilateur", "WebAssembly", "performance", "import attributes"]
theme: "Software"
tone: "news"
used_in: ["2026-12-19"]
---

## Résumé
Microsoft annonce la sortie stable de TypeScript 7.1, le compilateur porté en Go. Cette version ajoute les import attributes dans les modules ambiants, les source phase imports, la cible `es2026` et une nouvelle API organisée en plusieurs points d'entrée. Elle introduit aussi les « content mappers », qui apportent un support natif des formats de composants comme Vue ou Astro. Les gains de vitesse (jusqu'à 2,2x) et de mémoire (jusqu'à 49 %) sont mesurés sur plusieurs grands codebases. Elle comporte enfin un changement de comportement plus strict sur les types conditionnels distributifs.

## Points clés
- Les ambient modules acceptent désormais les import attributes (`declare module "*" with { type: "css" }`). On obtient ainsi une erreur si l'attribut est oublié, et le bon type selon l'attribut.
- Une nouvelle API modulaire (`typescript/sync`, `async`, `fs`, `ast`, etc.) repose sur des snapshots et des systèmes de fichiers virtuels en couches. Elle inclut une entrée WebAssembly expérimentale (`wasip1`).
- Les content mappers sont un nouveau point d'extension configuré dans `tsconfig.json`. Ils permettent de vérifier les types dans les fichiers Vue, Astro, CSS modules, etc., y compris en ligne de commande. Ils exigent `--runExternalCode`, car ce sont des exécutables arbitraires.
- Par rapport à TypeScript 7.0, `--noEmit` est de 1,2x à 2,2x plus rapide, et la mémoire baisse de 27 % à 49 % selon le codebase (bluesky, mui-docs, sentry, vscode…).
- TypeScript 7.1 ajoute `--target es2026` stable, `import source` et `--disableDynamicImportExtensionRewriting`. Les vérifications sur les paramètres de type distributifs sont plus strictes, ce qui peut casser du code existant.

## Analyse approfondie
Aujourd'hui, nous avons le plaisir d'annoncer la sortie de TypeScript 7.1 !

Si vous ne connaissez pas TypeScript, c'est un langage qui s'appuie sur JavaScript en y ajoutant une syntaxe de types. Le compilateur et vérificateur de types (`tsc`) permet de détecter les bugs tôt, en repérant des problèmes courants comme les vérifications de null manquantes, les propriétés mal orthographiées et d'autres incompatibilités de types potentielles. Le compilateur retire cette syntaxe de types et vous laisse du JavaScript pur, qui s'exécute partout où JavaScript le peut. Au-delà de la vérification du code, le support d'outillage de TypeScript facilite la navigation, la relecture et l'édition efficaces de codebases de toute taille.

Pour commencer à utiliser TypeScript, vous pouvez l'installer via npm avec la commande suivante :

```
npm install -D typescript
```

Voyons ce que TypeScript 7.1 apporte de nouveau !

## Quoi de neuf depuis la Beta et la RC ?

Depuis la Beta de TypeScript 7.1, nous avons livré plusieurs ajouts, améliorations et optimisations de performance. Au-delà d'une vitesse et d'une consommation mémoire encore meilleures, TypeScript 7.1 améliore les fonctionnalités de l'API. Il offre aussi des fonctionnalités et des valeurs par défaut plus puissantes pour les packages de content mappers, et introduit une nouvelle option `--disableDynamicImportExtensionRewriting`. De plus, un package WebAssembly expérimental a été publié, ce qui facilite l'exécution de TypeScript 7.1 dans le navigateur et dans les runtimes WASI.

Depuis la RC, nous avons étoffé notre documentation sur la nouvelle API de TypeScript 7.1 et sur les content mappers. Vous trouverez ci-dessous des exemples de content mappers plus complets, une vidéo de démonstration dans VS Code et des liens vers la documentation.

## Support des import attributes dans les modules ambiants

Les import attributes sont des métadonnées attachées aux instructions d'import. Ils servent généralement à indiquer aux runtimes et aux bundlers comment interpréter le contenu d'un import, ainsi que la forme du module obtenu. Par exemple :

```
import myData from "./data/someData.json" with { type: "json" };
```

Tout ce qui se trouve dans l'objet suivant le mot-clé `with` est un import attribute. Des environnements comme les navigateurs ne peuvent pas simplement décider du traitement d'un import d'après l'extension du fichier, comme `.json`. Préciser `type: "json"` indique au runtime que `someData.json` doit être interprété comme un fichier JSON, parsé, puis fourni via un import par défaut (ici, `myData`).

L'attribut `type` est devenu le moyen de facto pour les runtimes de personnaliser ce comportement. ECMAScript (JavaScript) a une proposition permettant de spécifier `type: "text"`, qui renvoie le contenu de l'import sous forme de chaîne.

```
import readme from "../README.md" with { type: "text" };
console.log(readme);
```

Il existe aussi une proposition pour `type: "bytes"`, qui renvoie un `Uint8Array` d'octets bruts.

```
import { pngToPixels, boxBlur } from "./photoUtils.js";
import photo from "./myPhoto.png" with { type: "bytes" };
const blurryPhoto = boxBlur(pngToPixels(photo));
```

Depuis quelques années, les navigateurs permettent aussi d'importer des fichiers CSS comme des `CSSStyleSheet` avec `type: "css"`.

```
import someTheme from "./themes/someCoolTheme.css" with { type: "css" };
document.adoptedStyleSheets.push(someTheme);
```

Pour permettre l'import de ces fichiers, on peut utiliser en TypeScript des *déclarations de modules ambiants* avec un motif joker (par ex. `*.css`).

```
// You can write this in a global `.d.ts` file with no import statements.
declare module "*.css" {
    const content: CSSStyleSheet;
    export default content;
}
declare module "*.txt" {
    const content: string;
    export default content;
}
declare module "*.md" {
    const content: string;
    export default content;
}
declare module "*.bin" {
    const content: Uint8Array;
    export default content;
}
```

Cela convient, mais ne fonctionne pas dans tous les environnements, car les import attributes ne sont pas du tout pris en compte.

On peut se demander pourquoi c'est un problème : au premier abord, le seul souci semble être qu'on peut oublier un import attribute par inadvertance.

```
// ❌ oops, forgot an import attribute
import readme from "../README.md";
// ✅ what we were supposed to write
import readme from "../README.md" with { type: "text" };
```

Mais cela reste un problème qui mérite d'être corrigé. Un autre souci est la répétition. Avec les import attributes, ce qui compte pour le runtime, ce sont les attributs, pas l'extension du fichier. Nous ne devrions pas avoir à redéclarer un motif pour les fichiers `.txt` et `.md` si les deux utilisent `type: "text"`.

Surtout, les environnements d'exécution peuvent prendre en charge des import attributes totalement différents, et se comporter différemment selon leur présence ou non. Par exemple, les bundlers peuvent utiliser par défaut une fonctionnalité de build appelée CSS Modules lors de l'import de fichiers `.css`. Spécifier `type: "css"`, pris en charge par les navigateurs, dans l'instruction d'import remplace ce comportement et garantit que le fichier `.css` est importé comme un objet `CSSStyleSheet`.

C'est pourquoi TypeScript 7.1 introduit le support des import attributes dans les déclarations de modules ambiants. Vous pouvez désormais écrire ce qui suit dans vos projets TypeScript, obtenir une erreur si vous importez un fichier sans les import attributes requis, et obtenir le bon type en fonction des attributs.

```
declare module "*" with { type: "css" } {
    const content: CSSStyleSheet;
    export default content;
}
declare module "*" with { type: "text" } {
    const content: string;
    export default content;
}
declare module "*" with { type: "bytes" } {
    const content: Uint8Array;
    export default content;
}
```

Notez que les imports correspondant à ces déclarations ne sont pas validés par rapport aux fichiers sur disque. Comme c'est déjà le cas quand un import correspond à une déclaration de module ambiant, les échecs de résolution seront signalés à l'exécution ou lors du build du bundler.

Notez aussi que ces déclarations ne sont pas livrées dans les bibliothèques intégrées de TypeScript. Nous recommandons aux bibliothèques de **ne pas** les inclure dans leurs packages publiés. Les utilisateurs finaux devront les déclarer dans leurs propres projets si nécessaire. Cela leur laisse de la flexibilité sur la configuration du scope global (par ex. `lib.dom.d.ts` ou `@types/node`) et évite des conflits avec les déclarations intégrées à l'avenir.

Pour plus d'informations, consultez la pull request d'implémentation.

## Source Phase Imports

Les source phase imports sont une nouvelle fonctionnalité proposée pour ECMAScript. Elle introduit un nouveau modificateur/mot-clé `source` placé après le mot-clé `import`. Seuls les imports par défaut peuvent être écrits avec `import source`.

```
import source SomeModule from "some-module";
```

L'idée est que, avec `import source`, on obtient un objet représentant le module après son parsing et son analyse par le runtime, mais *avant* le chargement de ses imports (donc avant leur validation ou leur liaison avec d'autres modules, et avant que le moindre code du module puisse s'exécuter). Cet objet est en soi « inerte » : c'est une instance de ce qu'on appelle un `AbstractModuleSource`, destiné à être *ultérieurement* importé ou instancié.

Pour les imports WebAssembly (wasm), cet objet est une instance de `WebAssembly.Module`. Ces objets sont utiles car ils peuvent être passés directement à `WebAssembly.instantiate`.

```
import source SuperFastThing from "./super-fast-thing.wasm";
import { WASI } from "node:wasi";
const wasi = new WASI({ /*...*/ });
const fastThingInstance = await WebAssembly.instantiate(SuperFastThing, {
    wasi_snapshot_preview1: wasi.wasiImport
});
wasi.start(fastThingInstance);
```

Les source imports WebAssembly sont déjà pris en charge dans les versions récentes de Node.js.

Pour l'instant, on ne peut pas faire grand-chose avec un source import d'un fichier JavaScript. L'esprit de la proposition laisse penser qu'on pourrait à terme passer directement une source de module JavaScript à un appel `import()`.

```
import source SomeModule from "./someModule.js";
const moduleInstance = await import(SomeModule);
```

L'idée est aussi qu'avec le temps, d'autres fonctionnalités permettront de personnaliser le chargement et l'instanciation des modules, comme nous l'avons fait avec `WebAssembly.instantiate` ci-dessus. Mais nous n'en sommes pas là, et de nombreux environnements et outils ne prennent pas encore en charge les source imports JavaScript.

Les source imports ne se limitent pas aux instructions `import`. On peut aussi effectuer un source import *dynamique* via la fonction méta-propriété `import.source`.

```
const SuperFastThing = await import.source("./super-fast-thing.wasm");
const fastThingInstance = await WebAssembly.instantiate(SuperFastThing, {
    // ...
});
```

Les source imports conservent leur identité. On peut donc les utiliser dans des `Map` et des `Set`, ou les comparer de façon fiable.

```
// Note that `WebAssembly.instantiate` always returns a distinct object.
import source source1 from "./plugin.wasm";
import source source2 from "./plugin.wasm";
const source3 = await import.source("./plugin.wasm");
console.log(source1 === source2); // true
console.log(source2 === source3); // true
```

Avec `import source`, chaque module importé a le type `AbstractModuleSource`, un nouveau type global dans `lib.esnext.d.ts`. Il faut un réglage `--module` approprié (c'est-à-dire `esnext`, `nodenext` ou `preserve`) pour utiliser les source imports, ainsi que l'option `esnext` appropriée dans `--lib` ou `--target`.

Cette fonctionnalité a été implémentée grâce au travail d'Oleksandr Tarasiuk.

## `--target es2026`

TypeScript 7.1 prend désormais en charge `es2026` comme option `--target` et `--lib` stable. Seuls les ajouts à `lib` sont significatifs : des déclarations ont été ajoutées, ou déplacées depuis `esnext`, au fur et à mesure que des fonctionnalités proposées se sont stabilisées dans ECMAScript 2026.

Les stabilisations dans `--lib es2026` comprennent :

- `Math.sumPrecise()`
- `Iterator.concat()`
- `JSON.rawJSON()`
- Une surcharge de `JSON.parse()` pour parser avec le texte d'origine
- `Error.isError()`
- `Map.prototype.*` : `getOrInsert()`, `getOrInsertComputed()`
- `WeakMap.prototype.*` : `getOrInsert()`, `getOrInsertComputed()`
- `Uint8Array.prototype.*` : `toBase64()`, `setFromBase64()`, `toHex()`, `setFromHex()`
- `Uint8Array.fromHex()`
- `Uint8Array.fromBase64()`
- `Array.fromAsync()`

La création des nouvelles cibles, ainsi qu'une grande partie des fichiers de déclaration eux-mêmes, a été réalisée par Oleksandr Tarasiuk.

## Nouvelles méthodes de bibliothèque

`--lib esnext` inclut désormais quelques méthodes de bibliothèque proposées pour ECMAScript, dont :

(La liste n'apparaît pas dans le contenu source fourni.)

Le support de ces méthodes de `Promise` et d'`Iterator` a été apporté par Oleksandr Tarasiuk.

## L'API de TypeScript 7.1

TypeScript 7.1 livre une nouvelle API qui permet de construire des outils et utilitaires puissants à partir de nos analyses syntaxiques et sémantiques.

Plutôt qu'une API monolithique, TypeScript 7.1 est organisé en plusieurs points d'entrée, chacun ayant un rôle précis.

| Point d'entrée | Rôle |
|---|---|
| `typescript/sync` | Un client de compilateur synchrone, prenant en charge les options de compilation, le type-checker et les API de programme |
| `typescript/async` | L'équivalent du client sync, basé sur les `Promise` |
| `typescript/fs` | Systèmes de fichiers complets et en couches, limités à une requête |
| `typescript/ast` | Types de nœuds de l'arbre syntaxique (AST) et enums comme `SyntaxKind` et `ScriptTarget` |
| `typescript/ast/is` | Type guards de nœuds |
| `typescript/ast/factory` | Fonctions `create*` et `update*` immuables |
| `typescript/wasm` | *(Expérimental)* Point d'entrée WebAssembly (`wasip1`) lorsque `@typescript/typescript-wasip1-wasm` est installé |

Voici un exemple de compilation simple avec l'API de TypeScript 7.1, où les noms de fichiers et les options de compilation sont passés explicitement en ligne de commande. Contrairement à `tsc`, cet exemple ne découvre ni ne charge de fichier `tsconfig.json` et ne prend pas en charge `--project`.

```
// Compile explicit filenames using command-line compiler options.
import { API, formatDiagnosticsWithColorAndContext, type Diagnostic } from "typescript/sync";
using api = new API();
const reportErrors = (diagnostics: readonly Diagnostic[]) => {
    console.log(formatDiagnosticsWithColorAndContext(diagnostics, api));
};
// Parse command-line filenames and compiler options, report any errors.
const commandLineArgs = process.argv.slice(2);
const parsedCommandLine = api.parseCommandLine(commandLineArgs);
if (parsedCommandLine.errors.length > 0) {
    reportErrors(parsedCommandLine.errors);
    process.exit(1);
}
// Create the program by resolving and parsing all files in the entry point.
using program = api.createProgram(parsedCommandLine.fileNames, parsedCommandLine.options);
// Collect and report any diagnostics from the program before emitting.
// You can customize whether any of these block reporting errors in subsequent passes if desired.
const diagnostics = [
    ...program.getGlobalDiagnostics(),
    ...program.getProgramDiagnostics(),
    ...program.getSyntacticDiagnostics(),
    ...program.getSemanticDiagnostics(),
];
if (diagnostics.length > 0) {
    reportErrors(diagnostics);
}
// Emit files - this respects the `noEmitOnError` option,
// so nothing will be emitted if an earlier step reported errors.
const emitResult = program.emit();
if (emitResult.diagnostics.length > 0) {
    reportErrors(emitResult.diagnostics);
}
```

Remarquez le mot-clé `using` dans nos déclarations ci-dessus. Il se peut que vous ne le connaissiez pas, car il est assez récent en JavaScript, mais pas d'inquiétude.

Les instances d'`API` et de `Program` sont toutes deux des objets `Disposable`. Quand on demande leur création, TypeScript alloue de la mémoire et fait la comptabilité nécessaire pour qu'ils persistent entre les runtimes Go et JavaScript. Cependant, quand on a fini de les utiliser, on ne peut pas simplement laisser le garbage collector s'en charger, sous peine de fuites côté Go. Il faut au contraire :

- les libérer manuellement par des appels de méthode explicites (par ex. `api.close()`, `program.dispose()` ou `api[Symbol.dispose]()`), ou
- les libérer automatiquement à la sortie de leur portée en les déclarant avec le mot-clé `using`.

Une fois un programme libéré, on ne peut plus l'utiliser.

### Snapshots

Ci-dessus, nous avons modélisé avec l'API une compilation « batch » linéaire. Mais beaucoup de workflows TypeScript tournent autour de changements qui surviennent au fil du temps. Plutôt que de tout reconstruire à chaque build, TypeScript sait modéliser les changements d'état des fichiers (sur disque ou pendant la frappe) depuis un instant antérieur.

Le concept central de l'API est celui de *snapshot*. Un snapshot est une version de tous les projets et programmes à un instant donné. On peut toujours créer un snapshot neuf contenant toutes les informations nécessaires avec `api.createSnapshot`, mais on peut aussi en dériver un nouveau à partir d'un précédent avec `snapshot.update(/*...*/)`. Cela peut souvent économiser beaucoup de travail, à la fois pour renvoyer toutes les informations d'origine et pour que le compilateur reconstruise tout.

```
import { ScriptTarget } from "typescript/ast";
import { createFileSystemLayer, createFileSystemWithLib } from "typescript/fs";
import { API } from "typescript/sync";
import { resolve } from "node:path";
const fileName = resolve("snapshot-example.ts");
using api = new API();
using before = api.createSnapshot({
    fileSystem: createFileSystemWithLib([
        [fileName, 'export const answer: number = "forty-two";'],
    ]),
    createPrograms: [
        {
            rootFiles: [fileName],
            compilerOptions: {
                strict: true,
                noEmit: true,
                target: ScriptTarget.ES2022,
            },
        },
    ],
});
using beforeProgram = before.operation.createdPrograms[0];
console.log("before:", beforeProgram.getSemanticDiagnostics().length);
using after = before.update({
    fileSystem: createFileSystemLayer([
        [fileName, "export const answer: number = 42;"],
    ]),
    ensurePrograms: [beforeProgram.id],
});
using afterProgram = after.getProgram(beforeProgram.id);
if (!afterProgram) {
    throw new Error("The updated program was not found.");
}
console.log("after:", afterProgram.getSemanticDiagnostics().length);
console.log("before again:", beforeProgram.getSemanticDiagnostics().length);
// Outputs:
//  before: 1
//  after: 0
//  before again: 1
```

Nous reviendrons sur ces API de système de fichiers dans un instant.

On remarque ici qu'on a pu partir d'un snapshot initial nommé `before` et en dériver un nouveau, `after`, avec quelques changements appliqués. Les snapshots peuvent contenir des objets `Program` (et des `Project`s) dont les `id`s persistent d'un snapshot à l'autre. Nous avons utilisé `ensurePrograms` pour indiquer les `Program`s dont nous voulons observer les mises à jour dans le nouveau snapshot (le comportement par défaut actuel est plus paresseux et permet d'empiler des appels à `update()` sans forcer la mise à jour des `Program`s).

Notez que même après l'appel à `update`, on peut continuer à utiliser les informations du snapshot précédent. Par exemple, on peut encore demander les diagnostics de `beforeProgram` et de `afterProgram`. Cela dit, veillez à ne pas mélanger des objets issus du programme, du projet ou du checker de snapshots différents.

Les snapshots sont des `Disposable`s comme les autres types ci-dessus : il faut donc soit appeler `dispose()` manuellement, soit créer un binding local avec des déclarations `using`. Une fois un `Snapshot` libéré, on ne peut plus l'utiliser.

### API de système de fichiers

Par défaut, les API de TypeScript opèrent sur le système de fichiers de l'hôte. Autrement dit, elles accèdent aux fichiers « sur disque », sauf indication contraire.

| Fonction | Comportement |
|---|---|
| `createFileSystem(files)` | Définit un système de fichiers complet. Les fichiers non listés sont absents, sauf montage explicite. |
| `createFileSystemWithLib(files)` | Définit un système de fichiers complet et monte un répertoire en lecture seule contenant les bibliothèques par défaut du compilateur. |
| `createFileSystemLayer(files)` | Surcharge certains fichiers tout en retombant sur le système de fichiers du snapshot de base, ou sur celui de l'hôte. |
| `createFileSystemFromSnapshot(oldSnapshot, extraFSLayer?)` | Réapplique les surcharges de système de fichiers synthétique d'un snapshot antérieur sur un snapshot plus récent, avec éventuellement des changements supplémentaires par-dessus. |

Dans notre exemple précédent, nous avons créé un système de fichiers virtuel (partiel) avec `createFileSystemWithLib` et spécifié uniquement le fichier du programme qui nous intéressait. Pour faire une mise à jour, il a suffi d'utiliser `createFileSystemLayer` pour les seuls fichiers modifiés. Les autres fichiers (comme `lib.d.ts` et tout le reste) ont continué à se résoudre via la couche de système de fichiers de base créée dans notre snapshot initial.

```
// ...
using snapshot = api.createSnapshot({
    fileSystem: createFileSystemWithLib([
        [
            mainFile,
            [
                'import { greeting } from "./generated.js";',
                "export const message: string = greeting;",
            ].join("\n"),
        ],
        [generatedFile, 'export const greeting = "Hello from memory!";'],
    ]),
    createPrograms: [
        {
            rootFiles: [mainFile],
            compilerOptions: {
                strict: true,
                module: ModuleKind.ESNext,
                moduleResolution: ModuleResolutionKind.Bundler,
                target: ScriptTarget.ES2022,
            },
        },
    ],
});
using program = snapshot.operation.createdPrograms[0];
// ...
// Get emit without writing files to any file system.
const emitResult = program.emitToString();
```

Il existe des moyens de contrôler la façon dont les fichiers sont observés à travers ces couches. Par exemple, `removedPaths` peut bloquer les requêtes vers le système sous-jacent. Vous pouvez aussi utiliser `createFileSystemFromSnapshot` pour reporter les surcharges de système de fichiers en couches sur des snapshots plus récents (comme des snapshots LSP mis à jour), sans renvoyer les fichiers virtuels inchangés.

Si vous avez besoin d'une forme de surveillance de fichiers (file watching), elle doit pour l'instant être gérée séparément. Les créations, suppressions et modifications de fichiers doivent être fournies via l'option `fileNotifications` de `snapshot.update()`. Toute modification qui n'a pas lieu dans le système de fichiers *hôte* doit être fournie avec une autre couche de système de fichiers.

### Content Mappers

TypeScript dispose depuis longtemps d'outils puissants de vérification et d'outillage pour le code TypeScript et JavaScript. Cependant, de nombreux développeurs utilisent des types de fichiers spécialisés pour écrire leurs composants. Par exemple, Vue.js regroupe des régions HTML, JavaScript et CSS dans un seul fichier `.vue`, avec des régions JavaScript embarquées dans le HTML. Il en va de même pour des bibliothèques comme Astro, Ember, Svelte et d'autres : ces frameworks déclarent leurs composants de façon similaire. À un moment, un projet nommé Volar est apparu pour fournir l'outillage TypeScript à ces formats de composants monofichiers, afin d'offrir une expérience de développement fluide dans l'éditeur. Volar fait remonter les erreurs, les complétions de code, la navigation et plus encore en s'appuyant sur les services de langage de TypeScript, et a pu étendre ses capacités à d'autres formats, comme les fichiers MDX.

Malheureusement, l'un des défis de Volar était que TypeScript manquait de certaines API pour offrir facilement une expérience cohérente. Par exemple, si le modèle de Volar brillait pour le support éditeur, les type-checkers en ligne de commande pour ces autres formats de fichiers ne pouvaient pas vraiment l'utiliser, car ils s'intègrent à des API complètement différentes de celles de TypeScript. Autre problème : Volar devait soit embarquer TypeScript comme sous-composant et prendre complètement le contrôle de l'expérience éditeur, soit recourir à des contournements maladroits pour s'intégrer à l'outillage TypeScript existant, à cause des limites de nos API. Avec TypeScript 7.0, nous avons saisi l'occasion de repenser la façon dont la chaîne d'outils pourrait mieux prendre en charge les formats qui embarquent du code JavaScript et TypeScript. En fait, avec TypeScript 7.1, le modèle central de Volar devient un citoyen de première classe.

TypeScript 7.1 introduit un nouveau point d'extension appelé *content mappers*. Un content mapper peut être enregistré pour une extension de fichier donnée, et peut produire une représentation virtuelle d'un fichier destinée à TypeScript. Cette représentation comporte aussi des régions qui renvoient au fichier d'origine, typiquement les régions contenant le code JavaScript ou TypeScript correspondant. Cela permet à TypeScript de fournir des messages d'erreur et des spans plus précis, et d'offrir de l'outillage pour ces régions embarquées.

Voici une vidéo montrant 3 content mappers en action : un pour Vue, un pour Astro et un pour les CSS modules, tous dans le même projet !

Pour utiliser un content mapper, il faut l'enregistrer pour un ensemble d'extensions dans le `tsconfig.json` de votre projet. Par exemple, si nous installions un package appelé `@vue/content-mapper`, nous pourrions l'inclure dans notre `tsconfig.json` comme suit :

```
{
  "compilerOptions": {
    // ...
  },
  "contentMappers": [
    {
      "package": "@vue/content-mapper",
      "options": {
        "target": 3.5,
      },
    },
  ],
}
```

Ici, `@vue/content-mapper` est enregistré comme content mapper dans notre `tsconfig.json`. Si vous regardez son `package.json`, vous verrez qu'il gère par défaut tous les fichiers `.vue`. Si le content mapper ne spécifiait *pas* d'extension par défaut, ou si nous voulions contrôler précisément les extensions de fichiers qu'il gère, nous pourrions inclure un tableau `extensions` lors de son enregistrement dans notre `tsconfig.json` :

```
{
  "compilerOptions": {
    // ...
  },
  "contentMappers": [
    {
      "package": "css-modules-content-mapper",
      "extensions": [".module.css"],
    },
  ],
}
```

Chaque fois qu'un fichier est inclus dans le programme, que ce soit via `files`/`include` dans votre `tsconfig.json` ou via un `import`, TypeScript vérifie les content mappers enregistrés et demande le contenu et les mappings de ce fichier. On peut ensuite lancer directement depuis la ligne de commande :

```
tsc --runExternalCode
```

Notez le flag `--runExternalCode`, requis pour autoriser TypeScript à exécuter des content mappers. Les content mappers sont en pratique des exécutables arbitraires auxquels TypeScript délègue, et le flag `--runExternalCode` le rend explicite.

Dans des éditeurs comme VS Code, TypeScript 7.1 « fonctionne tout simplement » avec les content mappers, même s'il faut accorder à la fois la confiance dans l'espace de travail (workspace trust) et les permissions des content mappers. Dans l'extension VS Code de TypeScript 7, vous pouvez désactiver entièrement cette fonctionnalité via le nouveau paramètre `js/ts.contentMappers.enabled`.

Des content mappers ont déjà été prototypés ou implémentés pour diverses bibliothèques et frameworks, notamment : (la liste n'apparaît pas dans le contenu source fourni).

Notez que certains ne sont publiés qu'en pré-version.

Les content mappers ne se limitent pas à ces bibliothèques et frameworks. On trouve des content mappers créatifs qui s'intègrent avec SQL, GraphQL, et plus encore.

Pour en savoir plus sur l'utilisation des content mappers, consultez notre site web.

Si vous souhaitez créer votre propre content mapper, l'API est très puissante, et nous avons pris le temps de documenter sur notre site les rouages internes et les spécificités des content mappers. Si vous implémentez le vôtre, l'extension VS Code Content Mapper Inspector pourra vous être utile pour le débogage. Vous pouvez aussi consulter cet exemple de content mapper pour les fichiers HTML. Moins sophistiqué que d'autres, il montre le support de JavaScript et TypeScript dans les balises `<script>` et les attributs de gestionnaires d'événements.

Pour plus d'informations, consultez la description des content mappers dans la pull request d'implémentation.

### Plus de détails sur l'API

Une documentation plus complète sur l'API TypeScript est actuellement en cours de relecture. Elle devrait vous donner une base pour exploiter la nouvelle API de façon correcte et efficace. Nous avons vu de nombreux exemples réussis de la nouvelle API de TypeScript en action, mais si vous trouvez que quelque chose n'est pas clair ou est difficile à réaliser, n'hésitez pas à ouvrir une issue.

## `--disableDynamicImportExtensionRewriting`

Quand `--rewriteRelativeImportExtensions` est activé, TypeScript émet normalement un petit helper runtime pour réécrire les extensions de fichiers dans les appels `import()` et `require()` dynamiques non littéraux. Par exemple, si un utilisateur a écrit `import(dir + "/foo.ts")`, l'argument de `import` est intercepté par un appel à une fonction capable de réécrire l'extension du fichier selon les règles d'extension d'import configurées.

Cela peut toutefois poser problème quand des content mappers décident d'une extension de sortie pour leurs fichiers et précisent aussi quels fichiers inclure (par ex. un content mapper spécifiant à la fois `outputExtensions` et un filtre glob `include`). Le helper runtime ne sait pas réécrire ces chemins de façon fiable : un import dynamique de chemin écrit avec cette combinaison d'options déclenchera donc une nouvelle erreur.

TypeScript 7.1 ajoute une nouvelle option de compilation `--disableDynamicImportExtensionRewriting` pour renoncer entièrement à l'émission de ce helper runtime, tout en conservant la réécriture des extensions d'imports relatifs statiques. C'est utile pour les projets qui rencontrent le problème ci-dessus, ou qui ne veulent simplement pas du helper runtime supplémentaire. Utiliser `--disableDynamicImportExtensionRewriting` signifie que les développeurs ou d'autres outils sont responsables d'écrire le « bon » chemin et de valider qu'il se résout correctement à l'exécution.

Pour plus d'informations, consultez la pull request d'implémentation.

## Support WebAssembly expérimental (`wasip1`)

TypeScript 7.1 introduit un support expérimental de `wasip1/wasm`, permettant à TypeScript de s'exécuter dans des environnements WebAssembly, dont les navigateurs et VS Code pour le web.

Un package nouvellement publié, `@typescript/typescript-wasip1-wasm`, contient le fichier `lib/tsc.wasm`. Ce fichier WebAssembly peut être consommé comme bibliothèque et instancié (par ex. avec `instantiateWasm`) pour accéder à l'API. Il peut aussi être exécuté comme commande WASI pour utiliser la CLI `tsc` ou le serveur LSP avec un runtime WASI comme wasmtime, wasmer ou wazero.

Ce travail permet aussi à TypeScript 7.1 de s'exécuter dans le TypeScript Playground, avec un support expérimental dans notre extension pour une exécution dans VS Code pour le web.

Pour plus d'informations, consultez la pull request d'implémentation.

## Optimisations

Lors de notre dernière version, nous avons dit que TypeScript 7 atteignait souvent environ 10x la performance de TypeScript 6. Nous en sommes fiers, mais TypeScript 7.1 apporte de nombreuses optimisations supplémentaires pour réduire la pression mémoire et accélérer les builds. En voici quelques-unes : (la liste n'apparaît pas dans le contenu source fourni).

Voici comment ces améliorations se traduisent en gains de performance réels, avec la valeur par défaut de 4 threads de type-checker et sous `--noEmit` :

| Codebase | TypeScript 7.0 | TypeScript 7.1 | Accélération | Réduction du temps |
|---|---|---|---|---|
| bluesky | 3,97 s | 3,3 s | 1,2x | 16,9 % |
| mui-docs | 19,1 s | 8,77 s | 2,2x | 54,2 % |
| sentry | 17,5 s | 12,8 s | 1,4x | 26,6 % |
| t3code-server | 23 s | 16,9 s | 1,4x | 26,5 % |
| vscode | 19,4 s | 14,9 s | 1,3x | 23,0 % |

| Codebase | TypeScript 7.0 | TypeScript 7.1 | Réduction de mémoire |
|---|---|---|---|
| bluesky | 2 036 MiB | 1 466 MiB | 28,0 % |
| mui-docs | 7 043 MiB | 3 580 MiB | 49,2 % |
| sentry | 6 459 MiB | 4 668 MiB | 27,7 % |
| t3code-server | 6 716 MiB | 4 768 MiB | 29,0 % |
| vscode | 8 401 MiB | 6 162 MiB | 26,6 % |

## Changements de comportement notables

Cette section met en avant un ensemble de changements notables qu'il faut connaître et comprendre lors de toute mise à niveau. Elle peut signaler des dépréciations, des suppressions et de nouvelles restrictions. Elle peut aussi contenir des corrections de bugs qui sont des améliorations fonctionnelles, mais qui peuvent affecter un build existant en introduisant de nouvelles erreurs.

### `lib.d.ts`

Les types générés pour le DOM peuvent avoir un impact sur la vérification de types de votre codebase. Pour plus d'informations, consultez les issues liées aux mises à jour du DOM et de `lib.d.ts` pour cette version de TypeScript.

### Vérifications plus strictes avec les paramètres de type distributifs

En TypeScript, un type conditionnel qui s'évalue par rapport à une variable de type (par ex. `T` dans `T extends Whatever ? TrueType : FalseType`) se distribue sur les types union fournis à la place de cette variable de type. Par exemple :

```
type Foo<T> = T extends "a" | "b" | "c" ? { known: T } : { unknown: T };
// { known: "a" } | { known: "b" } | { unknown: "x" } | { unknown: "y" }
type Bar = Foo<"a" | "b" | "x" | "y">;
```

Ici, `T` est un paramètre de type, et les types littéraux de chaîne `"a"`, `"b"`, `"x"` et `"y"` sont chacun évalués individuellement par rapport au type à droite du `extends`. La branche appropriée est instanciée pour chaque membre de l'union, puis les types obtenus sont réunis pour former le type de `Bar`.

Dans chaque branche du type conditionnel ci-dessus, nous faisons référence à `T`, mais ce n'est pas *tout à fait* le même `T` que le paramètre de type d'origine. Lors de la distribution, `T` représente un sous-ensemble plus précis du type union d'origine. Or, les versions précédentes de TypeScript ne faisaient pas la distinction.

```
type Show<A extends number, B extends A> = `${B} extends ${A}`;
type Issue<A extends number, B extends A> =
    A extends B ?
        never :
        Show<A, B>; // We shouldn't be allowed to write this branch!
```

Dans le type `Issue`, nous avons écrit `Show<A, B>` dans la branche fausse, et nous allons montrer pourquoi cela ne devrait pas être permis.

Le type `Show` garantit que son second paramètre de type est un sous-type du premier. Sous TypeScript 7.0 et avant, cela semblait vrai : le type `Issue` déclare que `B extends A`, alors pourquoi n'en serait-il pas ainsi ? Eh bien, la distribution vient brouiller cette hypothèse.

```
// Forms the string literal type `"0 extends 1"`
type UhOh = Issue<0 | 1, 0>;
```

Le problème, encore une fois, est que si un type littéral comme `0` est un sous-type de l'union `0 | 1` prise dans son ensemble, séparer l'union dans chaque branche nous laisse en réalité avec des types distincts qui peuvent n'avoir aucun rapport. On peut le reformuler ainsi : un `Cat` peut être un sous-type d'`Animal`, mais ce ne sera certainement pas un sous-type de chaque type d'`Animal`.

TypeScript 7.1 est plus strict sur ce point. Dans chaque branche, on peut considérer que `T` est un nouveau paramètre de type, sous-type de l'original, mais sans aucune relation avec d'autres types contraints par le paramètre de type d'origine.

```
type Show<A extends number, B extends A> = `${B} extends ${A}`;
type Issue<A extends number, B extends A> =
    A extends B ?
        never :
        Show<A, B>;
//              ~
// error!
// Type 'B' does not satisfy the constraint 'A'.
//   'B' is only assignable to the non-distributed 'A', but 'A' has been distributed here.
```

Le code concerné devra peut-être être modifié, soit en retirant la contrainte d'origine si elle est inutile, soit en ajoutant des vérifications de types conditionnels supplémentaires pour satisfaire les contraintes requises par d'autres types.

Pour plus d'informations, consultez l'issue de signalement ainsi que la pull request qui a introduit ce changement.

## Et ensuite ?

À ce stade, l'attention de notre équipe est portée sur TypeScript 7.2, dont les détails seront communiqués prochainement. TypeScript 7.2 mettra fortement l'accent sur des améliorations de la vitesse de build et de l'efficacité mémoire. Vous pouvez suivre le plan d'itération de TypeScript 7.2, qui contiendra des informations plus concrètes dans les semaines à venir.

D'ici là, TypeScript 7.1 est officiellement stable et prêt à être utilisé dans tous vos projets : essayez-le dès aujourd'hui ! Nous espérons qu'il fera de votre expérience de codage un plaisir.

Happy Hacking !

– Daniel Rosenwasser et l'équipe TypeScript

## 0 commentaire

Soyez le premier à lancer la discussion.

## Pourquoi ça compte
TypeScript 7.1 consolide le compilateur natif en Go avec des gains de performance et de mémoire mesurables sur de gros codebases. Il ouvre aussi l'écosystème d'outils, grâce à l'API publique et aux content mappers, qui rapprochent Vue, Astro ou Svelte du type-checking natif. Le durcissement des types conditionnels distributifs est à anticiper lors de la migration.
