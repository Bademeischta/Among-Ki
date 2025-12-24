import numpy as np
from shapely.geometry import LineString, Point
from typing import List, Dict, Any, Tuple
from src.sim.state import PlayerState, GameState
from src.sim.map_loader import MapData

class VisibilityEngine:
    def __init__(self, map_data: MapData):
        self.map_data = map_data
        self.vision_radius = 15.0 # Units

    def get_visible_entities(self, observer: PlayerState, game_state: GameState) -> List[Dict[str, Any]]:
        """
        Returns a list of entities visible to the observer.
        Implements Fog of War using Raycasting.
        """
        visible_entities = []
        observer_point = Point(observer.pos)

        # 1. Check Players
        for player in game_state.players:
            if player.id == observer.id:
                continue # Don't report self here, usually handled separately or implicitly

            # Check Distance
            dist = np.linalg.norm(np.array(player.pos) - np.array(observer.pos))
            if dist > self.vision_radius:
                continue

            # Check Line of Sight
            if self._has_line_of_sight(observer.pos, player.pos):
                visible_entities.append({
                    "id": player.id,
                    "pos": player.pos, # Ground truth, noise added later
                    "type": "player",
                    "role": player.role if player.dead else "unknown" # Can't see role usually unless dead/action
                })

        # 2. Could check for vents/tasks here (omitted for Phase 0 simplified)

        return visible_entities

    def _has_line_of_sight(self, start_pos: Tuple[float, float], end_pos: Tuple[float, float]) -> bool:
        """
        Casts a ray from start to end. Returns True if no wall is intersected.
        """
        ray = LineString([start_pos, end_pos])

        # Check intersection with all walls
        # Optimization: MapData could have a spatial index (STRtree) for walls
        # For Phase 0 (small map), iteration is acceptable

        for wall in self.map_data.walls:
            if ray.intersects(wall):
                return False

        return True
