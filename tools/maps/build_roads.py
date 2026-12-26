"""Generate the offline El Jadida road mesh from the Geofabrik Morocco extract."""

import argparse
import math
from pathlib import Path

import numpy as np
import osmium
from pyproj import Transformer
import shapely
from shapely import LineString, Polygon, box
import trimesh

ORIGIN = (-8.49884, 33.2433309)
CITY_RELATION = 2806096
PROJECTION = Transformer.from_crs(4326, 32629, always_xy=True)
ORIGIN_X, ORIGIN_Y = PROJECTION.transform(*ORIGIN)
SECTOR = 500
# Fallback carriageway widths in metres when OSM has no width or lane count.
WIDTHS = {
    "motorway": 7.5, "trunk": 8, "primary": 8, "secondary": 7,
    "tertiary": 7, "unclassified": 6, "residential": 5.5,
    "living_street": 4, "service": 3.5, "road": 5,
}


def width(tags, road_type):
    try:
        value = float(tags.get("width", "").removesuffix("m").replace(",", "."))
        if 2 <= value <= 30:
            return value
    except ValueError:
        pass
    lanes = tags.get("lanes", "")
    if lanes.isdigit() and 1 <= int(lanes) <= 8:
        return int(lanes) * 3.2
    return WIDTHS[road_type]


def boundary_ways(source):
    for relation in osmium.FileProcessor(source, osmium.osm.RELATION):
        if relation.id == CITY_RELATION:
            return {member.ref for member in relation.members if member.type == "w" and member.role == "outer"}
    raise ValueError("El Jadida boundary is missing from the extract")


def project(points):
    lon, lat = zip(*points)
    east, north = PROJECTION.transform(lon, lat)
    return LineString(zip(np.array(east) - ORIGIN_X, np.array(north) - ORIGIN_Y))


class Roads(osmium.SimpleHandler):
    def __init__(self, boundary):
        super().__init__()
        self.boundary = boundary
        self.edges = []
        self.lines = []
        self.nodes = {}
        self.surfaces = []
        self.length = 0.0

    def node(self, node):
        lon, lat = node.location.lon, node.location.lat
        # Retain only local nodes to avoid indexing all of Morocco in memory.
        if -8.65 < lon < -8.34 and 33.12 < lat < 33.36:
            self.nodes[node.id] = (lon, lat)

    def way(self, way):
        if way.id in self.boundary:
            self.edges.append(project([self.nodes[node.ref] for node in way.nodes]))
        tags = way.tags
        road_type = tags.get("highway", "").removesuffix("_link")
        if road_type not in WIDTHS or tags.get("area") == "yes":
            return
        if tags.get("service") in ("parking_aisle", "driveway"):
            return
        access = tags.get("motorcar") or tags.get("motor_vehicle") or tags.get("access")
        if access in ("no", "private"):
            return
        if tags.get("tunnel") == "yes":
            return
        points = [self.nodes.get(node.ref) for node in way.nodes]
        if len(points) < 2 or None in points:
            return
        self.lines.append((project(points), width(tags, road_type)))

    def clip(self):
        border = shapely.line_merge(shapely.MultiLineString(self.edges))
        if not border.is_ring:
            raise ValueError("El Jadida boundary is incomplete")
        city = Polygon(border)
        for center, metres in self.lines:
            line = center.intersection(city)
            if line.length > 0:
                self.length += line.length
                surface = line.buffer(metres / 2, quad_segs=3)
                self.surfaces.append(surface.intersection(city))


def build_mesh(surface):
    # Constrained triangulation preserves holes between streets and joins at junctions.
    triangles = shapely.get_parts(shapely.constrained_delaunay_triangles(surface))
    xy = shapely.get_coordinates(triangles).reshape(-1, 4, 2)[:, :3, :]
    vertices, indices = np.unique(xy.reshape(-1, 2), axis=0, return_inverse=True)
    xyz = np.column_stack((vertices[:, 0], np.zeros(len(vertices)), -vertices[:, 1]))
    faces = indices.reshape(-1, 3)
    # glTF uses counterclockwise front faces. East and north correspond to +X and -Z.
    clockwise = ~shapely.is_ccw(shapely.get_exterior_ring(triangles))
    faces[clockwise] = faces[clockwise, ::-1]
    return trimesh.Trimesh(vertices=xyz, faces=faces, process=False)


def export(roads, output):
    if not roads.surfaces:
        raise ValueError("No roads found in the El Jadida area")
    scene = trimesh.Scene()
    tree = shapely.STRtree(roads.surfaces)
    west, south, east, north = shapely.total_bounds(roads.surfaces)
    for column in range(math.floor(west / SECTOR), math.ceil(east / SECTOR)):
        for row in range(math.floor(south / SECTOR), math.ceil(north / SECTOR)):
            x, y = column * SECTOR, row * SECTOR
            tile = box(x, y, x + SECTOR, y + SECTOR)
            candidates = tree.query(tile)
            if not len(candidates):
                continue
            # Merge before clipping so adjacent sectors share the same road edges.
            surface = shapely.union_all([roads.surfaces[i] for i in candidates], grid_size=0.01)
            surface = shapely.intersection(surface, tile, grid_size=0.01)
            if surface.area == 0:
                continue
            mesh = build_mesh(surface)
            mesh.visual.vertex_colors = [77, 91, 100, 255]
            name = f"road_{x}_{y}-col"
            scene.add_geometry(mesh, node_name=name, geom_name=name)
    print(f"{len(roads.surfaces)} ways, {roads.length / 1000:.1f} km, "
          f"{len(scene.geometry)} sectors")
    output.write_bytes(scene.export(file_type="glb"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    roads = Roads(boundary_ways(args.source))
    roads.apply_file(str(args.source))
    roads.clip()
    output = Path(__file__).resolve().parents[2] / "game/world/cities/el_jadida/roads.glb"
    export(roads, output)
