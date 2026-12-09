---
title: "How to Detect Claude Duet"
date: 2026-12-09
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Ffingerprint.com%2Fblog%2Fhow-to-detect-claude-duet%2F%3Futm_source=tldrdev%26utm_medium=newsletter%26utm_campaign=Primary120826%26utm_content=header_session_identified_as%26utm_term=2026-12-08_tldr_dev/1/010001a255936cbb-36a28574-d7cb-41be-b718-6b6bbc02548e-000000/pArnnB5sViVGuBsMZUWX9LM4n7kvWJ4ByxNDkoUmDd4=452"
keywords: ["Claude Duet", "agent IA", "détection de bots", "Anthropic", "sécurité", "fraude en ligne"]
theme: "IA"
tone: "news"
used_in: ["2026-12-09"]
---

## Résumé

Claude Duet est le nouvel agent IA personnel d'Anthropic, capable de lire des emails, de se connecter à des sites et d'effectuer des achats pour de vrais utilisateurs, depuis son propre navigateur cloud. Parce qu'il agit comme un humain ordinaire (identifiants réels, cartes de paiement à usage unique), il est très difficile à distinguer d'un vrai client pour les systèmes anti-fraude. Anthropic le fait s'identifier volontairement via un en-tête User-Agent et une liste d'IP publiées, mais cette déclaration n'est pas cryptographiquement vérifiable et peut être imitée. Fingerprint, société de détection de bots, annonce désormais reconnaître Claude Duet nommément dans son Smart Signal, aux côtés d'autres agents IA déjà catalogués.

## Points clés

- Claude Duet est un agent IA (research preview, abonnés Claude Pro/Max/Ultra aux US) qui agit dans les comptes des utilisateurs via un navigateur cloud dédié, et continue de travailler même après fermeture de l'application.
- Son identité déclarée (en-tête User-Agent + IP publiées) n'est qu'une déclaration textuelle, pas une preuve cryptographique — elle peut donc être falsifiée.
- Il échappe aux détections classiques : pas de signaux d'automatisation (vrai navigateur cloud) et pas de comportement suspect (vrais identifiants, carte de paiement légitime à usage unique).
- Fingerprint ajoute un signal dédié `bot_type: "claude_duet"` dans son API et son dashboard, avec un niveau de confiance (`high`/`medium`/`low`) et une identité qualifiée d'« unknown » tant qu'aucune preuve vérifiable n'est fournie.
- Claude Duet est classé comme bot « good » car il se déclare comme agent, mais cela ne préjuge pas de ce qu'il doit être autorisé à faire : les équipes sécurité doivent appliquer leurs propres règles (friction sur login/paiement, blocage, etc.).
- Le déploiement est progressif, et les règles existantes basées sur `bot: "bad"` ou `chromium_automation` pourraient voir leur trafic détecté changer légèrement.

## Analyse approfondie

Claude Duet est le nouvel agent IA personnel d'Anthropic, et il peut lire des boîtes de réception, se connecter à des sites web et effectuer des achats pour de vrais utilisateurs qui lui écrivent comme à une personne. Les utilisateurs envoient un texte ou un message vocal à Claude Duet, lui confient une tâche, puis reçoivent des mises à jour au fur et à mesure que le travail progresse.

Chaque instance de Claude Duet fonctionne depuis son propre ordinateur dans le cloud, ce qui lui permet de continuer à travailler même après que l'utilisateur a fermé l'application. Lorsqu'un site ne dispose d'aucun connecteur, Claude Duet utilise son propre navigateur cloud.

Du point de vue des sites web qu'il visite, une session Claude Duet ressemble à une personne devant un navigateur : il charge des pages, remplit des formulaires, se connecte avec de vrais identifiants, et effectue des paiements avec une carte à usage unique provenant de Link ou de Shop Pay.

Claude Duet a été lancé en tant qu'aperçu de recherche (research preview) pour les abonnés Claude Pro, Max et Ultra aux États-Unis, avec un accès s'ouvrant par vagues depuis une liste d'attente. Le volume est faible aujourd'hui. Cela ne durera pas.

Cela rend Claude Duet utile pour ceux qui s'appuient sur lui. Cela le rend aussi difficile à distinguer d'eux.

Claude Duet est construit sur Claude, mais ce n'est pas le Claude que votre site reconnaît peut-être déjà. Ce n'est pas un assistant conversationnel qui récupère une page à la demande. C'est un agent qui agit au nom d'un utilisateur, à l'intérieur de ses comptes, depuis son propre navigateur.

Anthropic indique que Claude Duet est conçu pour s'identifier comme un agent : son navigateur envoie un en-tête User-Agent distinct, et Anthropic publie les adresses IP depuis lesquelles il navigue. C'est une déclaration, pas une signature cryptographique comme Web Bot Auth.

Trois éléments rendent sa détection difficile :

