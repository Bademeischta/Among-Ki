import random
from typing import Dict, Any, Tuple
from src.agent.interfaces import BaseAgent

class RandomAgent(BaseAgent):
    def get_action(self, observation: Dict[str, Any]) -> Tuple[float, float]:
        # Return random vector (-1 to 1)
        dx = random.uniform(-1.0, 1.0)
        dy = random.uniform(-1.0, 1.0)
        return (dx, dy)
