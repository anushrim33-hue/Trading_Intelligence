"""Phase 11.10 Part B — Educational Human Review Enablement & Isolated Practice Sandbox.

ABSOLUTE ISOLATION:
- Uses a separate SQLite database file (data/workspace/practice_sandbox.sqlite)
  and its own DeclarativeBase (_PracticeBase).
- NEVER imports or writes to any production review, AI, CA, or evidence table.
- NEVER alters Alembic revision 0004_phase11_10_ca_queue.
- All 5 practice cases are strictly illustrative ("PRACTICE DATA — NOT PRODUCTION EVIDENCE").
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Any

from sqlalchemy import Boolean, Column, DateTime, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, sessionmaker

REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_PRACTICE_DB_PATH = REPO_ROOT / "data" / "workspace" / "practice_sandbox.sqlite"


class _PracticeBase(DeclarativeBase):
    pass


class PracticeClassification(StrEnum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    CONFLICTING_EVIDENCE = "CONFLICTING_EVIDENCE"


class PracticeSubmissionORM(_PracticeBase):
    __tablename__ = "practice_review_submission"

    submission_id = Column(String(64), primary_key=True)
    case_id = Column(String(64), nullable=False, index=True)
    learner_user_id = Column(String(128), nullable=False, index=True)
    selected_classification = Column(String(40), nullable=False)
    rationale = Column(Text, nullable=False)
    evidence_refs_inspected = Column(Text, nullable=False, default="[]")
    reference_classification = Column(String(40), nullable=False)
    is_match = Column(Boolean, nullable=False)
    educational_feedback = Column(Text, nullable=False)
    submitted_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))


LESSONS: list[dict[str, Any]] = [
    {
        "lesson_id": "L1_INDEX_MEMBERSHIP",
        "title": "Lesson 1: Historical Index Membership",
        "what_it_means": "An equity index (such as Nifty 500) tracks a specific basket of companies. Historical membership records which companies were inside that index on each past trading date.",
        "why_it_matters": "Using today's index list to test past strategies causes survivorship bias because removed, merged, or failed companies disappear from the test.",
        "example": "A stock removed from the Nifty 500 in March 2021 must still be eligible in a backtest covering 2019–2020, and excluded only starting on its official removal effective date.",
        "common_mistakes": [
            "Assuming a stock active in today's Nifty 500 was always in the index.",
            "Confusing an announcement date with the effective date when the change actually takes effect.",
            "Ignoring revocation notices that cancel a previously announced change.",
        ],
        "what_to_verify": [
            "Exact company name and symbol in the official press release.",
            "Action type: ADDITION, REMOVAL, or REVOCATION.",
            "Official effective date stated in the primary notice.",
        ],
    },
    {
        "lesson_id": "L2_ISIN_IDENTITY",
        "title": "Lesson 2: ISIN and Security Identity",
        "what_it_means": "An ISIN (International Securities Identification Number) is a 12-character identifier for a specific security class. Ticker symbols can change or even be reused by different companies over time.",
        "why_it_matters": "Joining historical prices by ticker symbol alone can accidentally merge two completely different companies into one fake price history.",
        "example": "Two different companies may use a similar ticker years apart, while one company keeps the same underlying business when its ticker changes from OLDNAME to NEWNAME.",
        "common_mistakes": [
            "Matching historical records solely by current ticker symbol.",
            "Assuming every ISIN change is a routine ticker rename.",
            "Skipping verification of whether both old and new ISINs traded around the transition date.",
        ],
        "what_to_verify": [
            "Exact 12-character ISIN valid on the event's effective date.",
            "Historical exchange bhavcopy records immediately before and after the change.",
            "Official corporate-action circular linking an old ISIN to a new ISIN.",
        ],
    },
    {
        "lesson_id": "L3_CORPORATE_ACTIONS",
        "title": "Lesson 3: Corporate Actions",
        "what_it_means": "Corporate actions are official events—splits, bonuses, consolidations, mergers, demergers, name/symbol changes, new listings, and delistings—that alter share count, price scale, or security identity.",
        "why_it_matters": "Unadjusted splits or demergers create artificial crashes or spikes in price histories, corrupting returns and ML targets.",
        "example": "A 2-for-1 stock split halves the share price and doubles share count; an unadjusted chart looks like a -50% crash even though shareholder value did not drop.",
        "common_mistakes": [
            "Guessing a split ratio from a raw price chart without reading the official circular.",
            "Treating a demerger as a simple price drop.",
            "Confusing announcement date, ex-date, and record date.",
        ],
        "what_to_verify": [
            "Official NSE/issuer circular confirming action type and exact ratio.",
            "Explicit ex-date / effective date.",
            "Whether a later circular amended or superseded the original terms.",
        ],
    },
    {
        "lesson_id": "L4_EVIDENCE_INTERPRETATION",
        "title": "Lesson 4: Evidence Interpretation",
        "what_it_means": "Every document proves only a specific narrow fact. Strong research requires combining the right primary sources instead of treating any single file as total proof.",
        "why_it_matters": "A SHA-256 hash proves a file was not altered—not that the event inside it is complete or uncontested. An AI score is only an assistant—never an approval.",
        "example": "An official index press release proves an addition was announced for March 30, while a later revocation PDF proves that specific addition was canceled before taking effect.",
        "common_mistakes": [
            "Treating a matching SHA-256 checksum as proof of factual accuracy.",
            "Approving an event solely because an AI rule-based check returned SUPPORTED.",
            "Treating a daily bhavcopy appearance as proof of Nifty 500 membership.",
        ],
        "what_to_verify": [
            "Whether the document is an authoritative primary source.",
            "Whether any conflicting or superseding notices exist.",
            "Whether every claim in your rationale cites a specific document and page.",
        ],
    },
]

EVIDENCE_GUIDE: list[dict[str, Any]] = [
    {
        "source": "Official Index Press Release (Nifty Indices PDF)",
        "proves": "Published index additions, removals, revocations, publication date, and stated effective date.",
        "cannot_prove": "Does not independently prove every underlying ISIN transition or confirm no later revocation occurred.",
        "additional_evidence": "Pre/post-effective NSE bhavcopy + search for intervening revocation notices.",
        "common_mistake": "Assuming an earlier announcement remained effective without checking later notices.",
    },
    {
        "source": "NSE Corporate-Action Circular",
        "proves": "Official corporate-action type (split/bonus/consolidation/demerger), ratio, ex-date, and restructuring terms.",
        "cannot_prove": "Does not by itself prove historical Nifty 500 index membership.",
        "additional_evidence": "Issuer disclosure / NCLT order for complex mergers or demergers.",
        "common_mistake": "Inferring adjustment ratios from price moves instead of reading the circular.",
    },
    {
        "source": "NSE Daily Bhavcopy",
        "proves": "Exchange-observed trading symbol, ISIN, series, OHLC, and volume on a specific date.",
        "cannot_prove": "Does not prove index membership or explain why an ISIN changed.",
        "additional_evidence": "Official Nifty Indices press release (membership) or CA circular (ISIN transition).",
        "common_mistake": "Assuming every stock in the bhavcopy is a Nifty 500 constituent.",
    },
    {
        "source": "Historical Security Master",
        "proves": "Dated internal mapping of symbols to ISINs consolidated from verified exchange evidence.",
        "cannot_prove": "Not an independent primary source when underlying circulars are still pending.",
        "additional_evidence": "Original exchange archives backing each mapping transition.",
        "common_mistake": "Treating an unverified transition row as confirmed corporate action.",
    },
    {
        "source": "SHA-256 File Hash",
        "proves": "Byte-level file identity and integrity when matched against a recorded manifest hash.",
        "cannot_prove": "Does not prove the document's factual correctness or rule out conflicting notices.",
        "additional_evidence": "Human reading of the actual PDF content and date checks.",
        "common_mistake": "Approving an event just because the green SHA-256 badge is shown.",
    },
    {
        "source": "AI Evidence Recommendation (RULE_BASED_BASELINE)",
        "proves": "Automated structural checks (required fields, hash presence, baseline rules).",
        "cannot_prove": "Never replaces human judgment or verifies nuanced PDF wording/revocations.",
        "additional_evidence": "Independent human inspection of the primary official source.",
        "common_mistake": "Copying the AI recommendation directly into a human approval.",
    },
]

_PRACTICE_CASES: list[dict[str, Any]] = [
    {
        "case_id": "PRAC_CASE_01_CLEAR_ADDITION",
        "label": "PRACTICE DATA — NOT PRODUCTION EVIDENCE",
        "title": "Case 1: Clear Official Membership Addition",
        "description": "An illustrative company 'ALPHA TECH LTD' (symbol ALPHATECH, ISIN INE999P01011) appears in a semi-annual reconstitution press release as an ADDITION effective 2024-03-28. No later revocation exists.",
        "evidence_packet": [
            {"doc_id": "PRAC_DOC_01A", "source_type": "Illustrative Index Press Release PDF", "strength": "PRIMARY", "excerpt": "Table 2 — Additions to Index (effective March 28, 2024): ALPHATECH | ALPHA TECH LTD."},
            {"doc_id": "PRAC_DOC_01B", "source_type": "Illustrative Post-Effective Exchange Record", "strength": "SUPPORTING", "excerpt": "Trade Date 2024-03-28 | Symbol: ALPHATECH | ISIN: INE999P01011 | Series: EQ."},
        ],
        "questions": [
            "Does the primary notice explicitly list ALPHATECH as an addition?",
            "Does the effective date match the exchange identity evidence?",
            "Are there any revocations or conflicting notices?",
        ],
        "reference_classification": PracticeClassification.SUPPORTED.value,
        "explanation": "Both the primary index press release and the post-effective exchange identity record agree on symbol, ISIN, action type (ADDITION), and effective date, with no conflicting notices.",
    },
    {
        "case_id": "PRAC_CASE_02_CLEAR_REMOVAL",
        "label": "PRACTICE DATA — NOT PRODUCTION EVIDENCE",
        "title": "Case 2: Clear Official Membership Deletion",
        "description": "An illustrative company 'BETA FOODS LTD' (symbol BETAFOODS, ISIN INE999P01029) is explicitly listed for exclusion effective 2023-09-29, confirmed by pre-effective exchange records.",
        "evidence_packet": [
            {"doc_id": "PRAC_DOC_02A", "source_type": "Illustrative Index Press Release PDF", "strength": "PRIMARY", "excerpt": "Table 1 — Exclusions from Index (effective September 29, 2023): BETAFOODS | BETA FOODS LTD."},
            {"doc_id": "PRAC_DOC_02B", "source_type": "Illustrative Pre-Effective Exchange Record", "strength": "SUPPORTING", "excerpt": "Trade Date 2023-09-28 | Symbol: BETAFOODS | ISIN: INE999P01029 | Series: EQ."},
        ],
        "questions": [
            "Should identity for a removal be verified using pre-effective-date exchange evidence?",
            "Do all primary and supporting records agree?",
        ],
        "reference_classification": PracticeClassification.SUPPORTED.value,
        "explanation": "The removal notice clearly names BETAFOODS and its effective date, and pre-effective exchange evidence confirms its historical ISIN.",
    },
    {
        "case_id": "PRAC_CASE_03_INCOMPLETE_ISIN",
        "label": "PRACTICE DATA — NOT PRODUCTION EVIDENCE",
        "title": "Case 3: ISIN Transition with Incomplete Primary Evidence",
        "description": "Illustrative symbol GAMMAIND traded under INE999P01037 on Day T and INE999P01045 on Day T+1. No official corporate-action circular has been archived yet.",
        "evidence_packet": [
            {"doc_id": "PRAC_DOC_03A", "source_type": "Illustrative Exchange Record (Pre/Post)", "strength": "EXCHANGE_OBSERVED_ONLY", "excerpt": "Day T: GAMMAIND | INE999P01037 | Close 100.00. Day T+1: GAMMAIND | INE999P01045 | Open 100.20."},
            {"doc_id": "PRAC_DOC_03B", "source_type": "Circular Search Log", "strength": "MISSING", "excerpt": "Primary NSE corporate-action circular: NOT_FOUND_LOCALLY."},
        ],
        "questions": [
            "Is a matching ticker and near-1.0 price ratio enough to verify the ISIN transition?",
            "What classification prevents guessing unverified corporate-action terms?",
        ],
        "reference_classification": PracticeClassification.INSUFFICIENT_EVIDENCE.value,
        "explanation": "Exchange-observed trading records alone do not prove the legal or corporate-action reason for an ISIN change. Without the official circular, the correct classification is INSUFFICIENT_EVIDENCE.",
    },
    {
        "case_id": "PRAC_CASE_04_CONFLICTING_DATES",
        "label": "PRACTICE DATA — NOT PRODUCTION EVIDENCE",
        "title": "Case 4: Conflicting Dates Across Official Sources",
        "description": "An illustrative reconstitution notice states DELTACO is added effective 2022-03-31, while a subsequent circular cites 2022-04-07 without explicitly revoking or clarifying the first notice.",
        "evidence_packet": [
            {"doc_id": "PRAC_DOC_04A", "source_type": "Illustrative Notice A (2022-02-25)", "strength": "PRIMARY", "excerpt": "DELTACO inclusion effective close of business March 30, 2022 (effective March 31, 2022)."},
            {"doc_id": "PRAC_DOC_04B", "source_type": "Illustrative Notice B (2022-03-29)", "strength": "PRIMARY", "excerpt": "DELTACO inclusion scheduled effective April 07, 2022."},
        ],
        "questions": [
            "Should a reviewer silently pick one date and approve the event?",
            "How should two disagreeing primary documents be classified?",
        ],
        "reference_classification": PracticeClassification.CONFLICTING_EVIDENCE.value,
        "explanation": "Two authoritative primary notices state different effective dates without explicit supersession wording. Never guess—classify as CONFLICTING_EVIDENCE and escalate.",
    },
    {
        "case_id": "PRAC_CASE_05_INSUFFICIENT_CA_DOC",
        "label": "PRACTICE DATA — NOT PRODUCTION EVIDENCE",
        "title": "Case 5: Corporate Action with Insufficient Documentation",
        "description": "An illustrative third-party blog claims EPSILONCO announced a 5-for-1 split, but the official exchange notice PDF attached is truncated and missing the ratio/ex-date page.",
        "evidence_packet": [
            {"doc_id": "PRAC_DOC_05A", "source_type": "Secondary Blog Excerpt", "strength": "SECONDARY_NON_AUTHORITATIVE", "excerpt": "Blog states EPSILONCO plans a 5-for-1 split next month."},
            {"doc_id": "PRAC_DOC_05B", "source_type": "Truncated Official Filing PDF", "strength": "INCOMPLETE", "excerpt": "Cover page only — ratio, record date, and ex-date pages missing."},
        ],
        "questions": [
            "Can a secondary blog substitute for missing pages of an official circular?",
            "What is the safe, honest classification?",
        ],
        "reference_classification": PracticeClassification.INSUFFICIENT_EVIDENCE.value,
        "explanation": "Secondary blogs are not authoritative proof, and the official filing lacks ratio and ex-date pages. Mark INSUFFICIENT_EVIDENCE until the complete official notice is obtained.",
    },
]

_CASES_BY_ID = {c["case_id"]: c for c in _PRACTICE_CASES}


def list_practice_cases_public() -> list[dict[str, Any]]:
    """Return all 5 practice cases with reference_classification & explanation STRIPPED."""
    return [
        {
            "case_id": c["case_id"],
            "label": c["label"],
            "title": c["title"],
            "description": c["description"],
            "evidence_packet": c["evidence_packet"],
            "questions": c["questions"],
        }
        for c in _PRACTICE_CASES
    ]


class PracticeRepository:
    """Append-only repository backed strictly by the isolated practice sandbox DB."""

    def __init__(self, db_path: Path | None = None) -> None:
        target = db_path or DEFAULT_PRACTICE_DB_PATH
        target.parent.mkdir(parents=True, exist_ok=True)
        self.db_url = f"sqlite:///{target.resolve().as_posix()}"
        self.engine = create_engine(self.db_url, future=True)
        _PracticeBase.metadata.create_all(self.engine, checkfirst=True)
        self._session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)

    def submit_practice_decision(
        self,
        *,
        case_id: str,
        learner_user_id: str,
        selected_classification: PracticeClassification,
        rationale: str,
        evidence_refs_inspected: list[str],
    ) -> dict[str, Any]:
        if case_id not in _CASES_BY_ID:
            raise KeyError(f"Unknown practice case_id: {case_id}")
        clean_rationale = rationale.strip()
        if len(clean_rationale) < 10:
            raise ValueError("Rationale must be at least 10 characters explaining your evidence reasoning.")
        clean_refs = [r.strip() for r in evidence_refs_inspected if r.strip()]
        if not clean_refs:
            raise ValueError("At least one evidence reference must be selected/cited.")

        case = _CASES_BY_ID[case_id]
        ref_cls = case["reference_classification"]
        is_match = selected_classification.value == ref_cls
        feedback = (
            f"Match! Your classification ({selected_classification.value}) matches the educational reference "
            f"({ref_cls}). {case['explanation']}"
            if is_match
            else f"Learning Note: You selected {selected_classification.value}, while the educational reference "
            f"is {ref_cls}. {case['explanation']}"
        )

        rec = PracticeSubmissionORM(
            submission_id=f"PRAC_{uuid.uuid4().hex[:14].upper()}",
            case_id=case_id,
            learner_user_id=learner_user_id,
            selected_classification=selected_classification.value,
            rationale=clean_rationale,
            evidence_refs_inspected=json.dumps(clean_refs),
            reference_classification=ref_cls,
            is_match=is_match,
            educational_feedback=feedback,
        )
        with self._session_factory() as session:
            session.add(rec)
            session.commit()
            return {
                "submission_id": rec.submission_id,
                "case_id": rec.case_id,
                "namespace": "PRACTICE_SANDBOX_ONLY",
                "learner_user_id": rec.learner_user_id,
                "selected_classification": rec.selected_classification,
                "reference_classification": rec.reference_classification,
                "is_match": rec.is_match,
                "rationale": rec.rationale,
                "evidence_refs_inspected": clean_refs,
                "educational_feedback": rec.educational_feedback,
                "submitted_at": rec.submitted_at.isoformat() if rec.submitted_at else None,
            }

    def list_history(self, learner_user_id: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
        with self._session_factory() as session:
            stmt = select(PracticeSubmissionORM).order_by(PracticeSubmissionORM.submitted_at.desc()).limit(limit)
            if learner_user_id:
                stmt = stmt.where(PracticeSubmissionORM.learner_user_id == learner_user_id)
            rows = session.execute(stmt).scalars().all()
            return [
                {
                    "submission_id": r.submission_id,
                    "case_id": r.case_id,
                    "namespace": "PRACTICE_SANDBOX_ONLY",
                    "learner_user_id": r.learner_user_id,
                    "selected_classification": r.selected_classification,
                    "reference_classification": r.reference_classification,
                    "is_match": r.is_match,
                    "rationale": r.rationale,
                    "evidence_refs_inspected": json.loads(r.evidence_refs_inspected or "[]"),
                    "educational_feedback": r.educational_feedback,
                    "submitted_at": r.submitted_at.isoformat() if r.submitted_at else None,
                }
                for r in rows
            ]
