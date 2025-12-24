import numpy as np
from shapely.geometry import Point, LineString
from typing import Tuple
from src.sim.state import PlayerState
from src.sim.map_loader import MapData

class PhysicsEngine:
    def __init__(self, map_data: MapData):
        self.map_data = map_data
        self.player_radius = 0.5 # Approximate player radius in game units

    def move_player(self, player: PlayerState, vector: Tuple[float, float]) -> Tuple[float, float]:
        """
        Attempts to move the player by the given vector.
        Handles collision with walls (sliding).
        Returns the new position.
        """
        if player.dead:
            return player.pos

        dx, dy = vector
        current_pos = player.pos
        target_pos = (current_pos[0] + dx, current_pos[1] + dy)

        # Simple collision check: point in walkable polygon
        # A more robust one checks the path intersection with walls

        # 1. Check if target is valid
        if self._is_valid_position(target_pos):
            return target_pos

        # 2. If not, try sliding
        # Try moving only X
        target_pos_x = (current_pos[0] + dx, current_pos[1])
        if self._is_valid_position(target_pos_x):
            return target_pos_x

        # Try moving only Y
        target_pos_y = (current_pos[0], current_pos[1] + dy)
        if self._is_valid_position(target_pos_y):
            return target_pos_y

        # Blocked
        return current_pos

    def _is_valid_position(self, pos: Tuple[float, float]) -> bool:
        """
        Checks if the position is inside the walkable area and not colliding with walls.
        We use the map's walkable_area polygon for this.
        """
        point = Point(pos)
        # Check if point is inside the simplified walkable area
        # We also need to account for player radius (buffer)
        # For simplicity in Phase 0, we treat player as point.
        # But to prevent sticking to walls, we should check with buffer.

        # Phase 0: Point containment check
        return self.map_data.walkable_area.contains(point)
