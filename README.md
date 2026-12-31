Automated Compliance Document Parser (OpenAI API + Python)

A Python CLI tool built with OpenAI Structured Outputs (gpt-4o-mini + Pydantic) that parses unstructured supplier compliance declarations, identifies missing documentation or signatures, and generates structured, Jira-ready escalation payloads.

Problem & Motivation

In global regulatory compliance (EU RoHS, REACH SVHC, PFAS, TSCA), teams manually audit thousands of supplier declarations across hundreds of parts and vendors. Chasing missing third-party lab reports, blank signatures, and expired exemptions creates heavy operational bottlenecks. This tool automates first-pass document triage while enforcing strict schema validation and API reliability patterns.

Architecture

text
Unstructured Supplier Email / Declaration
                  │
                  ▼
        Python Preprocessor
                  │
                  ▼
   OpenAI API (Structured Outputs)
                  │
                  ▼
   Pydantic Schema & Gap Validation
                  │
                  ▼
     Jira-Ready JSON Escalation
Use code with caution.

Key Features

• Guaranteed Structured Outputs (Pydantic): Enforces a strict JSON schema (supplier_name, part_number, regulation, compliance_status, exemption_code, missing_fields, escalation_priority, and recommended_action) so downstream workflow tools never break on malformed responses.
• Deterministic Triage: Runs with temperature=0 to ensure consistent, repeatable compliance assessments across vendor submissions.
• Production Error Handling & Observability: Explicitly catches AuthenticationError, RateLimitError (HTTP 429), and general APIError exceptions while logging token usage per API call.

Quickstart


1. Clone the repository

bash
git clone https://github.com/urazi97/openai-compliance-doc-parser.git
cd openai-compliance-doc-parser

2. Install dependencies

bash
pip install -r requirements.txt

3. Configure your API key

Create a .env file in the root directory (never commit this file) and add your OpenAI API key:
env
OPENAI_API_KEY=sk-proj-your-key-here

4. Run the parser

bash
python parser.py

Example Output

json
{
  "supplier_name": "Acme Components Ltd.",
  "part_number": "AC-9921-B",
  "regulation": "EU RoHS",
  "compliance_status": "Exemption Claimed",
  "exemption_code": "6(c)",
  "missing_fields": [
    "Third-party lab test report",
    "Authorized signature"
  ],
  "escalation_priority": "High",
  "recommended_action": "Open Jira follow-up ticket requesting signed declaration and lab test report for Exemption 6(c)."
}

Roadmap

• Add PDF ingestion (pypdf) for multi-page supplier certificates
• Export batch results directly to Jira-compatible CSV format
• Implement exponential backoff retry logic for 429 rate-limit resilience
