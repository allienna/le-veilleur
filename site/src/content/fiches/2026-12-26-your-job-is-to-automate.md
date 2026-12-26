---
title: "Your job is to automate"
date: 2026-12-26
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fflaviocopes.com%2Fyour-job-is-to-automate%2F%3Futm_source=tldrnewsletter/1/010001a2acf30865-73cb6ac5-2dc4-426b-8a0c-28c83d8e3b00-000000/X1YNxrhpHppDQc5Vmdfz5FRBxjLSTIR9MlL6oaWCaX8=452"
canonical_url: "https://flaviocopes.com/your-job-is-to-automate/"
authors: ["Flavio Copes"]
keywords: ["automatisation", "agents de codage", "scripts", "productivité des développeurs", "garde-fous humains"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-26"]
---

## Résumé
Flavio Copes soutient que le métier de développeur consiste avant tout à automatiser, y compris ses propres corvées, trop souvent laissées à la main. Selon ce billet, les agents de codage ont fait chuter le coût d'un petit script : ce qui prenait un après-midi se décrit, se génère et se teste en une dizaine de minutes. L'auteur recommande toutefois d'exécuter d'abord la tâche à la main trois ou quatre fois, et de garder une validation humaine devant les actions irréversibles.

## Points clés
- Une corvée de cinq minutes répétée 80 fois coûte près de sept heures, sans compter les erreurs dues à la fatigue.
- Les agents de codage abaissent le seuil de rentabilité : l'auteur transforme en commande ou en hook toute séquence répétée trois fois dans une semaine.
- La valeur d'un développeur tient à sa capacité à repérer un processus désordonné, à le fiabiliser et à en assumer l'exécution.
- Automatiser trop tôt produit plus vite des résultats faux, faute de connaître les cas particuliers.
- Les tâches uniques ne méritent pas de pipeline, et les actions qui dépensent de l'argent, écrivent à des clients ou touchent une base de production sans retour arrière exigent un contrôle humain.

## Analyse approfondie

### Le raisonnement
Le billet part d'un paradoxe : les développeurs automatisent depuis des décennies le travail des autres (prise de commande, facturation, déploiement), mais traitent leurs propres routines à la main. Exporter un CSV et nettoyer deux colonnes, redimensionner des images, lancer quatre commandes pour diagnostiquer une tâche de fond bloquée : chaque fois, cinq minutes manuelles semblent préférables à une heure de script.

Ce calcul échoue parce qu'il ne regarde qu'une occurrence. À la perte de temps s'ajoutent deux coûts moins visibles. Le premier est l'erreur : au soixante-quatrième passage, une étape sautée peut coûter un après-midi. Le second est l'évitement : une opération pénible est repoussée, qu'il s'agisse de livrer un petit correctif ou de lancer une vérification. L'argument le plus fort du texte est là. Une commande unique ne fait pas que gagner du temps, elle change la fréquence à laquelle une bonne pratique est suivie.

Les agents de codage ajoutent un changement d'échelle. Avec les chiffres du billet, une déduction simple s'impose : à une heure de développement, le script était amorti après douze exécutions ; à dix minutes, il l'est après deux. Le rôle du développeur passe alors de l'exécution d'une liste à la conception du système, au contrôle de ses sorties et au traitement des cas limites.

L'auteur répond aussi à la peur de se rendre inutile. Celui dont l'apport principal est de répéter des étapes bien comprises occupe déjà un poste en sursis. La responsabilité du processus, elle, demeure, comme lors du passage à l'intégration continue. S'y ajoute le jugement : choisir quoi construire, écouter un utilisateur, tracer les limites de sécurité des outils.

### Ce que vaut l'argument
Il s'agit d'une opinion nourrie par une pratique personnelle, sans mesure. L'arithmétique des sept heures est juste, mais elle montre surtout que l'automatisation était déjà rentable avant les agents pour une tâche répétée 80 fois. L'affirmation selon laquelle une routine devenue commande est exécutée dix fois plus souvent n'est étayée par aucune donnée. Les dix minutes pour obtenir un script testé sur de vrais fichiers sont plausibles pour un petit utilitaire, moins pour un enchaînement qui touche des API, des droits d'accès et des environnements partagés.

La principale lacune concerne l'après. Le billet évoque la correction des cas limites et la responsabilité de l'exécution, mais ne chiffre pas l'entretien : une API qui change, un script que seul son auteur comprend, une collection de hooks que personne n'inventorie. Le seuil de deux exécutions vaut donc pour l'écriture, pas pour la durée de vie de l'outil. Pour une équipe, un script partagé demande un dépôt, un propriétaire et une alerte en cas d'échec.

### L'angle mort des compétences
La règle « à la main d'abord » est la partie la plus utile. Fuseaux horaires divergents, dossiers contenant des espaces, cache qui met dix secondes à se vider : ces détails n'apparaissent qu'à l'usage. Elle ne règle cependant que la connaissance au moment d'écrire le script, pas son érosion ensuite. Le 21 décembre, [un ancien SRE alertait sur ce point](https://allienne.fr/le-veilleur/fiches/2026-12-21-ai-handles-incidents-engineers-lose-touch-with-their-systems/) à propos des incidents : lorsque l'IA traite les cas de routine, les ingénieurs perdent l'entraînement qui leur permettait d'affronter les cas complexes, d'où sa proposition de simulations et de chaos engineering. L'idée que chaque couche automatisée libère du temps pour la suivante est donc incomplète : une équipe peut aussi perdre la compréhension de la couche quittée.

### Savoir s'arrêter
Le critère proposé pour les garde-fous est opérationnel : la réversibilité. Un mauvais diff se jette et se relit après coup ; un e-mail envoyé à de vrais clients ne se rattrape pas. L'auteur ajoute qu'une automatisation planifiée doit rester silencieuse quand tout va bien et ne solliciter un humain que lorsqu'un jugement est nécessaire. La mise en garde contre l'agitation pour elle-même trouve un écho à grande échelle : le 18 décembre, [un article sur les essaims d'agents d'Anthropic](https://allienne.fr/le-veilleur/fiches/2026-12-18-ai-agents-are-running-into-a-busywork-problem-techcrunch/) rapportait qu'une équipe d'agents s'était fabriqué sa propre bureaucratie, avec 61 435 demandes d'autorisation en une journée. Le contexte est très différent d'un script personnel, mais la leçon rejoint celle du billet : faire tourner davantage d'automatisation ne garantit pas davantage de travail utile.

En pratique, une équipe peut en tirer une grille courte : la tâche revient-elle souvent, ses surprises sont-elles connues, une erreur est-elle réversible, et qui répondra du script dans six mois ? Les trois premières questions viennent du billet ; la quatrième le prolonge.

## Pourquoi ça compte
Les agents de codage rendent rentables de petites automatisations jusque-là négligées, ce qui déplace la question du coût d'écriture vers l'entretien, les compétences conservées et le contrôle des actions irréversibles. Le billet offre des règles simples pour ouvrir cette discussion en équipe, à défaut de preuves chiffrées.
