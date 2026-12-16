---
title: "Updates, deletes, and why databases don't use CSVs"
date: 2026-12-16
url: "https://click.dataelixir.com/e5urr8o5wdb7helqz0ps8h88kx2vmflh8n82g/wnh2hghx9w56ndt7hx/aHR0cHM6Ly9iaWdpc2hkYXRhLmNvbS8yMDI2LzEyL3VwZGF0ZXMtYW5kLWRlbGV0ZXMvP3V0bV9jYW1wYWlnbj1EYXRhX0VsaXhpciZ1dG1fc291cmNlPURhdGFfRWxpeGlyXzYwMA=="
keywords: ["bases de données", "CSV", "CRUD", "pages", "système de fichiers", "os.replace"]
theme: "Data"
tone: "tutorial"
used_in: ["2026-12-16"]
---

## Résumé
Cet article de la série de construction du mini-SGBD `BIDBMS` ajoute les opérations Update et Delete à un moteur qui stocke ses tables dans des fichiers CSV. Comme l'OS n'offre aucun syscall pour insérer ou supprimer des octets au milieu d'un fichier, chaque modification impose de réécrire tout le fichier. Pour que cette réécriture reste sûre, l'auteur passe par un fichier temporaire, un `flush` et un `os.replace` atomique. Un benchmark à 1 000 000 de lignes montre le coût de cette approche : environ 1,8 s pour modifier ou supprimer une seule ligne. Ce coût explique pourquoi PostgreSQL, SQLite et MySQL découpent leurs fichiers en pages de taille fixe.

## Points clés
- Un fichier est une suite plate d'octets. L'OS permet de se positionner (`lseek`), d'écraser des octets ou d'ajouter à la fin, mais pas d'insérer ou de supprimer des octets au milieu. Écraser sur place avec une longueur différente corrompt le CSV sans lever d'erreur.
- `BIDBMS` réécrit le fichier en flux (une ligne à la fois) dans un fichier temporaire du même dossier. Il fait ensuite un `flush`, copie les permissions et appelle `os.replace` (un `rename` POSIX atomique). Un crash laisse l'ancien fichier intact.
- L'atomicité du `rename` ne protège pas des écritures concurrentes : deux mises à jour simultanées produisent un *lost update*. Le verrouillage viendra plus tard.
- À 1 000 000 de lignes (52,25 Mo), modifier une ligne (+10 octets) ou en supprimer une (−53 octets) réécrit tout le fichier et prend environ 1,8 s.
- PostgreSQL, SQLite et MySQL utilisent des pages de 4, 8 ou 16 Ko. Une modification n'affecte qu'une page, que la base atteint directement avec `lseek`. Un journal (WAL ou rollback journal) accompagne l'écriture.

## Analyse approfondie
Pour l'instant, `BIDBMS` sait insérer des livres dans ma bibliothèque et les chercher avec `find_by`. Les livres vivent dans `books.csv`, avec une ligne d'en-tête en ligne 1 et onze livres en dessous. Chaque livre a un `title`, un `author`, une `year` de publication et une date `lent_at` de dix caractères, comme `2026-11-28`, lorsqu'un exemplaire est prêté à un ami.

Si un ami rend *Kafka on the Shore*, qu'un autre emprunte *Lonesome Dove*, ou que je donne *The Unconsoled* à une bibliothèque locale, `BIDBMS` n'a aucun moyen de modifier ou de supprimer une ligne. Les quatre opérations de base que la plupart des applications attendent d'une base de données s'appellent **CRUD** : Create, Read, Update et Delete. `BIDBMS` a Create et Read ; il lui faut maintenant Update et Delete.

Pour compléter le CRUD, on ajoute les méthodes `update` et `delete` à côté de `insert` et `find_by`. Les deux exigent un filtre indiquant quelles lignes modifier ou supprimer, afin qu'on ne puisse pas vider la table par accident. Si l'on veut vraiment toucher toutes les lignes, on appelle `update_all` ou `delete_all`.

