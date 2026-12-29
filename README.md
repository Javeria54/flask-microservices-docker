# Flask Microservices with Docker Compose

Three small Flask services, each in its own container and started together with Docker Compose.

| Service | Port | Purpose |
|---|---|---|
| `calc` | 5001 | Basic arithmetic |
| `string` | 5002 | Text operations |
| `last` | 5003 | Stores and returns the last operation sent to it |

## Project structure

```
Project/
├── docker-compose.yml
├── calc/      app.py, Dockerfile, requirements.txt
├── string/    app.py, Dockerfile, requirements.txt
└── last/      app.py, Dockerfile, requirements.txt
tests/         tests for the three services
```

## Run

Requires Docker with the Compose plugin.

```bash
cd Project
docker compose up --build
```

Press `Ctrl+C` to stop, then run `docker compose down` to remove the containers.

## API

| Service | Endpoint | Parameters | Example response |
|---|---|---|---|
| calc | `GET /add`, `/sub`, `/mul`, `/div` | `a`, `b` (numbers) | `{"result": 5.0}` |
| string | `GET /upper`, `/lower` | `text` | `{"result": "HELLO"}` |
| string | `GET /concat` | `a`, `b` | `{"result": "foobar"}` |
| last | `POST /notify` | JSON body | `Saved` |
| last | `GET /last` | none | the last saved JSON |

Missing or invalid parameters and division by zero return `400`. `GET /last` returns `404` if nothing has been saved yet.

```bash
curl "http://localhost:5001/add?a=2&b=3"
curl "http://localhost:5002/upper?text=hello"

curl -X POST http://localhost:5003/notify \
  -H "Content-Type: application/json" \
  -d '{"op": "add", "args": [2, 3], "result": 5}'
curl http://localhost:5003/last
```

## Tests

```bash
pip install flask pytest
pytest
```

GitHub Actions runs the same tests on every push to `main`.

## Limitations and next steps

- `calc` and `string` do not call `last` automatically yet; operations are sent to `/notify` by hand
- `last` keeps its data inside the container, so it is lost when the container is removed; a Docker volume would keep it
- The services use the Flask development server; a production setup would use a server such as Gunicorn
