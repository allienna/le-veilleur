---
title: "Platformatic Fast-S3: High-Performance S3 Client for Node.js"
date: 2026-12-24
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fblog.platformatic.dev%2Fplatformatic-fast-s3-nodejs-client%3Futm_source=tldrdev/1/010001a2a2d526ab-d3f41dde-24d2-4bfb-8128-228e98a574f9-000000/sRZF5Z8Hxa1oOIZ0RGxAOA7oRl43_Y7uFOKjhencUzk=452"
authors: ["Platformatic"]
keywords: ["Node.js", "Amazon S3", "performance", "undici", "AWS SDK", "Platformatic"]
theme: "Software"
tone: "news"
used_in: ["2026-12-24"]
---

## Résumé
Platformatic présente @platformatic/fast-s3, un client S3 pour Node.js bâti sur undici, qui reprend les 115 opérations de @aws-sdk/client-s3 avec les mêmes paramètres et résultats. Selon leurs benchmarks, il est 6 à 8 fois plus rapide que le SDK AWS sur les petits objets et consomme 5 à 8 fois moins de CPU. Ce gain vient d'un code généré spécifiquement pour S3, d'un parseur XML dédié, d'une signature SigV4 sans allocations superflues et de checksums en WebAssembly. Les auteurs précisent que le gain porte sur la consommation CPU plutôt que sur la latence réseau, et ils listent quelques différences de comportement avec le SDK.

## Points clés
- Le SDK AWS consomme environ 125 µs de CPU pour une petite requête, alors que 15 µs suffiraient. Pour un `headObject`, sept cycles CPU sur huit sont superflus.
- fast-s3 gère les 115 opérations avec les mêmes entrées et sorties que le SDK. Il ajoute `upload` (multipart), `presign`, les paginators et les waiters comme méthodes du client.
- Les optimisations sont : du code généré depuis le modèle Smithy sans pile de middleware, un parseur XML « pull » minimal, une signature SigV4 avec clé en cache, l'API callback d'undici et des checksums CRC32C/CRC64NVME en WebAssembly.
- Les gains concernent surtout le CPU : les petits objets sont 6 à 7 fois plus rapides face à un vrai serveur, et le presigning est environ 30 fois plus rapide. Les gros objets et la latence réseau sont peu touchés.
- Quelques écarts avec le SDK : pas de `Expect: 100-continue`, pas de retry des streams, checksums de plages non vérifiés, et les checksums XXHASH demandent une implémentation fournie par l'utilisateur.
- Le client demande Node.js 22.19 ou plus récent et n'existe qu'en ES module.

## Analyse approfondie
Amazon S3 est la couche de stockage d'une grande partie d'Internet. Pour Node.js, une seule voie par défaut permet de lui parler : __@aws-sdk/client-s3__, téléchargé plus de 86 millions de fois par semaine. Il est complet, correct et bien maintenu. Il est aussi lent, et presque personne ne le remarque, car le temps est masqué derrière un appel réseau.

Nous l'avons vérifié nous-mêmes. L'envoi d'une petite requête avec le SDK AWS consomme environ 125 microsecondes de CPU, alors qu'il devrait n'en falloir qu'environ 15.

C'est pourquoi nous avons créé __@platformatic/fast-s3__, un client S3 pour Node.js construit sur __undici__. Il prend en charge les 115 opérations de `@aws-sdk/client-s3`, avec les mêmes paramètres et résultats. Il ajoute aussi les multipart uploads, les URL présignées, les POST policies, les paginators et les waiters. Pour les petits objets, il est 6 à 8 fois plus rapide que le SDK AWS et utilise 5 à 8 fois moins de CPU, même quand le serveur est le goulot d'étranglement.

```
import { S3Client } from '@platformatic/fast-s3'
const s3 = new S3Client({ region: 'eu-west-1' })
await s3.putObject({ Bucket: 'my-bucket', Key: 'hello.txt', Body: 'Hello!' })
const { Body } = await s3.getObject({ Bucket: 'my-bucket', Key: 'hello.txt' })
console.log(await Body!.text())
await s3.close()
```

Une requête S3 ressemble à de simples I/O : on fait un `await` et l'event loop continue. Mais avant que la moindre donnée ne quitte votre processus, le client résout l'endpoint, sérialise l'entrée, calcule un checksum et signe la requête. Quand la réponse revient, il analyse les en-têtes, traite le XML et construit la sortie. Tout cela se déroule en JavaScript sur un seul thread.

Voici le temps CPU passé dans le processus client pour chaque opération, mesuré avec `process.cpuUsage()` face à rustfs, un vrai serveur compatible S3, en loopback :

