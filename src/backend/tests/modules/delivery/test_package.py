"""Endpoint 10 of contracts/delivery-api.md and the exported package (T052, US6).

The last test installs the package in a Python 3.10 environment created with `uv venv` and runs
`run_agent.py --question` against a local OpenAI-compatible server that answers with the fake model
(research R14). The first run downloads Python 3.10 and the runner packages into the uv cache.
"""

import ast
import importlib.util
import io
import json
import os
import shutil
import subprocess
import threading
import zipfile
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import ModuleType
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.modules.accounts.service import STUB_CLIENT_OTHER_ID
from app.modules.agents.config_schema import AgentConfig
from app.modules.agents.service import AgentService, AgentVersion, DocumentFile, IndexedChunk
from app.modules.delivery.package.builder import build_package, package_file_name
from app.modules.proposals.service import ProjectService
from app.shared.ai.fake import FakeChatModel
from app.shared.ai.protocol import EMBEDDING_DIMENSIONS, ChatMessage
from app.shared.auth import create_access_token
from app.shared.config import get_settings
from app.shared.db import session_scope
from tests.modules.agents.helpers import create_document
from tests.modules.proposals.helpers import selected_project

BACKEND_DIR = Path(__file__).resolve().parents[3]
PACKAGE_ITEMS = {
    "agent.json",
    "knowledge",
    "run_agent.py",
    "requirements.txt",
    ".env.example",
    "README.md",
}
RUNNER_PACKAGES = {"openai", "fastembed", "numpy", "httpx", "python-dotenv"}
PLATFORM_AI_KEY = "sk-platform-key-that-must-never-leave-the-server"
HOURS = "Sunrise Bakery is open 7:00-19:00 every day."
PRICES = "A loaf of sourdough costs $6."


def _path(project_id: UUID) -> str:
    return f"/api/v1/projects/{project_id}/package"


def _project_with_documents(client: TestClient, headers: dict[str, str]) -> UUID:
    project_id = selected_project()
    hours = create_document(project_id=project_id, texts=[HOURS], file_name="opening-hours.txt")
    prices = create_document(project_id=project_id, texts=[PRICES], file_name="prices.txt")
    draft = {
        "config": {
            "name": "Bakery Helper",
            "instructions": "Answer from the bakery documents.",
            "documentIds": [str(hours.id)],
            "skills": [
                {
                    "key": "prices",
                    "name": "Prices",
                    "whenToUse": "Questions about prices.",
                    "documentIds": [str(prices.id)],
                }
            ],
        }
    }
    agent = f"/api/v1/projects/{project_id}/agent"
    saved = client.put(agent + "/draft", headers=headers, json=draft)
    assert saved.status_code == 200, saved.text
    assert client.post(agent + "/submit", headers=headers).status_code == 201
    return project_id


