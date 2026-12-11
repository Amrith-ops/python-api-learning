Lesson learnt from the crud operation given above:

in case of path parameter, the parameter name defined in url must match with argument name in the method or handler
i don't have to build the response json, just return the python object --> that object is converted into json and sent as response, i don't have to define status in case of success scenarios
i don't have to convert the incoming json object to python object, pydantic is handling it
i don't have to validate the schema of the incoming object pydantic is handling and its sending error response automatically
if the incoming body has json, then method should have argument and datatype assigned to pydantic instance class
in case of filter, the filter is not defined in the path code, its defined in the handler code as arguments (this i don't know why)

+# Step 4 learnings: layers, wiring, errors, validation
+
+## In my own words
+
+### Layers
+- **Service layer:** holds the common business logic. It isn't used by the handler alone, other modules (a nightly job, an admin tool) use it too.
+- **Repository layer:** only fetches details from the store and saves updates to it (a dict today, a database later). No business rules.
+- **Handler layer:** handles the request and the response. FastAPI uses the Pydantic input model to turn the JSON body into a Python object and validate it. To keep unwanted fields out of the response, a response Pydantic model is set, and any field not in that output schema is removed.
+
+### Wiring / dependency injection
+- Earlier I created the instances a class needed inside the service or repository constructor. That made me realise I was creating two different repositories instead of sharing one.
+- **Design principle:** always pass the object a class depends on from outside the class, as constructor arguments.
+- If the handler created the instances, every request would get new instances, and the data from the earlier request would be gone.
+- So a wiring file creates the objects once, manually, and passes them to the other classes. "Manually" matters: if a new class is added tomorrow, I have to create its instance in the wiring and pass it on myself. Next goal: handle this automatically (FastAPI `Depends`, or a container).
+
+### Handling errors
+- If a function in the handler, service or repository raises an error, let it pass up to the API handler without catching it.
+- Register the exception with FastAPI using `app.exception_handler`. FastAPI matches the raised exception with the registered exception classes. If that exact class isn't registered, it goes up to the parent class and uses that handler. FastAPI acts as the router to the custom exception handler.
+- The exception handler receives the original incoming request and the exception, and whatever it returns becomes the response.
+- Without a handler: the client gets a plain 500 with no details, the terminal shows the traceback, and the server keeps running.
+
+### Data validation
+- **Model classes** match what the store or database returns (internal fields such as cost price and stock).
+- **Schema classes** are separate, for input and output. The input schema matches the JSON the user must send. The output schema matches what we choose to send back and what we leave out.
+
+## Visual notes
+
+### How one request flows through the layers
+```mermaid
+flowchart LR
+    C[Client] -->|JSON| F[FastAPI]
+    F -->|"input schema checks shape (422 if bad)"| H[Handler / controller]
+    H --> S[Service: business rules]
+    S --> R[Repository: save and fetch]
+    R --> D[(Store: dict now, DB later)]
+    D --> R --> S -->|internal model| H
+    H -->|"output schema filters fields"| F -->|JSON| C
+```
+
+### The two-fridges bug and the fix
+```mermaid
+flowchart TB
+    subgraph Bug["Before: each class builds its own store"]
+        PS1[ProductService] --> PR1[(ProductRepository A: has Banana)]
+        OR1[OrderRepository] -->|"ProductRepository() inside __init__"| PR2[(ProductRepository B: empty)]
+    end
+    subgraph Fix["After: wiring builds once and shares"]
+        W[wiring] --> PR3[(one ProductRepository)]
+        W --> PS2[ProductService]
+        W --> OS2[OrderService]
+        PS2 --> PR3
+        OS2 --> PR3
+    end
+```
+
+### The dependency injection ladder (each step fixes the one before)
+| Step | Approach | What it fixes | What is still missing |
+|---|---|---|---|
+| 1 | Class builds its own store | nothing | two separate stores |
+| 2 | Pass stores in, built in the handler | hidden second store | new empty stores every request |
+| 3 | **wiring file, built once** (done) | data lasts between requests | manual, tests can't swap a fake store |
+| 4 | FastAPI `Depends` + `lru_cache` | fake stores in tests | only works inside handlers |
+| 5 | Own container (register + read type hints) | automatic, works anywhere | I maintain it |
+| 6 | Library container | ready-made | just recognise it |
+
+### How an error travels
+```mermaid
+flowchart BT
+    R["repository.get(99) raises ProductNotFound"] --> S["service: no try/except"]
+    S --> H["handler: no try/except"]
+    H --> F["FastAPI: is there a handler for ProductNotFound? no. Parent NotFound? yes"]
+    F --> N["not_found(request, exc) returns 404 + message"]
+```
+
+| Error family | Examples | Status |
+|---|---|---|
+| `NotFound` | ProductNotFound, OrderNotFound, CategoryNotFound | 404 |
+| `Conflict` | ProductAlreadyExists, OutOfStock, InvalidOrderStatus | 409 |
+| Pydantic validation | bad body or query | 422 (FastAPI built-in) |
+| anything unhandled | bugs | 500 |
-- 
2.43.0
