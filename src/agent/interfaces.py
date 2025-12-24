from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple

class PerceptionInterface(ABC):
    @abstractmethod
    def process(self, observation: Dict[str, Any]) -> Any:
        pass

class WorldModelInterface(ABC):
    @abstractmethod
    def update(self, perception_output: Any):
        pass

class BaseAgent(ABC):
    @abstractmethod
    def get_action(self, observation: Dict[str, Any]) -> Tuple[float, float]:
        pass
