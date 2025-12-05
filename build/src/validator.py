"""
Schema Validator for AI Framework Builder.

Validates transformed documents against JSON schemas and
performs content quality checks.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import jsonschema
from jsonschema import Draft202012Validator, ValidationError


# =============================================================================
# Validation Results
# =============================================================================


@dataclass
class ValidationIssue:
    """Represents a validation issue."""

    level: str  # "error", "warning", "info"
    message: str
    path: str = ""
    schema_path: str = ""
    context: dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Complete validation result."""

    is_valid: bool
    issues: list[ValidationIssue] = field(default_factory=list)
    checked_rules: int = 0
    passed_rules: int = 0

    @property
    def errors(self) -> list[ValidationIssue]:
        """Get only error-level issues."""
        return [i for i in self.issues if i.level == "error"]

    @property
    def warnings(self) -> list[ValidationIssue]:
        """Get only warning-level issues."""
        return [i for i in self.issues if i.level == "warning"]

    def add_issue(
        self,
        level: str,
        message: str,
        path: str = "",
        schema_path: str = "",
        **context: Any,
    ) -> None:
        """Add a validation issue."""
        self.issues.append(ValidationIssue(
            level=level,
            message=message,
            path=path,
            schema_path=schema_path,
            context=context,
        ))
        if level == "error":
            self.is_valid = False


# =============================================================================
# Schema Validator
# =============================================================================


