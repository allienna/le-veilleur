---
title: "How note inc. boosted modern web guideline adherence from 61% to 94% using Modern Web Guidance | Blog | Chrome for Developers"
date: 2026-12-05
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fdeveloper.chrome.com%2Fblog%2Fmwg-with-internal-component%3Futm_source=tldrdev/1/010001a240fbb93d-47baca6c-7a66-4f52-b55e-3768e6c35cf9-000000/Vp4Gxtmao2DaqGeEO1ffGKueDv5gNfgnZy5mU8mlD-E=452"
keywords: ["assistants IA", "standards web", "Next.js", "design system", "AGENTS.md", "CSS moderne"]
theme: "Software"
tone: "research"
used_in: ["2026-12-05"]
---

## Résumé
note inc., l'une des plus grandes plateformes de création et de médias du Japon (plus de 90 millions d'utilisateurs actifs mensuels), a évalué l'impact de "Modern Web Guidance" de Google — un ensemble de skills qui injectent l'expertise des standards web dans les agents de codage IA — sur sa base de code Next.js/React. Sur 180 runs couvrant six scénarios d'UI réels, l'adhésion aux standards web mesurée sur 19 critères est passée de 61% sans guidance à 94% avec guidance explicite, les agents remplaçant du JavaScript personnalisé par des API natives du navigateur (animations CSS pilotées par le défilement, `<details>`, `fetchpriority`, `content-visibility`). note a résolu la friction avec sa bibliothèque de composants interne `note-ui` en instaurant, dans son fichier `AGENTS.md`, une hiérarchie de règles qui priorise les composants internes et ne mobilise Modern Web Guidance que là où `note-ui` ne couvre pas le besoin.

