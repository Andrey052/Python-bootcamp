from dataclasses import dataclass


@dataclass
class RefreshJwtRequest:
    refreshToken: str