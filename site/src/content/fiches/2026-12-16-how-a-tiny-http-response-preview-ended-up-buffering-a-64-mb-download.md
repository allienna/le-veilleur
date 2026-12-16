---
title: "How a tiny HTTP response preview ended up buffering a 64 MB download"
date: 2026-12-16
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Foctri.dev%2Fblog%2Fhow-a-response-preview-buffered-an-entire-download%3Futm_source=tldrdev/1/010001a279a32e1e-0f73746b-a030-4e00-8322-35844dd409b3-000000/g4RrjLnXYEOfB4tV-vtfqWGjjknfC3R3iLXvm2HXEyg=452"
authors: ["Équipe Octri"]
keywords: ["fetch", "Response.clone", "streams", "mémoire", "Node.js", "monitoring"]
theme: "Software"
tone: "research"
used_in: ["2026-12-16"]
---

## Résumé
L'équipe d'Octri voulait prévisualiser les 4 premiers Ko d'une réponse HTTP pour son monitoring SDK, sans gêner l'application hôte. Appeler `response.clone()` puis lire la copie après coup garde tout le fichier en mémoire. Dans leur test, un téléchargement de 64 Mo a laissé environ 64 Mo d'array buffers retenus. La cause est le `tee()` du stream, dont la seconde branche met en file d'attente, sans limite, les chunks qu'elle n'a pas lus. Deux solutions ramènent la mémoire à un niveau négligeable: lire et annuler le clone tout de suite, ou, mieux, capturer la prévisualisation au passage avec un `TransformStream`.

## Points clés
- `Response.clone()` sépare le flux en deux branches (comme `ReadableStream.tee()`). Les chunks que la branche lente n'a pas lus sont mis en file sans limite fixe, donc un clone non lu retient tout le corps.
- Mesures sur Node.js v22.16.0: sans clone, 0,07 Mo d'array buffers; avec un clone non lu, 16,07 Mo pour 16 Mo et 64,07 Mo pour 64 Mo. Le heap JS bouge à peine (environ 6,69 à 6,91 Mo), donc `heapUsed` ne montre pas le problème. Il faut regarder `arrayBuffers`.
- Lire les 4 096 premiers octets du clone dès sa création, puis l'annuler, donne environ 0,26 Mo. Il ne faut pas faire `await` sur `cancel()` avant que l'application ait consommé l'original, car la promesse peut rester en attente.
- Un `TransformStream` qui copie les 4 096 premiers octets dans un buffer préalloué, puis laisse passer les chunks sans copie, coûte 0,07 Mo. Il conserve la contre-pression (backpressure), et le hash SHA-256 confirme qu'aucun octet n'est perdu.
- Ce qui compte, c'est le moment où l'on lit la copie, pas la quantité que l'on en lit.

## Analyse approfondie
*Note: cette section reformule fidèlement et en détail la source, sans en être une traduction intégrale mot à mot.*

### Contexte
Côté Monitoring d'Octri, l'équipe fait très attention au travail effectué chez l'utilisateur lorsqu'elle remonte des informations. Elle génère des SDK que d'autres développeurs intègrent dans leurs applications. L'utilisateur peut activer le monitoring depuis le SDK pour collecter des données de performance côté client et côté serveur. Toute collecte de télémétrie peut donc affecter l'UX de l'application et consommer de la mémoire supplémentaire.

L'équipe voulait prévisualiser une petite portion de la réponse sans interférer avec elle. L'objectif est de vérifier localement, tôt dans le cycle de vie de la réponse, pourquoi son parsing a échoué, sans stocker la réponse entière sur les serveurs d'Octri. Ce stockage n'est possible que si l'utilisateur autorise ce champ de corps précis, et il consomme son quota mensuel.

L'idée initiale en JavaScript:

```js
const response = await fetch(url);
const copy = response.clone();
```

La prévisualisation serait limitée à 4 Ko, pour analyser un petit échantillon. Mais après le téléchargement d'un fichier de 64 Mo, l'application garde 64 Mo de plus en mémoire en plus de la réponse originale. On peut monter jusqu'à 128 Mo pendant plus longtemps que prévu par le développeur. Avec plusieurs traitements en arrière-plan, la mémoire peut gonfler et provoquer un crash. Il fallait donc une approche plus efficace.

