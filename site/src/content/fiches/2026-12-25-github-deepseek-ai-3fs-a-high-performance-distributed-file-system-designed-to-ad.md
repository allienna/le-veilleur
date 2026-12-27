---
title: "GitHub - deepseek-ai/3FS: A high-performance distributed file system designed to address the challenges of AI training and inference workloads."
date: 2026-12-25
url: "https://tracking.tldrnewsletter.com/CL0/https:%2F%2Fgithub.com%2Fdeepseek-ai%2F3FS%3Futm_source=tldrai/1/010001a2a8896d05-ddea4fa2-553f-49c5-8393-186f4e282220-000000/CHt6Ke2oU794jNNOVF02UO6b_cV5MI4rsXzIxGu27og=452"
canonical_url: "https://github.com/deepseek-ai/3FS"
authors: ["DeepSeek (deepseek-ai)"]
keywords: ["système de fichiers distribué", "3FS", "DeepSeek", "KVCache", "inférence LLM", "RDMA"]
theme: "Software"
tone: "tutorial"
used_in: ["2026-12-25"]
---

## Résumé
3FS (Fire-Flyer File System) est un système de fichiers distribué haute performance publié par deepseek-ai sous licence MIT, conçu pour les charges de travail d'entraînement et d'inférence d'IA sur SSD modernes et réseaux RDMA. Il repose sur une architecture désagrégée, une cohérence forte (CRAQ) et des interfaces de fichiers classiques, et la branche `vnext` ajoute l'erasure coding ainsi qu'un client KVCache dédié. En production, un cluster de 240 nœuds atteint des pics de lecture de 4,67 TiB/s, et une instance de 300 nœuds dédiée au KVCache stocke environ 100 PiB. Le dépôt détaille aussi la compilation, la conteneurisation, les tests et le déploiement.

## Points clés
- La branche `vnext` ajoute par rapport à `main` l'erasure coding (EC) et un client KVCache qui accède directement au service de stockage via son API de chunks, au lieu de passer par des fichiers ordinaires.
- Architecture désagrégée, cohérence forte via CRAQ, services de métadonnées sans état adossés à un magasin clé-valeur transactionnel (par exemple FoundationDB).
- Interfaces FUSE et USRBIO, plus des clients natifs de système de fichiers et de blobs ; les usages couvrent la préparation de données, les dataloaders, le checkpointing et le KVCache d'inférence.
- Cluster de production de 240 nœuds : lecture moyenne de 0,96 TiB/s (pic à 4,67), écriture moyenne de 0,25 TiB/s (pic à 3,23).
- Instance KVCache de 300 nœuds : 6,3 TiB/s de lecture en moyenne, latence médiane de 14,7 ms, taux de hit moyens d'environ 95,0 % à 97,6 % selon le modèle.
- Compilation avec Clang 18, CMake et Rust ; prévoir environ 32 GiB de RAM et 60 GiB de disque pour un build complet avec tests et 8 jobs parallèles.

## Analyse approfondie
**GitHub - deepseek-ai/3FS : un système de fichiers distribué haute performance conçu pour relever les défis des charges de travail d'entraînement et d'inférence d'IA.**

> **Note**
>
> Par rapport à `main`, cette branche `vnext` ajoute la prise en charge de l'**erasure coding (EC)** et un **client KVCache** dédié. Alors que le KVCache était auparavant stocké sous forme de fichiers ordinaires, le nouveau client accède directement au service de stockage via son API de chunks.

Le Fire-Flyer File System (3FS) est un système de fichiers distribué haute performance conçu pour relever les défis des charges de travail d'entraînement et d'inférence d'IA. Il exploite les SSD modernes et les réseaux RDMA pour fournir une couche de stockage partagée qui simplifie le développement d'applications distribuées. Les principales fonctionnalités et les principaux avantages de 3FS sont les suivants :

- Performance et facilité d'utilisation
  - **Architecture désagrégée** : combine le débit de milliers de SSD et la bande passante réseau de centaines de nœuds de stockage, ce qui permet aux applications d'accéder aux ressources de stockage sans se soucier de leur localité.
  - **Cohérence forte** : implémente la Chain Replication with Apportioned Queries (CRAQ) pour garantir une cohérence forte, ce qui rend le code applicatif simple et facile à raisonner.
  - **Interfaces fichiers** : développe des services de métadonnées sans état adossés à un magasin clé-valeur transactionnel (par exemple FoundationDB). L'interface fichier est bien connue et utilisée partout. Il n'est pas nécessaire d'apprendre une nouvelle API de stockage.
  - **Interfaces d'I/O haute performance** : fournit les interfaces FUSE et USRBIO (I/O en espace utilisateur basées sur des rings), ainsi que des clients natifs de système de fichiers et de blobs pour les applications qui ont besoin d'un accès direct sans montage FUSE.
