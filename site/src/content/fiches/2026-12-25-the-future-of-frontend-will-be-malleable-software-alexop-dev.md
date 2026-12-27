---
title: "The future of frontend will be malleable software | alexop.dev"
date: 2026-12-25
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Falexop.dev%2Fposts%2Fthe-future-of-frontends%2F%3Futm_source=tldrnewsletter/1/010001a2a7d0f512-7d69632e-3012-4b15-b30a-70b4a0b436f5-000000/2BWETYH0F-w8oSCfMWNO3DdqIeQ75ok4WakeQymf2aI=452"
canonical_url: "https://alexop.dev/posts/the-future-of-frontends/"
authors: ["alexop.dev"]
keywords: ["logiciel malléable", "frontend", "agents de code", "Claude Code", "software factory", "développement produit"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-25"]
---

## Résumé

L'auteur soutient que l'avenir du frontend passe par le logiciel malléable : des applications que les utilisateurs et les équipes métier peuvent modifier pendant qu'ils s'en servent. Il l'illustre avec Shop Studio, une application Vue qui permet de cliquer sur un élément d'une boutique en ligne, de demander un changement à Claude Code et de le prévisualiser, chaque proposition étant isolée dans son propre Git worktree. Des vérifications automatiques (types, design tokens, tests Playwright) encadrent les changements avant l'ouverture d'une pull request en brouillon, que seul un développeur peut fusionner. Elles ne détectent toutefois pas forcément les erreurs de logique métier, comme un prix au litre calculé à partir du mauvais prix.

## Points clés

- Le logiciel malléable permet de changer le fonctionnement d'un outil en cours d'utilisation, pour l'équipe (mode édition privé) comme pour le client (vues personnelles), ce qui pose la question des parties modifiables de l'application.
- Shop Studio relie un clic dans une iframe à un composant Vue grâce à un plugin Vite, puis confie la modification à Claude Code dans un Git worktree dédié.
- Une « software factory » impose les mêmes contrôles à tous les auteurs de prompts : vérification de types, design tokens, réutilisation des composants, tests Playwright et une seule tentative de correction automatique.
- Les contrôles techniques ne remplacent pas la validation métier : 18,65 € et 14,65 € le litre passent tous deux le type check, d'où l'intérêt de transformer ces cas en tests.
- Pour l'hébergement, l'auteur propose une session Amazon Bedrock AgentCore par proposition, avec Vite, un proxy côté serveur et une PR en brouillon.
- Le gain de productivité viendrait surtout du raccourcissement du chemin entre la personne qui détient le contexte client et un changement fonctionnel.

## Analyse approfondie

Construiriez-vous une fonctionnalité si vous saviez qu'une seule personne l'utiliserait ?

Et si cette personne, c'était moi, et que j'étais ravi de la construire moi-même ?

Je repense sans cesse à la conférence de Maggie Appleton à Local-First Conf, à Berlin, en 2024. L'un de mes exemples préférés de ce qu'elle appelle le « home-cooked software » (logiciel fait maison) est une application que Robin Sloan a construite pour que sa famille puisse s'envoyer de courtes vidéos.

J'ai construit ma propre application d'écriture. Pendant que j'y rédigeais mon premier article, j'avais déjà une liste de choses que je voulais modifier.

Je pouvais ouvrir le code et les changer. Mais que se passe-t-il si j'aime l'application que j'utilisais déjà et que je ne veux changer qu'une seule chose ?

C'est ce que j'aime dans le logiciel malléable. Je peux changer la façon dont un outil fonctionne pendant que je l'utilise, même si le développeur n'a jamais pensé à ajouter un réglage pour cela.

### Deux directions

Je vois cela évoluer dans deux directions.

Vous connaissez sans doute quelqu'un qui construit des tableurs d'une complexité ridicule que la moitié de l'entreprise finit par utiliser.

Maggie appelle ces personnes des « barefoot developers » (développeurs aux pieds nus). Elles aiment résoudre les problèmes des gens qui les entourent. Elles ne veulent pas nécessairement devenir des programmeurs professionnels.

Imaginons que nous gérions une boutique en ligne. Une personne du support reçoit sans arrêt la même question sur nos prix et a une idée pour les afficher autrement.

Je peux ouvrir le dépôt, lancer Claude Code et essayer son idée. Pourquoi devrait-elle m'attendre ? Elle a déjà la boutique ouverte.

Je pense que la plupart des boutiques en ligne et des produits SaaS auront un mode édition privé pour leurs équipes. Imaginez quelque chose comme Lovable à l'intérieur de la boutique elle-même.

La personne du support pourrait cliquer sur un prix et décrire le changement. Un designer pourrait essayer une autre mise en page. Un business analyst pourrait vérifier comment cela fonctionne avec nos promotions. Ensuite, nous pourrions décider ensemble de le mettre en production ou non.

Ce que je pourrais faire en tant que client m'intéresse encore plus.

Disons que je m'entraîne dans deux salles de sport. Les deux ont une presse à cuisses. Sur l'une des machines, je peux déplacer beaucoup plus de poids que sur l'autre.

Mon application de suivi d'entraînement me montre ce que j'ai soulevé la dernière fois. Le problème, c'est que la dernière fois, j'étais dans l'autre salle.

J'aimerais expliquer à l'application ce que j'entends par « la dernière fois » :

> Quand j'enregistre une presse à cuisses, montre-moi ma dernière série sur cette machine. Pour les exercices à la barre, montre-moi ma dernière série quelle que soit la salle.

Je doute que cela remonte très haut dans le backlog de l'équipe. Et pourquoi devrait-il y passer ?

L'application possède déjà mon historique d'entraînement. Laissez-moi lui dire quelle machine j'utilise et enregistrer cette comparaison pour ma prochaine séance.

Même dans une boutique en ligne, j'aimerais construire ma propre vue des produits que j'achète régulièrement. Je pourrais les trier selon l'évolution de leur prix depuis ma dernière commande. En revanche, je ne devrais pas pouvoir changer ce que la boutique me facture.

C'est une question à laquelle, je pense, nous devrons répondre en tant que développeurs frontend : quelles parties de l'application les gens peuvent-ils modifier pour eux-mêmes ?

### Shop Studio

J'ai construit Shop Studio pour voir jusqu'où une personne du support pouvait aller sans ouvrir un terminal.

Dans ma boutique d'exemple, une canette de soda à l'orange de 330 ml coûte 1,89 €. Une canette de bière de 500 ml coûte 2,49 €. Laquelle est la moins chère au litre ?

J'ai cliqué sur 1,89 € et saisi ma demande.

Puis j'ai basculé l'aperçu en mode mobile.

Le soda à l'orange coûte 5,73 € le litre. La bière coûte 4,98 €.

J'ai cliqué sur un seul prix et Claude a modifié toutes les fiches produit. Je n'ai pas eu besoin de savoir qu'il existait un composant Vue appelé `ProductCard.vue`.

La dernière phrase de mon prompt était celle que je voulais vérifier moi-même :

> Utilise le prix soldé pour les offres.

Une bouteille de vin de 750 ml coûtait auparavant 13,99 €. Elle coûte désormais 10,99 €. Si Claude avait utilisé l'ancien prix, la fiche indiquerait 18,65 € le litre. Elle indique 14,65 €.

Les deux chiffres paraissent raisonnables. Les deux passent le type check.

C'est là que j'aimerais que notre business analyst fasse un essai. Quel prix devons-nous afficher si la remise ne s'applique qu'à l'achat de six bouteilles ?

J'appelle Shop Studio un « custom UI harness » (harnais d'interface sur mesure). C'est une application Vue qui me permet de désigner un élément de la boutique, de demander à Claude Code de le modifier et d'essayer le résultat.

