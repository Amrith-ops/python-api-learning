# A tiny HTTP server built on the lesson 3 TCP socket. No frameworks, only Python's standard library.
#
# Analogy: the TCP socket is still the phone line from lesson 3. HTTP is the ORDER SLIP that both
# sides agree to read out over that line, always in the same layout:
#
#   REQUEST (the customer's slip)          RESPONSE (the shop's reply slip)
#   POST /orders HTTP/1.1                  HTTP/1.1 201 Created          <- first line
#   Host: 127.0.0.1:8000                   Content-Type: application/json <- headers, one per line
#   Content-Type: application/json         Content-Length: 41
#   Content-Length: 29                                                    <- one empty line
#                                          {"order_id": 1, "item": ...}  <- body
#   {"item": "apples", "qty": 2}
#
# This file reads the customer's slip by hand and writes the reply slip by hand,
# so you can see that HTTP is just text going over a TCP connection.
import json    # turns Python dicts/lists into JSON text and back
import socket  # the same handset from lesson 3

HOST = "127.0.0.1"  # this computer only (loopback)
PORT = 8000         # the "extension number" browsers and curl will dial

# The shop's shelf. A real API would read this from a database (later in the course).
PRODUCTS = [
    {"id": 1, "name": "apples", "price": 120, "unit": "kg"},
    {"id": 2, "name": "milk", "price": 30, "unit": "500 ml"},
    {"id": 3, "name": "bread", "price": 45, "unit": "loaf"},
]

# Order numbers are handed out one by one, like tokens at a counter.
# (They live in memory, so they reset every time you restart the server.)
next_order_id = 1

# Every status code this file uses, with the short phrase that goes on the first line.
REASONS = {
    200: "OK",
    201: "Created",
    400: "Bad Request",
    404: "Not Found",
    422: "Unprocessable Content",
}


def read_request(conn):
    """Read one whole HTTP request from the connection. Returns the raw bytes,
    or None if the other side sent nothing."""
    # Lesson 3, experiment 4: TCP is a stream, so one recv() may give us only PART of the slip.
    # So we keep a basket and keep adding to it until the slip is complete.
    data = b""

    # Step 1: read until we see the empty line (\r\n\r\n) that ends the headers.
    # HTTP lines end with \r\n (carriage return + new line), an old typewriter habit kept in the standard.
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(1024)   # up to 1024 bytes from the OS receive buffer
        if not chunk:             # b"" means the caller hung up
            return data or None   # None = they never said anything
        data += chunk

    # Step 2: split off the head (first line + headers) to find out how long the body is.
    head, _, body_so_far = data.partition(b"\r\n\r\n")
    content_length = 0
    for line in head.split(b"\r\n")[1:]:              # skip the first line, look at headers only
        name, _, value = line.partition(b":")
        if name.strip().lower() == b"content-length":  # header names ignore upper/lower case
            content_length = int(value.strip())

    # Step 3: Content-Length tells us exactly how many body bytes to expect.
    # This is HTTP's answer to lesson 3's "how do I know I have everything?" problem.
    while len(body_so_far) < content_length:
        chunk = conn.recv(1024)
        if not chunk:
            break
        body_so_far += chunk
        data += chunk

    return data


def parse_request(raw):
    """Split the raw slip into its parts: method, path, version, headers (dict) and body (text)."""
    head, _, body = raw.partition(b"\r\n\r\n")
    lines = head.decode("iso-8859-1").split("\r\n")  # HTTP headers are plain Latin-1 text

    # First line, e.g. "POST /orders HTTP/1.1" -> three words.
    method, path, version = lines[0].split(" ", 2)

    # Every other line is "Name: value". We store names in lower case so lookups are easy.
    headers = {}
    for line in lines[1:]:
        name, _, value = line.partition(":")
        headers[name.strip().lower()] = value.strip()

    return method, path, version, headers, body.decode("utf-8", errors="replace")


def build_response(status, content_type, body_text):
    """Write the reply slip by hand: status line, headers, empty line, body."""
    # Count bytes, not letters: "₹" is 1 letter but 3 bytes in UTF-8, and Content-Length means bytes.
    body_bytes = body_text.encode("utf-8")

    head = (
        f"HTTP/1.1 {status} {REASONS[status]}\r\n"   # status line: version, code, reason phrase
        f"Content-Type: {content_type}\r\n"          # what kind of body this is (HTML, JSON, ...)
        f"Content-Length: {len(body_bytes)}\r\n"     # how many body bytes follow, so the reader knows when to stop
        "Connection: close\r\n"                      # "I'll hang up after this reply"
        "\r\n"                                       # the empty line: headers end here
    )
    return head.encode("iso-8859-1") + body_bytes


