# JSONVapor example server

A small Vapor 5 server that uses `JSONVapor` for `application/json`. It depends on the adapter in this repository by path. Run it from this directory, because it loads [`Content/product.schema.json`](Content/product.schema.json) at startup.

```sh
swift run VaporJSONExample            # 127.0.0.1:8080; set JSONVAPOR_PORT to change the port
```

Vapor 5 also reads `HOSTNAME` from the environment and prefers it to the address in the program. Containers set that variable, so there the server listens on the container's address.

| Route | What it shows |
|---|---|
| `GET /health` | Liveness |
| `POST /echo` | Parses the body exactly and returns it unchanged in value |
| `POST /products` | Decodes a typed `Product` through Vapor's `req.content` with Swift-JSON |
| `POST /products/validated` | Validates the exact body against the product schema |
| `POST /products/checked` | The same check as middleware in front of the route |
| `POST /products/import` | Reads NDJSON products one by one |
| `GET /products/export` | Streams products as NDJSON |

```sh
# Exact numbers survive the round trip.
curl -X POST -H 'content-type: application/json' \
     --data '{"id":9007199254740993,"price":0.10000000000000000001}' localhost:8080/echo

# Typed and schema-validated routes.
curl -X POST -H 'content-type: application/json' --data @Content/product.json localhost:8080/products
curl -X POST -H 'content-type: application/json' --data @Content/product.json localhost:8080/products/validated

# NDJSON in and out.
curl localhost:8080/products/export | curl -X POST --data-binary @- localhost:8080/products/import

# Rejections answer with 4xx through Vapor's default error middleware:
curl -i -X POST -H 'content-type: application/json' --data '{"id":1,}' localhost:8080/echo                        # 400
curl -i -X POST -H 'content-type: application/json' --data '{"name":"x"}' localhost:8080/products/validated       # 422
```
