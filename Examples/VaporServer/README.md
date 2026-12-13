# JSONVapor example server

A small Vapor 5 server that uses `JSONVapor` for `application/json` and shows the exact, schema-validated and failure paths. It depends on the adapter in this repository by path.

```sh
swift run VaporJSONExample            # 127.0.0.1:8080; set JSONVAPOR_PORT to change the port
```

| Route | What it shows |
|---|---|
| `GET /health` | Liveness |
| `GET /exact` | Exact numbers such as `9007199254740993` and `1e400` survive a round trip |
| `POST /echo` | Parses the body exactly and returns it; duplicate keys or invalid JSON give a 400 |
| `POST /validated` | Validates the body against [`Content/product.schema.json`](Content/product.schema.json) |
| `POST /input-budget`, `GET /output-budget` | Parsing and writing limits that are deliberately tiny |
| `GET /model-failure`, `GET /config-failure` | A model that cannot be encoded, and an invalid codec configuration |
| `GET /context`, `GET /context-failure` | Per-call `userInfo` passed into `Codable` encoding |
| `GET /cancel-before`, `GET /cancel-work` | Cancellation before and during work never produces a successful response |

```sh
curl localhost:8080/exact
curl -X POST -H 'content-type: application/json' --data '{"id":9007199254740993,"price":0.10000000000000000001}' localhost:8080/echo
```
