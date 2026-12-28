"""Central API router aggregating versioned route modules."""

from fastapi import APIRouter

from app.api.routes import (
    ai_evidence_review,
    auth,
    factors,
    governance,
    health,
    intelligence,
    membership_review,
    paper_trading,
    remediation,
    research,
    reviewer_enablement,
    terminal_market,
    workspace,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router)
api_router.include_router(workspace.router)
api_router.include_router(terminal_market.router)
api_router.include_router(remediation.router)
api_router.include_router(research.router)
api_router.include_router(reviewer_enablement.router)
api_router.include_router(factors.router)
api_router.include_router(intelligence.strategies_router)
api_router.include_router(intelligence.patterns_router)
api_router.include_router(paper_trading.router)
api_router.include_router(governance.router)
api_router.include_router(membership_review.router)
api_router.include_router(ai_evidence_review.router)