- Charges de travail variées
  - **Préparation des données** : organise les sorties des pipelines d'analyse de données en arborescences hiérarchiques et gère efficacement un grand volume de sorties intermédiaires.
  - **Dataloaders** : élimine le besoin de prefetching ou de shuffling des jeux de données en permettant l'accès aléatoire aux échantillons d'entraînement depuis l'ensemble des nœuds de calcul.
  - **Checkpointing** : prend en charge le checkpointing parallèle à haut débit pour l'entraînement à grande échelle.
  - **KVCache pour l'inférence** : offre une alternative économique au cache en DRAM, avec un débit élevé et une capacité nettement plus grande.

Une documentation supplémentaire sur les composants se trouve sous `src/`.

La figure suivante montre la bande passante en lecture et en écriture à l'échelle du cluster, sur une journée, pour un cluster 3FS de production de 240 nœuds sur lequel des jobs de post-training et d'évaluation s'exécutent simultanément. Chaque nœud de stockage est équipé d'un CPU à 96 cœurs, de 12 × 96 Go de RAM DDR5 à 6400 MHz, de 20 SSD PCIe 5.0 ×4 de 30,72 To et de 2 NIC RDMA à 400 Gbit/s. La bande passante agrégée en lecture est en moyenne de 0,96 TiB/s avec un pic à 4,67 TiB/s, tandis que la bande passante agrégée en écriture est en moyenne de 0,25 TiB/s avec un pic à 3,23 TiB/s ; toutes les 20 minutes, la bande passante en écriture monte en rafale à environ 3 TiB/s pendant environ 6 secondes lors de l'écriture des checkpoints.

Pour réaliser un benchmark d'un montage 3FS avec fio, voir le moteur fio USRBIO.

Le KVCache est une technique utilisée pour optimiser le processus d'inférence des LLM. Il évite les calculs redondants en mettant en cache les vecteurs key et value des tokens précédents dans les couches du décodeur.

Dans notre déploiement de production pour le serving de LLM, une instance 3FS dédiée de 300 nœuds stocke environ 100 PiB de KVCache. Sur une journée, elle soutient une bande passante agrégée en lecture de 6,3 TiB/s en moyenne (pic à 10,8 TiB/s) et une bande passante en écriture de 530 GiB/s en moyenne (pic à 858 GiB/s), avec une latence de lecture médiane de 14,7 ms par requête. La grande capacité dédiée permet de maintenir des taux de hit du KVCache élevés (en moyenne environ 95,0 % pour DeepSeek-V4-Flash et 97,6 % pour DeepSeek-V4-Pro) et des TTL de l'ordre de la journée (au moins 2,7 jours pour l'API et 7,7 jours pour le chatbot) sur une semaine complète.

Après avoir cloné le dépôt, récupérez les submodules :

`git submodule update --init --recursive`

Les hôtes cibles nécessitent SSE4.2 et AVX2 sur x86_64, ou ARMv8-A avec LSE sur ARM64.

Le dépôt inclut un environnement de build Ubuntu 24.04 reproductible dans `docker/Dockerfile.build-env`. Il fournit clang-18/lld-18, CMake, Ninja, Meson, Rust 1.100.1, `uv`, `nasm` et les bibliothèques système requises par 3FS et ses dépendances tierces.

```
docker build -f docker/Dockerfile.build-env -t 3fs-build-env:dev docker
docker run --rm -it -v "$PWD":/workspace -w /workspace 3fs-build-env:dev bash
```

Le Dockerfile accepte les arguments de build `BASE_IMAGE`, `RUSTUP_INIT_URL`, `RUSTUP_DIST_SERVER`, `RUSTUP_UPDATE_ROOT`, `RUST_VERSION`, `UV_RELEASE_URL` et `UV_VERSION` (par exemple pour utiliser une autre image de base ou un miroir de releases). Les binaires de l'arborescence de build embarquent des entrées `RUNPATH` relatives à `$ORIGIN` (`CMAKE_BUILD_RPATH_USE_ORIGIN`) pour les bibliothèques fournies `libfdb_c.so` et `libjemalloc.so.2`, mais l'exécution directe sur l'hôte de binaires compilés en conteneur exige tout de même une glibc et des bibliothèques système compatibles (correspondant à Ubuntu 24.04) ; à défaut, exécutez-les dans le conteneur ou compilez-les nativement.

