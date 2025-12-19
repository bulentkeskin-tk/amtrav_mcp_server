from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


Json = Dict[str, Any]


@dataclass
class JsonRpcError:
    code: int
    message: str
    data: Any = None

    def to_dict(self) -> Json:
        out: Json = {"code": self.code, "message": self.message}
        if self.data is not None:
            out["data"] = self.data
        return out


def jsonrpc_response(*, request_id: Any, result: Any = None, error: Optional[JsonRpcError] = None) -> Json:
    payload: Json = {"jsonrpc": "2.0", "id": request_id}
    if error is not None:
        payload["error"] = error.to_dict()
    else:
        payload["result"] = result
    return payload


def initialize_result() -> Json:
    return {
        "protocolVersion": "2024-11-05",
        "serverInfo": {"name": "AmTrav MCP Server", "version": "1.0.0"},
        "capabilities": {"tools": {}},
    }


def tools_list_result() -> Json:
    # Mirrors the C# tool list and input schemas.
    return {
        "tools": [
            {
                "name": "SearchFlights",
                "description": "Search for available flights based on origin, destination, date, and cabin class",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "origin": {
                            "type": "string",
                            "description": "Origin airport code (e.g., 'JFK', 'LAX', 'ORD')",
                        },
                        "destination": {
                            "type": "string",
                            "description": "Destination airport code (e.g., 'SFO', 'MIA', 'CHI')",
                        },
                        "departureDate": {
                            "type": "string",
                            "description": "Departure date in YYYY-MM-DD format",
                        },
                        "cabinClass": {
                            "type": "string",
                            "description": "Cabin class: Economy, Business, or First (default: Economy)",
                        },
                    },
                    "required": ["origin", "destination", "departureDate"],
                },
            },
            {
                "name": "ListBookings",
                "description": "Retrieve all flight bookings associated with a specific email address",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "email": {"type": "string", "description": "Customer email address"}
                    },
                    "required": ["email"],
                },
            },
            {
                "name": "CreateBooking",
                "description": "Create a new flight booking for a customer",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "email": {"type": "string", "description": "Customer email address"},
                        "flightNumber": {
                            "type": "string",
                            "description": "Flight number to book (e.g., 'AA100', 'UA2567')",
                        },
                        "passengerName": {"type": "string", "description": "Full name of the passenger"},
                        "origin": {"type": "string", "description": "Origin airport code"},
                        "destination": {"type": "string", "description": "Destination airport code"},
                        "departureTime": {
                            "type": "string",
                            "description": "Departure date and time in YYYY-MM-DD HH:mm format",
                        },
                        "totalPrice": {"type": "number", "description": "Total price of the booking"},
                    },
                    "required": [
                        "email",
                        "flightNumber",
                        "passengerName",
                        "origin",
                        "destination",
                        "departureTime",
                        "totalPrice",
                    ],
                },
            },
            {
                "name": "ModifyBooking",
                "description": "Modify an existing booking's passenger name or flight number",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "email": {"type": "string", "description": "Customer email address"},
                        "bookingId": {"type": "string", "description": "Booking ID to modify"},
                        "newPassengerName": {
                            "type": "string",
                            "description": "New passenger name (if changing)",
                        },
                        "newFlightNumber": {
                            "type": "string",
                            "description": "New flight number (if changing)",
                        },
                    },
                    "required": ["email", "bookingId"],
                },
            },
            {
                "name": "CancelBooking",
                "description": "Cancel an existing flight booking",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "email": {"type": "string", "description": "Customer email address"},
                        "bookingId": {"type": "string", "description": "Booking ID to cancel"},
                    },
                    "required": ["email", "bookingId"],
                },
            },
        ]
    }


def call_tool_result_text(text: str, *, is_error: bool = False) -> Json:
    out: Json = {"content": [{"type": "text", "text": text}]}
    if is_error:
        out["isError"] = True
    return out
