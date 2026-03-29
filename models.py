from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Driver:
    id: str
    name: str
    bus_id: Optional[str] = None
    is_active: bool = True

@dataclass
class Trip:
    id: Optional[int]
    driver_id: str
    bus_id: str
    route_id: str
    status: str = "active"
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

@dataclass
class GpsLog:
    trip_id: int
    latitude: float
    longitude: float

@dataclass
class EmergencyAlert:
    driver_id: str
    trip_id: Optional[int]
    resolved: bool = False
