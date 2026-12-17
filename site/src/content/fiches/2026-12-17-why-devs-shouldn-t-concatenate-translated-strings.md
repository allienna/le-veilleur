---
title: "Why Devs Shouldn't Concatenate Translated Strings"
date: 2026-12-17
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fivylocalization.com%2Farticles%2Fwhy-devs-shouldnt-concatenate-translated-strings%3Futm_source=tldrdev/1/010001a27ec8c14b-56b9ed4c-e4f5-4e89-aa36-107a27b00cc1-000000/J99cjIBsiLdhOdHf3Iu7bgDzTuh1cNYyPOi4HiLxbjQ=452"
keywords: ["localisation", "internationalisation", "traduction", "chaînes de caractères", "i18n", "bonnes pratiques"]
theme: "Software"
tone: "opinion"
used_in: ["2026-12-17"]
---

## Résumé
L'article soutient que les développeurs ne doivent pas concaténer des fragments de texte traduits, car chaque langue organise différemment sujets, verbes, compléments et modificateurs. Découper une phrase en clés de traduction séparées (préfixe, lien, etc.) impose à toutes les langues la structure de l'anglais et empêche les traducteurs de produire une traduction juste. La solution consiste à traduire toute phrase affichée comme une phrase complète, en y laissant des variables (par exemple l'URL) comme paramètres. Une telle architecture rend possible une traduction exacte dans toutes les langues.

## Points clés
- Les blocs de construction du langage (sujet, verbe, objet, adverbiaux, modificateurs) sont ordonnés différemment selon les langues, et même au sein d'une même langue.
- Si l'objectif est une traduction précise, l'implémentation technique ne doit pas figer l'ordre de ces blocs.
- Le réflexe d'ingénieur (réutiliser une clé « Privacy Policy » partagée et garder l'URL hors de la traduction) force pourtant toute traduction à adopter la structure de l'anglais.
- Un traducteur ne peut pas traduire correctement un fragment de phrase comme « By continuing, you agree to our », même s'il connaît parfaitement votre base de code.
- Règle à retenir : ce qui est affiché dans une seule phrase doit être traduit comme une seule phrase, avec des paramètres (ex. `:url`) pour les éléments dynamiques.

## Analyse approfondie
# Pourquoi les développeurs ne devraient pas concaténer des chaînes traduites

Sujets, verbes, objets, adverbiaux, modificateurs : voilà les éléments de base du langage humain. Chaque langue les organise à sa façon.

The quick brown fox jumps over the lazy dog.

Cela vaut même au sein d'une même langue. On peut structurer de multiples manières un même sens voulu.

The quick brown fox jumps over the lazy dog.

Où je veux en venir : les éléments de base de la langue écrite humaine fluctuent et évoluent. **Si votre entreprise vise une traduction précise, votre implémentation technique ne doit pas entraver la circulation de ces blocs d'une langue à l'autre.**

## Coder en ingénieur

Si vous travaillez sur une base de code localisée, vous avez très probablement quelque chose comme ceci :

```
// lang/en/legal.php
return [
    'agree_prefix' => 'By continuing, you agree to our',
    'privacy_policy' => 'Privacy Policy',
];
```
```
<!-- resources/views/auth/register.blade.php -->
<p>
    {{ __('legal.agree_prefix') }}
    <a href="{{ $url }}">{{ __('legal.privacy_policy') }}</a>.
</p>
```
C'est logique d'un point de vue ingénierie, pour deux raisons :

1. Vous utilisez probablement « Privacy Policy » plus d'une fois dans votre code ; l'extraire dans une clé partagée pourrait donc vous faire économiser de l'argent *(parenthèse : un prochain article reviendra sur cette hypothèse erronée)*.
2. Garder `$url` en dehors de la traduction est une bonne idée, car vous pourrez le modifier plus tard. Bon instinct !

Malheureusement, cela oblige tout le contenu traduit à être structuré comme de l'anglais.

By continuing, you agree to our Privacy Policy.

Tout traducteur à qui l'on demande de traduire la phrase « By continuing, you agree to our » passera un mauvais moment. Même s'il connaissait votre base de code aussi bien que vous, il ne pourrait pas traduire avec exactitude un fragment de phrase.

## Coder en linguiste

Quelle est donc la solution ? **Si un contenu est présenté à l'utilisateur dans une seule phrase, il doit être traduit comme une seule phrase.**

```
// lang/en/legal.php
return [
    'agree_to_privacy_policy' => 'By continuing, you agree to our <a href=":url">Privacy Policy</a>.',
];
```
```
<!-- resources/views/auth/register.blade.php -->
<p>{!! __('legal.agree_to_privacy_policy', [ 'url' => e($url), ]) !!}</p>
```
By continuing, you agree to our Privacy Policy.

Vous avez désormais mis en place dans votre code une architecture qui permet une traduction précise d'une langue à l'autre. Félicitations !

## Pourquoi ça compte
La concaténation de chaînes traduites est un anti-pattern d'internationalisation courant, qui produit des traductions fautives ou impossibles dans les langues à l'ordre des mots différent. Pour une veille tech, c'est un rappel concret de bonne pratique i18n, simple à appliquer en revue de code.