Regardez à nouveau la première ligne. Pour une requête `headObject`, qui n'envoie ni ne reçoit de corps, **sept cycles CPU sur huit utilisés par le SDK AWS ne sont pas réellement nécessaires pour obtenir** le même résultat.

Quelques façons de lire ces chiffres :

- **Un seul cœur de CPU peut traiter un peu moins de 9 000 petites requêtes par seconde.** À 130 microsecondes chacune, un processus Node.js qui ne fait qu'appeler S3 atteint sa limite à ce niveau, avant même que votre propre code ne s'exécute.
- **Traiter 1 000 requêtes par seconde utilise 13 % d'un cœur.** Si votre service lit S3 à chaque requête, c'est le seul coût du client. Avec fast-s3, il tombe sous les 2,5 %.
- **Le listing d'objets est le pire cas.** Une page de 1 000 clés prend plus de 5 millisecondes de CPU. Parcourir un bucket de 100 millions d'objets représente 100 000 pages : environ neuf minutes de CPU côté client, contre seulement 75 secondes.
- **Le presigning est du pur CPU.** Il n'y a aucun appel réseau, et le SDK a pourtant besoin de 81 µs pour une URL. Un endpoint qui renvoie une page de 50 miniatures présignées y passe 4 ms de temps d'event loop, contre 0,13 ms.

En Node.js, ce n'est pas seulement un coût sur votre facture. Le temps CPU sur le thread principal ajoute de la latence à toutes les autres requêtes que traite votre processus. Il influe aussi sur votre autoscaler : si votre flotte scale selon l'usage CPU, vous finissez par ajouter des pods juste pour faire tourner le client S3.

Personne n'a choisi de payer ce coût. Le SDK est conçu pour prendre en charge tous les services AWS avec le même système : un objet command et une pile de middleware pour chaque appel. Cette approche générale ajoute du surcoût à chaque requête. Pour la plupart des services, ce n'est pas grave. Mais S3 est différent, car il se trouve souvent sur le hot path.

Ici, il n'y a ni commands ni middleware. Chaque opération est simplement une méthode, le second argument servant aux options de requête. Les entrées et sorties restent identiques, donc la migration est surtout une réécriture simple.

Les variables d'environnement, les fichiers de configuration partagés et la chaîne de credentials par défaut fonctionnent exactement comme dans le SDK AWS. Vous pouvez aussi utiliser les providers de `@aws-sdk/credential-providers` comme `credentials`. Tout ce que vous avez configuré pour le SDK continuera de fonctionner.

Les fonctionnalités qui sont des packages séparés dans le SDK sont ici de simples méthodes du client :

```
// Multipart upload of content of any size, also when the size is unknown
await s3.upload(
 { Bucket: 'my-bucket', Key: 'backup.tar', Body: createReadStream('backup.tar') },
 { partSize: 16 * 1024 * 1024, queueSize: 8 }
)
// A URL that works without credentials for one hour
const url = await s3.presign('getObject', { Bucket: 'my-bucket', Key: 'hello.txt' }, { expiresIn: 3600 })
// One page at a time
for await (const page of s3.paginateListObjectsV2({ Bucket: 'my-bucket', Prefix: 'logs/' })) {
 for (const object of page.Contents ?? []) console.log(object.Key, object.Size)
}
```

Il fonctionne aussi avec les services compatibles S3. Il suffit de définir l'`endpoint`, et d'utiliser `forcePathStyle` si le service ne gère pas les buckets dans le nom d'hôte.

Il n'y a pas d'astuce unique. Le client est rapide parce que chaque étape entre votre appel et le socket a été conçue spécifiquement pour S3, et rien d'autre.

**Chaque opération utilise du code généré.** Le client est construit à partir du modèle Smithy officiel de S3, comme le SDK AWS. Mais au lieu de produire une description pour un runtime générique, il génère le code réel qui construit le chemin, la query string et les en-têtes, et qui lit la réponse. Les appels vont directement de la méthode au socket, sans pile de middleware.

**Le parseur XML est conçu uniquement pour S3.** Les réponses sont traitées par un parseur pull minimal. Les lecteurs générés utilisent un entier calculé à partir de la longueur et du premier caractère de chaque balise, de sorte qu'aucune chaîne n'est allouée pour les noms d'éléments. C'est pourquoi la lecture d'une page de 1 000 clés est sept fois plus rapide.

**La signature se fait sans allocations superflues.** La clé de signature SigV4 ne change qu'une fois par jour : elle est donc mise en cache avec tout ce qui en dérive. Le HMAC est calculé avec deux hachages one-shot sur des blocs préalloués, ce qui est bien plus rapide que de créer un nouvel objet `Hmac` à chaque requête. C'est ainsi que nous obtenons le gain de 30x sur les URL présignées.