Modifier une ligne d'un CSV paraît simple : on ouvre `books.csv` dans un éditeur de texte, on tape `2026-12-05` sur la ligne 2 et on enregistre. En coulisses, l'éditeur n'a pas inséré dix caractères au milieu du fichier. Avant d'écrire le code de `BIDBMS` pour update et delete, il faut donc regarder ce qu'est réellement un fichier et ce que le système d'exploitation permet à un programme d'en faire.

### Octets, fichiers et syscalls de l'OS
Quand un programme ouvre un fichier, il voit une séquence plate d'octets numérotés. Chaque octet fait huit bits et contient un entier de `0` à `255`, généralement écrit avec deux chiffres hexadécimaux de `0x00` à `0xff`.

Les programmes transforment ces nombres en texte avec UTF-8, l'encodage standard presque partout, y compris dans `BIDBMS`. Les lettres anglaises, les chiffres, les virgules et les sauts de ligne occupent un octet chacun. Des caractères comme le a-rond (`å`) du nom de Karl Ove Knausgård en occupent deux (`0xc3 0xa5`), et les emojis comme `📚` en occupent quatre (`0xf0 0x9f 0x93 0x9a`). La longueur en octets d'une ligne n'est donc pas toujours sa longueur en caractères.

La commande de dump hexadécimal `xxd` appliquée à `data/books.csv` montre ses octets bruts, collés les uns aux autres sans trou, 514 octets au total.

```
$ xxd -l 120 data/books.csv
00000000: 7469 746c 652c 6175 7468 6f72 2c79 6561  title,author,yea
00000010: 722c 6c65 6e74 5f61 740a 4c6f 6e65 736f  r,lent_at.Loneso
00000020: 6d65 2044 6f76 652c 4c61 7272 7920 4d63  me Dove,Larry Mc
00000030: 4d75 7274 7279 2c31 3938 352c 0a4d 7920  Murtry,1985,.My 
00000040: 5374 7275 6767 6c65 3a20 426f 6f6b 2031  Struggle: Book 1
00000050: 2c4b 6172 6c20 4f76 6520 4b6e 6175 7367  ,Karl Ove Knausg
00000060: c3a5 7264 2c32 3030 392c 3230 3236 2d31  ..rd,2009,2026-1
00000070: 312d 3234 0a4d 6f72                      1-24.Mor
```

Chaque saut de ligne est `0x0a`. L'en-tête se termine à l'octet 25 (`0x19`). *Lonesome Dove* se termine par un saut de ligne à l'octet 60 (`0x3c`), et l'octet 61 (`0x3d`) est déjà `0x4d`, le `M` majuscule de *My Struggle: Book 1*. À l'octet 96 (`0x60`), le `å` de `Knausgård` occupe deux octets (`c3 a5`), ce qui fait que cette ligne de 55 caractères pèse 56 octets.

Les programmes ne parlent pas directement au matériel de stockage. Le noyau du système d'exploitation s'interpose, et ouvrir, lire ou modifier un fichier passe par des appels système, ou syscalls. Sur macOS et Linux, le noyau fournit les syscalls de fichiers définis par POSIX, le standard d'interface Unix, notamment `open`, `read`, `write`, `lseek` et `rename`. Le système de fichiers de l'OS (APFS, ext4, ou NTFS sous Windows) organise le stockage en chemins nommés et en séquences d'octets.

Des langages comme Python, C et Rust construisent leurs fonctions de fichiers sur ces mêmes syscalls. Les méthodes `seek` et `write` de Python reposent sur `lseek` et `write`. On peut sauter à n'importe quelle position et écraser des octets, ou ajouter à la fin comme le fait `insert`. Pourtant, l'OS n'a aucun syscall pour insérer quelques octets au milieu et repousser le reste vers l'avant.

Si l'on ouvre `books.csv` en Python, qu'on se place à l'octet 60 et qu'on écrit `b"2026-12-05"`, ces dix octets ne décalent pas *My Struggle: Book 1* vers le bas du fichier.