### Test sur un petit échantillon de téléchargements
L'équipe a monté un petit serveur de test qui renvoie un fichier de 64 Mo fait d'octets dupliqués. Il l'envoie en chunks séparés et attend le drain de son buffer d'écriture quand c'est nécessaire.

Côté client, le fichier est consommé en stream. `response.arrayBuffer()` allouerait de toute façon toute la mémoire du fichier, ce qui empêcherait de mesurer le coût du clone.

Premier test, lecture asynchrone des chunks:

```js
const response = await fetch(url);
for await (const chunk of response.body) {
  // Le travail de l'application va ici.
}
```

Second test: la réponse est clonée sans être consommée, et la copie est gardée jusqu'à la fin du téléchargement. Ensuite, 4 096 octets sont lus dans un buffer de prévisualisation et le reste du flux cloné est annulé.

Les deux tests ont été comparés, avec des fichiers de 16 Mo et de 64 Mo, pour voir si la mémoire dépend de la taille de la réponse:

| Taille de la réponse | Array buffers sans clone | Array buffers avec un clone non lu |
|---|---|---|
| 16 Mo | 0,07 | 16,07 |
| 64 Mo | 0,07 | 64,07 |

Les valeurs sont en Mo. Ce sont les médianes de 3 exécutions de chaque test sur Node.js v22.16.0. Elles ont été relevées après la fin du téléchargement original, avant toute lecture du clone, et après passage du garbage collector. La réponse originale était streamée et non conservée dans un buffer. On observe donc environ 64 Mo d'array buffers supplémentaires, et non 128 Mo de mémoire mesurée. Si l'on collectait aussi l'original dans un buffer conservé, les deux corps représenteraient environ 128 Mo.

L'usage du heap JavaScript a très peu varié, d'environ 6,69 Mo à 6,91 Mo pour le gros fichier. En ne regardant que `heapUsed`, rien n'aurait indiqué qu'un fichier entier restait en mémoire. Node rapporte la mémoire des buffers sous-jacents à part, dans `arrayBuffers`. Cette valeur est aussi incluse dans `external`, donc il ne faut pas additionner les deux.

### Pourquoi le fichier entier restait-il en mémoire ?
`Response.clone()` divise le flux d'origine en deux readable streams, ce que l'on peut faire soi-même avec `ReadableStream.tee()`. Les deux flux reçoivent le même contenu et peuvent être lus indépendamment.

Supposons que l'application ait traité le premier chunk et soit prête pour le suivant, alors que le code de monitoring n'a encore rien lu de sa copie. Si le flux original attendait que les deux consommateurs aient traité le chunk, l'application ne pourrait plus télécharger tant que le monitoring n'aurait pas lu sa copie.

À la place, le flux original continue de fournir des données au rythme du consommateur le plus rapide, et les chunks que l'autre n'a pas lus sont mis en file pour lui. La documentation MDN de `Response.clone()` le mentionne, et il n'y a pas de limite fixe à la quantité de données mise en file sur cette seconde branche.

Cela explique que la mémoire d'array buffers ait augmenté de la taille du fichier dans les deux tests. Chaque fois que l'application en avait fini avec un chunk, la copie devait pouvoir le fournir si on le lisait plus tard. À la fin du téléchargement, le fichier entier était en file de l'autre côté. Peu importait que l'on ne lise ensuite que 4 096 octets, car le flux ne pouvait pas le deviner.

### Et si l'on lisait la prévisualisation sur le clone avant le téléchargement ?
Première idée: lire les 4 096 premiers octets du clone dès sa création, puis annuler son flux. On évite ainsi de mettre en file les chunks restants pendant que l'application télécharge le reste.

Attention: appeler `await reader.cancel()` sur le reader du clone avant de laisser l'application consommer l'original peut bloquer. L'annulation d'une branche d'un flux « teed » peut laisser la promesse en attente jusqu'à ce que l'autre branche se termine ou soit annulée. L'équipe a donc lancé l'annulation sans `await`, laissé l'application télécharger le fichier, puis attendu la promesse ensuite.

