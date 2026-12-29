import importlib.util
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parent.parent / "Project"


def client_for(service):
    """Load Project/<service>/app.py and return its Flask test client."""
    spec = importlib.util.spec_from_file_location(service, PROJECT / service / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.app.test_client()


@pytest.mark.parametrize("path, expected", [
    ("/add?a=2&b=3", 5),
    ("/sub?a=2&b=3", -1),
    ("/mul?a=2&b=3", 6),
    ("/div?a=6&b=3", 2),
    ("/add?a=0&b=3", 3),
])
def test_calc(path, expected):
    response = client_for("calc").get(path)
    assert response.status_code == 200
    assert response.get_json()["result"] == expected


@pytest.mark.parametrize("path", ["/add?a=2", "/add?a=x&b=3", "/div?a=1&b=0"])
def test_calc_rejects_bad_input(path):
    assert client_for("calc").get(path).status_code == 400


@pytest.mark.parametrize("path, expected", [
    ("/upper?text=hello", "HELLO"),
    ("/lower?text=HELLO", "hello"),
    ("/concat?a=foo&b=bar", "foobar"),
])
def test_string(path, expected):
    assert client_for("string").get(path).get_json()["result"] == expected


def test_last_stores_operation(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    client = client_for("last")
    assert client.get("/last").status_code == 404

    operation = {"op": "add", "args": [2, 3], "result": 5}
    assert client.post("/notify", json=operation).status_code == 200
    assert client.get("/last").get_json() == operation