@pytest.fixture
def approved_with_documents(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> UUID:
    project_id = _project_with_documents(client, auth_headers("BUILDER"))
    with session_scope() as db:
        ProjectService().approve(db, project_id)
    return project_id


@pytest.fixture
def platform_secrets(monkeypatch: pytest.MonkeyPatch) -> Iterator[list[str]]:
    monkeypatch.setenv("AI_API_KEY", PLATFORM_AI_KEY)
    get_settings.cache_clear()
    settings = get_settings()
    secrets = [
        PLATFORM_AI_KEY,
        settings.jwt_secret.get_secret_value(),
        os.environ["AI_KEY_ENCRYPTION_KEY"],
    ]
    yield secrets
    get_settings.cache_clear()


def _download(client: TestClient, project_id: UUID, headers: dict[str, str]) -> zipfile.ZipFile:
    response = client.get(_path(project_id), headers=headers)
    assert response.status_code == 200, response.text
    assert response.headers["content-type"] == "application/zip"
    return zipfile.ZipFile(io.BytesIO(response.content))


# ------------------------------------------------------------------ access


def test_a_project_that_is_not_approved_has_no_package(
    client: TestClient, auth_headers: Callable[..., dict[str, str]], submitted: UUID
) -> None:
    response = client.get(_path(submitted), headers=auth_headers("CLIENT"))

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "PACKAGE_NOT_AVAILABLE"
    assert response.json()["error"]["message"] == "The project is not approved yet."


@pytest.mark.parametrize("who", ["builder", "stranger"])
def test_only_the_client_can_download_the_package(
    client: TestClient, auth_headers: Callable[..., dict[str, str]], approved: UUID, who: str
) -> None:
    headers = (
        auth_headers("BUILDER")
        if who == "builder"
        else {
            "Authorization": f"Bearer {create_access_token(STUB_CLIENT_OTHER_ID, 'CLIENT').token}"
        }
    )

    response = client.get(_path(approved), headers=headers)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_an_unknown_project_is_not_found(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    response = client.get(_path(uuid4()), headers=auth_headers("CLIENT"))

    assert response.status_code == 404


def test_signing_in_is_required(client: TestClient, approved: UUID) -> None:
    assert client.get(_path(approved)).status_code == 401


# ------------------------------------------------------------------ contents


def test_the_zip_is_named_after_the_agent_and_holds_exactly_six_items(
    client: TestClient,
    auth_headers: Callable[..., dict[str, str]],
    approved_with_documents: UUID,
) -> None:
    response = client.get(_path(approved_with_documents), headers=auth_headers("CLIENT"))

    assert response.status_code == 200
    disposition = response.headers["content-disposition"]
    assert disposition == 'attachment; filename="bakery-helper-v1.zip"'
    names = zipfile.ZipFile(io.BytesIO(response.content)).namelist()
    assert {name.split("/")[0] for name in names} == PACKAGE_ITEMS
    assert sorted(n for n in names if n.startswith("knowledge/")) == [
        "knowledge/index.json",
        "knowledge/opening-hours.txt",
        "knowledge/prices.txt",
    ]


def test_agent_json_and_the_index_match_the_approved_version(
    client: TestClient,
    auth_headers: Callable[..., dict[str, str]],
    approved_with_documents: UUID,
) -> None:
    archive = _download(client, approved_with_documents, auth_headers("CLIENT"))
    with session_scope() as db:
        version = AgentService().get_latest_version(db, approved_with_documents)
        chunks = AgentService().get_knowledge_chunks(db, version.id)

    assert json.loads(archive.read("agent.json")) == version.config.to_json()
    index = json.loads(archive.read("knowledge/index.json"))
    assert index["embeddingModel"] == get_settings().embedding_model
    assert index["dimensions"] == EMBEDDING_DIMENSIONS
    assert [(c["documentId"], c["fileName"], c["content"]) for c in index["chunks"]] == [
        (str(c.document_id), c.file_name, c.content) for c in chunks
    ]
    assert index["chunks"][0]["embedding"] == pytest.approx(chunks[0].embedding)


def test_requirements_pin_the_runner_packages_and_env_example_has_names_only(
    client: TestClient,
    auth_headers: Callable[..., dict[str, str]],
    approved_with_documents: UUID,
) -> None:
    archive = _download(client, approved_with_documents, auth_headers("CLIENT"))

    requirements = archive.read("requirements.txt").decode().splitlines()
    pins = [line.split(";")[0].strip() for line in requirements if line.strip()]
    assert {pin.split("==")[0] for pin in pins} == RUNNER_PACKAGES
    assert all("==" in pin for pin in pins)
    lock = (BACKEND_DIR / "uv.lock").read_text()
    numpy_lock = lock.split('name = "numpy"\nversion = "')[1].split('"')[0]
    assert f"numpy=={numpy_lock}" not in pins
    assert archive.read(".env.example").decode().splitlines() == [
        "AI_BASE_URL=",
        "AI_API_KEY=",
        "AI_MODEL=",
    ]


def test_no_file_contains_a_platform_secret(
    client: TestClient,
    auth_headers: Callable[..., dict[str, str]],
    approved_with_documents: UUID,
    platform_secrets: list[str],
) -> None:
    archive = _download(client, approved_with_documents, auth_headers("CLIENT"))

    for name in archive.namelist():
        content = archive.read(name).decode("utf-8", errors="replace")
        for secret in platform_secrets:
            assert secret not in content, f"{name} contains a platform secret"


def test_the_copied_files_parse_as_python_3_10(
    client: TestClient,
    auth_headers: Callable[..., dict[str, str]],
    approved_with_documents: UUID,
) -> None:
    archive = _download(client, approved_with_documents, auth_headers("CLIENT"))
    runner = archive.read("run_agent.py").decode()

    ast.parse(runner, feature_version=(3, 10))
    assert "from app." not in runner
    assert "import app" not in runner
    assert "NET_ALLOW_PRIVATE_HOSTS" not in runner


def test_knowledge_files_get_unique_names_and_keep_index_json_free() -> None:
    config = AgentConfig.model_validate({"name": "Trợ lý Phòng khám Đà Nẵng"})
    version = AgentVersion(uuid4(), uuid4(), 3, config, datetime.now(UTC))
    files = [
        DocumentFile("faq.txt", b"first"),
        DocumentFile("faq.txt", b"second"),
        DocumentFile("index.json", b"{}"),
        DocumentFile("../../etc/passwd", b"x"),
    ]
    chunk = IndexedChunk(uuid4(), "faq.txt", 0, "text", [0.0] * EMBEDDING_DIMENSIONS)

    package = build_package(version, files, [chunk], "model")
    archive = zipfile.ZipFile(io.BytesIO(package.content))

    assert package.file_name == "tro-ly-phong-kham-da-nang-v3.zip"
    assert package_file_name(version) == package.file_name
    assert sorted(n for n in archive.namelist() if n.startswith("knowledge/")) == [
        "knowledge/faq (2).txt",
        "knowledge/faq.txt",
        "knowledge/index (2).json",
        "knowledge/index.json",
        "knowledge/passwd",
    ]
    assert archive.read("knowledge/faq (2).txt") == b"second"


# ------------------------------------------------------------------ the runner


def _load_runner(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location("exported_run_agent", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "url", ["https://localhost/slots", "https://10.0.0.1/slots", "http://example.com/slots"]
)
def test_the_runner_copy_refuses_private_addresses_even_with_the_override(
    client: TestClient,
    auth_headers: Callable[..., dict[str, str]],
    approved: UUID,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    url: str,
) -> None:
    monkeypatch.setenv("NET_ALLOW_PRIVATE_HOSTS", "true")
    _download(client, approved, auth_headers("CLIENT")).extractall(tmp_path)
    runner = _load_runner(tmp_path / "run_agent.py")

    with pytest.raises(runner.ActionCallError):
        runner.require_public_action_url(url)


class _FakeProvider(BaseHTTPRequestHandler):
    """An OpenAI-compatible chat completions endpoint that answers with the fake model."""

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        messages = [ChatMessage(m["role"], m["content"]) for m in body["messages"]]
        result = FakeChatModel().complete(messages, response_format="text")
        payload = _completion(result.content)
        data = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: Any) -> None:
        return


def _completion(content: str) -> dict[str, Any]:
    return {
        "id": "fake",
        "object": "chat.completion",
        "created": 0,
        "model": "fake",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
    }


@pytest.fixture
def fake_provider() -> Iterator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), _FakeProvider)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}/v1"
    server.shutdown()
    server.server_close()


