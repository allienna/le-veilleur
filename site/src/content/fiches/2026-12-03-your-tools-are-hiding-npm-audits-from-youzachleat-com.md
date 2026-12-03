---
title: "Your Tools are Hiding npm Audits from You—zachleat.com"
date: 2026-12-03
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fwww.zachleat.com%2Fweb%2Fnpm-audit-report%3Futm_source=tldrdev/1/010001a236aefcf9-80bb202c-05e7-4c7b-a88d-339f04c2f3f4-000000/3P_w5nbPwcAg0YodwBIMJQJfDup65aLlu_lLD4mKU4s=452"
authors: ["Zach Leatherman"]
keywords: ["npm audit", "sécurité des dépendances", "Next.js", "Gatsby", "vulnérabilités", "bundling"]
theme: "Sécurité"
tone: "opinion"
used_in: ["2026-12-03"]
---

## Résumé
L'auteur montre que la commande `npm audit` est trompeuse pour comparer la sécurité de différents frameworks JavaScript : un projet Next.js tout juste créé affiche "0 vulnérabilité" alors qu'il embarque en réalité 139 dépendances non auditées (dont 3 critiques) directement dans `node_modules/next/dist/compiled`, en dehors du mécanisme standard d'audit. À l'inverse, un projet Gatsby (non maintenu) affiche 78 vulnérabilités visibles, mais s'avère en fin de compte moins affecté que Next.js une fois les dépendances cachées prises en compte. L'auteur pointe aussi d'autres pratiques qui masquent les rapports d'audit (CLI `create-` qui cachent la sortie console, `npm install --no-audit`, pnpm/yarn qui n'affichent pas les rapports après installation) et présente un outil personnel, le "Prototype Pollution Report", conçu pour comparer les écosystèmes de façon plus honnête.

## Points clés
- Un `npm audit` à "0 vulnérabilité" ne signifie pas qu'un projet est sécurisé : Next.js bundle 139 dépendances hors de `node_modules` (dont 3 vulnérabilités critiques) qui échappent à l'audit standard.
- Gatsby, bien que non maintenu et affichant 78 vulnérabilités visibles, a en réalité moins de vulnérabilités critiques cachées que Next.js.
- Vite pratique aussi le bundling de dépendances, mais maintient un bien meilleur historique de mise à jour et d'absence de vulnérabilités.
- Plusieurs CLI de création de projet (`create-gatsby`, `create-astro`, `create-preact`, TanStack CLI, `create-nuxt`, `ng new`, `sv create`) masquent totalement ou partiellement la sortie d'audit lors de l'installation.
- pnpm et yarn, contrairement à npm, n'affichent pas automatiquement les rapports d'audit après une installation.
- L'auteur a créé le "Prototype Pollution Report" pour comparer les écosystèmes de frameworks de façon plus transparente et régulièrement mise à jour.

## Analyse approfondie
### Vos outils vous cachent les audits npm

### Des audits significatifs sont importants
Regardez ces deux sorties de `npm audit` générées ce matin et dites-moi quel projet est le plus sécurisé :

```
$ npm audit
# euh… 521 lignes de rapports de vulnérabilités tronquées
78 vulnérabilités (7 faibles, 23 modérées, 46 élevées, 2 critiques)
```
```
$ npm audit
0 vulnérabilité trouvée
```
Quel projet est le plus sécurisé ? Celui avec 0 vulnérabilité, non ? *Pas nécessairement !*

Le premier a été créé avec une commande `create-gatsby` fraîche pour générer un projet Gatsby. Le second a été créé avec un `create-next-app` fraîche pour générer un projet Next.js (options par défaut sélectionnées dans les deux cas).

*Avis tranché à venir :* Next.js et Gatsby ont tous les deux une empreinte de sécurité tout aussi *flagrante*, mais Next balaie ses rapports de vulnérabilités sous le tapis.

### Cache-cache des dépendances
`next` (en `v16.4.6` au moment de l'écriture) contourne entièrement `node_modules` pour ses propres dépendances (j'en avais déjà parlé en 2023). Si vous regardez dans `node_modules/next/dist/compiled`, vous verrez 139 dépendances uniques qui, une fois auditées, révèlent 11 vulnérabilités faibles, 2 modérées, 19 élevées et 3 critiques, autrement *non signalées* par les mécanismes d'audit standards.

Gatsby n'est plus maintenu, il était donc surprenant de constater plus de vulnérabilités critiques **(cachées)** dans Next.js que de vulnérabilités critiques **(visibles)** dans Gatsby.

Cette pratique consistant à embarquer (bundle) les dépendances n'est pas propre à Next.js : Vite reproduit une pratique sans doute similaire dans `node_modules/vite/dist`, bien qu'avec une sortie générée par le bundler. Il est un peu plus facile d'excuser cette pratique puisqu'il s'agit d'un outil de développement local et non d'un runtime de production, mais (à mon avis personnel) cela ressemble à une surcorrection que d'exclure entièrement des dépendances des audits.

(Il faut aussi noter que Vite a un *très bon historique* en matière de maintien à jour de ses dépendances embarquées, sans vulnérabilités détectées.)

La transparence et la visibilité sont les éléments les plus importants des mécanismes d'audit de sécurité, et lancer un `npm audit` en utilisant ces outils passe à côté des dépendances réellement utilisées.

### Derrière le rideau
Une autre pratique courante (quoique *moins* flagrante) pour balayer les audits sous le tapis consiste à faire en sorte que votre **package CLI `create-`** installe les dépendances pour vous et masque commodément la sortie de l'audit lors de l'étape d'installation. Cette pratique est moins grave car elle ne *cache* pas les dépendances utilisées à une commande `npm audit` lancée indépendamment dans le projet, bien que je soutienne qu'elle n'est pas suffisamment transparente.

- `create-gatsby` utilise `npm install --no-audit`
- `create-astro`, TanStack CLI et `create-preact` n'affichent pas la sortie console
- `create-nuxt` et `ng new` (Angular) n'affichent la sortie console qu'en cas d'échec de l'installation
- `sv create` (Svelte) l'affiche momentanément mais efface le log après l'installation

Votre **gestionnaire de paquets** peut aussi avoir un parti pris sur ce point. Alors que `npm` affiche les rapports d'audit après une commande `npm install`, ni pnpm ni yarn ne le font !

### Prototype Pollution Report
Je voulais un rapport qui neutralise ces problèmes afin de comparer différents écosystèmes de frameworks, et vous pouvez en voir le résultat sur le rapport malicieusement baptisé Prototype Pollution Report.

Il se met à jour environ une fois par jour et montre l'évolution des différents écosystèmes au fil du temps.

- L'Ecosystem Scoreboard mesure *tous* les paquets non dépréciés publiés par les différents projets et adopte un parti pris : les mainteneurs doivent déprécier les paquets qu'ils ne maintiennent plus !
- Le Core-only Scoreboard mesure *uniquement* le paquet principal, ce qui me semblait suffisamment intéressant pour être présenté à part.
- Les listes complètes de paquets (avec le nombre de vulnérabilités détectées par audit) sont affichées à la fin.

## Pourquoi ça compte
Cet article rappelle qu'un résultat "0 vulnérabilité" de `npm audit` peut être un faux signal de sécurité dès qu'un framework bundle ses propres dépendances hors de `node_modules` ; pour une veille sécurité, c'est un signal fort pour auditer manuellement les dépendances embarquées des frameworks populaires plutôt que de se fier aux outils automatisés par défaut.
