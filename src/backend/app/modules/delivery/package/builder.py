"""Builds the agent package ZIP in memory (architecture.md, Section 5.2; research R4, R6, R14).

`run_agent.py` is assembled from the platform's own files, so the exported agent answers with the
same logic and calls actions with the same outbound rules: `shared/ai/protocol.py`,
`shared/ai/json_output.py`, `shared/ai/agent_core.py`, the action rules of `shared/net.py` and
`runner_cli.py`. Their module docstrings and `app.` imports are removed; the other imports are
merged at the top of the file. Nothing from the platform's settings is read, so the package never
holds a key or another secret.
"""

import ast
import io
import json
import re
import sys
import unicodedata
import zipfile
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

from app.modules.agents.service import AgentVersion, DocumentFile, IndexedChunk
from app.shared import net
from app.shared.ai import agent_core, json_output, protocol
from app.shared.ai.protocol import EMBEDDING_DIMENSIONS

PACKAGE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = PACKAGE_DIR / "templates"
TEMPLATE_FILES = ("requirements.txt", ".env.example", "README.md")
INDEX_FILE = "index.json"
# Platform-only parts of `shared/net.py` that the runner must not contain.
NET_EXCLUDED = {"require_public_https_url", "get_settings"}

RUNNER_HEADER = '''"""AgentForge agent runner, generated for one approved agent version.

Usage: python run_agent.py [--question "..."]. See README.md for the setup.
"""

'''


@dataclass(frozen=True)
class AgentPackage:
    file_name: str
    content: bytes


def build_package(
    version: AgentVersion,
    files: list[DocumentFile],
    chunks: list[IndexedChunk],
    embedding_model: str,
) -> AgentPackage:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("agent.json", json.dumps(version.config.to_json(), indent=2))
        for name, content in _knowledge_files(files):
            archive.writestr(f"knowledge/{name}", content)
        archive.writestr(f"knowledge/{INDEX_FILE}", _index_json(chunks, embedding_model))
        archive.writestr("run_agent.py", build_runner())
        for name in TEMPLATE_FILES:
            archive.writestr(name, (TEMPLATES_DIR / name).read_bytes())
    return AgentPackage(package_file_name(version), buffer.getvalue())


def package_file_name(version: AgentVersion) -> str:
    """`<agent-name>-v<n>.zip`, with the name in lowercase ASCII words joined by hyphens."""
    name = version.config.name.replace("đ", "d").replace("Đ", "D")
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_name.decode().lower()).strip("-") or "agent"
    return f"{slug}-v{version.version_no}.zip"


def build_runner() -> str:
    """The source of `run_agent.py`."""
    parts = [
        _module_parts(Path(protocol.__file__)),
        _module_parts(Path(json_output.__file__)),
        _module_parts(Path(agent_core.__file__)),
        _module_parts(Path(net.__file__), excluded=NET_EXCLUDED),
        _module_parts(PACKAGE_DIR / "runner_cli.py"),
    ]
    imports = _merged_imports([node for part_imports, _ in parts for node in part_imports])
    bodies = [body for _, body in parts]
    source = RUNNER_HEADER + imports + "\n\n\n" + "\n\n\n".join(bodies) + "\n"
    if re.search(r"\bapp\.|\bget_settings\b", source):
        raise RuntimeError("run_agent.py still refers to the platform")
    return source


def _module_parts(
    path: Path, excluded: Iterable[str] = ()
) -> tuple[list[ast.Import | ast.ImportFrom], str]:
    """The non-`app` imports of a module and the rest of its source, without its docstring,
    its imports and the top-level functions named in `excluded`."""
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    tree = ast.parse(source)
    excluded_names = set(excluded)
    imports: list[ast.Import | ast.ImportFrom] = []
    dropped: set[int] = set()
    for position, node in enumerate(tree.body):
        start = min([node.lineno, *(d.lineno for d in getattr(node, "decorator_list", []))])
        end = node.end_lineno or node.lineno
        is_docstring = position == 0 and _is_docstring(node)
        is_import = isinstance(node, ast.Import | ast.ImportFrom)
        is_excluded = getattr(node, "name", None) in excluded_names
        if not (is_docstring or is_import or is_excluded):
            continue
        if isinstance(node, ast.Import | ast.ImportFrom) and not _is_app_import(node):
            imports.append(node)
        dropped.update(range(start, end + 1))
    kept = [line for number, line in enumerate(lines, start=1) if number not in dropped]
    return imports, "\n".join(kept).strip("\n")


def _merged_imports(nodes: list[ast.Import | ast.ImportFrom]) -> str:
    """One `import` line per module and one `from` line per module with all its names, standard
    library first, as isort would order them."""
    plain: set[str] = set()
    names_from: dict[str, set[str]] = {}
    for node in nodes:
        if isinstance(node, ast.Import):
            plain.update(_alias(a) for a in node.names)
        else:
            names_from.setdefault(node.module or "", set()).update(_alias(a) for a in node.names)
    groups: list[str] = []
    for stdlib in (True, False):
        lines = [f"import {name}" for name in sorted(plain) if _is_stdlib(name) == stdlib]
        lines += [
            f"from {module} import {', '.join(sorted(names_from[module]))}"
            for module in sorted(names_from)
            if _is_stdlib(module) == stdlib
        ]
        if lines:
            groups.append("\n".join(lines))
    return "\n\n".join(groups)


def _alias(alias: ast.alias) -> str:
    return f"{alias.name} as {alias.asname}" if alias.asname else alias.name


def _is_stdlib(module: str) -> bool:
    return module.split(".")[0] in sys.stdlib_module_names


def _is_docstring(node: ast.stmt) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def _is_app_import(node: ast.stmt) -> bool:
    if isinstance(node, ast.ImportFrom):
        return (node.module or "").split(".")[0] == "app"
    return isinstance(node, ast.Import) and any(a.name.split(".")[0] == "app" for a in node.names)


def _knowledge_files(files: list[DocumentFile]) -> list[tuple[str, bytes]]:
    """The version's documents under unique base names; `index.json` stays reserved."""
    taken = {INDEX_FILE}
    named: list[tuple[str, bytes]] = []
    for document in files:
        name = _unique_name(_base_name(document.file_name), taken)
        taken.add(name)
        named.append((name, document.content))
    return named


def _base_name(file_name: str) -> str:
    return PurePosixPath(PureWindowsPath(file_name).name).name.strip(". ") or "document"


def _unique_name(name: str, taken: set[str]) -> str:
    path = PurePosixPath(name)
    candidate, counter = name, 2
    while candidate in taken:
        candidate = f"{path.stem} ({counter}){path.suffix}"
        counter += 1
    return candidate


def _index_json(chunks: list[IndexedChunk], embedding_model: str) -> str:
    index: dict[str, Any] = {
        "embeddingModel": embedding_model,
        "dimensions": EMBEDDING_DIMENSIONS,
        "chunks": [
            {
                "documentId": str(chunk.document_id),
                "fileName": chunk.file_name,
                "chunkIndex": chunk.chunk_index,
                "content": chunk.content,
                "embedding": chunk.embedding,
            }
            for chunk in chunks
        ],
    }
    return json.dumps(index, ensure_ascii=False)
