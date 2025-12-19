from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List


@dataclass
class Flight:
    flight_number: str
    airline: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    duration: timedelta
    available_cabin_classes: List[str] = field(default_factory=list)
    economy_price: float = 0.0
    business_price: float = 0.0
    first_price: float = 0.0
    seats_available: int = 0


@dataclass
class Booking:
    booking_id: str
    email: str
    passenger_name: str
    flight_number: str
    origin: str
    destination: str
    departure_time: datetime
    total_price: float
    status: str = "Confirmed"
    booking_date: datetime = field(default_factory=lambda: datetime.utcnow())
