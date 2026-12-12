from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
import pathlib
import re
from typing import Any

REGULATED_CLAIM_RE = re.compile(
    r"\b("
    r"iec\s*61508|"
    r"sil\s*[1-4]|"
    r"ul[\s-]+(certif\w*|listed|recogni[sz]ed)|"
    r"ce[\s-]+(certif\w*|marked)|"
    r"fda[\s-]+(approv\w*|clear\w*|certif\w*)|"
    r"atex[\s-]+(certif\w*|approv\w*)|"
    r"safety[- ]critical\s+(shutdown|control|signoff)|"
    r"certified\s+safety"
    r")\b",
    flags=re.IGNORECASE,
)

VALID_REQ_STATUSES = {"verified_check", "unresolved"}
VALID_TEST_STATUSES = {"not_run", "in_progress", "passed", "failed"}
VALID_VERIFICATION_METHODS = {
    "automated_fit_check",
    "automated_dfm_check",
    "automated_electrical_check",
    "physical_test",
}


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    path: str
    message: str


@dataclass
class ValidationResult:
    ok: bool
    errors: list[ValidationIssue] = field(default_factory=list)
    summary: dict[str, int] = field(default_factory=dict)
    unresolved: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "errors": [asdict(e) for e in self.errors],
            "summary": dict(self.summary),
        }


def _is_number(val: Any) -> bool:
    return type(val) is int or (isinstance(val, float) and math.isfinite(val))


def _reject_constant(token: str) -> None:
    raise ValueError(f"Invalid JSON numeric constant: {token}")