### Du clic au composant

Comment Claude passe-t-il d'un clic sur 1,89 € à `ProductCard.vue` ?

J'exécute la boutique dans une iframe. Un plugin Vite injecte un inspecteur dans l'aperçu. Quand je sélectionne le prix, l'inspecteur part de l'élément sur lequel j'ai cliqué et remonte le DOM. À chaque étape, il cherche un nom de fichier Vue.

```
const file = node.__vueParentComponent?.type?.__file
if (file) files.push(file.split('/').pop())
```

Oui, j'utilise ici un mécanisme interne de Vue. Si Vue cesse d'exposer `__file`, je perds les indications de noms de fichiers. La boutique elle-même n'en dépend pas.

L'inspecteur renvoie les noms de fichiers à l'éditeur, avec le libellé de l'élément, la route, la largeur du viewport et le chemin dans le DOM.

Je ne voudrais pas qu'un clic décide quel fichier Claude modifie. La boutique utilise un composant partagé `UiPrice`. Si nous y ajoutions le calcul, il faudrait décider ce que signifie un prix au litre pour le total d'un panier.

Claude a modifié un seul fichier, `ProductCard.vue`. Il a ajouté le prix au litre sous `UiPrice` et n'a pas touché au composant partagé.

Chaque proposition dispose de son propre Git worktree. Claude y modifie les fichiers et Vite met à jour mon aperçu. Les clients voient toujours la boutique d'origine.

