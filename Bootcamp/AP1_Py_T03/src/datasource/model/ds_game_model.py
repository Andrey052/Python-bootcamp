from dataclasses import dataclass

from datasource.model.ds_board_model import DSBoard


@dataclass
class DSGame:
    id: str
    board: DSBoard