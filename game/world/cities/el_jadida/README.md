# El Jadida

Données © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), disponibles sous [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Source du modèle 3D `roads.glb` issue de [Geofabrik Maroc](https://download.geofabrik.de/africa/morocco.html), extraits du 25 décembre 2026 à 21:21:35 UTC.

Le réseau est découpé selon la [limite communale OSM 2806096](https://www.openstreetmap.org/relation/2806096) en secteurs de 500 m. Chaque secteur possède une collision statique. Le point d’origine est à 33.2433309° N, 8.49884° O.

Coordonnées locales en mètres, projection UTM 29N (EPSG:32629). L’axe X pointe vers l’est et −Z vers le nord. Les routes sont planes. La largeur est estimée à partir du type de voie si les données de largeur ou de nombre de voies manquent.

## Visualiser

Depuis la racine du dépôt, importer puis lancer avec Godot 4.8 stable.

```sh
godot --headless --path game --import
godot --path game
```

Glisser à la souris ou au doigt pour déplacer la carte. Utiliser la molette ou le pincement pour zoomer. Les flèches du clavier déplacent aussi la vue.

## Régénérer

Avec Python 3.12, depuis la racine du dépôt, utiliser un environnement virtuel et conserver l’extrait OSM en dehors du projet Godot. Les mises à jour de l’extrait changent la géométrie.

```sh
python3 -m venv tools/maps/.venv
tools/maps/.venv/bin/pip install -r tools/maps/requirements.txt
curl -fL https://download.geofabrik.de/africa/morocco-latest.osm.pbf -o /tmp/morocco.osm.pbf
tools/maps/.venv/bin/python tools/maps/build_roads.py /tmp/morocco.osm.pbf
```
