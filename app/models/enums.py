"""Domain enumerations. Stored as plain strings in the DB (no native PG enums)."""

from enum import StrEnum


class AccountType(StrEnum):
    PLATFORM_ADMIN = "platform_admin"
    ORG_ADMIN = "org_admin"
    ORG_REVIEWER = "org_reviewer"
    VENDOR = "vendor"


class SubscriptionTier(StrEnum):
    FREE = "free"
    SCHOOL = "school"
    MID_MARKET = "mid_market"
    ENTERPRISE = "enterprise"


class RiskTier(StrEnum):
    """Review track assigned at triage (Layer 1)."""

    LIGHT = "light"
    STANDARD = "standard"
    HIGH_RISK = "high_risk"


class VendorStatus(StrEnum):
    PENDING = "pending"
    IN_ASSESSMENT = "in_assessment"
    APPROVED = "approved"
    APPROVED_WITH_CONDITIONS = "approved_with_conditions"
    REJECTED = "rejected"


class DocumentType(StrEnum):
    DPA = "dpa"
    SOC2 = "soc2"
    ISO27001 = "iso27001"
    MODEL_CARD = "model_card"
    PRIVACY_POLICY = "privacy_policy"
    SECURITY_QUESTIONNAIRE = "security_questionnaire"
    ARCHITECTURE_DIAGRAM = "architecture_diagram"
    OTHER = "other"


class AssessmentStatus(StrEnum):
    PENDING = "pending"
    EXTRACTING = "extracting"
    SCORING = "scoring"
    AWAITING_REVIEW = "awaiting_review"
    COMPLETED = "completed"
    FAILED = "failed"


class Verdict(StrEnum):
    APPROVE = "approve"
    APPROVE_WITH_CONDITIONS = "approve_with_conditions"
    REJECT = "reject"


class AlertLevel(StrEnum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