class SchemaValidator:
    """
    Validates documents against JSON schemas and content rules.

    Supports:
    - JSON Schema validation (Draft 2020-12)
    - Content quality checks
    - Link validation
    - Code syntax validation
    """

    def __init__(self, schemas_dir: Path | str | None = None) -> None:
        """
        Initialize validator with schemas directory.

        Args:
            schemas_dir: Directory containing JSON schemas
        """
        self.schemas_dir = Path(schemas_dir) if schemas_dir else None
        self._schemas: dict[str, dict[str, Any]] = {}
        self._load_schemas()

    def _load_schemas(self) -> None:
        """Load all schemas from schemas directory."""
        if not self.schemas_dir or not self.schemas_dir.exists():
            return

        for schema_file in self.schemas_dir.glob("*.schema.json"):
            try:
                schema = json.loads(schema_file.read_text(encoding="utf-8"))
                schema_name = schema_file.stem.replace(".schema", "")
                self._schemas[schema_name] = schema
            except (json.JSONDecodeError, OSError) as e:
                print(f"Warning: Could not load schema {schema_file}: {e}")

    def validate_guide(
        self,
        data: dict[str, Any],
        schema_name: str = "guide",
    ) -> ValidationResult:
        """
        Validate guide data against schema.

        Args:
            data: Guide data dictionary
            schema_name: Name of schema to validate against

        Returns:
            ValidationResult with any issues found
        """
        result = ValidationResult(is_valid=True)

        # Schema validation
        if schema_name in self._schemas:
            schema = self._schemas[schema_name]
            self._validate_schema(data, schema, result)
        else:
            result.add_issue(
                "warning",
                f"Schema '{schema_name}' not found, skipping schema validation",
            )

        # Content validation
        self._validate_content(data, result)

        return result

    def validate_code_example(
        self,
        data: dict[str, Any],
    ) -> ValidationResult:
        """
        Validate code example against schema.

        Args:
            data: Code example data

        Returns:
            ValidationResult
        """
        result = ValidationResult(is_valid=True)

        if "code-example" in self._schemas:
            self._validate_schema(data, self._schemas["code-example"], result)

        # Basic code validation
        self._validate_code(data, result)

        return result

    def validate_knowledge_graph(
        self,
        data: dict[str, Any],
    ) -> ValidationResult:
        """
        Validate knowledge graph against schema.

        Args:
            data: Knowledge graph data

        Returns:
            ValidationResult
        """
        result = ValidationResult(is_valid=True)

        if "knowledge-graph" in self._schemas:
            self._validate_schema(data, self._schemas["knowledge-graph"], result)

        # Graph consistency validation
        self._validate_graph(data, result)

        return result

    def _validate_schema(
        self,
        data: dict[str, Any],
        schema: dict[str, Any],
        result: ValidationResult,
    ) -> None:
        """Validate data against JSON schema."""
        try:
            validator = Draft202012Validator(schema)
            errors = list(validator.iter_errors(data))

            result.checked_rules += 1
            if not errors:
                result.passed_rules += 1
            else:
                for error in errors:
                    result.add_issue(
                        "error",
                        error.message,
                        path="/".join(str(p) for p in error.absolute_path),
                        schema_path="/".join(str(p) for p in error.absolute_schema_path),
                    )
        except jsonschema.exceptions.SchemaError as e:
            result.add_issue(
                "error",
                f"Invalid schema: {e.message}",
            )

    def _validate_content(
        self,
        data: dict[str, Any],
        result: ValidationResult,
    ) -> None:
        """Validate content quality."""
        result.checked_rules += 1

        # Check required metadata fields
        metadata = data.get("metadata", {})

        if not metadata.get("title"):
            result.add_issue(
                "error",
                "Missing required field: metadata.title",
                path="metadata/title",
            )

        if not metadata.get("id"):
            result.add_issue(
                "error",
                "Missing required field: metadata.id",
                path="metadata/id",
            )

        # Check for empty content
        content = data.get("content", {})
        if not content.get("summary"):
            result.add_issue(
                "warning",
                "Missing summary - consider adding a summary for better searchability",
                path="content/summary",
            )

        # Check sections have content
        structure = data.get("structure", {})
        sections = structure.get("sections", [])
        for idx, section in enumerate(sections):
            if not section.get("heading"):
                result.add_issue(
                    "warning",
                    f"Section {idx} has no heading",
                    path=f"structure/sections/{idx}/heading",
                )

        # Check code examples have language
        code_examples = content.get("code_examples", [])
        for idx, code in enumerate(code_examples):
            if not code.get("language"):
                result.add_issue(
                    "warning",
                    f"Code example {idx} has no language specified",
                    path=f"content/code_examples/{idx}/language",
                )

        if not result.errors:
            result.passed_rules += 1

    def _validate_code(
        self,
        data: dict[str, Any],
        result: ValidationResult,
    ) -> None:
        """Validate code example quality."""
        result.checked_rules += 1

        code = data.get("code", "")
        language = data.get("language", "")

        if not code:
            result.add_issue(
                "error",
                "Code example has no code content",
                path="code",
            )
            return

        # Basic syntax checks by language
        if language == "python":
            # Check for obvious syntax issues
            if code.count("(") != code.count(")"):
                result.add_issue(
                    "warning",
                    "Unbalanced parentheses in Python code",
                    path="code",
                )
            if code.count("[") != code.count("]"):
                result.add_issue(
                    "warning",
                    "Unbalanced brackets in Python code",
                    path="code",
                )
            if code.count("{") != code.count("}"):
                result.add_issue(
                    "warning",
                    "Unbalanced braces in Python code",
                    path="code",
                )

        elif language in ("typescript", "javascript"):
            if code.count("{") != code.count("}"):
                result.add_issue(
                    "warning",
                    "Unbalanced braces in JavaScript/TypeScript code",
                    path="code",
                )

        elif language == "json":
            try:
                json.loads(code)
            except json.JSONDecodeError as e:
                result.add_issue(
                    "warning",
                    f"Invalid JSON: {e.msg}",
                    path="code",
                )

        if not result.errors:
            result.passed_rules += 1

    def _validate_graph(
        self,
        data: dict[str, Any],
        result: ValidationResult,
    ) -> None:
        """Validate knowledge graph consistency."""
        result.checked_rules += 1

        nodes = data.get("nodes", [])
        edges = data.get("edges", [])

        # Build node ID set
        node_ids = {node.get("id") for node in nodes}

        # Check all edges reference valid nodes
        for idx, edge in enumerate(edges):
            source = edge.get("source")
            target = edge.get("target")

            if source not in node_ids:
                result.add_issue(
                    "error",
                    f"Edge {idx} references non-existent source node: {source}",
                    path=f"edges/{idx}/source",
                )

            if target not in node_ids:
                result.add_issue(
                    "error",
                    f"Edge {idx} references non-existent target node: {target}",
                    path=f"edges/{idx}/target",
                )

        # Check for duplicate node IDs
        seen_ids: set[str] = set()
        for idx, node in enumerate(nodes):
            node_id = node.get("id")
            if node_id in seen_ids:
                result.add_issue(
                    "error",
                    f"Duplicate node ID: {node_id}",
                    path=f"nodes/{idx}/id",
                )
            seen_ids.add(node_id)

        # Check for orphan nodes (no edges)
        connected_nodes: set[str] = set()
        for edge in edges:
            connected_nodes.add(edge.get("source", ""))
            connected_nodes.add(edge.get("target", ""))

        orphans = node_ids - connected_nodes
        if orphans:
            result.add_issue(
                "warning",
                f"Found {len(orphans)} orphan nodes with no connections",
                context={"orphan_ids": list(orphans)[:10]},
            )

        if not result.errors:
            result.passed_rules += 1


