"""Test that all aiohttp.ClientSession calls have explicit timeout."""
import ast
from pathlib import Path


def test_all_aiohttp_sessions_have_timeout():
    """Verify all aiohttp.ClientSession() calls include timeout parameter."""
    repo_root = Path(__file__).parent.parent
    files_to_check = [
        "letta/functions/async_composio_toolset.py",
        "letta/schemas/providers.py",
        "letta/schemas/providers/ollama.py",
        "letta/llm_api/mistral.py",
    ]

    violations = []
    for rel_path in files_to_check:
        file_path = repo_root / rel_path
        if not file_path.exists():
            continue

        source = file_path.read_text()
        tree = ast.parse(source)

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Attribute):
                    if (
                        node.func.attr == "ClientSession"
                        and isinstance(node.func.value, ast.Name)
                        and node.func.value.id == "aiohttp"
                    ):
                        has_timeout = any(kw.arg == "timeout" for kw in node.keywords)
                        if not has_timeout:
                            violations.append(f"{rel_path}:{node.lineno}")

    assert not violations, f"Found aiohttp.ClientSession() without timeout: {violations}"


def test_no_debug_print_in_async_composio_toolset():
    """Verify no debug print statements remain in async_composio_toolset.py."""
    repo_root = Path(__file__).parent.parent
    file_path = repo_root / "letta/functions/async_composio_toolset.py"

    if not file_path.exists():
        return

    source = file_path.read_text()
    tree = ast.parse(source)

    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            if isinstance(node.value.func, ast.Name) and node.value.func.id == "print":
                raise AssertionError(
                    f"Found bare print() statement at line {node.lineno}. Use logger instead."
                )
