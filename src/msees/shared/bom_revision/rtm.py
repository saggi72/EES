"""SC-09 Requirement Traceability Matrix builder (M24 · WP24.4; REQ-REV-004).

Builds an RTM from a requirement-to-test mapping and records the latest
result per requirement. Release is blocked when a MUST requirement has no
test case or no PASSED result without an accepted known issue.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RtmRow:
    """One RTM row: requirement -> test case -> result."""

    requirement_id: str
    priority: str
    test_case_id: str
    result: str
    known_issue: str | None = None


@dataclass
class Rtm:
    """Requirement Traceability Matrix."""

    rows: list[RtmRow] = field(default_factory=list)

    def add(
        self,
        requirement_id: str,
        priority: str,
        test_case_id: str,
        result: str,
        known_issue: str | None = None,
    ) -> None:
        """Add a row to the matrix."""
        self.rows.append(
            RtmRow(
                requirement_id=requirement_id,
                priority=priority,
                test_case_id=test_case_id,
                result=result,
                known_issue=known_issue,
            )
        )

    def release_blockers(self) -> list[str]:
        """Return MUST requirements without a test case or PASSED result."""
        blockers: list[str] = []
        for row in self.rows:
            if row.priority != "MUST":
                continue
            if not row.test_case_id:
                blockers.append(f"{row.requirement_id}: no test case")
            elif row.result != "PASSED" and row.known_issue is None:
                blockers.append(
                    f"{row.requirement_id}: result {row.result} without accepted known issue"
                )
        return blockers

    def coverage(self) -> float:
        """Return the fraction of rows with a test case."""
        if not self.rows:
            return 0.0
        covered = sum(1 for row in self.rows if row.test_case_id)
        return covered / len(self.rows)
