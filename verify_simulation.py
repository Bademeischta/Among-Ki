import time
import argparse
from src.sim.env import AmongUsEnv
from src.agent.random_agent import RandomAgent

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--render", action="store_true", help="Enable pygame visualization")
    args = parser.parse_args()

    # Create Environment
    render_mode = "human" if args.render else None
    env = AmongUsEnv(render_mode=render_mode)
    agent = RandomAgent()

    print("Resetting Environment...")
    obs, _ = env.reset()
    print(f"Initial Observation keys: {obs.keys()}")

    # Run Loop
    for i in range(args.steps):
        action = agent.get_action(obs)

        # Step
        obs, reward, terminated, truncated, info = env.step(action)

        # Verify Observation Structure
        if i % 100 == 0:
            print(f"Step {i}:")
            print(f"  My Pos: {obs['my_pos']}")
            print(f"  Visible Entities: {len(obs['visible_entities'])}")
            if len(obs['visible_entities']) > 0:
                print(f"  First Visible: {obs['visible_entities'][0]}")

        # Verification Checks
        # 1. Physics: Ensure positions don't jump (handled by physics engine, but we can monitor)
        # 2. Fog of War: We rely on the visual check or the fact that visible entities count fluctuates

        if args.render:
            # Handle Pygame events to allow closing window
            import pygame
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    env.close()
                    return

            # Cap framerate if rendering
            # clock tick is inside env.render()
            pass
        else:
            # Run faster without render
            pass

    env.close()
    print("Simulation finished successfully.")

if __name__ == "__main__":
    main()