def validate_spec_data(data: Any) -> ValidationResult:
    errors: list[ValidationIssue] = []

    if not isinstance(data, dict):
        errors.append(ValidationIssue("INVALID_ROOT", "$", "Spec root must be a JSON object."))
        return ValidationResult(ok=False, errors=errors)

    metadata = data.get("metadata")
    if not isinstance(metadata, dict):
        errors.append(ValidationIssue("MISSING_METADATA", "$.metadata", "Missing metadata object."))
    else:
        for req_key in ("id", "name", "revision"):
            if not isinstance(metadata.get(req_key), str) or not metadata[req_key].strip():
                errors.append(
                    ValidationIssue(
                        "MISSING_METADATA_FIELD",
                        f"$.metadata.{req_key}",
                        f"metadata.{req_key} must be a non-empty string.",
                    )
                )
        if metadata.get("regulated_certification_excluded") is not True:
            errors.append(
                ValidationIssue(
                    "REGULATED_USE_FORBIDDEN",
                    "$.metadata.regulated_certification_excluded",
                    "Spec must explicitly set metadata.regulated_certification_excluded = true.",
                )
            )

    if not isinstance(data.get("operating_envelope"), dict) or not data["operating_envelope"]:
        errors.append(
            ValidationIssue(
                "MISSING_OPERATING_ENVELOPE",
                "$.operating_envelope",
                "Spec must define a non-empty operating_envelope object.",
            )
        )

    requirements = data.get("requirements")
    seen_ids: set[str] = set()
    verified_count = 0
    unresolved_count = 0

    if not isinstance(requirements, list) or not requirements:
        errors.append(
            ValidationIssue(
                "MISSING_REQUIREMENTS",
                "$.requirements",
                "Spec must define at least one requirement.",
            )
        )
    else:
        for idx, req in enumerate(requirements):
            prefix = f"$.requirements[{idx}]"
            if not isinstance(req, dict):
                errors.append(ValidationIssue("INVALID_REQUIREMENT", prefix, "Requirement must be an object."))
                continue

            req_id = req.get("id")
            if not isinstance(req_id, str) or not req_id.strip():
                errors.append(ValidationIssue("MISSING_REQ_ID", f"{prefix}.id", "Requirement id must be non-empty."))
            elif req_id in seen_ids:
                errors.append(
                    ValidationIssue("DUPLICATE_REQ_ID", f"{prefix}.id", f"Duplicate requirement id '{req_id}'.")
                )
            else:
                seen_ids.add(req_id)

            statement = req.get("statement")
            if not isinstance(statement, str) or not statement.strip():
                errors.append(
                    ValidationIssue("MISSING_STATEMENT", f"{prefix}.statement", "Requirement statement must be non-empty.")
                )
            elif REGULATED_CLAIM_RE.search(statement):
                errors.append(
                    ValidationIssue(
                        "REGULATED_USE_FORBIDDEN",
                        f"{prefix}.statement",
                        f"Requirement '{req_id}' claims regulated or safety-critical certification outside scope.",
                    )
                )

            category = req.get("category")
            if not isinstance(category, str) or not category.strip():
                errors.append(
                    ValidationIssue("MISSING_CATEGORY", f"{prefix}.category", "Requirement category must be non-empty.")
                )

            status = req.get("status")
            if not isinstance(status, str) or status not in VALID_REQ_STATUSES:
                errors.append(
                    ValidationIssue(
                        "INVALID_REQ_STATUS",
                        f"{prefix}.status",
                        f"Requirement status must be one of {sorted(VALID_REQ_STATUSES)}.",
                    )
                )
            elif status == "verified_check":
                verified_count += 1
            elif status == "unresolved":
                unresolved_count += 1

            if status == "verified_check" or "check" in req:
                check = req.get("check")
                if not isinstance(check, dict):
                    errors.append(
                        ValidationIssue(
                            "REQ_MISSING_CHECK",
                            f"{prefix}.check",
                            f"Requirement '{req_id}' needs a valid measurable check object.",
                        )
                    )
                else:
                    metric = check.get("metric")
                    unit = check.get("unit")
                    method = check.get("verification_method")
                    bounds = [check[k] for k in ("nominal", "min", "max") if k in check]
                    if (
                        not isinstance(metric, str)
                        or not metric.strip()
                        or not isinstance(unit, str)
                        or not unit.strip()
                        or not isinstance(method, str)
                        or method not in VALID_VERIFICATION_METHODS
                        or not bounds
                        or not all(_is_number(value) for value in bounds)
                    ):
                        errors.append(
                            ValidationIssue(
                                "REQ_MISSING_CHECK",
                                f"{prefix}.check",
                                f"Requirement '{req_id}' check must include metric, unit, valid verification_method, and finite numeric nominal/min/max.",
                            )
                        )
                    if _is_number(check.get("min")) and _is_number(check.get("max")):
                        if check["min"] > check["max"]:
                            errors.append(
                                ValidationIssue(
                                    "INVALID_CHECK_BOUNDS",
                                    f"{prefix}.check",
                                    f"Requirement '{req_id}' check min ({check['min']}) exceeds max ({check['max']}).",
                                )
                            )
                    if "tolerance" in check and (not _is_number(check["tolerance"]) or check["tolerance"] < 0):
                        errors.append(
                            ValidationIssue(
                                "INVALID_TOLERANCE",
                                f"{prefix}.check.tolerance",
                                f"Requirement '{req_id}' tolerance must be a finite non-negative number.",
                            )
                        )
            if status == "unresolved" or "unresolved_rationale" in req:
                rationale = req.get("unresolved_rationale")
                if not isinstance(rationale, str) or not rationale.strip():
                    errors.append(
                        ValidationIssue(
                            "UNRESOLVED_MISSING_RATIONALE",
                            f"{prefix}.unresolved_rationale",
                            f"Requirement '{req_id}' needs a non-empty unresolved rationale.",
                        )
                    )

    physical_tests = data.get("physical_tests_required")
    if not isinstance(physical_tests, list) or not physical_tests:
        errors.append(
            ValidationIssue(
                "PHYSICAL_TESTS_REQUIRED",
                "$.physical_tests_required",
                "Spec must list at least one required physical verification test.",
            )
        )
        physical_count = 0
    else:
        physical_count = len(physical_tests)
        for idx, test in enumerate(physical_tests):
            prefix = f"$.physical_tests_required[{idx}]"
            if not isinstance(test, dict):
                errors.append(ValidationIssue("INVALID_PHYSICAL_TEST", prefix, "Physical test must be an object."))
                continue
            for key in ("id", "name", "procedure"):
                if not isinstance(test.get(key), str) or not test[key].strip():
                    errors.append(
                        ValidationIssue("MISSING_PHYSICAL_TEST_FIELD", f"{prefix}.{key}", f"Missing non-empty {key}.")
                    )
            tstatus = test.get("status")
            if not isinstance(tstatus, str) or tstatus not in VALID_TEST_STATUSES:
                errors.append(
                    ValidationIssue(
                        "INVALID_PHYSICAL_TEST_STATUS",
                        f"{prefix}.status",
                        f"Physical test status must be one of {sorted(VALID_TEST_STATUSES)}.",
                    )
                )
            elif tstatus in {"passed", "failed"}:
                rev = test.get("built_revision")
                equip = test.get("test_equipment")
                if not isinstance(rev, str) or not rev.strip() or not isinstance(equip, str) or not equip.strip():
                    errors.append(
                        ValidationIssue(
                            "PHYSICAL_TEST_EVIDENCE_MISSING",
                            prefix,
                            f"Physical test '{test.get('id')}' with status '{tstatus}' must record built_revision and test_equipment.",
                        )
                    )
            verifies = test.get("verifies", [])
            if not isinstance(verifies, list):
                errors.append(
                    ValidationIssue(
                        "INVALID_VERIFIES",
                        f"{prefix}.verifies",
                        "Physical test 'verifies' must be a list of requirement ids.",
                    )
                )
            else:
                for req_ref in verifies:
                    if not isinstance(req_ref, str) or req_ref not in seen_ids:
                        errors.append(
                            ValidationIssue(
                                "UNKNOWN_VERIFIED_REQ",
                                f"{prefix}.verifies",
                                f"Physical test references unknown requirement '{req_ref}'.",
                            )
                        )

    summary = {
        "total_requirements": len(requirements) if isinstance(requirements, list) else 0,
        "verified_check_requirements": verified_count,
        "unresolved_requirements": unresolved_count,
        "physical_tests_required": physical_count,
    }
    decisions = []
    if not errors:
        decisions = [
            {key: req[key] for key in ("id", "category", "statement")}
            for req in requirements if req["status"] == "unresolved"
        ]
    return ValidationResult(ok=not errors, errors=errors, summary=summary, unresolved=decisions)


def validate_spec_file(path: str | pathlib.Path) -> ValidationResult:
    file_path = pathlib.Path(path)
    try:
        raw = json.loads(file_path.read_text(encoding="utf-8"), parse_constant=_reject_constant)
    except (OSError, ValueError) as exc:
        return ValidationResult(
            ok=False,
            errors=[ValidationIssue("SPEC_READ_ERROR", str(file_path), str(exc))],
        )
    return validate_spec_data(raw)
