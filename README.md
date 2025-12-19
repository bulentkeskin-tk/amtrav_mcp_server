# AmTrav MCP Server (Python)

This is a tiny, dependency-free example of an MCP-style server using JSON-RPC over HTTP.

It exposes five tools:
- `SearchFlights`
- `ListBookings`
- `CreateBooking`
- `ModifyBooking`
- `CancelBooking`

## Run

From this folder:

```bash
python server.py
```

The server listens on `http://127.0.0.1:3000`.

## Try It (example JSON-RPC)

Initialize:

```bash
curl -sS -X POST http://127.0.0.1:3000/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize"}'
```

List tools:

```bash
curl -sS -X POST http://127.0.0.1:3000/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

Call a tool (`SearchFlights`):

```bash
curl -sS -X POST http://127.0.0.1:3000/mcp \
  -H 'Content-Type: application/json' \
  -d @- <<'JSON'
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "SearchFlights",
    "arguments": {
      "origin": "JFK",
      "destination": "LAX",
      "departureDate": "2025-12-20",
      "cabinClass": "Economy"
    }
  }
}
JSON
```

## Notes

- This is intentionally "toy" code meant for learning the MCP idea.
- All data is in-memory mock data; restarting the server resets bookings.
