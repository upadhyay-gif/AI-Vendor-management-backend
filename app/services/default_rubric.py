"""The default 8-dimension AI vendor assessment rubric.

Derived from the "Vendor Assessment Framework" (presentation, slide 20) and the
weighted-score model (slide 8). Weights sum to 1.0. The three critical domains
(Security, Privacy, Data Residency) carry a score_cap_trigger: when a vendor scores
at or below that raw value on the dimension, the overall assessment is capped at 2.0.
"""

# Each entry: key, label, weight, score_cap_trigger (0 = never caps), criteria, guidance.
DEFAULT_DIMENSIONS = [
    {
        "dimension_key": "model_performance",
        "label": "Model Performance & Pedagogical Safety",
        "weight": 0.13,
        "score_cap_trigger": 0,
        "scoring_criteria": {
            "5": "Continuous runtime monitoring of model drift; live accuracy/validation reports.",
            "4": "Formal model cards and periodic validation reports.",
            "3": "High-level performance claims with some documentation.",
            "2": "Unilateral marketing claims, no validation data.",
            "1": "No model performance tracking, validation, or uptime history.",
        },
        "guidance_prompt": (
            "Assess historical uptime, hallucination resistance, accuracy profiles, and "
            "pedagogical safety. Look for live validation reports and drift monitoring."
        ),
    },
    {
        "dimension_key": "security_compliance",
        "label": "Security & System Compliance",
        "weight": 0.15,
        "score_cap_trigger": 1,
        "scoring_criteria": {
            "5": "SOC 2 Type II + ISO 27001, automated runtime detection for adversarial prompts.",
            "4": "SOC 2 Type II certification; documented vulnerability response framework.",
            "3": "Corporate security questionnaire completed; standard controls described.",
            "2": "Incomplete security questionnaire.",
            "1": "No external security attestations or vulnerability response framework.",
        },
        "guidance_prompt": (
            "Assess SOC 2 Type II, ISO 27001, and adversarial resistance testing. "
            "Absence of any external security attestation caps the overall score at 2."
        ),
    },
    {
        "dimension_key": "privacy_data",
        "label": "Privacy & Minor Data Handling",
        "weight": 0.15,
        "score_cap_trigger": 1,
        "scoring_criteria": {
            "5": "Enterprise DPA with explicit 'no student data training'; verified wipe schedules.",
            "4": "Signed DPA; strict tenant data isolation enforced.",
            "3": "Standard vendor privacy policy provided.",
            "2": "Unilateral terms of service; vague data handling.",
            "1": "Vendor claims ownership/training rights over user inputs, or no visibility.",
        },
        "guidance_prompt": (
            "Assess granular data tracking, no-training policies for minors, and verified wipe "
            "schedules. Explicit training rights over student data caps the overall score at 2."
        ),
    },
    {
        "dimension_key": "technical_fit",
        "label": "Technical Fit & Educational Infrastructure",
        "weight": 0.10,
        "score_cap_trigger": 0,
        "scoring_criteria": {
            "5": "Native LMS compatibility, documented APIs, flexible deployment topologies.",
            "4": "Good integration coverage with verified architecture maps.",
            "3": "High-level architecture diagrams provided.",
            "2": "Limited integration documentation.",
            "1": "Closed ecosystem, incompatible with institutional software/LMS.",
        },
        "guidance_prompt": "Assess LMS compatibility, APIs, and deployment topologies.",
    },
    {
        "dimension_key": "transparency",
        "label": "Transparency & Content Guardrails",
        "weight": 0.12,
        "score_cap_trigger": 0,
        "scoring_criteria": {
            "5": "Explicit guardrails blocking prompt injection/self-harm; human-in-the-loop escalation.",
            "4": "Documented safety filters and content moderation.",
            "3": "Basic safety filters described.",
            "2": "Minimal guardrail documentation.",
            "1": "No safety filters; unmoderated outputs to student-facing apps.",
        },
        "guidance_prompt": (
            "Assess model weights/feature attribution transparency and safety filters/guardrails."
        ),
    },
    {
        "dimension_key": "data_residency",
        "label": "Data Residency & HK PDPO Alignment",
        "weight": 0.13,
        "score_cap_trigger": 1,
        "scoring_criteria": {
            "5": "All storage, fine-tuning, and inference strictly within HK regional boundaries.",
            "4": "Verifiable regional infrastructure isolation maps.",
            "3": "Storage boundary described, some compute visibility.",
            "2": "Limited geographic routing visibility.",
            "1": "Data processed in jurisdictions violating HK EDB security mandates.",
        },
        "guidance_prompt": (
            "Assess storage/compute boundary mapping and HK cross-border PDPO alignment. "
            "Processing in non-compliant jurisdictions caps the overall score at 2."
        ),
    },
    {
        "dimension_key": "commercial_legal",
        "label": "Commercial, Legal, & EdTech Viability",
        "weight": 0.10,
        "score_cap_trigger": 0,
        "scoring_criteria": {
            "5": "Strong financials, multi-model fallback, full IP indemnity for the school.",
            "4": "Stable vendor with documented indemnity terms.",
            "3": "Adequate viability with some commercial documentation.",
            "2": "Thin financials or limited indemnity.",
            "1": "High bankruptcy/closure risk; no IP protection or liability indemnity.",
        },
        "guidance_prompt": "Assess startup health, dependency concentration, and IP indemnity.",
    },
    {
        "dimension_key": "support_maturity",
        "label": "Support & Institutional Maturity",
        "weight": 0.12,
        "score_cap_trigger": 0,
        "scoring_criteria": {
            "5": "Real-time alerts on model changes; comprehensive on-site teacher training.",
            "4": "Documented incident-response plan and change notifications.",
            "3": "Standard support channels and SLAs.",
            "2": "Limited support documentation.",
            "1": "No institutional support infrastructure or training resources.",
        },
        "guidance_prompt": (
            "Assess school-level IR plans, model-change notification, and teacher training."
        ),
    },
]

DEFAULT_PROFILE = {
    "name": "EDB Standard 8-Dimension Rubric",
    "approve_threshold": 4.5,
    "conditional_threshold": 3.0,
    "is_default": True,
    "version": 1,
}

# The overall score ceiling applied when a critical-domain cap triggers.
CAP_CEILING = 2.0
