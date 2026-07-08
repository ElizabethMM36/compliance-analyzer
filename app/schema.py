from pydantic import BaseModel, Field
from typing import List, Literal

class Finding(BaseModel):
    id: str = Field(..., description="Unique incremental finding ID (e.g., find_001)")
    clause_title: str = Field(..., description="The name of the contract or plan clause evaluated.")
    user_text_excerpt: str = Field(..., description="The exact raw text excerpt from the uploaded file.")
    page_number: int = Field(..., description="The exact page number where this text was found.")
    status: Literal["COMPLIANT", "NON_COMPLIANT", "NEEDS_HUMAN_REVIEW"] = Field(..., description="Compliance outcome.")
    regulatory_framework: str = Field(..., description="The specific regulatory code or industry standard used for checking.")
    violated_rule_reference: str = Field(..., description="The exact clause/article reference number from the rulebook.")
    matched_regulation_excerpt: str = Field(..., description="Verbatim text from the regulation that applies.")
    severity_score: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    remediation_suggestion: str = Field(..., description="Clear instructions on how to rewrite or fix the non-compliant section.")

class ComplianceAuditReport(BaseModel):
    document_name: str
    overall_status: Literal["APPROVED", "REJECTED", "NEEDS_AMENDMENT"]
    total_violations_found: int
    findings: List[Finding]