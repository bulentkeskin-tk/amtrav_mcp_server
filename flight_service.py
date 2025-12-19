from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from models import Booking, Flight
from protocol import call_tool_result_text


class FlightService:
    def __init__(self) -> None:
        self._flights: List[Flight] = []
        self._bookings: List[Booking] = []
        self._booking_counter = 1000
        self._initialize_mock_data()

    def _initialize_mock_data(self) -> None:
        now = datetime.utcnow()

        self._flights.extend(
            [
                Flight(
                    flight_number="AA100",
                    airline="American Airlines",
                    origin="JFK",
                    destination="LAX",
                    departure_time=(now + timedelta(days=1)).replace(hour=8, minute=0, second=0, microsecond=0),
                    arrival_time=(now + timedelta(days=1)).replace(hour=14, minute=0, second=0, microsecond=0),
                    duration=timedelta(hours=6),
                    available_cabin_classes=["Economy", "Business", "First"],
                    economy_price=350.00,
                    business_price=1200.00,
                    first_price=2500.00,
                    seats_available=120,
                ),
                Flight(
                    flight_number="UA2567",
                    airline="United Airlines",
                    origin="LAX",
                    destination="ORD",
                    departure_time=(now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0),
                    arrival_time=(now + timedelta(days=1)).replace(hour=16, minute=0, second=0, microsecond=0),
                    duration=timedelta(hours=4),
                    available_cabin_classes=["Economy", "Business"],
                    economy_price=280.00,
                    business_price=950.00,
                    first_price=0.0,
                    seats_available=85,
                ),
                Flight(
                    flight_number="DL450",
                    airline="Delta Airlines",
                    origin="JFK",
                    destination="MIA",
                    departure_time=(now + timedelta(days=2)).replace(hour=7, minute=0, second=0, microsecond=0),
                    arrival_time=(now + timedelta(days=2)).replace(hour=10, minute=0, second=0, microsecond=0),
                    duration=timedelta(hours=3),
                    available_cabin_classes=["Economy", "Business", "First"],
                    economy_price=220.00,
                    business_price=780.00,
                    first_price=1800.00,
                    seats_available=95,
                ),
                Flight(
                    flight_number="SW789",
                    airline="Southwest Airlines",
                    origin="LAX",
                    destination="SFO",
                    departure_time=(now + timedelta(days=1)).replace(hour=15, minute=0, second=0, microsecond=0),
                    arrival_time=(now + timedelta(days=1)).replace(hour=16, minute=30, second=0, microsecond=0),
                    duration=timedelta(minutes=90),
                    available_cabin_classes=["Economy"],
                    economy_price=120.00,
                    business_price=0.0,
                    first_price=0.0,
                    seats_available=140,
                ),
            ]
        )

        self._bookings.append(
            Booking(
                booking_id="BK1001",
                email="john@example.com",
                passenger_name="John Doe",
                flight_number="AA100",
                origin="JFK",
                destination="LAX",
                departure_time=(now + timedelta(days=1)).replace(hour=8, minute=0, second=0, microsecond=0),
                total_price=350.00,
                status="Confirmed",
                booking_date=now - timedelta(days=5),
            )
        )

    # --- core operations ---

    def search_flights(
        self, *, origin: str, destination: str, departure_date: datetime, cabin_class: str = "Economy"
    ) -> List[Flight]:
        # Same idea as the C# sample: mutate one random flight to "fit" the query.
        flight = random.choice(self._flights)
        flight.origin = origin
        flight.destination = destination
        flight.departure_time = departure_date.replace(
            hour=flight.departure_time.hour, minute=0, second=0, microsecond=0
        )
        flight.available_cabin_classes = [cabin_class]

        out: List[Flight] = []
        for f in self._flights:
            if f.origin.lower() != origin.lower():
                continue
            if f.destination.lower() != destination.lower():
                continue
            if f.departure_time.date() != departure_date.date():
                continue
            if cabin_class.lower() not in {c.lower() for c in f.available_cabin_classes}:
                continue
            out.append(f)
        return out

    def list_bookings(self, *, email: str) -> List[Booking]:
        return [b for b in self._bookings if b.email.lower() == email.lower() and b.status != "Cancelled"]

    def create_booking(
        self,
        *,
        email: str,
        flight_number: str,
        passenger_name: str,
        origin: str,
        destination: str,
        departure_time: datetime,
        total_price: float,
    ) -> Booking:
        self._booking_counter += 1
        booking = Booking(
            booking_id=f"BK{self._booking_counter}",
            email=email,
            passenger_name=passenger_name,
            flight_number=flight_number,
            origin=origin,
            destination=destination,
            departure_time=departure_time,
            total_price=total_price,
            status="Confirmed",
            booking_date=datetime.utcnow(),
        )
        self._bookings.append(booking)
        return booking

    def modify_booking(
        self, *, email: str, booking_id: str, new_passenger_name: Optional[str], new_flight_number: Optional[str]
    ) -> Optional[Booking]:
        booking = next(
            (
                b
                for b in self._bookings
                if b.booking_id.lower() == booking_id.lower()
                and b.email.lower() == email.lower()
                and b.status != "Cancelled"
            ),
            None,
        )
        if booking is None:
            return None

        if new_passenger_name:
            booking.passenger_name = new_passenger_name
        if new_flight_number:
            booking.flight_number = new_flight_number
        return booking

    def cancel_booking(self, *, email: str, booking_id: str) -> Optional[Booking]:
        booking = next(
            (
                b
                for b in self._bookings
                if b.booking_id.lower() == booking_id.lower()
                and b.email.lower() == email.lower()
                and b.status != "Cancelled"
            ),
            None,
        )
        if booking is None:
            return None
        booking.status = "Cancelled"
        return booking

    # --- MCP tool wrappers ---

    def execute_search_flights(self, args: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        if not args:
            return call_tool_result_text("Arguments are required", is_error=True)

        origin = str(args.get("origin") or "").strip()
        destination = str(args.get("destination") or "").strip()
        departure_date_str = str(args.get("departureDate") or "").strip()
        cabin_class = str(args.get("cabinClass") or "Economy").strip() or "Economy"

        if not origin:
            return call_tool_result_text("origin is required", is_error=True)
        if not destination:
            return call_tool_result_text("destination is required", is_error=True)
        if not departure_date_str:
            return call_tool_result_text("departureDate is required", is_error=True)

        departure_date = _try_parse_date(departure_date_str)
        if departure_date is None:
            return call_tool_result_text(
                "Invalid departure date format. Please use YYYY-MM-DD format.", is_error=True
            )

        flights = self.search_flights(
            origin=origin, destination=destination, departure_date=departure_date, cabin_class=cabin_class
        )

        if not flights:
            return call_tool_result_text(
                f"No flights found from {origin} to {destination} on {departure_date:%Y-%m-%d} in {cabin_class} class."
            )

        lines = [
            f"Found {len(flights)} flight(s) from {origin} to {destination} on {departure_date:%Y-%m-%d} in {cabin_class} class:",
            "",
        ]

        for f in flights:
            price = f.economy_price
            if cabin_class.lower() == "business":
                price = f.business_price
            elif cabin_class.lower() == "first":
                price = f.first_price

            hours = int(f.duration.total_seconds() // 3600)
            minutes = int((f.duration.total_seconds() % 3600) // 60)

            lines.extend(
                [
                    f"Flight: {f.flight_number} ({f.airline})",
                    f"  Departure: {f.departure_time:%Y-%m-%d %H:%M}",
                    f"  Arrival: {f.arrival_time:%Y-%m-%d %H:%M}",
                    f"  Duration: {hours}h {minutes}m",
                    f"  Price: ${price:.2f}",
                    f"  Seats Available: {f.seats_available}",
                    "",
                ]
            )

        return call_tool_result_text("\n".join(lines).rstrip() + "\n")

    def execute_list_bookings(self, args: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        if not args:
            return call_tool_result_text("Arguments are required", is_error=True)

        email = str(args.get("email") or "").strip()
        if not email:
            return call_tool_result_text("email is required", is_error=True)

        bookings = self.list_bookings(email=email)
        if not bookings:
            return call_tool_result_text(f"No bookings found for email: {email}")

        lines = [f"Found {len(bookings)} booking(s) for {email}:", ""]
        for b in bookings:
            lines.extend(
                [
                    f"Booking ID: {b.booking_id}",
                    f"  Passenger: {b.passenger_name}",
                    f"  Flight: {b.flight_number}",
                    f"  Route: {b.origin} → {b.destination}",
                    f"  Departure: {b.departure_time:%Y-%m-%d %H:%M}",
                    f"  Total Price: ${b.total_price:.2f}",
                    f"  Status: {b.status}",
                    f"  Booked On: {b.booking_date:%Y-%m-%d %H:%M}",
                    "",
                ]
            )

        return call_tool_result_text("\n".join(lines).rstrip() + "\n")

    def execute_create_booking(self, args: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        if not args:
            return call_tool_result_text("Arguments are required", is_error=True)

        email = str(args.get("email") or "").strip()
        flight_number = str(args.get("flightNumber") or "").strip()
        passenger_name = str(args.get("passengerName") or "").strip()
        origin = str(args.get("origin") or "").strip()
        destination = str(args.get("destination") or "").strip()
        departure_time_str = str(args.get("departureTime") or "").strip()
        total_price_raw = args.get("totalPrice")

        missing = [k for k, v in {
            "email": email,
            "flightNumber": flight_number,
            "passengerName": passenger_name,
            "origin": origin,
            "destination": destination,
            "departureTime": departure_time_str,
            "totalPrice": total_price_raw,
        }.items() if v is None or (isinstance(v, str) and not v)]

        if missing:
            return call_tool_result_text(f"Missing required field(s): {', '.join(missing)}", is_error=True)

        departure_time = _try_parse_datetime(departure_time_str)
        if departure_time is None:
            return call_tool_result_text(
                "Invalid departure time format. Please use YYYY-MM-DD HH:mm format.", is_error=True
            )

        try:
            total_price = float(total_price_raw)
        except Exception:
            return call_tool_result_text("Invalid total price format.", is_error=True)

        booking = self.create_booking(
            email=email,
            flight_number=flight_number,
            passenger_name=passenger_name,
            origin=origin,
            destination=destination,
            departure_time=departure_time,
            total_price=total_price,
        )

        lines = [
            "✓ Booking created successfully!",
            "",
            f"Booking ID: {booking.booking_id}",
            f"Passenger: {booking.passenger_name}",
            f"Email: {booking.email}",
            f"Flight: {booking.flight_number}",
            f"Route: {booking.origin} → {booking.destination}",
            f"Departure: {booking.departure_time:%Y-%m-%d %H:%M}",
            f"Total Price: ${booking.total_price:.2f}",
            f"Status: {booking.status}",
            f"Confirmation Number: {booking.booking_id}",
        ]
        return call_tool_result_text("\n".join(lines) + "\n")

    def execute_modify_booking(self, args: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        if not args:
            return call_tool_result_text("Arguments are required", is_error=True)

        email = str(args.get("email") or "").strip()
        booking_id = str(args.get("bookingId") or "").strip()
        new_passenger_name = str(args.get("newPassengerName") or "").strip() or None
        new_flight_number = str(args.get("newFlightNumber") or "").strip() or None

        if not email:
            return call_tool_result_text("email is required", is_error=True)
        if not booking_id:
            return call_tool_result_text("bookingId is required", is_error=True)
        if not new_passenger_name and not new_flight_number:
            return call_tool_result_text(
                "At least one of newPassengerName or newFlightNumber must be provided.", is_error=True
            )

        booking = self.modify_booking(
            email=email,
            booking_id=booking_id,
            new_passenger_name=new_passenger_name,
            new_flight_number=new_flight_number,
        )
        if booking is None:
            return call_tool_result_text(
                f"Booking {booking_id} not found for email {email}, or it has been cancelled.", is_error=True
            )

        lines = [
            "✓ Booking modified successfully!",
            "",
            f"Booking ID: {booking.booking_id}",
            f"Passenger: {booking.passenger_name}",
            f"Email: {booking.email}",
            f"Flight: {booking.flight_number}",
            f"Route: {booking.origin} → {booking.destination}",
            f"Departure: {booking.departure_time:%Y-%m-%d %H:%M}",
            f"Total Price: ${booking.total_price:.2f}",
            f"Status: {booking.status}",
        ]
        return call_tool_result_text("\n".join(lines) + "\n")

    def execute_cancel_booking(self, args: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        if not args:
            return call_tool_result_text("Arguments are required", is_error=True)

        email = str(args.get("email") or "").strip()
        booking_id = str(args.get("bookingId") or "").strip()
        if not email:
            return call_tool_result_text("email is required", is_error=True)
        if not booking_id:
            return call_tool_result_text("bookingId is required", is_error=True)

        booking = self.cancel_booking(email=email, booking_id=booking_id)
        if booking is None:
            return call_tool_result_text(
                f"Booking {booking_id} not found for email {email}, or it is already cancelled.", is_error=True
            )

        lines = [
            "✓ Booking cancelled successfully!",
            "",
            f"Booking ID: {booking.booking_id}",
            f"Passenger: {booking.passenger_name}",
            f"Email: {booking.email}",
            f"Flight: {booking.flight_number}",
            f"Route: {booking.origin} → {booking.destination}",
            f"Departure: {booking.departure_time:%Y-%m-%d %H:%M}",
            f"Total Price: ${booking.total_price:.2f}",
            f"Status: {booking.status}",
            "",
            "Refund will be processed within 5-7 business days.",
        ]
        return call_tool_result_text("\n".join(lines) + "\n")


def _try_parse_date(value: str) -> Optional[datetime]:
    value = value.strip()
    # Accept YYYY-MM-DD (primary), and tolerate full ISO strings.
    try:
        if len(value) == 10:
            return datetime.strptime(value, "%Y-%m-%d")
        return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
    except Exception:
        return None


def _try_parse_datetime(value: str) -> Optional[datetime]:
    value = value.strip()
    # Primary: YYYY-MM-DD HH:mm
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except Exception:
            pass

    # Tolerate ISO with seconds/timezone.
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
    except Exception:
        return None