def _run(command: list[str], env: dict[str, str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command, cwd=cwd, env=env, capture_output=True, text=True, timeout=900, check=False
    )


def test_the_package_installs_and_answers_on_python_3_10(
    client: TestClient,
    auth_headers: Callable[..., dict[str, str]],
    approved_with_documents: UUID,
    fake_provider: str,
    tmp_path: Path,
) -> None:
    uv = shutil.which("uv")
    assert uv is not None, "the package test needs uv on PATH (dev-setup.md)"
    package_dir = tmp_path / "package"
    _download(client, approved_with_documents, auth_headers("CLIENT")).extractall(package_dir)
    (package_dir / ".env").write_text(
        f"AI_BASE_URL={fake_provider}\nAI_API_KEY=client-key\nAI_MODEL=fake\n"
    )
    cache = Path(get_settings().fastembed_cache_dir)
    env = {
        "PATH": os.environ["PATH"],
        "HOME": os.environ.get("HOME", str(tmp_path)),
        "FASTEMBED_CACHE_PATH": str(cache if cache.is_absolute() else BACKEND_DIR / cache),
    }
    venv = tmp_path / "venv"
    python = venv / "bin" / "python"

    created = _run([uv, "venv", "--python", "3.10", str(venv)], env, tmp_path)
    assert created.returncode == 0, created.stderr
    version = _run([str(python), "--version"], env, tmp_path)
    assert version.stdout.startswith("Python 3.10"), version.stdout
    requirements = str(package_dir / "requirements.txt")
    installed = _run(
        [uv, "pip", "install", "--python", str(python), "-r", requirements], env, tmp_path
    )
    assert installed.returncode == 0, installed.stderr
    answered = _run(
        [str(python), "run_agent.py", "--question", "When are you open?"], env, package_dir
    )

    assert answered.returncode == 0, answered.stderr
    assert f"According to the documents: {HOURS}" in answered.stdout
    assert "Sources: opening-hours.txt" in answered.stdout