def json_response(status, data):
    """Shortcut: turn a Python dict or list into JSON text and wrap it in a reply slip."""
    return build_response(status, "application/json", json.dumps(data))


def handle_create_order(body):
    """POST /orders: check the customer's order and either accept it or say what's wrong."""
    global next_order_id  # we change the shared token counter, so Python needs this line

    # 400 Bad Request: the slip itself is unreadable (not valid JSON at all).
    try:
        order = json.loads(body)
    except json.JSONDecodeError:
        return json_response(400, {"error": "body must be valid JSON"})

    # 422: we can READ the slip, but what it says doesn't make sense for our shop.
    if not isinstance(order, dict):
        return json_response(422, {"error": "body must be a JSON object like {\"item\": ..., \"qty\": ...}"})

    item = order.get("item")
    qty = order.get("qty")

    if not isinstance(item, str) or not item:
        return json_response(422, {"error": "item must be a non-empty string"})

    # bool is checked separately because Python treats True as the number 1.
    if not isinstance(qty, int) or isinstance(qty, bool) or qty < 1:
        return json_response(422, {"error": "qty must be a positive whole number"})

    # 201 Created: the order is accepted, and here is its new token number.
    new_order = {"order_id": next_order_id, "item": item, "qty": qty}
    next_order_id += 1
    return json_response(201, new_order)

def handlehealth_check():
    """GET /health: return a simple health check response."""
    return json_response(200, {"status": "ok"})


def route(method, path, body):
    """The counter clerk: look at WHAT the customer wants (method) and WHERE (path), pick the right reply."""
    if method == "GET" and path == "/":
        html = "<h1>Hello from your own HTTP server!</h1><p>Try <a href='/products'>/products</a>.</p>"
        return build_response(200, "text/html; charset=utf-8", html)

    if method == "GET" and path == "/products":
        return json_response(200, PRODUCTS)

    if method == "POST" and path == "/orders":
        return handle_create_order(body)

    if method == "GET" and path == "/health":
        return handlehealth_check()

    # Nothing matched: 404 Not Found, as plain text. (Your turn, exercise 2, changes this.)
    return build_response(404, "text/plain; charset=utf-8", {"error":"Not found"})


def main():
    # Lesson 3 again: pick up a handset (IPv4, TCP), allow quick restarts, claim port 8000, switch the ringer on.
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    # Windows quirk: while accept() is waiting, Windows doesn't let Ctrl+C through, so the server
    # looks stuck. With a 1 second timeout, accept() gives up every second, Python gets a chance to
    # notice Ctrl+C, and we simply go back to waiting if nobody called.
    server.settimeout(1)

    print(f"HTTP server running on http://{HOST}:{PORT}/  (press Ctrl+C to stop)")

    try:
        # Unlike lesson 3, we don't stop after one caller: a server answers call after call, forever.
        while True:
            try:
                conn, (client_ip, client_port) = server.accept()
            except socket.timeout:
                continue  # nobody called in the last second; wait again

            # Don't let one silent caller hold the line for ever. Browsers sometimes open a spare
            # connection "just in case" and send nothing on it; after 2 seconds we hang up on it.
            conn.settimeout(2)

            try:
                raw = read_request(conn)
                if raw is None:
                    continue  # an empty call (the browser's spare line): nothing to answer

                # Show the customer's slip exactly as it arrived, so you can see HTTP is just text.
                print(f"\n----- request from {client_ip}:{client_port} -----")
                print(raw.decode("utf-8", errors="replace"))

                method, path, version, headers, body = parse_request(raw)
                response = route(method, path, body)

                # Send the reply slip back down the same line (TCP delivers it in order).
                conn.sendall(response)
                status_line = response.split(b"\r\n", 1)[0].decode()  # e.g. "HTTP/1.1 201 Created"
                print(f"----- replied: {status_line} -----")
            except socket.timeout:
                print(f"\n(caller {client_ip}:{client_port} went quiet, hanging up)")
            except ValueError:
                # The first line wasn't "METHOD PATH VERSION" (someone sent something that isn't HTTP).
                conn.sendall(build_response(400, "text/plain; charset=utf-8", "Bad request"))
            finally:
                conn.close()  # hang up this caller's handset (FIN), whatever happened
    except KeyboardInterrupt:
        print("\nCtrl+C pressed, shutting down")
    finally:
        server.close()  # put the main handset down and free port 8000
        print("Server closed")


# Only start the server when you run this file directly (python http_server.py),
# not when another file imports it.
if __name__ == "__main__":
    main()
