# A tiny HTTP client that places one grocery order, using only Python's standard library.
# Use it instead of curl if the Windows quoting gets in the way.
#
# Analogy: this is the customer filling in an order slip and handing it over the counter.
# urllib writes the slip's first line and headers for us; we only give it the address and the body.
import json
import urllib.error
import urllib.request

URL = "http://127.0.0.1:8000/orders"  # where the counter is, and which desk (path)

# What we want to order. Try changing qty to 0 or "two" and see the 422 come back.
order = {"item": "apples", "qty": 2}

# Fill in the slip: method POST, a JSON body, and a header saying the body is JSON.
request = urllib.request.Request(
    URL,
    data=json.dumps(order).encode("utf-8"),        # the body, as bytes
    headers={"Content-Type": "application/json"},  # urllib adds Content-Length for us
    method="POST",
)

try:
    # Hand the slip over and wait for the reply slip.
    with urllib.request.urlopen(request) as response:
        print(response.status, response.reason)   # e.g. 201 Created
        print(response.read().decode("utf-8"))    # the reply body (JSON text)
except urllib.error.HTTPError as error:
    # urllib treats 4xx and 5xx as errors, but they are still normal HTTP replies with a body.
    print(error.code, error.reason)
    print(error.read().decode("utf-8"))
