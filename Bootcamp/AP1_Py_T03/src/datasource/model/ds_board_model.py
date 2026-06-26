from dataclasses import dataclass
from typing import List


@dataclass
class DSBoard:
    grid: List[List[int]]