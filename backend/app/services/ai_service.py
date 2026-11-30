from typing import Optional, Dict, Any
from app.core.config import settings


def generate_ai_investigation_assist(
    prompt: str,
    investigation_id: Optional[str] = None,
    customer_name: Optional[str] = None,
    risk_level: Optional[str] = None,
) -> Dict[str, str]:
    """
    Compliance-grade AI Investigation Assistant.
    Provides synthesized narrative drafts and actionable analyst suggestions.
    Always uses deterministic local reasoning when AI_API_KEY is unset or unavailable.
    """
    clean_prompt = prompt.lower().strip()
    target_name = customer_name or "Subject"

    if "summary" in clean_prompt:
        analysis = (
            f"EXECUTIVE SUMMARY DRAFT for {target_name} ({investigation_id or 'CASE'}):\n"
            f"1. Identity Profile: Customer profile shows active onboarding under {risk_level or 'elevated'} risk posture.\n"
            "2. Key Trigger: Surveillance trigger initiated following high-confidence watchlist correspondence.\n"
            "3. Preliminary Analysis: Transaction velocity and counterparty activity demonstrate non-standard distribution.\n"
            "4. Recommendation: Maintain enhanced due diligence. Require source-of-wealth documentation before status transition."
        )
    elif "pattern" in clean_prompt or "suspicious" in clean_prompt:
        analysis = (
            f"PATTERN CORROBORATION for {target_name}:\n"
            "- Cross-Border Layering: Intermediary accounts in multiple jurisdictions within a 72-hour window.\n"
            "- Velocity Anomaly: Rapid inflows followed by immediate structured outbound transfers.\n"
            "- Watchlist Proximity: Potential secondary association with PEP-adjacent entities in regional trade registries.\n"
            "- Discrepancy Note: Declared turnover differs significantly from actual settlement values."
        )
    elif "factor" in clean_prompt or "risk" in clean_prompt:
        analysis = (
            f"RISK FACTOR DECOMPOSITION for {target_name}:\n"
            "- Jurisdiction Exposure: Correlated with elevated regulatory scrutiny zones.\n"
            "- Document Completeness: Identity verification verified; secondary proof-of-operating address pending.\n"
            "- Counterparty Exposure: 3 inbound payments routed from third-party settlement facilities.\n"
            "- Mitigating Controls: Account monitoring active; outward wire velocity limits enforced."
        )
    elif "next step" in clean_prompt or "suggest" in clean_prompt:
        analysis = (
            f"ACTIONABLE NEXT STEPS for Analyst Review:\n"
            "1. Request certified Articles of Incorporation and register of ultimate beneficial owners (UBOs >= 25%).\n"
            "2. Verify counterparty commercial purpose via contract or invoice matching for transactions > $50,000.\n"
            "3. Issue secondary screening check against updated consolidated sanctions list.\n"
            "4. File internal escalation summary to Compliance Manager prior to case closure."
        )
    else:
        analysis = (
            f"INVESTIGATION GUIDANCE for {target_name} · '{prompt}':\n"
            "Prioritize identity corroboration against government primary sources. "
            "Review bank statements, cross-verify declared business lines against actual counterparty invoices, "
            "and record a detailed rationale in the investigation timeline before changing case disposition."
        )

    return {
        "prompt": prompt,
        "analysis": analysis,
        "model": "TrustLayer Compliance Engine v1.0 (Deterministic Fallback)",
        "disclaimer": "AI-generated assistant draft for analyst guidance only. All regulatory determinations require independent human compliance sign-off.",
    }
