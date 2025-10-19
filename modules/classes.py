from typing import NamedTuple


class Pressure(NamedTuple):
    mb: float
    inhg: float


class Temperature(NamedTuple):
    c: float
    f: float


class Humidity(NamedTuple):
    relative: float


class Wind(NamedTuple):
    direction_cardinal: str
    direction_degrees: float
    speed_mph: float
    speed_kt: float


class Visibility(NamedTuple):
    miles: float
