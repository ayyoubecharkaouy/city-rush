# City Rush — consignes du projet

## Objectif et périmètre

City Rush est un jeu de course automobile en 3D pour Android. Les amis pourront courir ensemble dans des villes marocaines reconnaissables. La première ville est El Jadida. La circulation, les piétons, les feux et les patrouilles de police font partie de la simulation.

Commencer par une course solo sur un petit parcours réel. Reporter le multijoueur et le choix entre Bluetooth, Wi-Fi local et autres transports à une étape dédiée. Garder les commandes de conduite séparées de la simulation pour pouvoir fournir les mêmes entrées depuis un joueur local, une IA ou un futur client réseau.

## Choix techniques

Décision du 26 décembre 2026. Utiliser ces choix par défaut pour les prochaines tâches. Consigner ici la version exacte du moteur dès son installation et mettre à jour les décisions si les mesures sur Android justifient un changement.

| Besoin | Choix |
| --- | --- |
| Moteur et édition | Godot 4 stable, édition standard. Utiliser les modèles d’export de la même version. |
| Jeu et IA | GDScript typé pour la conduite, les courses, les agents, la caméra et l’interface tactile. |
| Rendu | Mobile avec Vulkan en priorité. Tester Compatibility avec OpenGL ES 3 sur les appareils qui le nécessitent. |
| Modélisation | Blender pour les véhicules, façades et accessoires. Exporter en glTF 2.0 binaire (.glb). |
| Cartographie | OpenStreetMap via Geofabrik, QGIS pour vérifier les données, Python avec GeoPandas et pyproj pour préparer les secteurs hors jeu. |
| Android | OpenJDK 17, Android SDK selon la documentation de la version de Godot, ADB et téléphone physique. APK de débogage pour les essais, AAB pour une future publication sur Google Play. |
| Suivi | Git pour le code et les scènes. Garder les sources des données, les paramètres de conversion et les licences avec le projet. |

## Organisation DevOps

- Garder `main` stable. Pour chaque tâche, partir de `origin/main` à jour et créer une branche courte au nom explicite, par exemple `feat/traffic-lights`, `fix/vehicle-braking`, `docs/map-import` ou `ci/android-build`.
- Faire des commits ciblés. Vérifier le diff, exécuter les contrôles disponibles et publier la branche sur `origin`. Ouvrir une pull request vers `main` avec le contexte, les résultats des tests et les éventuelles limites. Lier la tâche GitHub si elle existe.
- Passer par une revue et attendre les contrôles requis avant fusion. Laisser la décision de fusion au responsable du projet, sauf instruction explicite. Après fusion, synchroniser `main` et supprimer la branche intégrée.
- Dès que le projet Godot existe, automatiser les vérifications sur GitHub Actions pour les pull requests et les changements sur `main`. Commencer par l’import Godot en mode headless, la validation des scripts et les tests disponibles. Ajouter un export Android de débogage dès que la configuration le permet.
- Pour les versions publiées, utiliser des tags `vMAJEUR.MINEUR.CORRECTIF` et des builds reproductibles. Conserver les clés de signature et les jetons hors du dépôt public, dans les secrets GitHub Actions. Réserver la publication à une étape explicitement autorisée.

## Pourquoi ce choix

La machine actuelle sous Linux dispose d’environ 8 Go de RAM et d’un GPU Intel HD Graphics 620. Godot indique 4 Go de RAM au minimum pour son éditeur natif sur PC. Unity 6 recommande au moins 8 Go. Ces chiffres concernent l’éditeur. Le téléphone détermine le budget graphique du jeu.

- **Godot 4** fournit un éditeur de scènes, un débogueur, des outils de navigation et un export Android. GDScript permet de tester rapidement les changements de conduite et de circulation. Le support de C# sur Android est encore expérimental dans la documentation consultée.
- **Unity 6, C# et URP** constituent une alternative pour un projet mobile 3D. Sur cette machine, la mémoire disponible pour les outils de création en parallèle serait limitée.
- **Unreal Engine 5, Blueprints et C++** permettent un rendu avancé. Sur Android, Lumen reste expérimental et exige des appareils haut de gamme compatibles avec le rendu de bureau. Le premier parcours doit fonctionner sur un téléphone courant.
- **Bevy et Rust** permettent de développer le jeu en Rust. Le travail serait plus centré sur le code et demanderait davantage d’outillage pour éditer les rues et les scènes. Pour City Rush, la priorité est de pouvoir ajuster visuellement les intersections et les trajectoires.

## Place de Rust et de l’IA

