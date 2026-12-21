---
title: "The Most Underrated Join in Data Quality"
date: 2026-12-21
url: "https://open.substack.com/pub/andreaskretz/p/the-most-underrated-join-in-data"
authors: ["Andreas Kretz"]
keywords: ["qualité des données", "Databricks", "runbook", "ownership", "Zapier", "alerting"]
theme: "Data"
tone: "opinion"
used_in: ["2026-12-21"]
---

## Résumé
L'auteur explique que les contrôles de qualité de données dans Databricks s'exécutent bien, mais qu'aucune interface ne permet de les suivre, et que la plupart des outils maison résolvent le mauvais problème. Les résultats d'expectations stockés dans une table Delta disent ce qui a cassé, mais pas pourquoi cela compte ni qui doit agir. Sa solution est un runbook (une simple Google Sheet) joint aux résultats via le nom de l'expectation, ce qui permet un dashboard et un alerter qui préviennent le bon responsable. Le message central : un contrôle qui ne prévient personne est du théâtre, il faut donc commencer par une ligne par expectation et un responsable par ligne.

## Points clés
- Les résultats de qualité (15 colonnes par contrôle, 2 000 lignes dans le lab) sont riches mais presque inutiles seuls : aucune notion de responsable, de gravité ni d'impact métier.
- Le runbook, volontairement basique, associe à chaque expectation une sévérité, une équipe, un email, un canal Slack, un composant Jira, des étapes de remédiation et l'impact métier.
- La clé de jointure est le nom de l'expectation. Les deux sources étant dans des systèmes distincts, la jointure passe par Zapier : via le serveur MCP (Claude lit et joint) ou via le SDK (jointure en TypeScript).
- Le LLM n'assigne pas la sévérité : un humain l'écrit une fois dans le runbook, et les règles d'alerte sont du TypeScript déterministe. L'alerter est en mode preview par défaut, l'envoi est un clic volontaire.
- Limites : qui possède l'écart entre deux systèmes (réconciliation) ? Réponse : un contrôle dédié avec sa propre ligne et son propre responsable. Un contrôle passe à l'alerte automatique une fois qu'un responsable l'a accepté et que la règle a fait ses preuves en preview.

## Analyse approfondie
Suivre les contrôles de qualité de données dans Databricks est plutôt pénible. Databricks exécute très bien les contrôles, mais il n'existe pas de véritable interface pour les surveiller, si bien que tout le monde finit par construire quelque chose soi-même.

Et la plupart de ce qui est construit résout le mauvais problème.

Quelques mots de contexte sur la raison pour laquelle j'ai construit tout ça. Le serveur MCP de Zapier et leur SDK sont tous deux assez récents, et je me suis associé à Zapier pour les essayer. La question que je me suis posée était simple : que pourrait-on construire avec cela qui aide réellement les ingénieurs ? Pas une démo qui a l'air jolie pendant cinq minutes, mais quelque chose qu'une équipe data pourrait utiliser le lundi matin.

La qualité des données était le choix évident, car c'est un problème que je rencontre sans cesse.

### **Toutes les données sont là**

Dans mon lab gratuit, chaque exécution de pipeline écrit ses résultats d'expectations dans une table Delta. Une ligne par expectation et par exécution, vingt expectations, cent exécutions, deux mille lignes.

Chaque ligne est riche : ID d'exécution, timestamp, pipeline, dataset, nom de l'expectation, politique, statut, nombre d'enregistrements valides, en échec, écartés et au total, taux d'échec, un échantillon des enregistrements fautifs, le message d'erreur et le fichier source. Quinze colonnes pour un seul contrôle.

Une excellente matière première. Et, seule, presque inutile.

### **Zéro ownership**

Voici une ligne réelle. L'expectation no_future_order_date a été exécutée sur silver_orders et a échoué. Trois enregistrements sur environ dix mille avaient une date de commande dans le futur.

Alors, est-ce un désastre ou juste du bruit ? Qui corrige ? Que doit-on même faire ?

La table n'en a aucune idée. Elle sait tout sur ce qui a cassé et rien sur la raison pour laquelle c'est important. Et c'est le vrai problème de la plupart des dispositifs de qualité que j'ai vus. Les contrôles existent, ils se déclenchent, puis personne ne s'en saisit, parce que personne n'en est responsable.

### **Le runbook**

La moitié manquante est ennuyeuse par conception. Un runbook, et dans mon cas, c'est littéralement une Google Sheet.

Pour chaque nom d'expectation, il contient la sévérité, l'équipe responsable, son email, le canal Slack, le composant Jira, les étapes de remédiation et l'impact métier. Pour no_future_order_date, cela donne : critique, Orders Data Team, #data-quality-orders, vérifier la conversion de fuseau horaire, l'horloge du système source et la logique de batch. Les commandes futures corrompent le chiffre d'affaires quotidien et la planification des expéditions.

La même ligne qu'avant. Soudain, elle compte.

### **« Une Google Sheet ? Vraiment ? »**

Quand j'ai publié à ce sujet, certains d'entre vous ont objecté, et c'est de bonne guerre. Un commentaire disait que laisser un LLM attribuer la sévérité à partir d'un runbook dans Google Sheets crée un désordre de gouvernance discret.