**undici est utilisé de la manière la plus efficace possible.** Les requêtes utilisent l'API callback d'undici, avec un pool de connexions keep-alive par hôte. Vous pouvez brancher n'importe quel dispatcher undici : `ProxyAgent` et `MockAgent` fonctionnent comme ailleurs.

**Checksums en WebAssembly.** S3 applique désormais par défaut un checksum à chaque upload et download. Node.js fournit CRC32 sur toutes les lignes de versions supportées, mais CRC32C seulement à partir de 26.14 et CRC64NVME __pas encore__ : ces deux-là sont donc calculés par un petit module WebAssembly. SigV4a, requis par les Multi-Region Access Points, est également intégré : aucun CRT à installer.

**Nous évitons le hachage déjà couvert par TLS.** Sous TLS, le contenu de votre objet est protégé à la fois par TLS et par son checksum ; nous ne le hachons donc pas une nouvelle fois en SHA-256 pour la signature. Le hachage est la partie la plus coûteuse d'un upload. Si votre bucket policy l'exige, utilisez `payloadSigning: 'always'`.

Le client n'a que deux dépendances d'exécution : `undici` et `@aws-sdk/credential-provider-node` pour la chaîne de credentials par défaut.

Nous l'avons comparé à `@aws-sdk/client-s3` 3.1191.0, sous Node.js 24.18.0 sur un portable Apple Silicon, en HTTP simple et avec 50 requêtes concurrentes.

Le premier tableau utilise un faux serveur qui ne fait rien, afin de mesurer les clients seuls :

Avec un vrai serveur (rustfs), la lecture de petits objets reste 6 à 7 fois plus rapide. Les écritures et les listings ont le même débit pour les deux clients, car le serveur est le goulot d'étranglement. La différence se situe dans le temps CPU utilisé par le client.

Les chiffres exacts varient selon votre machine et chaque exécution. Vous pouvez reproduire ces résultats avec `npm run bench` et `npm run bench:rustfs`.

Deux choses échappent à ces tableaux. Les gros objets bénéficient d'une amélioration moindre, car déplacer un mégaoctet prend le même temps quel que soit l'outil. Et sur un vrai réseau, la latence du service est le facteur principal : **attendez-vous à une consommation CPU réduite, pas à des réponses beaucoup plus rapides.** Votre `getObject` ne reviendra pas sept fois plus vite, mais votre processus aura sept fois plus de capacité pour faire autre chose pendant l'attente.

Un client rapide qui se comporte différemment du SDK serait risqué, c'est pourquoi notre suite de tests se concentre sur la parité. Un test envoie chaque opération avec ce client et avec le SDK AWS, puis compare les requêtes et les résultats. Des tests d'intégration tournent contre rustfs sur Node.js 22, 24 et 26.

Quelques différences de comportement sont à connaître avant de migrer :

- `Expect: 100-continue` n'est pas envoyé, car undici ne le gère pas : le corps d'un upload rejeté peut tout de même être envoyé.
- Les requêtes dont le corps est un stream ne sont pas rejouées, car le stream ne peut pas être relu. Utilisez un `Buffer`, un `Blob` ou `upload()`.
- Le checksum d'une plage n'est pas vérifié, sauf s'il s'agit d'une partie entière demandée avec `PartNumber`.
- Les checksums `XXHASH` nécessitent une implémentation dans l'option `checksumAlgorithms`. Tous les autres sont intégrés.

`@platformatic/fast-s3` est disponible dès maintenant sur npm. Il requiert Node.js 22.19 ou plus récent et n'est disponible qu'en ES module.

Les benchmarks ont été exécutés sur un portable en loopback. Ils mesurent le client lui-même, ce qui est le but, mais ne garantissent rien pour votre charge de travail. Mesurez l'usage CPU de votre propre service avant et après.

```
npm install @platformatic/fast-s3
```

Le code est sur GitHub, à __platformatic/fast-s3__, avec les scripts de benchmark inclus.

Les appels S3 sont sur le hot path de nombreux services Node.js, et pendant des années leur coût a été vu comme une taxe fixe. Mais elle n'est pas fixe : l'essentiel n'a jamais été nécessaire. Si vous rencontrez un cas limite ou remarquez une différence avec le SDK AWS, merci d'__ouvrir une issue__. La parité avec le SDK est notre objectif, et les charges réelles nous aident à repérer les écarts restants.

## Pourquoi ça compte
Pour les services Node.js qui appellent S3 à chaque requête, le coût CPU du SDK AWS peut peser sur la latence et sur l'autoscaling. Cet article montre qu'un client spécialisé et compatible peut libérer une capacité notable sans changer d'architecture. Les chiffres viennent toutefois des benchmarks de l'éditeur et sont à vérifier sur sa propre charge.
