import pygame
import numpy as np
from src.sim.state import GameState

# Simple coordinate transformer
# Map coords: approx -80 to 80
# Screen: 800x600

SCALE = 5.0
OFFSET_X = 400
OFFSET_Y = 300

def to_screen(pos):
    x, y = pos
    sx = int(x * SCALE + OFFSET_X)
    sy = int(y * SCALE + OFFSET_Y)
    return (sx, sy)

def render_frame(surface, game_state: GameState, agent_id: str):
    surface.fill((0, 0, 0)) # Black background

    # Draw Map Walls
    if game_state.map_data:
        walls = game_state.map_data.get_walls()
        for wall in walls:
            if wall.is_empty: continue
            # Handle LineString
            coords = list(wall.coords)
            screen_coords = [to_screen(p) for p in coords]
            if len(screen_coords) >= 2:
                pygame.draw.lines(surface, (100, 100, 100), False, screen_coords, 2)

    # Draw Players
    for player in game_state.players:
        color = player.color
        if player.id == agent_id:
            color = (0, 255, 0) # Green for Agent

        spos = to_screen(player.pos)
        pygame.draw.circle(surface, color, spos, 5)

        # ID text
        # font = pygame.font.SysFont(None, 16)
        # img = font.render(player.id, True, (255, 255, 255))
        # surface.blit(img, (spos[0]+5, spos[1]+5))

    # Draw View Cone / Rays for Agent
    # (Optional: Visualizing what the agent sees)

    pygame.display.flip()
