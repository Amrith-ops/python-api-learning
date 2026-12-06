# Lesson 4: HTTP is just text over TCP

**Analogy first.** Lesson 3's TCP socket is a phone line. HTTP is the **order slip** both sides agree to read out over that line, always in the same layout:

1. **First line:** what you want and where (`POST /orders HTTP/1.1`), or on the reply, how it went (`HTTP/1.1 201 Created`)
2. **Headers:** one `Name: value` per line (`Content-Type`, `Content-Length`, ...)
3. **One empty line:** "headers end here"
4. **Body:** the actual order or answer (often JSON)

In this lesson you run a real HTTP server that reads those slips and writes the replies **by hand**, on top of the same `socket` code from lesson 3. No frameworks. Later, FastAPI will do all of this for you, and you'll know what it's doing underneath.

## Files

- `http_server.py`: the server, with every line commented. Read it top to bottom once before running it.
- `send_order.py`: a tiny client that places one order, if you'd rather not use curl.

**How the server's code is laid out:**

| Function | What it does | Shop analogy |
| --- | --- | --- |
| `main()` | socket, bind, listen, then `accept()` callers forever | opening the shop and answering every call |
| `read_request()` | `recv()` until the empty line, then read exactly `Content-Length` body bytes | waiting until the whole slip is handed over |
| `parse_request()` | splits the first line into method, path, version, and headers into a dict | reading the slip |
| `route()` | picks a reply based on method + path | the clerk deciding which desk handles it |
| `handle_create_order()` | checks the JSON order, answers 201, 400 or 422 | checking the order makes sense |
| `build_response()` | writes status line, headers, empty line, body | writing the reply slip |

**Routes:**

| Request | Reply |
| --- | --- |
| `GET /` | 200, a small HTML page |
| `GET /products` | 200, a JSON list of groceries |
| `POST /orders` with `{"item": "apples", "qty": 2}` | 201 Created, with an `order_id` |
| `POST /orders` with a bad `qty` (0, "two", -1) | 422 Unprocessable Content |
| `POST /orders` with a body that isn't JSON | 400 Bad Request |
| anything else | 404 Not Found |

## Run it on Windows

Open Command Prompt (not PowerShell, for the curl part below) and `cd` into this folder.

```
python http_server.py
```

You'll see:

```
HTTP server running on http://127.0.0.1:8000/  (press Ctrl+C to stop)
```

If Windows Firewall asks about Python, you can click Cancel: everything stays on your own computer.

**1. Use your browser.** Open these two addresses:

- http://127.0.0.1:8000/ shows "Hello from your own HTTP server!"
- http://127.0.0.1:8000/products shows the JSON list

Now look at the server window. It prints each request exactly as the browser sent it, something like:

```
----- request from 127.0.0.1:54012 -----
GET /products HTTP/1.1
Host: 127.0.0.1:8000
Connection: keep-alive
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...
Accept: text/html,application/xhtml+xml,...
Accept-Language: en-US,en;q=0.9

----- replied: HTTP/1.1 200 OK -----
```

That's the order slip, as plain text. Two things you may also notice:

- A request for `/favicon.ico` getting a 404. Browsers ask every site for a little tab icon. We don't have one, so that's expected.
- `(caller ... went quiet, hanging up)`. Browsers sometimes open a spare connection and send nothing on it. The server hangs up after 2 seconds. Because this server answers one caller at a time, a page can occasionally take 2 seconds to load because of this. Real servers handle many callers at once, which is a later lesson.

**2. Place an order with curl.** Open a second Command Prompt window. `curl` comes with Windows 10 and 11. `-i` shows the reply's status line and headers, not just the body.

```
curl -i -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" -d "{\"item\": \"apples\", \"qty\": 2}"
```

Command Prompt needs the inner quotes written as `\"`. You'll get:

```
HTTP/1.1 201 Created
Content-Type: application/json
Content-Length: 43
Connection: close

{"order_id": 1, "item": "apples", "qty": 2}
```

Run it again and the `order_id` goes up to 2.

Now try the error cases:

```
curl -i -X POST http://127.0.0.1:8000/orders -H "Content-Type: application/json" -d "{\"item\": \"apples\", \"qty\": 0}"
```

gives `HTTP/1.1 422 Unprocessable Content` with `{"error": "qty must be a positive whole number"}`.

```
curl -i -X POST http://127.0.0.1:8000/orders -d "this is not json"
```

gives `HTTP/1.1 400 Bad Request` with `{"error": "body must be valid JSON"}`.

```
curl -i http://127.0.0.1:8000/hello
```

gives `HTTP/1.1 404 Not Found` with the body `Not found`.

**3. Or place an order with Python instead of curl.** If the quoting gets annoying, in the second window run:

```
python send_order.py
```

It prints:

```
201 Created
{"order_id": 3, "item": "apples", "qty": 2}
```

Open `send_order.py`, change `"qty": 2` to `"qty": 0`, run it again, and you'll see the 422.

**4. Stop the server.** Press Ctrl+C in the server window. Within a second you'll see:

```
Ctrl+C pressed, shutting down
Server closed
```

(Why "within a second"? Read the comment above `server.settimeout(1)` in `http_server.py`.)

## Experiments

1. **Find Content-Length doing its job.** In the server window, look at a POST request. `Content-Length: 28` and the body `{"item": "apples", "qty": 2}` is exactly 28 characters. That number is how `read_request()` knows when the body is finished, which fixes lesson 3's "recv only gave me part of it" problem.
2. **Break the count.** In `build_response()`, change `len(body_bytes)` to `len(body_bytes) - 5`, restart, and open http://127.0.0.1:8000/products. The browser trusts Content-Length and cuts the last 5 characters off. Put it back afterwards.
3. **Restart and lose orders.** Place two orders, restart the server, place another. The `order_id` starts at 1 again, because orders only live in the program's memory. That's why real APIs use a database.

## Your turn

Two small changes. Restart the server after each one (Ctrl+C, then `python http_server.py`), then test with the browser or curl.

**1. Add a health check: `GET /health` returns `{"status": "ok"}` with 200.**

Real APIs have this so a load balancer (lesson 6) can ask "are you alive?" every few seconds.

Hints:
- All the routing happens in `route()`. Look at how `GET /products` is handled.
- `json_response()` turns a Python dict into a JSON reply for you.
- Test: `curl -i http://127.0.0.1:8000/health` should show `HTTP/1.1 200 OK`, `Content-Type: application/json` and `{"status": "ok"}`.

**2. Make "not found" a JSON reply: `{"error": "not found"}` instead of the plain text `Not found`.**

An API's clients are programs, not people, so every reply, even an error, should be JSON they can read the same way.

Hints:
- Find the last line of `route()`. It's the one every unmatched request falls through to.
- You already have a helper that makes JSON replies with any status code.
- Test: `curl -i http://127.0.0.1:8000/hello` should show `HTTP/1.1 404 Not Found`, `Content-Type: application/json` and `{"error": "not found"}`. The browser's `/favicon.ico` request will now get JSON too, which is fine.

## Questions to think about

- The server reads headers into a dict with lower-case names. Why might that matter if one client sends `Content-Length` and another sends `content-length`?
- Why is a bad `qty` a 422 and not a 400? What's the difference between "I can't read your slip" and "I can read it, but it doesn't make sense"?
- The server says `Connection: close` and hangs up after every reply. What would it cost a browser that needs 20 files from the same site?
- This server answers one caller at a time. What happens to everyone else while one slow caller is being served?
