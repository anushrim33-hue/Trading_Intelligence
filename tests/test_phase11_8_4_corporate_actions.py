"""Phase 11.8.4 tests for CorporateActionEvidenceStatus, SHA-256, date ordering & supersession."""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from app.shared.security_master.corporate_actions import (
    CorporateActionEvidenceStatus,
    CorporateActionRecord,
    CorporateActionRegistry,
    CorporateActionReviewStatus,
    CorporateActionType,
)

VALID_SHA = "d1dbddc6a77eb6ef37a6e37594002f0346f40b78038d19d5cac0928e4659ac7e"


def test_invalid_sha256_and_date_ordering_rejected():
    reg = CorporateActionRegistry()
    with pytest.raises(ValueError, match="64-char hex source_sha256"):
        reg.add(
            CorporateActionRecord(
                action_id="BAD_SHA",
                isin="INE493A01027",
                action_type=CorporateActionType.SUSPENSION,
                source_doc_id="DOC",
                source_sha256="not-a-sha",
            )
        )
    with pytest.raises(ValueError, match="announcement_date"):
        reg.add(
            CorporateActionRecord(
                action_id="BAD_DATES",
                isin="INE493A01027",
                action_type=CorporateActionType.SPLIT,
                announcement_date=date(2024, 5, 10),
                effective_date=date(2024, 5, 1),
                source_doc_id="DOC",
                source_sha256=VALID_SHA,
            )
        )


def test_supersession_and_evidence_vs_review_separation():
    reg = CorporateActionRegistry()
    reg.add(
        CorporateActionRecord(
            action_id="CA_V1",
            isin="INE000A01001",
            action_type=CorporateActionType.SPLIT,
            announcement_date=date(2024, 1, 1),
            effective_date=date(2024, 2, 1),
            available_at=datetime(2024, 1, 1, 12, 0, tzinfo=timezone.utc),
            source_doc_id="DOC_V1",
            source_sha256=VALID_SHA,
            page_reference="p.1",
            evidence_status=CorporateActionEvidenceStatus.PRIMARY_CIRCULAR_VERIFIED,
            review_status=CorporateActionReviewStatus.VERIFIED,
            reviewer_identity="TEST_REVIEWER",
        )
    )
    reg.add(
        CorporateActionRecord(
            action_id="CA_V2",
            isin="INE000A01001",
            action_type=CorporateActionType.SPLIT,
            announcement_date=date(2024, 1, 10),
            effective_date=date(2024, 2, 5),
            available_at=datetime(2024, 1, 10, 12, 0, tzinfo=timezone.utc),
            source_doc_id="DOC_V2",
            source_sha256=VALID_SHA,
            page_reference="p.2",
            evidence_status=CorporateActionEvidenceStatus.PRIMARY_CIRCULAR_VERIFIED,
            review_status=CorporateActionReviewStatus.VERIFIED,
            reviewer_identity="TEST_REVIEWER",
            supersedes_action_id="CA_V1",
        )
    )
    res = reg.get_for_isin_as_of("INE000A01001", datetime(2024, 1, 20, tzinfo=timezone.utc), verified_only=True)
    assert [r.action_id for r in res] == ["CA_V2"]
