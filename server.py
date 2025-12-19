from __future__ import annotations

import json
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict, Optional

from flight_service import FlightService
from protocol import JsonRpcError, initialize_result, jsonrpc_response, tools_list_result


class McpHandler(BaseHTTPRequestHandler):
    server_version = "AmTravMcpServer/1.0"

    def do_POST(self) -> None:
        if self.path != "/mcp":
            self._send_text(404, "Not Found")
            return

        now = datetime.now().strftime("%H:%M")
        sys.stdout.write(f"{now}: POST /mcp\n")
        sys.stdout.flush()

        try:
            length = int(self.headers.get("Content-Length") or "0")
            raw = self.rfile.read(length) if length > 0 else b""
            request = json.loads(raw.decode("utf-8") or "{}")
        except Exception as ex:
            self._send_json(400, {"error": str(ex)})
            return

        request_id = request.get("id")
        method = request.get("method")
        params = request.get("params") or {}

        sys.stdout.write(f"REQUEST: Method={method}, Id={request_id}\n")
        sys.stdout.flush()

        result: Any = None
        error: Optional[JsonRpcError] = None

        try:
            if not isinstance(method, str) or not method:
                raise Exception("Missing method")

            if method == "initialize":
                result = initialize_result()
            elif method == "tools/list":
                result = tools_list_result()
            elif method == "tools/call":
                result = self._handle_tool_call(params)
            else:
                raise Exception(f"Unknown method: {method}")
        except Exception as ex:
            error = JsonRpcError(code=-32603, message=str(ex))

        payload = jsonrpc_response(request_id=request_id, result=result, error=error)

        sys.stdout.write(f"RESPONSE: Success={error is None}, Method={method}\n")
        sys.stdout.flush()

        self._send_json(200, payload)

    def _handle_tool_call(self, params: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(params, dict):
            raise Exception("params is required for tools/call")

        name = params.get("name")
        args = params.get("arguments")
        if not isinstance(name, str) or not name.strip():
            raise Exception("Tool name is required")

        sys.stdout.write(f"Calling: {name}\n")
        sys.stdout.flush()

        service: FlightService = self.server.flight_service  # type: ignore[attr-defined]

        if name == "SearchFlights":
            return service.execute_search_flights(args)
        if name == "ListBookings":
            return service.execute_list_bookings(args)
        if name == "CreateBooking":
            return service.execute_create_booking(args)
        if name == "ModifyBooking":
            return service.execute_modify_booking(args)
        if name == "CancelBooking":
            return service.execute_cancel_booking(args)

        raise Exception(f"Tool not found: {name}")

    def log_message(self, fmt: str, *args: Any) -> None:
        # Keep output simple and consistent with the C# sample.
        return

    def _send_text(self, status: int, text: str) -> None:
        body = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class McpHttpServer(HTTPServer):
    def __init__(self, server_address: tuple[str, int]) -> None:
        super().__init__(server_address, McpHandler)
        self.flight_service = FlightService()


def main() -> None:
    host = "127.0.0.1"
    port = 3000

    print("╔═══════════════════════════════════════╗")
    print("║   AmTrav MCP Server v1.0.0 (Python)   ║")
    print("╚═══════════════════════════════════════╝")
    print()
    print(f"Server starting on http://{host}:{port}")
    print(f"MCP endpoint: POST http://{host}:{port}/mcp")
    print()
    print("Available Tools:")
    print(" - SearchFlights")
    print(" - ListBookings")
    print(" - CreateBooking")
    print(" - ModifyBooking")
    print(" - CancelBooking")
    print()
    print("Press Ctrl+C to shutdown")
    print()

    server = McpHttpServer((host, port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