# =============================================================================
# Link Validator
# =============================================================================


class LinkValidator:
    """Validates internal and external links."""

    def __init__(self, guides_dir: Path | str) -> None:
        """Initialize with guides directory."""
        self.guides_dir = Path(guides_dir)

    def validate_internal_links(
        self,
        guides: list[dict[str, Any]],
    ) -> ValidationResult:
        """
        Validate all internal links between guides.

        Args:
            guides: List of guide data dictionaries

        Returns:
            ValidationResult
        """
        result = ValidationResult(is_valid=True)

        # Build set of valid guide IDs and anchors
        valid_guides: set[str] = set()
        valid_anchors: dict[str, set[str]] = {}

        for guide in guides:
            guide_id = guide.get("metadata", {}).get("id", "")
            valid_guides.add(guide_id)

            # Collect section anchors
            anchors: set[str] = set()
            for section in guide.get("structure", {}).get("sections", []):
                if section.get("id"):
                    anchors.add(section["id"])
            valid_anchors[guide_id] = anchors

        # Check all internal links
        result.checked_rules += 1
        for guide in guides:
            guide_id = guide.get("metadata", {}).get("id", "")
            internal_links = guide.get("content", {}).get("internal_links", [])

            for link in internal_links:
                target = link.get("target", "")
                anchor = link.get("anchor", "")

                # Check target guide exists
                if target and target not in valid_guides:
                    result.add_issue(
                        "error",
                        f"Broken link in {guide_id}: target guide '{target}' not found",
                        path=f"guides/{guide_id}/internal_links",
                        context={"link": link},
                    )

                # Check anchor exists
                if target and anchor:
                    if target in valid_anchors and anchor not in valid_anchors[target]:
                        result.add_issue(
                            "warning",
                            f"Broken anchor in {guide_id}: '{target}#{anchor}' not found",
                            path=f"guides/{guide_id}/internal_links",
                            context={"link": link},
                        )

        if not result.errors:
            result.passed_rules += 1

        return result


# =============================================================================
# Validation Runner
# =============================================================================


def run_full_validation(
    guides: list[dict[str, Any]],
    schemas_dir: Path | str | None = None,
    guides_dir: Path | str | None = None,
) -> ValidationResult:
    """
    Run full validation suite on all guides.

    Args:
        guides: List of transformed guide data
        schemas_dir: Directory containing JSON schemas
        guides_dir: Directory containing source guides

    Returns:
        Combined ValidationResult
    """
    result = ValidationResult(is_valid=True)

    # Schema validation
    if schemas_dir:
        schema_validator = SchemaValidator(schemas_dir)
        for guide in guides:
            guide_result = schema_validator.validate_guide(guide)
            result.issues.extend(guide_result.issues)
            result.checked_rules += guide_result.checked_rules
            result.passed_rules += guide_result.passed_rules
            if not guide_result.is_valid:
                result.is_valid = False

    # Link validation
    if guides_dir:
        link_validator = LinkValidator(guides_dir)
        link_result = link_validator.validate_internal_links(guides)
        result.issues.extend(link_result.issues)
        result.checked_rules += link_result.checked_rules
        result.passed_rules += link_result.passed_rules
        if not link_result.is_valid:
            result.is_valid = False

    return result