### La version hébergée

Pour cette démo, j'ai exécuté Shop Studio en local avec mon propre abonnement Claude Code. Une personne du support ne devrait pas avoir besoin que mon ordinateur portable soit allumé.

Voici comment je construirais la version hébergée. Imaginez que vous êtes dans la boutique, en train de répondre à la question d'un client. Vous passez en mode édition, cliquez sur 1,89 € et demandez à la boutique d'afficher le prix au litre.

Je donnerais à chaque proposition sa propre session Amazon Bedrock AgentCore. À l'intérieur, Claude Code récupérerait une copie du dépôt GitHub de la boutique et utiliserait le compte AWS de l'entreprise pour appeler Claude via Bedrock.

J'exécuterais Vite dans cette même session. C'est ce que j'aime dans cet exemple AWS. Le navigateur charge la boutique depuis Vite. Quand Claude enregistre `ProductCard.vue`, Vite indique au navigateur ce qui a changé via un WebSocket. L'aperçu se met à jour et vous pouvez continuer à l'utiliser.

La démo AWS exécute un proxy sur votre ordinateur. Je placerais plutôt ce proxy sur notre serveur. Il vérifierait qui peut accéder à l'aperçu et transmettrait à la fois les requêtes de pages et la connexion WebSocket. Vous n'auriez besoin que de votre navigateur.

Une fois que les vérifications passent et que l'aperçu vous convient, vous cliquez sur **Send to developer** (Envoyer à un développeur). Shop Studio pousserait la révision exacte que vous avez essayée sur une nouvelle branche et ouvrirait une PR en brouillon. Les clients verraient toujours la boutique d'origine.

AWS propose deux exemples que vous pouvez essayer sur GitHub. L'un montre comment prévisualiser une application en cours d'exécution pendant que l'agent la modifie. L'autre montre comment Claude Code récupère un dépôt, lance les tests et ouvre une pull request.

### La software factory

Je peux casser le panier avec un prompt aussi facilement qu'une personne du support.

Chaque changement doit donc passer par le même pipeline, quel que soit l'auteur du prompt.

C'est là qu'intervient la « software factory » (usine logicielle). En tant que développeurs, nous inscrivons nos règles dans la base de code. Personne ne devrait avoir à penser à ajouter « lance les tests, s'il te plaît » à son prompt.

Voici ce qui se passe dans Shop Studio avant que je puisse envoyer un changement à un développeur :

1. Pendant que Claude modifie la boutique, il peut inspecter l'aperçu et lancer lui-même le vérificateur de types TypeScript. Il ne peut pas modifier les vérifications qui décident si le changement est accepté.
2. Shop Studio vérifie le commit de manière indépendante. Il relance le vérificateur de types, contrôle les design tokens et la réutilisation des composants, et effectue le rendu des exemples du design system.
3. Playwright essaie la boutique comme un client. Il ajoute une bière au panier et vérifie que le compteur augmente. Il recherche « Pale Ale » et s'assure que la Helles Lager disparaît. Il vérifie aussi l'absence de débordement horizontal et de noms accessibles manquants sur les contrôles.
4. Si le changement fait échouer une vérification, Studio renvoie l'erreur à Claude. Claude a droit à une tentative pour la corriger. Studio relance les vérifications. Si elles échouent toujours, je ne peux pas envoyer le changement.

