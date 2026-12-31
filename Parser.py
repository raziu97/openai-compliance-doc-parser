import json
import logging
import os
from typing import Literal, Optional
from dotenv import load_dotenv
from openai import OpenAI, APIError, RateLimitError, AuthenticationError
from pydantic import BaseModel, Field

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 1. Define strict schema using Pydantic (guarantees valid JSON from the API)
class ComplianceAssessment(BaseModel):
    supplier_name: str = Field(description="Name of the supplier or vendor")
    part_number: str = Field(description="Part or SKU identifier")
    regulation: Literal["EU RoHS", "REACH SVHC", "PFAS", "TSCA", "Unknown"]
    compliance_status: Literal["Compliant", "Non-Compliant", "Exemption Claimed", "Incomplete"]
    exemption_code: Optional[str] = Field(description="e.g., RoHS 6(c) if claimed, else null")
    missing_fields: list[str] = Field(description="Any missing dates, signatures, or substance thresholds")
    escalation_priority: Literal["Low", "Medium", "High"]
    recommended_action: str = Field(description="Actionable next step for Jira ticket")

def parse_declaration(raw_text: str) -> dict:
    """Sends unstructured supplier declaration text to OpenAI and returns validated JSON."""
    try:
        response = client.beta.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert regulatory compliance parser. Extract structured compliance "
                        "metadata from supplier declarations and flag any missing evidence or discrepancies."
                    ),
                },
                {"role": "user", "content": raw_text},
            ],
            response_format=ComplianceAssessment,
            temperature=0,
        )
        parsed_data = response.choices[0].message.parsed
        logging.info(f"Parsed successfully. Tokens used: {response.usage.total_tokens}")
        return parsed_data.model_dump()

    except AuthenticationError:
        logging.error("Invalid OPENAI_API_KEY. Check your .env file.")
        raise
    except RateLimitError:
        logging.warning("Rate limit hit (429). Implement exponential backoff retry.")
        raise
    except APIError as e:
        logging.error(f"OpenAI API error: {e}")
        raise

if __name__ == "__main__":
    sample_supplier_email = """
    From: Acme Components Ltd.
    Re: Part #AC-9921-B RoHS Declaration
    We confirm Part AC-9921-B meets EU RoHS Directive 2011/65/EU using exemption 6(c) for lead in copper alloy.
    Note: Lab test report pending from third-party lab; signature block left blank.
    """
    result = parse_declaration(sample_supplier_email)
    print(json.dumps(result, indent=2))
