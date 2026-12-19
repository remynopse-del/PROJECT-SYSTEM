from threading import Thread
from urllib.request import urlopen, Request
from urllib.error import HTTPError
import json
from http.server import ThreadingHTTPServer

from project_system.models import Claim, Classification
from project_system.store import KnowledgeStore
from project_system.web import create_handler


def running_server(tmp_path):
    db = tmp_path / "knowledge.db"
    store = KnowledgeStore(db)
    store.add_claim(Claim("Progression systems award experience", Classification.FICTIONAL))
    server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(db))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{server.server_port}"


def test_health_and_claims_are_readable(tmp_path):
    server, base = running_server(tmp_path)
    try:
        health = json.loads(urlopen(base + "/api/health").read())
        claims = json.loads(urlopen(base + "/api/claims").read())
        assert health["status"] == "ok"
        assert health["mode"] == "read_only"
        assert claims["count"] == 1
        assert claims["items"][0]["classification"] == "fictional"
    finally:
        server.shutdown()
        server.server_close()


def test_search_and_empty_query_validation(tmp_path):
    server, base = running_server(tmp_path)
    try:
        result = json.loads(urlopen(base + "/api/claims/search?q=progression").read())
        assert result["count"] == 1
        try:
            urlopen(base + "/api/claims/search")
            assert False, "Expected HTTP 400"
        except HTTPError as error:
            assert error.code == 400
    finally:
        server.shutdown()
        server.server_close()


def test_mutation_endpoint_is_not_available(tmp_path):
    server, base = running_server(tmp_path)
    try:
        try:
            urlopen(Request(base + "/api/claims", data=b"{}", method="POST"))
            assert False, "Expected HTTP 405"
        except HTTPError as error:
            assert error.code == 405
    finally:
        server.shutdown()
        server.server_close()


def test_mobile_shell_is_served(tmp_path):
    server, base = running_server(tmp_path)
    try:
        response = urlopen(base + "/")
        assert response.status == 200
        assert b"PROJECT-SYSTEM" in response.read()
    finally:
        server.shutdown()
        server.server_close()
