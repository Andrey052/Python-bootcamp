from dataclasses import dataclass
from typing import List


@dataclass
class WebBoard:
    grid: List[List[int]]