```
with open("data/books.csv", "r+b") as f:
    f.seek(60)
    f.write(b"2026-12-05")
```

Ils écrasent au contraire le saut de ligne de *Lonesome Dove* (`0x0a`) et les neuf premiers octets de la ligne suivante (`My Strugg`), fusionnant deux livres en une seule ligne mutilée.

`Lonesome Dove,Larry McMurtry,1985,2026-12-05le: Book 1,Karl Ove Knausgård,2009,2026-11-24`

Pire, `BIDBMS` relit ce fichier endommagé comme dix livres, sans lever la moindre erreur. `csv.DictReader` place `"2026-12-05le: Book 1"` dans `lent_at` et conserve les trois champs supplémentaires dans une liste sous la clé `None`. `_scan` ne lit jamais cette clé, car il construit chaque ligne uniquement à partir des colonnes déclarées. Écraser des octets sur place ne fonctionne que si les nouveaux octets ont la même longueur que les anciens. `BIDBMS` n'édite donc jamais le milieu d'un CSV.

Supprimer une ligne au milieu d'un fichier se heurte à la même limite. L'OS n'a aucun syscall pour retirer quelques octets et faire glisser les octets restants vers l'arrière. Mettre à jour ou supprimer une ligne d'un CSV exige donc d'écrire une nouvelle copie du fichier.

PostgreSQL, SQLite et MySQL gardent eux aussi leurs tables dans des fichiers ordinaires et font face aux mêmes choix du système de fichiers : écraser des octets sur place ou ajouter à la fin.[1] La différence tient à la façon dont ils organisent les octets à l'intérieur de ces fichiers.

### Réécritures sûres : flux, flush et `os.replace`
La façon la plus simple de réécrire `books.csv` serait de charger tous les octets en mémoire, d'appliquer la modification et d'écraser directement `books.csv`. Cela échoue si une table dépasse la RAM disponible. Et si le programme plante en pleine écriture, on peut perdre la fin du fichier.

`BIDBMS` combine à la place cinq concepts de gestion de fichiers :

1. **`open` et `close` :** appeler `open` demande à l'OS de trouver un fichier existant ou d'en créer un nouveau pour qu'un programme puisse le lire ou l'écrire. `close` indique à l'OS que le programme a terminé.
2. **Streaming :** `BIDBMS` ouvre `books.csv` en lecture et un nouveau fichier temporaire du même dossier en écriture. Il traite une ligne à la fois, de sorte que la mémoire reste constante quelle que soit la taille de la table.
3. **Buffers et `flush` :** Python n'émet pas un syscall `write` pour chaque ligne. Il accumule d'abord les écritures dans un petit buffer en mémoire utilisateur. Si l'on écrit les douze lignes de `books.csv` (514 octets) dans un fichier temporaire via `csv.writer`, la taille du fichier reste à `0` octet tant que `flush()` ou la fermeture du fichier n'a pas transmis ces octets à l'OS.
4. **Inodes et entrées de répertoire :** une fois le fichier temporaire fermé, deux fichiers complets coexistent dans le même dossier. Dans un système de fichiers de type Unix, les octets, la taille et les permissions d'un fichier sont suivis par un enregistrement interne appelé **inode**, tandis que `books.csv` n'est qu'un nom, dans le répertoire, qui pointe vers cet inode.[2]
5. **`os.replace` (`rename`) :** `BIDBMS` remplace l'ancien fichier avec `os.replace` de Python, qui appelle le `rename` POSIX. L'entrée de répertoire `books.csv` bascule vers le nouvel inode en une seule étape atomique (tout ou rien), sans copier d'octets.

Si le programme plante en cours d'écriture, l'ancien `books.csv` reste intact et valide. Tout lecteur qui parcourait déjà le fichier termine proprement sa lecture sur l'ancien inode.

