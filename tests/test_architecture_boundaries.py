import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def _python_files(root: Path) -> list[Path]:
    return sorted(path for path in root.rglob("*.py") if "__pycache__" not in path.parts)


def _violations(root: Path, forbidden_prefixes: tuple[str, ...]) -> list[tuple[Path, str]]:
    violations: list[tuple[Path, str]] = []
    for path in _python_files(root):
        for module in _imported_modules(path):
            if module.startswith(forbidden_prefixes):
                violations.append((path.relative_to(ROOT), module))
    return violations


def test_ops_admin_route_stays_http_adapter_only():
    imported_modules = _imported_modules(ROOT / "app" / "api" / "ops" / "admin.py")

    assert "app.ops_application" in imported_modules
    legacy_services_module = "app." + "services"
    assert not any(
        module.startswith(
            (
                "app.intent_ops_governance",
                "app.quality_feedback_loop",
                "app.runtime_infrastructure",
                legacy_services_module,
            )
        )
        for module in imported_modules
    )


def test_runtime_sessions_route_stays_http_adapter_only():
    imported_modules = _imported_modules(ROOT / "app" / "api" / "runtime" / "sessions.py")

    assert "app.runtime_application" in imported_modules
    legacy_services_module = "app." + "services"
    assert not any(
        module.startswith(
            (
                "app.runtime_core",
                "app.runtime_infrastructure",
                "app.intent_ops_governance",
                "app.quality_feedback_loop",
                legacy_services_module,
            )
        )
        for module in imported_modules
    )


def test_turn_processor_does_not_read_concrete_index_files():
    source = (ROOT / "app" / "runtime_core" / "turn_processor.py").read_text(encoding="utf-8")
    imported_modules = _imported_modules(ROOT / "app" / "runtime_core" / "turn_processor.py")

    assert "app.runtime_core.contracts" in imported_modules
    assert "json" not in imported_modules
    assert "intent_status.json" not in source
    assert ".read_text(" not in source


def test_keyword_recall_does_not_read_concrete_index_files():
    source = (ROOT / "app" / "runtime_core" / "recall" / "keyword_recall.py").read_text(encoding="utf-8")
    imported_modules = _imported_modules(ROOT / "app" / "runtime_core" / "recall" / "keyword_recall.py")

    assert "app.runtime_core.contracts" in imported_modules
    assert "json" not in imported_modules
    assert "keyword_index.json" not in source
    assert ".read_text(" not in source


def test_vector_recall_does_not_construct_or_locate_vector_index_files():
    source = (ROOT / "app" / "runtime_core" / "recall" / "vector_recall.py").read_text(encoding="utf-8")
    imported_modules = _imported_modules(ROOT / "app" / "runtime_core" / "recall" / "vector_recall.py")

    assert "app.runtime_core.contracts" in imported_modules
    assert "app.runtime_infrastructure.stores.sqlite_vec_store" not in imported_modules
    assert "vector_index.sqlite" not in source
    assert "index_dir" not in source


def test_runtime_core_respects_layer_dependencies():
    violations = _violations(
        ROOT / "app" / "runtime_core",
        (
            "app.runtime_infrastructure",
            "app.intent_ops_governance",
            "app.quality_feedback_loop",
            "app.api",
            "app.ops_application",
            "app.runtime_application",
        ),
    )
    assert not violations, f"runtime_core forbidden imports: {violations}"


def test_runtime_infrastructure_respects_layer_dependencies():
    violations = _violations(
        ROOT / "app" / "runtime_infrastructure",
        (
            "app.runtime_core",
            "app.intent_ops_governance",
            "app.quality_feedback_loop",
            "app.api",
            "app.ops_application",
            "app.runtime_application",
        ),
    )
    assert not violations, f"runtime_infrastructure forbidden imports: {violations}"


def test_intent_ops_governance_respects_layer_dependencies():
    violations = _violations(
        ROOT / "app" / "intent_ops_governance",
        (
            "app.runtime_core",
            "app.runtime_infrastructure",
            "app.quality_feedback_loop",
            "app.api",
            "app.ops_application",
            "app.runtime_application",
        ),
    )
    assert not violations, f"intent_ops_governance forbidden imports: {violations}"


def test_quality_feedback_loop_respects_layer_dependencies():
    violations = _violations(
        ROOT / "app" / "quality_feedback_loop",
        (
            "app.runtime_core",
            "app.runtime_infrastructure",
            "app.intent_ops_governance",
            "app.api",
            "app.ops_application",
            "app.runtime_application",
        ),
    )
    assert not violations, f"quality_feedback_loop forbidden imports: {violations}"


def test_runtime_application_respects_composition_boundary():
    imported_modules = _imported_modules(ROOT / "app" / "runtime_application.py")

    assert not any(
        module.startswith(
            (
                "app.api",
                "app.ops_application",
                "app.intent_ops_governance",
            )
        )
        for module in imported_modules
    )


def test_ops_application_respects_composition_boundary():
    imported_modules = _imported_modules(ROOT / "app" / "ops_application.py")

    assert not any(
        module.startswith(
            (
                "app.api",
                "app.runtime_core",
                "app.runtime_application",
            )
        )
        for module in imported_modules
    )