- **Une identité déclarée peut être copiée.** Un en-tête User-Agent n'est que du texte, et n'importe qui peut en envoyer un. Un en-tête indiquant « Claude Duet » ne prouve rien en soi.
- **Aucun indicateur d'automatisation.** Claude Duet exécute un véritable navigateur dans le cloud, de sorte que les signaux sur lesquels se base la plupart des détections de bots n'apparaissent jamais.
- **Aucun comportement révélateur.** Il se connecte avec les identifiants réels de l'utilisateur et paie avec une carte à usage unique approuvée par celui-ci, de sorte que les vérifications de compte et de paiement voient un client ordinaire.

C'est pourquoi une identité déclarée ne peut pas être votre seul signal. Anthropic indique qu'elle continuera à affiner la façon dont Claude Duet s'identifie, et les politiques fondées uniquement sur un en-tête peuvent se briser lorsque cela change.

Pour les équipes de fraude et de sécurité, cela pose une question gênante : comment savoir qu'un agent est bien celui qu'il prétend être ?

Identifier les visiteurs, même ceux qui ne se présentent pas, d'une manière respectueuse de la vie privée, est le problème que Fingerprint a été conçu pour résoudre. Notre Smart Signal de détection de bots (Bot Detection) qualifie désormais directement dans sa réponse l'automatisation inférée comme étant Claude Duet, séparément du trafic de l'assistant Claude que nous vérifions déjà.

Claude Duet rejoint une liste d'agents et d'assistants IA que Fingerprint identifie déjà, notamment Grok Bot de xAI, Muse de Meta, l'agent ChatGPT basé sur le cloud (Dots) d'OpenAI, Gemini Deep Research de Google, Claude Code d'Anthropic, et Perplexity, avec bien d'autres répertoriés dans notre Bot Directory.

**Étape 1. Installez Fingerprint sur votre site web.** Vous pouvez commencer avec un compte gratuit et voir des données apparaître en quelques minutes.

**Étape 2. Recherchez Claude Duet dans vos résultats de détection de bots.** À l'aide de notre API serveur ou de notre serveur MCP, vérifiez la présence de bot_type : `"claude_duet"`, ou filtrez votre tableau de bord pour les événements portant le nom de bot « Claude Duet ».

Lorsque Claude Duet apparaît, la réponse de détection inclut :

```
{
  "bot": "good",
  "bot_type": "claude_duet",
  "bot_info": {
    "category": "ai_agent",
    "provider": "Anthropic",
    "provider_url": "https://claude.com/product/claude-duet",
    "name": "Claude Duet",
    "identity": "unknown",
    "confidence": "high"
  }
}
```

Voici comment interpréter ce résultat :

- `bot_type: "claude_duet"` identifie l'automatisation inférée comme étant Claude Duet d'Anthropic.
- `category: "ai_agent"` classe le trafic comme provenant d'un agent IA.
- `identity: "unknown"` signifie que l'agent est reconnu, mais qu'aucune identité vérifiable n'a été présentée.
- Le niveau de confiance reflète la confiance dans l'inférence et peut être `"high"`, `"medium"` ou `"low"`.

**Étape 3. Appliquez des règles et des politiques.** Utilisez notre moteur de règles ou votre propre système pour décider de ce qui se passe lorsque Claude Duet atteint votre site : l'autoriser, ajouter de la friction sur les parcours sensibles comme la connexion et le paiement, ou le bloquer.

Il convient de noter que Fingerprint classe Claude Duet comme un bot « good » (bon) parce qu'il se déclare lui-même comme un agent. Cette classification décrit la façon dont il s'identifie, pas ce qu'il devrait être autorisé à faire. Vous pourriez accorder à un agent déclaré davantage de latitude qu'à une automatisation anonyme, mais un agent agissant à l'intérieur du compte d'un client doit tout de même gagner sa confiance, action par action.

Si vous êtes déjà client de Fingerprint avec Bot Detection, la détection de Claude Duet est incluse sans coût supplémentaire. Contactez notre équipe support pour démarrer. (*Afin de protéger nos clients les plus sensibles d'un point de vue algorithmique, dont certains exigent un préavis en cas de changement de modèle, nous déployons cette fonctionnalité de façon progressive. Les sessions Claude Duet qui étaient auparavant signalées comme automatisation générique de navigateur seront désormais identifiées nommément ; si vous avez des règles basées sur bot : "bad" ou chromium_automation, vous pourriez constater un léger changement dans le trafic qu'elles détectent.)*

Si vous n'êtes pas encore client de Fingerprint, vous pouvez démarrer gratuitement dès aujourd'hui et commencer à détecter le trafic Claude Duet, ou échanger avec notre équipe sur la façon dont cela s'intègre à ce que vous construisez.

### Tags de l'article

- Détection d'agents IA
- Détection de bots

## Pourquoi ça compte

Ce cas illustre un défi émergent et structurant pour la sécurité web : à mesure que les agents IA agissent comme de vrais utilisateurs (vrais identifiants, vrais paiements), les signaux classiques de détection de bots deviennent insuffisants, et l'identité déclarée par le fournisseur ne peut plus servir de garantie unique.