L'atomicité du rename ne règle **pas** le cas de deux mises à jour simultanées. Les deux processus lisent le même fichier d'origine et écrivent des fichiers temporaires distincts. Le deuxième `os.replace` à passer écrase silencieusement la modification du premier. Lancer deux mises à jour concurrentes sur une table de 100 000 lignes confirme directement ce *lost update*.

```
table rows: 100,000
writer 1 exitcode=0: updated 'Lonesome Dove #1' -> '2026-12-05'
writer 2 exitcode=0: updated 'Morning Star #3' -> '2026-12-06'
after both finished:
  Lonesome Dove #1: lent_at=''
  Morning Star #3: lent_at='2026-12-06'
```

Les deux writers sont sortis avec le statut `0`, et pourtant la modification du writer 1 a disparu. Le verrouillage résoudra plus tard le problème des écritures concurrentes.

Tout ce travail sur les fichiers se transpose directement quand `BIDBMS` dépassera le CSV. Les pages de taille fixe de PostgreSQL, SQLite et MySQL reposent sur exactement les mêmes fondamentaux : ouvrir et fermer des fichiers, se placer à des offsets d'octets, gérer des buffers et des flushes.

### Écrire `update` et `delete` dans `BIDBMS`
Dans `bidbms/engine.py` (désormais 279 lignes), `BIDBMS` conserve `create_table`, `insert` et `find_by` avec les mêmes appels qu'avant. Il ajoute cinq méthodes : `insert_many`, `update`, `update_all`, `delete` et `delete_all`.

```
class BIDBMS:
    def insert_many(
        self, table: str, rows: Iterable[dict[str, str | int]]
    ) -> int: ...
    def update(
        self,
        table: str,
        *,
        where: dict[str, str | int],
        values: dict[str, str | int],
    ) -> int: ...
    def update_all(
        self, table: str, /, **values: str | int
    ) -> int: ...
    def delete(
        self, table: str, /, **filters: str | int
    ) -> int: ...
    def delete_all(self, table: str) -> int: ...
```

`delete` prend des filtres sur les colonnes comme `find_by`. `update` prend deux dictionnaires nommés, réservés aux arguments par mot-clé : `where` pour les lignes à cibler et `values` pour les nouvelles données de colonne. Les deux rejettent les filtres vides, pour qu'un appel accidentel ne puisse pas toucher toute la table. Ils bloquent les modifications de la table interne `_structure` via `_require_mutable`, valident les noms et les types de colonnes, et renvoient le nombre de lignes correspondantes.[3]

Les quatre méthodes de mise à jour et de suppression délèguent leur travail sur fichier à un seul assistant partagé de 38 lignes, `_rewrite` (lignes 90 à 127 de `bidbms/engine.py`).

```
def _rewrite(
    self,
    table: str,
    path: Path,
    columns: dict[str, type],
    matches: Callable[[dict[str, str | int]], bool],
    updates: dict[str, str | int] | None = None,
) -> int:
    tmp_path: Path | None = None
    count = 0
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            newline="",
            encoding="utf-8",
            dir=self.data_dir,
            prefix=f".{table}.",
            suffix=".tmp",
            delete=False,
        ) as out:
            tmp_path = Path(out.name)
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(columns)
            for row in self._scan(path, columns):
                if matches(row):
                    count += 1
                    if updates is None:
                        continue
                    row = {**row, **updates}
                writer.writerow(row.values())
            out.flush()
        shutil.copymode(path, tmp_path)
        os.replace(tmp_path, path)
    except BaseException:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)
        raise
    return count
```

