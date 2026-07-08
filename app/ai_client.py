import os
import instructor
from google import genai
from dotenv import load_dotenv
from app.schema import ComplianceAuditReport
from instructor import from_genai  # 1. Add this import
load_dotenv()
# Initialize the official free SDK
raw_client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
# Wrap it with Instructor to handle structured output generation
ai_client = instructor.from_genai(client = raw_client)


def evaluate_compliance(document_markdown: str, regulatory_context: str) -> ComplianceAuditReport:
    # Using gemini-2.5-flash which has 250 requests/day free tier limit
    return ai_client.messages.create(
        model="gemini-2.5-flash",
        response_model=ComplianceAuditReport,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an elite enterprise compliance auditor. Analyze the provided user document "
                    "against the retrieved regulatory frameworks. For every discrepancy, missing element, "
                    "or legal breach, create an item inside the findings list. Be thorough and objective."
                )
            },
            {
                "role": "user",
                "content": f"--- REGULATORY BASELINE ---\n{regulatory_context}\n\n--- UPLOADED DOCUMENT ---\n{document_markdown}"
            }
        ]
    )