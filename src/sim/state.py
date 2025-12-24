from dataclasses import dataclass, field
from typing import List, Tuple, Optional
import numpy as np

@dataclass
class PlayerState:
    id: str
    pos: Tuple[float, float]
    velocity: Tuple[float, float] = (0.0, 0.0)
    role: str = "crewmate" # "crewmate" or "impostor"
    color: Tuple[int, int, int] = (255, 0, 0) # RGB
    dead: bool = False

@dataclass
class GameState:
    players: List[PlayerState] = field(default_factory=list)
    map_data: Optional[object] = None # Reference to MapData
    time: float = 0.0