Créer le fichier temporaire avec `dir=self.data_dir` le garde sur le même système de fichiers que `books.csv`, car `rename` ne fonctionne qu'au sein d'un seul système de fichiers. D'un système de fichiers à l'autre, `os.replace` ne se rabat pas sur une copie d'octets : il lève une `OSError` (`EXDEV`). Une fois que `_scan` a fini de parcourir toutes les lignes, en sautant les lignes correspondantes pour les suppressions (`updates is None`) ou en fusionnant `updates` pour les mises à jour, `_rewrite` vide le buffer et ferme le fichier temporaire. Il copie ensuite les permissions du fichier d'origine avec `shutil.copymode` (car `NamedTemporaryFile` utilise `0600` par défaut), puis appelle `os.replace`. Fermer un fichier vide aussi son buffer, ce qui rend le `out.flush()` explicite redondant ; il reste dans le code pour correspondre à l'étape sur les buffers et `flush` décrite plus haut. Si quoi que ce soit échoue avant l'échange, le bloc `except BaseException` supprime proprement le fichier temporaire.

#### L'exécuter dans `library-app`
`library-app/create.py` et `library-app/query.py` restent inchangés. Un nouveau script, `library-app/update.py`, marque *Kafka on the Shore* comme rendu en vidant `lent_at`, marque *Lonesome Dove* comme prêté le `2026-12-05`, et supprime *The Unconsoled*.

```
from bidbms import BIDBMS
db = BIDBMS("../data")
returned = db.update(
    "books",
    where={"title": "Kafka on the Shore"},
    values={"lent_at": ""},
)
lent = db.update(
    "books",
    where={"title": "Lonesome Dove"},
    values={"lent_at": "2026-12-05"},
)
donated = db.delete("books", title="The Unconsoled")
print(f"Returned: {returned} book")
print(f"Lent out: {lent} book")
print(f"Donated (deleted): {donated} book")
```

Exécuter `update.py` puis `query.py` confirme les trois opérations et conserve les permissions `-rw-r--r--`. Le fichier `data/books.csv` passe de 11 livres et 514 octets à 10 livres et 478 octets.

```
$ PYTHONPATH=.. python3 update.py
Returned: 1 book
Lent out: 1 book
Donated (deleted): 1 book
$ ls -l ../data/books.csv
-rw-r--r--@ 1 jackschultz  staff  478 Dec  6 08:01 ../data/books.csv
$ PYTHONPATH=.. python3 query.py
At home: The Wind-Up Bird Chronicle (1994)
At home: Kafka on the Shore (2002)
At home: Killing Commendatore (2017)
```

### Le coût à 1 000 000 de lignes
Avec onze livres, réécrire 514 octets paraît instantané, ce qui masque le coût réel de la réécriture d'un fichier CSV entier. Pour le mesurer, `library-app/benchmark.py` utilise `insert_many` pour écrire d'un coup 1 000 000 de livres. Il met ensuite à jour trois fois une ligne proche du milieu (`Lonesome Dove #499995`), puis supprime trois lignes différentes, une par une.

Sur mon laptop avec Python 3.15.2, le benchmark donne ces chiffres :

```
$ PYTHONPATH=.. python3 benchmark.py
Python 3.15.2 — loaded 1,000,000 rows in 1.432 s (52,252,549 bytes / 52.25 MB)
Update 1 row (+10 bytes, rewrote 52,252,559 bytes): runs=[1.798, 1.789, 1.847] s, median=1.798 s
Delete 1 row (-53 bytes, rewrote 52,252,506 bytes): runs=[1.789, 1.788, 1.785] s, median=1.788 s
```

| Opération | Lignes modifiées | Variation de taille | Octets lus | Octets écrits | Temps médian (Python 3.15.2) |
|---|---|---|---|---|---|
| Chargement (`insert_many`) | 1 000 000 | +52 252 549 o | 0 o | 52,25 Mo | 1,432 s |
| Update d'1 ligne | 1 | +10 o | 52,25 Mo | 52,25 Mo | 1,798 s |
| Delete d'1 ligne | 1 | −53 o | 52,25 Mo | 52,25 Mo | 1,788 s |