Avec cette méthode, les deux téléchargements donnent environ 0,26 Mo d'array buffers, ce qui est bien plus raisonnable. Mais cela supposait de lire un second flux avant que l'application consomme le corps, d'où l'envie d'éviter complètement de scinder le flux.

### Collecter la prévisualisation pendant que l'application consomme le flux
Puisque l'application reçoit tous les chunks quand elle lit la réponse, autant prélever les premiers octets nécessaires au passage et laisser l'application traiter les chunks originaux normalement. Une fois la prévisualisation complète, les chunks suivants passent sans copie. On le fait avec un `TransformStream`:

```js
const preview = new Uint8Array(4096);
let captured = 0;
const body = response.body.pipeThrough(new TransformStream({
  transform(chunk, controller) {
    const count = Math.min(chunk.byteLength, preview.length - captured);
    if (count > 0) {
      preview.set(chunk.subarray(0, count), captured);
      captured += count;
    }
    controller.enqueue(chunk);
  }
}));
```

L'application consomme `body` au lieu de `response.body`, et l'on récupère les octets collectés via `preview.subarray(0, captured)`. Le buffer de 4 Ko est alloué à l'avance et les octets y sont copiés. Garder un simple `subarray` d'un chunk entrant conserverait une vue sur le buffer sous-jacent du chunk, donc potentiellement une allocation bien plus grande pour quelques octets. Ce serait ironique vu le problème traité.

Autre avantage: si l'application cesse un moment de lire, le code de monitoring ne continue pas de tirer la réponse de son côté. La contre-pression (backpressure) de l'application se propage à travers la transformation. Il ne reste à prendre en compte qu'un buffer de prévisualisation de taille fixe, en plus du buffering normal du client HTTP et des streams.

Les tests ont été relancés avec la transformation. Les 4 approches côte à côte (en Mo):

| Taille de la réponse | Sans prévisualisation | Clone non lu | Clone lu puis annulé tôt | Prévisualisation inline |
|---|---|---|---|---|
| 16 Mo | 0,07 | 16,07 | 0,26 | 0,07 |
| 64 Mo | 0,07 | 64,07 | 0,26 | 0,07 |

Les mêmes 4 096 octets que ceux du clone ont donc été obtenus sans retenir la réponse entière pendant le téléchargement. Le hash SHA-256 du fichier reçu par l'application a été vérifié dans les 4 tests, pour chaque taille, afin de s'assurer qu'aucun octet n'avait été perdu en traversant la transformation.

### À considérer avant d'utiliser cela dans un SDK
- Avec la seconde approche (inline), rien n'est collecté si l'application ne lit jamais la réponse, ce qui convient ici. Si l'application n'en consomme qu'une partie avant d'annuler, seuls les octets passés par la transformation sont disponibles.
- Pour exposer le corps transformé via un objet `Response`, il faut garder à l'esprit les métadonnées et le comportement d'annulation de l'original. Construire une nouvelle `Response` avec ce corps ne préserve pas tout, par exemple `url` et `redirected`.
- Pour la plupart des données remontées au monitoring (durée d'une opération, code de statut, exception levée par le parser du SDK), il n'est même pas nécessaire de lire le corps séparément.
- L'expérience n'a utilisé que des octets factices et gardé la prévisualisation en local. Un échantillon de 4 Ko peut révéler qu'une page d'erreur HTML a été renvoyée au lieu de JSON. Il n'explique pas forcément un échec de parsing dont la donnée problématique serait plus loin.
- Même une petite prévisualisation peut contenir des informations sensibles. La décision d'inspecter une réponse localement doit rester distincte de celle d'envoyer des données à un serveur.

### Conclusion
Si votre client HTTP ou vos middlewares clonent les réponses pour les inspecter plus tard, essayez le même test sur un endpoint qui renvoie un gros fichier. L'équipe pensait d'abord le coût mémoire en termes de quantité lue sur la copie. Ce qui a fait la différence, c'est le moment où la copie est lue.

## Pourquoi ça compte
Cet article montre qu'un geste anodin, `response.clone()`, peut retenir en mémoire des téléchargements entiers sans que les métriques de heap le révèlent. C'est utile à toute personne qui écrit des SDK, des middlewares HTTP ou des outils d'observabilité en JavaScript, et le pattern `TransformStream` est directement réutilisable.