Playwright exécute la boutique avant et après le changement, en 1440 et 390 pixels de large. C'est de là que viennent les quatre captures d'écran de ma pull request en brouillon.

Le commit que j'approuve doit être celui qui a passé les vérifications. Si je demande à Claude un petit changement supplémentaire, nous devons aussi vérifier cette version.

Regardez la case non cochée à côté du vin. Les six vérifications ont réussi, mais aucune n'aurait détecté un affichage à 18,65 € le litre au lieu de 14,65 €.

Pour une boutique en production, j'ajouterais au pipeline le linting et la suite de tests complète du projet. Je transformerais aussi cette case à cocher en test :

- Effectuer le rendu de la fiche produit d'une bouteille de 750 ml qui coûte normalement 13,99 €.
- La mettre en promotion à 10,99 €.
- Vérifier que la fiche affiche 14,65 € le litre.

Désormais, la prochaine personne qui modifiera l'affichage des prix pourra oublier cette bouteille en particulier. Le test s'exécutera quand même.

Au moment où j'ai ouvert la PR, `main` avait trois commits d'avance. Je relancerais les vérifications en incluant ces changements avant de fusionner.

Aujourd'hui, un développeur peut commenter la PR et je verrai ses retours dans Shop Studio. Il peut aussi reprendre la branche. Seul un développeur peut la fusionner.

Je pense que nous finirons par ne plus lire chaque diff pour des changements de ce type. C'est un peu drôle d'écrire cela après avoir construit un outil qui ouvre des pull requests.

Pour la boutique en ligne, nous devons encore nous mettre d'accord sur le prix à afficher, car tous les clients le verront.

Pour mon suivi d'entraînement, je n'ai besoin de l'accord de personne. Je veux simplement aller à la salle demain et voir ce que j'ai soulevé sur cette machine la dernière fois.

### Du ticket à la conversation

Disons que je peux désormais implémenter le prix au litre en cinq minutes. Combien de temps le ticket a-t-il mis pour m'arriver ?

Si nous travaillons encore comme en 2025, une personne du métier parle à un client, puis s'assoit avec un designer. Ils font des allers-retours sur une maquette. Quelqu'un rédige un ticket. Nous en discutons en refinement et je finis par le prendre.

Je peux terminer le ticket en cinq minutes et le client peut quand même attendre deux semaines.

Ce qui me dérange encore plus, c'est tout ce que nous perdons en chemin. Quand le ticket m'arrive, il dit peut-être : « Afficher le prix au litre. »

Mais imaginez que le client ait demandé : « Est-ce que je dois acheter six bouteilles pour avoir ce prix ? »

La personne qui a pris cet appel sait pourquoi le client était perdu. Elle sait probablement quelles autres promotions posent le même problème. J'adorerais qu'elle puisse essayer un changement pendant qu'elle a encore cette page produit ouverte.

La première fois que nous nous asseyons ensemble, elle peut me montrer la boutique :

> J'ai essayé ça hier. Ça marche pour les bouteilles à l'unité. Qu'est-ce qu'on fait pour le pack de six ?

En tant que développeur frontend, je veux construire les outils qui permettent à n'importe qui dans l'équipe de faire cela. C'est aussi pourquoi je tiens tant à la software factory. La personne du support ne devrait pas avoir besoin de savoir quels tests lancer ni comment obtenir un aperçu privé.

Je pense que nous ne verrons d'énormes gains de productivité que lorsque la personne qui détient le plus de contexte pourra passer directement d'une conversation avec un client à un changement fonctionnel.

## Pourquoi ça compte

L'article donne un exemple concret d'ouverture du développement aux profils non techniques grâce aux agents de code, avec une architecture et des garde-fous réutilisables. Il rappelle aussi que les vérifications automatiques ne garantissent pas la justesse métier, un point clé pour les équipes qui envisagent ce modèle.