Ajouter une date de dix octets à une seule ligne force `BIDBMS` à lire un million de lignes et à réécrire tout le fichier de 52,25 Mo. Cela représente plus de cinq millions d'octets écrits par octet modifié, pour un temps médian de `1.798 s`. Supprimer une ligne coûte exactement le même prix (`1.788 s`). Supprimer la moitié de la table écrit deux fois moins d'octets (~26,1 Mo), mais lit quand même chaque ligne du fichier pour décider quoi conserver.

#### Pourquoi PostgreSQL, SQLite et MySQL découpent leurs fichiers en pages
Cette réécriture complète du fichier explique pourquoi PostgreSQL, SQLite et MySQL ne stockent pas leurs tables dans un seul fichier CSV continu. Ils divisent leurs fichiers en blocs de taille fixe, appelés **pages**, typiquement de `4 Ko`, `8 Ko` ou `16 Ko` par défaut. PostgreSQL et SQLite remplissent les pages de table par défaut, tandis qu'InnoDB laisse environ 1/16 de chaque page libre lorsque les lignes arrivent dans l'ordre. Les suppressions et les mises à jour libèrent ensuite plus d'espace.

Charger les mêmes 1 000 000 de livres du benchmark dans SQLite 3.54.1 avec chacune de ces trois tailles de page donne des chiffres concrets :

| Taille de page SQLite | Nombre de pages | Taille du fichier | Livres par page (moyenne) |
|---|---|---|---|
| 4 Ko (`4 096 o`, défaut de SQLite) | 14 115 | 57,82 Mo | 70,8 |
| 8 Ko (`8 192 o`, taille de page de PostgreSQL) | 7 037 | 57,65 Mo | 142,1 |
| 16 Ko (`16 384 o`, taille de page d'InnoDB) | 3 506 | 57,44 Mo | 285,2 |

Les trois lignes concernent SQLite. PostgreSQL ajoute à chaque ligne un en-tête de 23 octets et un pointeur de 4 octets. Ses pages de 8 Ko contiennent donc moins de ces livres que celles de SQLite.

Les petites pages de taille fixe sont l'astuce. Quand une page a de l'espace libre, elle absorbe une modification de dix octets sans changer sa longueur totale en octets. Comme cette longueur ne change pas, la base peut sauter directement à l'offset de la page avec `lseek` et n'écraser que ces quelques kilo-octets, plus un enregistrement de log du changement, au lieu de réécrire 52,25 Mo. PostgreSQL et InnoDB écrivent cet enregistrement dans un write-ahead log ; SQLite, par défaut, copie d'abord l'ancienne page dans un rollback journal.

Avec `update` et `delete` en place, `BIDBMS` dispose maintenant des quatre opérations CRUD sur de simples fichiers CSV, et d'une mesure de référence à 1 000 000 de lignes à laquelle comparer la suite. Avant de remplacer le CSV par des pages, nous construirons le reste de ce que les applications attendent d'une base de données sur ces mêmes fichiers, en commençant par une API de requêtes plus propre et un filtrage plus riche.

**Notes**

1. Quelques systèmes spécialisés, comme Oracle Automatic Storage Management ou d'anciennes configurations IBM Db2 sur périphériques bruts, peuvent contourner le système de fichiers pour gérer directement les disques. C'est peu courant aujourd'hui.
2. Le catalogue de répertoires et d'inodes d'un système de fichiers est lui-même une base de données spécialisée ; APFS, XFS, Btrfs et NTFS utilisent même des B-trees en interne.
3. `create_table` rejette désormais aussi les mots-clés Python comme `class` ou `from` en tant que noms de table ou de colonne, ce qui évite les conflits avec les arguments nommés de `insert` et `delete`.

## Pourquoi ça compte
L'article montre, chiffres à l'appui, pourquoi les bases de données ne reposent pas sur de simples fichiers plats : l'écart entre « un octet modifié » et « 52 Mo réécrits » justifie toute l'architecture à base de pages. C'est une bonne référence pédagogique sur les fondamentaux du stockage (syscalls, atomicité du rename, journalisation) pour qui suit les moteurs de bases de données.
