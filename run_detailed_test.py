import os
from markdown_parser import MarkdownConverter

def main():
    # Define a comprehensive markdown string with advanced edge cases
    sample_markdown = """
# 🚀 Enterprise Solution Proposal: Next-Gen AI Hub

## 1. Executive Overview
This document specifies the design of a next-generation **AI Analytics Hub**. The goal is to improve operational efficiency by *250%* while retaining strict security protocols. For further details, see our internal portal at [Microsoft Corporation](https://microsoft.com) or [Google](https://google.com).

---

## 2. Technical Stack & Architectures
We will use a microservice architecture built on containerized APIs. Below is a Python ingestion worker sample.

```python
def process_embeddings(text: str, model: str = "text-embedding-3-small") -> list[float]:
    \"\"\"
    Edge Case Test: Nested strings, special characters (~!@#\$%^&*),
    and multi-line logic blocks.
    \"\"\"
    try:
        # Generate dummy vector
        import random
        vector = [random.uniform(-1.0, 1.0) for _ in range(1536)]
        print(f"Processed vector for model: {model}")
        return vector
    except Exception as err:
        print(f"Error processing: {str(err)}")
        return []
```

Here is a quick SQL check schema:
```sql
SELECT id, name, created_at
FROM users
WHERE active = TRUE AND role = 'admin'
ORDER BY created_at DESC;
```

---

## 3. Workflow Diagrams (Mermaid Visualizations)
Below is the system communication sequence:

```mermaid
sequenceDiagram
    participant User
    participant Gateway
    participant AI Service
    participant Database

    User->>Gateway: POST /analyze
    Gateway->>AI Service: Get Embeddings
    AI Service-->>Gateway: Embeddings JSON
    Gateway->>Database: Log request & metadata
    Database-->>Gateway: Confirmed
    Gateway-->>User: 200 OK (Results)
```

---

## 4. Mathematical Specifications
The model uses standard cosine similarity to measure matching vectors:

$$ \\text{similarity} = \\cos(\\theta) = \\frac{\\mathbf{A} \\cdot \\mathbf{B}}{\\|\\mathbf{A}\\| \\|\\mathbf{B}\\|} $$

Where the vector dot product is:
$ \\mathbf{A} \\cdot \\mathbf{B} = \\sum_{i=1}^{n} A_i B_i $.

---

## 5. Commercial Schedule (Table Formatting Edge Cases)

| Milestone ID | Description | Timeline | Estimated Cost | Risk Level |
| :--- | :--- | :---: | :---: | :--- |
| **MS-01** | Discovery & [Database Design](https://mysql.com) | 2 Weeks | ₹4,50,000 | Low |
| **MS-02** | *API Integration* & Pipeline Config | 4 Weeks | ₹12,00,000 | **Medium** |
| **MS-03** | Frontend Dashboard & UAT | 3 Weeks | — | High |
| **MS-04** | Final Deployment & Handover | 1 Week | ₹3,50,000 | *Minimal* |

---

## 6. Operational Checklist & Pre-requisites

### 6.1 Action Checklist
- [x] Client must provision AWS IAM roles with least-privilege access.
- [ ] Sign-off on the Data Processing Agreement (DPA).
- [ ] Allocate a dedicated point of contact (POC) for weekly syncs.

### 6.2 Recursive List Levels
1. **Phase 1: Environment Setup**
   1. Initialize Terraform state in S3.
   2. Configure security groups.
      - Allow inbound traffic on port `443`.
      - Block all public traffic on port `22`.
2. **Phase 2: Data Ingestion**
   1. Run extraction scripts.
   2. Validate integrity checks.
      - Check md5 checksums.
      - Check row counts against MySQL dump.

---

> **Crucial Warning:** The production database *must* be isolated behind a secure VPC. Failure to enforce this will breach `Section 43A` of the IT Act. 
> 
> *Note: This requirement is non-negotiable for the Q3 rollout.*

Thank you for reviewing our proposal.
"""

    print("Starting Advanced Parsing and Conversion Tests...\n")
    parser = MarkdownConverter()

    # --- Test 1: HTML Output ---
    print("Converting to HTML...", end=" ")
    html_result = parser.to_html(sample_markdown, theme="dark", title="AI Hub Specification")
    with open("detailed_test_output.html", "w", encoding="utf-8") as f:
        f.write(html_result)
    print("SUCCESS (Created detailed_test_output.html)")

    # --- Test 2: Word Output ---
    print("Converting to Word (DOCX)...", end=" ")
    parser.to_word(sample_markdown, filename="detailed_test_output.docx")
    print("SUCCESS (Created detailed_test_output.docx)")

    # --- Test 3: JSON Output ---
    print("Converting to JSON...", end=" ")
    json_result = parser.to_json(sample_markdown)
    with open("detailed_test_output.json", "w", encoding="utf-8") as f:
        f.write(json_result)
    print("SUCCESS (Created detailed_test_output.json)")

    print("\n" + "="*40)
    print("ALL ADVANCED TESTS COMPLETED SUCCESSFULLY!")
    print("="*40)
    print("Created artifacts:\n- detailed_test_output.html\n- detailed_test_output.docx\n- detailed_test_output.json")

if __name__ == "__main__":
    main()
