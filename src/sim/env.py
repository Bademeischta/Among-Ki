import gymnasium as gym
from gymnasium import spaces
import numpy as np
from typing import Dict, Any, Tuple
import random

from src.sim.map_loader import MapData
from src.sim.state import GameState, PlayerState
from src.sim.physics import PhysicsEngine
from src.sim.visibility import VisibilityEngine

class AmongUsEnv(gym.Env):
    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 30}

    def __init__(self, render_mode=None):
        self.map_data = MapData()
        self.physics = PhysicsEngine(self.map_data)
        self.visibility = VisibilityEngine(self.map_data)

        self.render_mode = render_mode
        self.window = None
        self.clock = None

        # Action Space: Move X, Move Y (-1.0 to 1.0)
        # We might add discrete actions (Kill, Use) later.
        # For now, simple continuous movement vector.
        self.action_space = spaces.Box(low=-1.0, high=1.0, shape=(2,), dtype=np.float32)

        # Observation Space: This is tricky because it's a dynamic Dict.
        # Gym prefers fixed spaces. For Phase 0 Custom Env, we can just return Dict
        # and define a dummy space or a complex Dict space.
        # We will use a loose Dict space definition.
        self.observation_space = spaces.Dict({
            "my_pos": spaces.Box(low=-100, high=100, shape=(2,), dtype=np.float32),
             # Visible entities is dynamic length, so hard to specify in Gym Standard.
             # We will treat the output of get_observation() as the "info" or processed obs.
             # But for Gym compliance, we define a simplified space here.
        })

        self.game_state = GameState()
        self.agent_id = "Agent_0"
        self.num_npcs = 9

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)

        self.game_state = GameState()
        self.game_state.map_data = self.map_data

        # Spawn Agent
        start_pos = self.map_data.get_random_spawn_point()
        agent = PlayerState(id=self.agent_id, pos=start_pos, color=(0, 0, 255))
        self.game_state.players.append(agent)

        # Spawn NPCs
        for i in range(self.num_npcs):
            pos = self.map_data.get_random_spawn_point()
            npc = PlayerState(id=f"NPC_{i}", pos=pos, color=(255, 0, 0))
            self.game_state.players.append(npc)

        return self.get_observation(), {}

    def step(self, action):
        # Action is (dx, dy)
        move_vec = (float(action[0]), float(action[1]))

        # 1. Move Agent
        agent = self._get_player(self.agent_id)
        if agent:
            # Scale movement speed
            speed = 0.5 # units per tick
            scaled_vec = (move_vec[0] * speed, move_vec[1] * speed)
            new_pos = self.physics.move_player(agent, scaled_vec)
            agent.pos = new_pos
            agent.velocity = scaled_vec

        # 2. Move NPCs (Random Walk)
        for player in self.game_state.players:
            if player.id == self.agent_id: continue

            # Simple random walk
            if np.random.random() < 0.1: # Change direction occasionally
                vx = np.random.uniform(-1, 1)
                vy = np.random.uniform(-1, 1)
                player.velocity = (vx * 0.3, vy * 0.3)

            new_pos = self.physics.move_player(player, player.velocity)
            player.pos = new_pos

        # 3. Observation
        observation = self.get_observation()

        # 4. Reward & Done
        reward = 0.0
        terminated = False
        truncated = False
        info = {}

        if self.render_mode == "human":
            self.render()

        return observation, reward, terminated, truncated, info

    def get_observation(self):
        agent = self._get_player(self.agent_id)
        if not agent:
            return {}

        visible = self.visibility.get_visible_entities(agent, self.game_state)

        # Add Noise
        noisy_visible = []
        noise_std = 0.5 # Standard deviation for noise

        for entity in visible:
            true_pos = entity["pos"]
            noise = np.random.normal(0, noise_std, 2)
            noisy_pos = (true_pos[0] + noise[0], true_pos[1] + noise[1])

            noisy_entity = entity.copy()
            noisy_entity["pos"] = noisy_pos
            noisy_visible.append(noisy_entity)

        return {
            "my_pos": agent.pos,
            "visible_entities": noisy_visible
        }

    def _get_player(self, p_id):
        for p in self.game_state.players:
            if p.id == p_id:
                return p
        return None

    def render(self):
        if self.render_mode == "human":
            import pygame
            from src.viz.debug_render import render_frame

            if self.window is None:
                pygame.init()
                pygame.display.init()
                self.window = pygame.display.set_mode((800, 600))
                self.clock = pygame.time.Clock()

            render_frame(self.window, self.game_state, self.agent_id)
            self.clock.tick(self.metadata["render_fps"])

    def close(self):
        if self.window is not None:
            import pygame
            pygame.display.quit()
            pygame.quit()
