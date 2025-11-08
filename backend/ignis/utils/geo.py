import math
from typing import Tuple

EARTH_RADIUS_KM = 6371.0


def haversine_distance_km(
    lat1: float, lon1: float, lat2: float, lon2: float
) -> float:
    lat1_rad, lon1_rad, lat2_rad, lon2_rad = map(
        math.radians, [lat1, lon1, lat2, lon2]
    )
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_KM * c


def bounding_box_from_center(
    latitude: float, longitude: float, size_km: float
) -> Tuple[float, float, float, float]:
    """
    Returns north, south, east, west bounds.
    """
    delta_lat = math.degrees(size_km / (2 * EARTH_RADIUS_KM))
    delta_lon = math.degrees(
        size_km / (2 * EARTH_RADIUS_KM * math.cos(math.radians(latitude)))
    )
    north = latitude + delta_lat
    south = latitude - delta_lat
    east = longitude + delta_lon
    west = longitude - delta_lon
    return north, south, east, west


def grid_cell_area(size_km: float) -> float:
    return size_km * size_km