Pour compiler hors de Docker, installez les paquets listés dans docker/Dockerfile.build-env (ou leurs équivalents pour votre distribution). Principaux prérequis :

- Clang/LLVM 18 (`clang-18`, `clang++-18`, `lld-18`, `g++` pour `libstdc++`, plus `clang-format-18`, `clang-tidy-18`, `libclang-rt-18-dev` et `llvm-18` pour le formatage, les sanitizers et la couverture)
- CMake 3.25+, Ninja ou Unix Makefiles, Meson, `make`, autotools (`autoconf`, `automake`, `libtool`, `m4`), pkg-config, Git, `python3-dev` et `nasm` (sur x86_64)
- Rust 1.95+ (l'image de build utilise Rust 1.100.1)
- Les bibliothèques système de `docker/Dockerfile.build-env` (Boost, gflags et glog sont compilés depuis les sources par CMake, leurs paquets système sont donc inutiles)

Pendant la configuration, CMake télécharge automatiquement l'archive Boost 1.83.0 à version fixée et le paquet client FoundationDB (plus `fdbserver` et `fdbcli` pour les builds de test). Pour les builds hors ligne ou via miroir, passez `-DHF3FS_BOOST_URL` pour Boost et `-DHF3FS_FDB_ROOT` (préfixe local) ou `-DHF3FS_FDB_RELEASE_URL` (miroir) pour FoundationDB ; voir cmake/Boost.cmake et cmake/FoundationDB.cmake pour les détails. libfuse, Apache Arrow et (si nécessaire) libpqxx sont également téléchargés et compilés pendant le build.

Pour un build `RelWithDebInfo` complet, avec les tests activés et 8 jobs parallèles, prévoyez environ **32 GiB de RAM et 60 GiB d'espace disque libre**. Vérifiez les ressources disponibles avec `free -h` et `df -h .`. Réduisez `jobs` si l'hôte ou le conteneur dispose de moins de mémoire. Prévoyez de l'espace disque supplémentaire pour les images Docker, les caches et les presets de build additionnels.

```
jobs=8
cmake -S . -B build \
      -DCMAKE_CXX_COMPILER=clang++-18 -DCMAKE_C_COMPILER=clang-18 \
      -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
      -DHF3FS_DEPENDENCY_BUILD_JOBS="$jobs" \
      -DHF3FS_SHUFFLE_METHOD=g++10
cmake --build build -j "$jobs"
```

Le build principal et les builds de dépendances imbriqués peuvent s'exécuter simultanément. Si vous manquez de mémoire, définissez `jobs=4` et relancez les deux commandes CMake avec le même répertoire `build/` pour réutiliser le travail déjà effectué. Si vous n'avez pas besoin des tests, ajoutez `-DBUILD_TESTING=OFF` à la commande de configuration pour économiser de l'espace disque.

Les binaires des composants C++ sont produits sous `build/bin/` (`storage_main`, `meta_main`, `mgmtd_main`, `admin_cli`, `hf3fs_fuse_main`, `hf3fs_fuse_ro_main`, `gc_worker_main`, `ec_worker_main`, `meta_cache_directory_main`, `monitor_collector_main`), et les binaires Rust (`hf3fs-webui`, `trash_cli`, `trash_cleaner`) sous `build/cargo-target/<profile>/` (modifiable avec `-DHF3FS_CARGO_TARGET_DIR=<dir>`).

`cmake --install build --prefix <dir>` installe les binaires, les bibliothèques fournies `libjemalloc.so.2`/`libfdb_c.so` et les configurations par défaut dans un préfixe dédié tel que `/opt/hf3fs` (par défaut : `build/install` ; évitez `/usr` ou `/usr/local` afin que les bibliothèques fournies et `fusermount3` ne masquent pas les paquets système).

CMakePresets.json définit également les presets Ninja `release`, `dev`, `asan` et `tsan`, qui compilent sous `build/<preset>` (par exemple, `cmake --preset release -DHF3FS_DEPENDENCY_BUILD_JOBS=8 && cmake --build --preset release -j 8`). Le preset `release` définit `BUILD_TESTING=OFF` (ce qui ignore les tests et les téléchargements de `fdbserver`/`fdbcli`). Les autres presets activent les tests par défaut.

cmake/Options.cmake définit toutes les options du projet (à passer sous la forme `-DNAME=value` à la configuration). Options courantes :

- `BUILD_TESTING=OFF` : ignore les tests et les dépendances réservées aux tests (activé par défaut).
- `HF3FS_BUILD_BENCHMARKS=ON` / `HF3FS_BUILD_TOOLS=OFF` : active ou désactive les microbenchmarks (`benchmarks/`) et les outils de développement (`tools/`).
- `HF3FS_DEPENDENCY_BUILD_JOBS=<n>` : parallélisme des builds de dépendances imbriqués (par défaut le nombre de CPU, plafonné à 48 ; Arrow respecte aussi `HF3FS_ARROW_BUILD_JOBS`, Cargo respecte `CARGO_BUILD_JOBS`).
- `HF3FS_ENABLE_CLANG_TIDY=ON` / `HF3FS_ENABLE_COVERAGE=ON` / `HF3FS_ENABLE_FRAME_POINTER=ON` : active clang-tidy, la couverture ou les frame pointers (`perf record --call-graph fp`).
- `HF3FS_ENABLE_LTO=ON` : active IPO/ThinLTO pour les cibles 3FS optimisées sans sanitizers (par défaut `OFF`).
- `HF3FS_ENABLE_ASSERTIONS=AUTO|ON|OFF` : contrôle les assertions (`AUTO` les active uniquement pour `Debug` et `FastDebug`).
- `HF3FS_SANITIZER=OFF|ASAN|MSAN|UBSAN|TSAN` : sélectionne un sanitizer (par défaut `OFF`).
- `HF3FS_ALLOCATOR_MODE=DEFAULT|OVERRIDE|OVERRIDE_WITH_SIZE` : configure l'allocateur C++ global (conservez `DEFAULT` pour les SDK C++).
- `HF3FS_ROCKSDB_PORTABLE=OFF` : permet à RocksDB d'utiliser `-march=native` sur x86_64 au lieu de builds portables.
- `-DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache` : active la mise en cache optionnelle avec `ccache`.

Les binaires compilés avec des implémentations différentes de `std::shuffle` peuvent être incompatibles. Définissez `HF3FS_SHUFFLE_METHOD` sur `g++10` (par défaut), `g++11` ou `stdshuffle` :

- Pour les clusters existants, utilisez le même algorithme de shuffle que lors du déploiement.
- Pour les nouveaux clusters, choisissez `g++10` ou `g++11` et conservez ce choix pour tous les builds futurs.

Pour les builds avec preset, utilisez `build/<preset>` (par exemple `build/release`) partout où les commandes ci-dessous utilisent `build`.

Pour construire toutes les images d'exécution des composants à partir d'un build natif, sur un hôte où Docker est installé :

`docker/build-components.sh --build-dir build --tag dev`

Passez des noms de composants (voir `docker/build-components.sh --help`) pour n'en construire qu'une partie, et utilisez `--base-image`, `--registry` et `--push` pour personnaliser l'image de base et la publication. Par exemple, pour ne construire que `storage` et `trash-cli` :

`docker/build-components.sh --build-dir build --tag dev storage trash-cli`

Si vous avez compilé dans `docker/Dockerfile.build-env` (qui n'inclut pas de CLI Docker), collectez d'abord les fichiers d'exécution dans le conteneur de build, puis construisez les images sur l'hôte Docker (passez les mêmes noms de composants aux deux commandes si vous n'en construisez qu'une partie) :

```
# Dans le conteneur de build
docker/collect-runtime.sh --build-dir build --output runtime
# Sur l'hôte Docker
docker/build-components.sh --runtime-dir runtime --tag dev
```

Chaque répertoire sous docker/components contient le `Dockerfile` d'un composant. docker/collect-runtime.sh installe les binaires, les bibliothèques fournies et les modèles de configuration dans un répertoire d'exécution, et supprime les sections de debug des exécutables installés et de jemalloc (passez `--keep-debug` pour les conserver, ou définissez `STRIP` pour choisir un autre exécutable strip). docker/build-components.sh transmet en flux le `Dockerfile` et les fichiers d'exécution de chaque composant à `docker build` ; avec `--runtime-dir`, l'hôte de build n'a besoin que de Bash, GNU tar et Docker.

Les images des composants n'incluent pas FoundationDB. Pour les déploiements conteneurisés, exécutez l'image officielle `foundationdb/foundationdb` correspondant à la version fixée dans cmake/FoundationDB.cmake (`7.1.11` sur x86_64, `7.3.68` sur ARM64) dans un conteneur dédié partageant le même fichier `fdb.cluster`. Voir docker/README.md pour les options d'exécution des conteneurs et le modèle docker/docker-compose.yml.

Les tests sont compilés par défaut (`BUILD_TESTING=ON`). Les suites d'intégration et de bout en bout peuvent nécessiter RDMA, FoundationDB (`FDB_UNITTEST_CLUSTER` ; voir `tests/scripts/fdb_loopback.sh`), FUSE, `libjerasure2`/`libgf-complete1t64` (`test_erasure_coding`) ou une base de test PostgreSQL locale `hf3fs_test` sur `127.0.0.1:30432` (`test_sql`, `test_migration`).

Les tests de stockage (`test_storage_store` et les autres suites `test_storage*`), `TestLibUring` (`test_common`) et les suites d'intégration qui démarrent des services de stockage nécessitent également `io_uring` (`sysctl kernel.io_uring_disabled=0`). Le profil seccomp par défaut de Docker bloque `io_uring_setup`, `io_uring_enter` et `io_uring_register` ; pour exécuter ces tests dans un conteneur, utilisez un profil seccomp personnalisé autorisant ces syscalls, ou passez `--security-opt seccomp=unconfined` à un conteneur de test jetable (voir docker/README.md).

```
# Compiler et exécuter un seul test unitaire léger (fonctionne dans le conteneur de build)
cmake --build build --target test_monitor_collector -j 8
ctest --test-dir build --output-on-failure -R test_monitor_collector
# Exécuter la suite de tests complète (ou utiliser `ctest --preset dev` pour un build avec preset)
ctest --test-dir build --output-on-failure
# Exécuter les tests du workspace Rust (les tests chunk_engine relèvent automatiquement la limite soft nofile ; passer `-- --test-threads=8` si la limite hard est basse)
cargo test --workspace
# Compiler et tester avec les presets AddressSanitizer ou ThreadSanitizer
cmake --preset asan -DHF3FS_DEPENDENCY_BUILD_JOBS=4 && cmake --build --preset asan -j 4 && ctest --preset asan
cmake --preset tsan -DHF3FS_DEPENDENCY_BUILD_JOBS=4 && cmake --build --preset tsan -j 4 && ctest --preset tsan
# Formater le code C++ / vérifier le formatage (nécessite clang-format-18)
cmake --build build --target format
cmake --build build --target check-format
# Exécuter clang-tidy (nécessite clang-tidy-18)
cmake --build build --target clang-tidy
# Régénérer les configurations serveur par défaut sous configs/
cmake --build build --target dump-config -j 8
```

Choisissez un guide de déploiement ou une démo mono-hôte :

- Démo système de fichiers : monter 3FS avec FUSE et essayer deux organisations de fichiers (file layouts).
- Démo KVCache : écrire et lire des valeurs avec la chain replication et l'erasure coding.
- Docker et Docker Compose : exécuter les conteneurs des composants et la démo mono-hôte docker/docker-compose.yml.
- Déploiement systemd : déploiements bare-metal gérés par systemd.
- Tableaux de bord Grafana pour superviser les serveurs et les clients avec ClickHouse.

La cible `dump-config` régénère l'intégralité des valeurs par défaut dans `configs/`. Voir Data Placement pour les topologies multi-hôtes, et initialisez les tables de métriques ClickHouse pour `monitor_collector` avec deploy/sql/monitor_tables.sql.

Veuillez utiliser le suivi des tickets (issue tracker) du dépôt pour signaler les bugs.

3FS est distribué sous licence MIT.

## Pourquoi ça compte
3FS montre comment DeepSeek utilise un stockage distribué sur SSD et RDMA comme alternative économique à la DRAM pour le KVCache, à l'échelle d'environ 100 PiB. C'est une référence open source à suivre pour les équipes qui conçoivent des infrastructures d'entraînement et de serving de LLM.