Rust offre des performances natives et une gestion sûre de la mémoire. La qualité de l’IA dépend surtout des règles, des données de circulation et des algorithmes. Commencer avec des machines à états et des graphes de trajet. Ces comportements sont faciles à tester et à régler sans entraîner de modèle.

Mesurer d’abord le coût CPU sur Android. Si un calcul reste coûteux après optimisation, par exemple la recherche de trajets de nombreux véhicules, isoler ce calcul et comparer GDScript à une extension Rust via godot-rust et GDExtension. Vérifier la compilation Android arm64, le coût des échanges avec Godot et le gain sur le téléphone avant adoption. Le choix de Rust dépend de ce gain.

## Construire El Jadida et étendre la carte

1. Extraire un secteur d’El Jadida depuis les données OSM du Maroc. Vérifier les sens de circulation, les voies, les carrefours et les empreintes de bâtiments. Compléter les données absentes à partir de relevés et de photos autorisés.
2. Projeter les coordonnées géographiques en mètres. Conserver la projection et l’origine de chaque ville. Utiliser des coordonnées locales proches de zéro dans Godot, avec Y vers le haut et une unité par mètre.
3. Générer des secteurs chargeables séparément. Conserver des identifiants stables et des connexions entre les voies aux limites des secteurs. Charger les secteurs proches du véhicule et anticiper ceux situés dans sa direction.
4. Réutiliser le même format de données et les mêmes outils pour les autres villes. Pour les longues distances, prévoir un changement d’origine locale et tester la précision de la physique.
5. Conserver la provenance des données. Afficher « © OpenStreetMap contributors » avec le lien vers https://www.openstreetmap.org/copyright et vérifier les obligations ODbL avant toute diffusion.

## Conduite et ville vivante

- **Joueur** — partir de RigidBody3D avec suspension, adhérence, freinage et direction réglables. Tester le comportement en virage et sur les bordures. Godot documente des limites de VehicleBody3D pour la simulation réaliste.
- **Circulation** — utiliser un graphe de voies orientées avec trajectoires, priorités, feux et distances de sécurité. Simuler les véhicules proches en détail et simplifier les déplacements lointains.
- **Piétons** — utiliser NavigationRegion3D et NavigationAgent3D sur les trottoirs et passages piétons. Gérer l’attente et la traversée aux feux.
- **Police** — réutiliser la conduite du trafic et ajouter des états de patrouille, de réaction aux infractions et de poursuite. Limiter le nombre d’agents actifs selon les mesures de performance.

## Qualité graphique et validation

Créer un premier parcours autour de la Cité portugaise et du front de mer, sous réserve de vérifier les rues carrossables. Inclure un carrefour, une voiture jouable, du trafic, des piétons et une patrouille. Privilégier les repères locaux, les matériaux réalistes, les marquages au sol et l’éclairage de jour.

Utiliser des textures PBR, de l’éclairage précalculé pour les éléments fixes, des ombres dynamiques proches, des niveaux de détail (LOD) et MultiMesh pour les objets répétés. Adapter la densité de la ville aux mesures sur appareil.

Objectif provisoire de 30 images/s stables sur un téléphone Android de référence, soit environ 33 ms par image. Viser 60 images/s sur les appareils plus puissants. Choisir le téléphone de référence au premier essai. Mesurer le temps CPU et GPU, la mémoire, les saccades pendant le chargement et la tenue des performances après 15 minutes de course avant d’élargir la carte.

## Références techniques

- [Godot — configuration matérielle](https://docs.godotengine.org/en/stable/about/system_requirements.html) · [export Android](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_android.html) · [moteurs de rendu](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html)
- [Godot — formats 3D](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html) · [optimisation 3D](https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html) · [grandes coordonnées](https://docs.godotengine.org/en/stable/tutorials/physics/large_world_coordinates.html)
- [Godot — VehicleBody3D](https://docs.godotengine.org/en/stable/classes/class_vehiclebody3d.html) · [NavigationAgent3D](https://docs.godotengine.org/en/stable/classes/class_navigationagent3d.html) · [godot-rust](https://godot-rust.github.io/)
- [Unity 6 — configuration](https://docs.unity3d.com/6000.0/Documentation/Manual/system-requirements.html) · [Unreal — Lumen sur mobile](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-lumen-global-illumination-on-mobile-in-unreal-engine) · [Bevy — démarrage](https://bevy.org/learn/quick-start/getting-started/setup/)
- [Geofabrik — Maroc](https://download.geofabrik.de/africa/morocco.html) · [OpenStreetMap — licence et attribution](https://www.openstreetmap.org/copyright)
