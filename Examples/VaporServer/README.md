# Vapor 5 reference server

A minimal working example **pending first native Swift 6.4 / Vapor 5 build**.

Run from the repository root on a qualified Swift 6.4 host:

```sh
swift run -c release --package-path Examples/VaporServer VaporJSONExample
```

Requests (assuming a locally configured server at port 8080):

```sh
curl -is http://127.0.0.1:8080/health
curl -is http://127.0.0.1:8080/exact
curl -is -X POST http://127.0.0.1:8080/echo -H 'Content-Type: application/json' \
  --data-binary '{"n":9007199254740993,"x":0.1}'
curl -is -X POST http://127.0.0.1:8080/validated -H 'Content-Type: application/json' \
  --data-binary '{"name":"Book","price":0.1}'
```

`/exact` and `/echo` preserve JSON number semantics and decoded-scalar object key identity; the writer normalizes numeric spelling by default. `POST /validated` compiles one offline schema before starting HTTP and returns a generic 422 on ordinary invalidity. The example maps strict JSON syntax failures to 400 and its own quota failures to 413. Other operational errors propagate to the host.

The example intentionally does **not** demonstrate storage, Fluent, HTTP streaming, automatic body-size controls beyond Vapor's own route and the JSON quotas, caching, authentication or live hot reload. This is **not** a production server configuration. No credentials or live endpoints are included.
