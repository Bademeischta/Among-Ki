import networkx as nx
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from typing import List, Dict, Tuple, Optional

class MapData:
    def __init__(self):
        self.walls: List[LineString] = []
        self.rooms: Dict[str, Polygon] = {}
        self.nav_graph: nx.Graph = nx.Graph()
        self._build_poly_skeld()

    def _build_poly_skeld(self):
        """
        Constructs the simplified geometry of The Skeld map.
        We define rooms as polygons and derive walls from them.
        """
        # Define room coordinates (simplified)
        # 0,0 is center of Cafeteria

        # Room Polygons (Adjusted for connectivity)
        self.rooms["Cafeteria"] = Polygon([(-20, -10), (20, -10), (20, 10), (-20, 10)])
        # Weapons: 25,5 to 45,5. Corridor: 20,-2 to 50,2.
        # Fix: Extend Weapons down or Corridor up.
        # Let's widen corridor to y=6 in right branch, or extend room down.
        # Adjusted Weapons: Starts at y=2
        self.rooms["Weapons"] = Polygon([(25, 1), (45, 1), (45, 20), (25, 20)])

        self.rooms["Navigation"] = Polygon([(50, -5), (70, -5), (70, 10), (50, 10)])

        # Shields: Connected to Navigation and Storage.
        # Nav is at y=-5. Storage at y=-30.
        # Shields at 30,-30 to 50,-15.
        # Need vertical corridor for this later, but for now let's ensure overlaps.

        self.rooms["Shields"] = Polygon([(30, -30), (50, -30), (50, -15), (30, -15)])
        self.rooms["Admin"] = Polygon([(10, -40), (25, -40), (25, -25), (10, -25)])
        self.rooms["Storage"] = Polygon([(-10, -50), (10, -50), (10, -30), (-10, -30)])
        self.rooms["Electrical"] = Polygon([(-35, -40), (-20, -40), (-20, -25), (-35, -25)])
        self.rooms["Lower Engine"] = Polygon([(-50, -25), (-35, -25), (-35, -10), (-50, -10)])

        # Upper Engine: y=10 to 25. Corridor y=-2 to 2. Gap 8.
        # Extend Upper Engine down to y=1
        self.rooms["Upper Engine"] = Polygon([(-50, 1), (-35, 1), (-35, 25), (-50, 25)])

        self.rooms["Reactor"] = Polygon([(-70, -10), (-55, -10), (-55, 10), (-70, 10)])
        self.rooms["Security"] = Polygon([(-45, -5), (-35, -5), (-35, 5), (-45, 5)])
        # Medbay: y=-5 to 10. Corridor y=-2 to 2. Overlap OK.
        self.rooms["MedBay"] = Polygon([(-30, -5), (-15, -5), (-15, 10), (-30, 10)])

        # Corridors (simplified as rectangles connecting rooms)
        corridors = []
        # Cafe to Nav/Weapons (Right)
        corridors.append(Polygon([(20, -5), (55, -5), (55, 5), (20, 5)]))

        # Cafe to Storage (Bottom)
        # Cafe ends at y=-10. Storage starts y=-30.
        # Corridor needs to span -10 to -30.
        corridors.append(Polygon([(-5, -31), (5, -31), (5, -9), (-5, -9)]))

        # Cafe to Upper Engine / Medbay / Lower Engine (Left)
        corridors.append(Polygon([(-55, -5), (-20, -5), (-20, 5), (-55, 5)]))

        # Vertical corridor Left (connecting Upper Engine, Security, Lower Engine)
        # Upper Engine x=-35..-50. Lower x=-35..-50.
        # Reactor x=-70..-55.
        corridors.append(Polygon([(-45, -20), (-40, -20), (-40, 20), (-45, 20)]))

        # Vertical corridor Right (Weapons, Shields, Nav)
        corridors.append(Polygon([(40, -20), (45, -20), (45, 10), (40, 10)]))

        # Merge all walkable areas to define the interior
        # This is a bit complex for walls.
        # Easier approach for Phase 0: Define Rooms + Corridors,
        # then Walls are the boundaries of the Union of all walkable space.

        all_walkable = list(self.rooms.values()) + corridors
        self.walkable_area = unary_union(all_walkable)

        # Walls are the boundary of the walkable area
        if self.walkable_area.geom_type == 'Polygon':
            self.walls.append(self.walkable_area.boundary)
        elif self.walkable_area.geom_type == 'MultiPolygon':
            for poly in self.walkable_area.geoms:
                self.walls.append(poly.boundary)

        # Build Navigation Graph (Nodes = Center of Rooms, Edges based on adjacency)
        # For Phase 0, we just manually link them loosely or based on distance
        for name, poly in self.rooms.items():
            self.nav_graph.add_node(name, pos=(poly.centroid.x, poly.centroid.y))

        # Simple graph connections (Manual for now to ensure logic)
        self.nav_graph.add_edge("Cafeteria", "Weapons")
        self.nav_graph.add_edge("Cafeteria", "Upper Engine")
        self.nav_graph.add_edge("Cafeteria", "MedBay")
        self.nav_graph.add_edge("Cafeteria", "Storage")
        self.nav_graph.add_edge("Cafeteria", "Admin")
        self.nav_graph.add_edge("Weapons", "Navigation")
        self.nav_graph.add_edge("Weapons", "Shields")
        self.nav_graph.add_edge("Navigation", "Shields")
        self.nav_graph.add_edge("Storage", "Shields")
        self.nav_graph.add_edge("Storage", "Admin")
        self.nav_graph.add_edge("Storage", "Electrical")
        self.nav_graph.add_edge("Storage", "Lower Engine")
        self.nav_graph.add_edge("Lower Engine", "Upper Engine")
        self.nav_graph.add_edge("Lower Engine", "Reactor")
        self.nav_graph.add_edge("Upper Engine", "Reactor")
        self.nav_graph.add_edge("Upper Engine", "Security")

    def coord_to_node(self, x: float, y: float) -> Optional[str]:
        """
        Returns the room name for a given coordinate.
        """
        point = Point(x, y)
        for name, poly in self.rooms.items():
            if poly.contains(point):
                return name
        return "Corridor" # Or None, or find nearest

    def get_walls(self) -> List[LineString]:
        return self.walls

    def get_random_spawn_point(self):
        # Return a point within the Cafeteria for simplicity
        minx, miny, maxx, maxy = self.rooms["Cafeteria"].bounds
        import random
        return (random.uniform(minx+2, maxx-2), random.uniform(miny+2, maxy-2))
