from dataclasses import dataclass


@dataclass
class JwtResponse:
    type: str
    accessToken: str
    refreshToken: str