---
title: "Let Your Browser Tests Heal Themselves - exe.dev blog"
date: 2026-12-31
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fblog.exe.dev%2Flazycue%3Futm_source=tldrnewsletter/1/010001a2c6ad7513-644996f9-b1ef-40b3-a658-3149183334a0-000000/gJTMPvvPq5klB3MjAiWaOanCqFBKhYtLloPm9o27ie0=452"
canonical_url: "https://blog.exe.dev/lazycue"
keywords: ["tests navigateur", "tests auto-réparants", "agents IA", "CI/CD", "Playwright", "LazyCue"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-31"]
---

## Résumé
Le blog d'exe.dev présente LazyCue, un outil où un test navigateur n'est plus un script mais une courte description en langage naturel de ce qu'il faut vérifier. Un agent la traduit au premier passage en instructions mises en cache, ensuite rejouées telles quelles. En cas d'échec en CI, une boucle agentique tente de « réparer » ce cache, puis le commite et le pousse. L'auteur affirme que cela fonctionne avec peu de renouvellement du cache, sans publier de mesure.

## Points clés
- La description en prose est l'intention du test ; les instructions navigateur ne sont qu'un produit dérivé, régénérable.
- Le cache est stocké dans `git`, ce qui suppose d'accepter que la CI modifie le dépôt qu'elle teste.
- Sur l'exemple montré, la génération prend environ 3 s et coûte à peu près 0,029 $, contre 861 ms sans appel au modèle au passage suivant.
- LazyCue s'utilise en ligne de commande ou dans le framework de test de Go, sans Node, grâce à la bibliothèque chromedp.
- Le code se trouve dans le dépôt de Shelley, sous `boldsoftware/shelley`.

## Analyse approfondie

### Le modèle n'intervient que lorsque le script casse
Le point de départ est une corvée banale. Un test Selenium, Playwright ou Cypress encode souvent des détails d'implémentation : il casse quand la page change, même si la fonction visée marche toujours. Le réflexe est alors de coller l'erreur dans un agent et de commiter sa correction sans trop la lire. L'auteur en tire la conséquence : puisque l'agent fait déjà la réparation, autant l'intégrer à l'exécution des tests.

Le mécanisme évite de confier chaque exécution à un modèle. L'exemple demande de visiter la page `/sharing-with-agents` d'un blog et d'y vérifier la présence d'une vidéo YouTube intégrée. L'agent en tire deux instructions, appelées « cues » : naviguer vers l'adresse, puis attendre qu'un cadre `iframe` pointant vers YouTube soit visible. La première exécution consomme 7 175 tokens en entrée et 120 en sortie, et l'agent occupe la quasi-totalité des 3 secondes. La seconde rejoue les deux instructions sans lui. En régime normal, le test reste donc un script déterministe, au coût d'un script.

Ces chiffres portent sur un cas minimal de deux étapes. Ils ne disent rien du coût, de la durée ou du taux de réussite sur un parcours avec authentification, formulaires et états intermédiaires, précisément là où les tests navigateur deviennent pénibles. La CI doit aussi disposer d'une clé d'API, et son résultat dépend alors, les jours d'échec, d'un service externe.

### Réparer un test, ce n'est pas reformater du code
Pour justifier que la CI réécrive l'arbre qu'elle teste, l'auteur invoque un précédent maison : leur file de fusion y applique le formatage depuis près de deux ans. L'analogie est fragile. Un formateur est censé ne rien changer au comportement du code ; une réparation change ce qui est vérifié.

Or un échec de test peut signifier deux choses : l'interface a évolué normalement, ou elle est cassée. Un agent chargé de faire repasser le test au vert risque de traiter le second cas comme le premier. Dans l'exemple, si la vidéo disparaissait au profit d'un simple lien, une réparation complaisante pourrait se contenter de vérifier ce lien. La description en prose sert de garde-fou, puisqu'elle parle d'une vidéo intégrée, mais son respect repose sur le jugement du modèle. Plus elle est vague, plus la marge est grande. Ce scénario est une déduction : le billet ne rapporte aucun cas de ce genre, mais il ne décrit pas non plus comment la boucle distingue une régression d'un changement légitime, ni qui relit le commit poussé. La même question vaut pour un échec intermittent, un chargement trop lent par exemple, qui pourrait faire réécrire un cache pourtant correct.

Une [fiche du 10 octobre sur les portes de contrôle pour le code écrit par des agents](https://allienne.fr/le-veilleur/fiches/2026-10-10-don-t-merge-what-you-didn-t-run-a-test-gate-for-agent-written-code-runtime/) décrivait le risque d'un agent qui affaiblit une assertion pour passer, et recommandait de rejouer les anciens tests sur le nouveau code, la décision revenant à un humain en cas d'échec. LazyCue automatise le mouvement inverse : l'ancien test qui échoue est remplacé. Une équipe qui l'adopte a donc intérêt à traiter chaque modification du cache comme un changement à relire. Le stockage dans `git` s'y prête, puisque la réparation laisse une trace, à condition que quelqu'un la regarde avant la fusion.

### Une confiance qui repose sur le ressenti
À la question de savoir si cela marche, la réponse tient à un retour d'usage de l'auteur sur son propre outil : oui, et le cache bouge peu. Aucun nombre de tests, aucune fréquence de réparation, aucun décompte des réparations erronées ou abandonnées. Un faible renouvellement du cache est rassurant sur le coût, mais ne prouve pas que les rares réécritures étaient justes.

L'auteur concède en revanche qu'avec la montée du développement par agents, il sent moins bien quels tests comptent et échouent pour de bonnes raisons. L'aveu vise les tests en général, LazyCue n'y faisant pas exception selon lui. Il pèse pourtant davantage quand le test peut se réécrire seul. L'idée paraît surtout adaptée à des vérifications de fumée, dont l'intention tient en une phrase sans ambiguïté. Pour un parcours critique, paiement ou contrôle d'accès, un échec qui bloque reste une information qu'il serait coûteux de voir absorbée.

## Pourquoi ça compte
LazyCue illustre une architecture à suivre pour les tests assistés par IA : une intention en langage naturel, un script en cache, et le modèle appelé seulement en cas de rupture. La question à surveiller est le contrôle des réparations, car un test qui s'adapte seul peut aussi cesser de protéger sans bruit.