Je sais. Un tableur n'est pas le lieu idéal pour cela, et je ne le présenterais jamais comme tel. J'ai délibérément construit quelque chose de simple qui aide vite, y compris pour les petites équipes qui n'ont ni data catalog ni plateforme de gestion d'incidents sous la main. Et migrer plus tard le runbook vers une vraie base de données ou une plateforme n'est qu'une autre connexion Zapier : la jointure reste exactement la même.

Une chose que je veux clarifier, cependant. Le LLM n'attribue pas la sévérité. Un humain l'écrit dans le runbook, une fois, pour chaque expectation. Le modèle ne fait que la lire. Et dans la version SDK, les règles d'alerte sont du TypeScript pur : un échec dur est un incident, un taux d'échec supérieur au seuil du runbook est critique. Aucune supposition du modèle n'intervient.

Un autre lecteur l'a dit mieux que moi : le tableur n'est pas un compromis, c'est la version honnête. Un contrôle qui se déclenche vers personne est du théâtre. Le vrai rôle du runbook n'est pas d'enregistrer la sévérité, c'est de nommer l'humain qui agit avant la prochaine exécution.

Et deux autres idées issues des commentaires que je reprendrais tout de suite. La sévérité compte autant que le responsable, car sans elle chaque contrôle en échec paraît également urgent et les gens apprennent à ignorer toute la table. Et ajoutez une date de dernière revue à chaque ligne, afin que les étapes de remédiation périmées soient repérées avant que quelqu'un ne les suive à 2 h du matin.

### **La clé de jointure**

Ce qui relie les deux, c'est le nom de l'expectation. Il figure dans la table Databricks et dans le runbook, et c'est la clé de jointure pour tout.

Le hic : c'est une jointure que SQL ne peut pas faire en une seule requête, car les deux côtés vivent dans deux systèmes totalement séparés. Il faut donc un intermédiaire capable d'atteindre les deux. Dans le lab, c'est Zapier. Via le serveur MCP, Claude lit les deux côtés et les joint « dans sa tête ». Via le SDK, je récupère les deux en parallèle et je les joins en TypeScript simple.

Dans les deux cas, la jointure est tout l'enjeu. Databricks vous dit ce qui a cassé. Le runbook vous dit pourquoi c'est important et qui en est responsable.

### **De voir à agir**

Une fois cette jointure en place, le reste devient étonnamment facile.

Le dashboard transforme cent exécutions en quelque chose de lisible d'un coup d'œil : 93 % de taux de réussite, 151 avertissements, 7 incidents, et une liste des principaux fautifs où chaque ligne porte son responsable et sa sévérité.

Et l'alerter va un cran plus loin. On choisit une exécution, on lit les résultats, on joint le runbook, on retrouve le responsable et le correctif, puis on envoie un email à ce responsable via Gmail. Il fonctionne par défaut en mode preview, et l'envoi est un clic délibéré, parce qu'on ne veut vraiment pas qu'un alerter sollicite de vraies personnes avant d'avoir confiance dans les règles.

Gmail n'est que celui que j'ai choisi. Un message Slack ou un ticket Jira suit le même schéma.

### **Ce que cela ne résout pas**

Il y a une question des commentaires pour laquelle je n'ai pas de réponse nette. Le routage vers un responsable fonctionne très bien quand la défaillance se situe dans une seule table, comme des nulls, un changement de schéma ou une date de commande future. Mais que se passe-t-il si tous les contrôles passent et que les totaux ne correspondent toujours pas au système source ? Personne n'est responsable de l'écart entre deux systèmes : qui reçoit cette alerte ?

Mon avis honnête : ce contrôle de réconciliation doit d'abord exister, puis il lui faut sa propre ligne dans le runbook avec son propre responsable. En général, c'est la personne qui possède le pipeline entre les deux systèmes. Si personne ne veut de cette ligne, c'est ça, votre vrai constat.

Et quand un contrôle passe-t-il de la feuille à une alerte automatisée ? Pour moi, lorsque la règle a un responsable qui l'a acceptée, et que je l'ai observée assez longtemps en mode preview pour être sûr qu'elle ne spammera personne. Avant cela, elle reste une ligne que les gens consultent.

### **Commencez par la feuille**

Si vos contrôles se déclenchent dans le vide en ce moment, ne commencez pas par un nouvel outil. Commencez par une feuille avec une ligne par expectation et un responsable sur chaque ligne. Cela seul vous mène plus loin que la plupart des dashboards de qualité.

Si vous voulez voir le tout construit — chat, dashboard et alerter — c'est dans mon lab Zapier gratuit : **https://go.learndataengineering.com/uhvec7pm**

J'ai aussi créé l'eBook Zapier One Day Build, un complément gratuit de 57 pages à mon cours : **https://go.learndataengineering.com/6733n9df**

Qui est responsable de vos contrôles en échec en ce moment ? Et sauraient-ils si l'un d'eux échouait ?

***

Prêt à devenir Data Engineer ? Alors rejoignez dès aujourd'hui mon **Learn Data Engineering Academy** !

Vous cherchez des projets pratiques et des tutoriels gratuits ? Alors découvrez mes **Free Labs**.

Plus de contenu Data Engineering sur : **YouTube** | **LinkedIn** | **Spotify**

## Pourquoi ça compte
Cet article rappelle que la valeur d'un dispositif de data quality tient moins aux contrôles eux-mêmes qu'à leur rattachement à un responsable, une sévérité et une action. Pour une veille data, c'est un schéma simple et réutilisable (jointure résultats/runbook, alerting déterministe, LLM en lecture seule) applicable bien au-delà de Databricks et de Zapier.