## Points clés
- Étude comparative menée par note inc. sur 180 runs, deux agents de codage IA commerciaux, six scénarios d'UI, et trois conditions : sans guidance, avec guidance implicite (disponible dans le repository) et avec guidance explicite (prompt dédié).
- L'adhésion aux 19 critères de standards web (DOM rendu, CSS calculé, mise en page), vérifiée par tests automatisés sur navigateurs Chromium et WebKit, progresse de 61% à 94% avec la guidance explicite.
- Sans guidance, les agents génèrent du JS sur mesure (écouteurs de scroll, gestion d'état manuelle) ; avec guidance, ils adoptent des fonctionnalités natives déclaratives (CSS scroll-driven animations, `<details hidden="until-found">`, `fetchpriority`, `content-visibility`).
- Une instruction explicite et inconditionnelle pousse les agents à préférer des éléments HTML natifs même quand un composant `note-ui` équivalent existe déjà — un risque pour la cohérence du design system.
- La solution retenue : une hiérarchie de règles dans `AGENTS.md` (priorité à `note-ui`, recours à Modern Web Guidance en complément, respect des props/attributs du composant en cas de conflit).

## Analyse approfondie
### Contexte : moderniser l'architecture frontend avec les standards web

note inc. est l'une des plus grandes plateformes de création et de médias du Japon, servant plus de 90 millions d'utilisateurs actifs mensuels. Dans le cadre d'un effort continu de modernisation de son frontend, les applications web de note sont construites avec Next.js et React.

L'équipe d'ingénierie frontend a intégré des assistants de codage IA dans son flux de développement. Pour aider ces outils à générer du code moderne et conforme aux standards, note a introduit Modern Web Guidance de Google, un ensemble de skills qui intègrent directement l'expertise de la plateforme web, les bonnes pratiques et les données de compatibilité navigateur dans les agents de codage.

Pour évaluer l'impact de Modern Web Guidance sur le code généré dans leur base de code Next.js et déterminer comment l'intégrer à leur bibliothèque de composants interne (`note-ui`), note a mené une évaluation comparative structurée sur six scénarios d'UI réels.

### Le défi : coordonner les composants internes avec les standards web

note maintient `note-ui`, une bibliothèque de composants React interne fournissant des éléments cohérents avec la marque et accessibles, tels que des dialogues, des tooltips, des accordéons et des champs de formulaire. Les directives de l'équipe précisent d'utiliser `note-ui` pour maintenir la cohérence visuelle et les standards d'accessibilité sur l'ensemble de la plateforme.

L'équipe frontend de note souhaitait déterminer où Modern Web Guidance apporte le plus grand bénéfice architectural, et comment coordonner au mieux les standards web avec leur bibliothèque de composants existante.

### Le dispositif d'évaluation

note a mené une étude comparative sur des clones de leur base de code Next.js de production, sur six tâches d'UI réelles, en comparant trois conditions :

1. Sans guidance : les outils IA fonctionnant sans Modern Web Guidance.
2. Avec guidance explicite : les outils IA équipés de Modern Web Guidance et explicitement invités à la consulter.
3. Avec guidance implicite : Modern Web Guidance disponible dans le repository sans mention explicite dans le prompt.

Les six tâches ont été catégorisées selon leur relation avec la bibliothèque de composants interne de note :

- **Tâches couvertes par `note-ui`** : boîte de dialogue de confirmation de suppression.
- **Tâches hors du périmètre de `note-ui`** : en-tête qui se réduit au défilement (scroll-shrinking header), optimisations de vitesse de la page d'article.
- **Tâches partiellement couvertes par `note-ui`** : accordéon de FAQ (nécessitant un comportement d'ouverture unique et une capacité de recherche dans la page), tooltips de profil utilisateur enrichis, formulaires d'inscription des membres.

Les implémentations ont été vérifiées non seulement par analyse statique du code, mais aussi par inspection du DOM rendu et des propriétés CSS dans des tests automatisés sur navigateurs Chromium et WebKit.

Voici les six scénarios d'UI et les critères fonctionnels sur lesquels note les a évalués.

### Principaux constats : où Modern Web Guidance a le plus d'impact

Pour mesurer l'impact réel de Modern Web Guidance, note a exécuté une évaluation structurée sur 180 runs, sur des clones de son repository Next.js de production. Ils ont évalué deux agents de codage IA commerciaux de pointe sur six scénarios d'UI, selon trois conditions : sans guidance, avec guidance non sollicitée (skill disponible au niveau du repository) et avec prompt explicite.

Des suites de tests automatisées ont vérifié le DOM rendu, la mise en page et les propriétés CSS calculées dans des environnements de navigateurs headless Chromium et WebKit, par rapport à 19 critères définis dans les standards web modernes.

#### Adhésion aux standards web selon la condition d'évaluation

#### 1. Améliorations architecturales et de performance

Modern Web Guidance s'est révélé être un complément puissant à l'architecture existante de note. Tandis que la bibliothèque de composants `note-ui` maintenait la cohérence de marque pour les éléments d'UI standards, Modern Web Guidance a permis aux outils IA de gérer des comportements interactifs complexes et des optimisations de performance en utilisant les API natives du navigateur.

Sans guidance, les outils IA généraient fréquemment des écouteurs d'événements JavaScript personnalisés, de la gestion d'état manuelle et un chargement d'assets ad hoc. Avec Modern Web Guidance, les outils adoptaient systématiquement des fonctionnalités natives déclaratives et renforçaient les bonnes pratiques critiques de performance.

#### Impact de l'adoption des standards web modernes par rapport à une implémentation non guidée

L'impact de Modern Web Guidance sur votre base de code varie selon les prompts et les fonctionnalités utilisées. Pour un exemple concret, voici comment les écouteurs de défilement JavaScript impératifs pour l'en-tête ont été remplacés par des animations CSS pilotées par le défilement natives.

```
/* Avec Modern Web Guidance : animation CSS pilotée par le défilement (extrait, CSS Modules) */
.header {
  --shrink-progress: 0;
  --shrink-distance: calc(var(--header-max-height) - var(--header-min-height));
  position: fixed;
  inset: 0 0 auto;
  /* Sans support, un fallback JS met à jour --shrink-progress */
  height: calc(var(--header-max-height) - var(--shrink-distance) * var(--shrink-progress));
}
/* L'ombre apparaît uniquement via l'opacité */
.header::after {
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  box-shadow: var(--elevation-4);
  opacity: var(--shrink-progress);
}
@supports ((animation-timeline: scroll()) and (animation-range: 0% 100%)) {
  .header,
  .header::after,
  .logo {
    animation-duration: auto;
    animation-timing-function: linear;
    animation-fill-mode: both;
    animation-timeline: scroll(block root);
    animation-range: 0px var(--shrink-distance);
  }
  .header { animation-name: header-shrink; }
  .header::after { animation-name: header-shadow; }
  .logo { animation-name: logo-shrink; }
}
@media (prefers-reduced-motion: reduce) {
  .header,
  .header::after,
  .logo {
    animation-timing-function: steps(1, end);
  }
}
@keyframes header-shrink { to { height: var(--header-min-height); } }
@keyframes header-shadow { to { opacity: 1; } }
@keyframes logo-shrink   { to { transform: scale(0.5); } }
```

#### 2. Établir la bonne frontière opérationnelle pour les design systems internes

L'évaluation a également mis en lumière la façon dont les outils de codage IA interprètent les instructions. Lorsque les outils recevaient une instruction explicite et inconditionnelle de suivre la guidance web, ils sélectionnaient naturellement des éléments HTML natifs (comme `<dialog>` ou `<input>` natifs), même lorsqu'un composant `note-ui` préexistant était disponible.

note a constaté que la solution est simple : plutôt que de traiter la guidance web comme un interrupteur tout-ou-rien, les équipes obtiennent le meilleur résultat en établissant une **hiérarchie de règles** claire dans les instructions du repository (comme `AGENTS.md`).

### La décision : une structure de règles hiérarchique dans `AGENTS.md`

Sur la base des résultats de l'évaluation, note a établi une règle systématique dans les directives de son repository (`AGENTS.md`) pour guider les développeurs et les outils IA :

```
## Composants d'UI et Modern Web Guidance
Lors de la création d'une UI, respectez cet ordre de priorité. Cela s'applique même si le skill `modern-web-guidance` se présente comme obligatoire pour toutes les tâches HTML/CSS et JavaScript côté client.
1. **Priorité à noteui** : pour les éléments d'UI déjà fournis par noteui (dialogues, toasts, boutons, champs de formulaire, popovers, etc.), utilisez ces composants et respectez les conventions existantes (comme `useDialogState` et react-hook-form). Dans les applications, importez-les via `@/ui/noteui`. Ne remplacez pas un composant disponible par un élément HTML natif (comme `<dialog>` ou un simple `<input>`) simplement parce que Modern Web Guidance le recommande.
2. **Utilisez Modern Web Guidance là où noteui montre ses limites** : pour les fonctionnalités que noteui ne couvre pas ou les exigences qu'il ne peut pas satisfaire, consultez le skill `modern-web-guidance` avant d'écrire du HTML, du CSS ou du JavaScript côté client. Par exemple :
   - Effets liés au défilement : utilisez les animations CSS pilotées par le défilement plutôt que des écouteurs d'événements de scroll.
   - Divulgation exclusive ou recherchable dans la page : utilisez `<details name="...">` et `hidden="until-found"`.
   - Core Web Vitals : utilisez `fetchpriority` pour les images LCP et `content-visibility` pour le contenu hors écran.
   - Attributs de formulaire : transmettez des attributs comme `autocomplete` et le `type` de l'input via les props du composant de champ.
3. **Priorité aux composants existants en cas de conflit avec les recommandations** : n'appliquez Modern Web Guidance qu'au travers des props et attributs pris en charge par le composant. Pour les champs de formulaire noteui, affichez les erreurs de validation via les mécanismes intégrés du composant (`validationState` / `errorMessage`, ou `HelpText` avec `aria-describedby`) plutôt que via des éléments d'alerte personnalisés.
```

En définissant cette hiérarchie :

- **La cohérence de l'UI existante est préservée** : les dialogues et formulaires standards continuent d'utiliser `note-ui`.
- **Le JavaScript personnalisé est éliminé** : les nouveaux comportements interactifs et animations s'appuient sur les capacités natives du navigateur.
- **La qualité du code est standardisée** : les outils de développement suivent automatiquement les standards web modernes là où cela compte le plus.

### Enseignements pour les équipes d'ingénierie

- **Utilisez les fonctionnalités de la plateforme moderne là où le design system s'arrête** : les bibliothèques de composants excellent pour les éléments d'UI de marque, mais les navigateurs modernes offrent de puissantes capacités natives pour le défilement, les popovers et les priorités de chargement. Modern Web Guidance aide les outils de développement à adopter ces capacités natives plutôt que d'écrire du JavaScript personnalisé.
- **Définissez une hiérarchie de priorité claire** : dans les bases de code disposant déjà d'une bibliothèque de composants, l'ajout d'un ordre de priorité concis dans les fichiers du repository (comme AGENTS.md) garantit que les outils respectent votre design system tout en adoptant les standards web modernes.
- **Vérifiez dans de vrais environnements de navigateur** : tester le rendu dans des navigateurs automatisés fournit un retour immédiat sur la façon dont le CSS et le HTML modernes interagissent avec des bundlers et environnements de framework spécifiques.

## Pourquoi ça compte
Ce cas pratique montre concrètement comment encadrer des agents de codage IA via des règles hiérarchiques dans `AGENTS.md` pour concilier standards web modernes et design system interne, un patron réutilisable pour toute équipe qui outille ses assistants IA en entreprise.
