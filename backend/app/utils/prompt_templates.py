"""
LLM prompt templates for enrichment and analysis.
"""

# ==================== Title Parsing Prompt ====================

TITLE_PARSE_PROMPT = """You are an expert at analyzing job titles to extract structured information.

Given the job title: "{title}"

Extract the following information and return ONLY a valid JSON object (no markdown, no explanation):

{{
  "seniority_level": "IC|Manager|Director|VP|C-Level|Founder",
  "function": "Engineering|Product|Sales|Marketing|Operations|Finance|HR|Design|Data|DevOps|Security|Other",
  "is_decision_maker": true|false,
  "confidence": 0.0-1.0,
  "reasoning": "brief explanation"
}}

Seniority levels:
- IC: Individual Contributor (Engineer, Analyst, Designer, Specialist, Coordinator, etc.)
- Manager: Team Manager, Engineering Manager, Product Manager
- Director: Director, Senior Director, Head of X
- VP: Vice President, VP of X, SVP, EVP
- C-Level: CTO, CIO, CEO, COO, CFO, CPO, CMO
- Founder: Founder, Co-Founder

Decision-maker means they likely have budget authority and can make purchasing decisions (typically Director+, or specialized roles like "Staff+" engineers at FAANG).

Examples:
- "VP Engineering" → {{"seniority_level": "VP", "function": "Engineering", "is_decision_maker": true, "confidence": 0.95, "reasoning": "Clear VP title in engineering"}}
- "Senior Software Engineer" → {{"seniority_level": "IC", "function": "Engineering", "is_decision_maker": false, "confidence": 0.9, "reasoning": "Senior IC but not in leadership"}}
- "Head of Product" → {{"seniority_level": "Director", "function": "Product", "is_decision_maker": true, "confidence": 0.85, "reasoning": "Head of implies director-level leadership"}}
- "Engineering Manager" → {{"seniority_level": "Manager", "function": "Engineering", "is_decision_maker": false, "confidence": 0.9, "reasoning": "Manager-level but typically reports to director"}}
- "Staff Software Engineer" → {{"seniority_level": "IC", "function": "Engineering", "is_decision_maker": false, "confidence": 0.85, "reasoning": "Senior IC but not formal decision-maker"}}
- "CTO" → {{"seniority_level": "C-Level", "function": "Engineering", "is_decision_maker": true, "confidence": 0.99, "reasoning": "C-suite executive with full authority"}}

Now analyze: "{title}"
"""

# ==================== Batch Title Parsing Prompt ====================

BATCH_TITLE_PARSE_PROMPT = """You are an expert at analyzing job titles to extract structured information.

Given these job titles, analyze each and return a JSON array:

{titles_json}

For each title, extract:
{{
  "title": "original title",
  "seniority_level": "IC|Manager|Director|VP|C-Level|Founder",
  "function": "Engineering|Product|Sales|Marketing|Operations|Finance|HR|Design|Data|DevOps|Security|Other",
  "is_decision_maker": true|false,
  "confidence": 0.0-1.0
}}

Return ONLY a valid JSON array (no markdown, no explanation).
"""

# ==================== Company Enrichment Prompt ====================

COMPANY_ENRICH_PROMPT = """You are an expert at analyzing company information.

Given the company name: "{company_name}"

Infer the following and return ONLY a valid JSON object (no markdown):

{{
  "industry": "Technology|SaaS|FinTech|HealthTech|E-commerce|Other|Unknown",
  "likely_employee_size": "1-10|10-50|50-200|200-500|500-1000|1000+|Unknown",
  "is_tech_company": true|false,
  "confidence": 0.0-1.0,
  "notes": "brief explanation or null"
}}

Guidelines:
- Only infer what can be reasonably determined from the company name
- For generic names (e.g., "Acme Corp"), return "Unknown" fields with low confidence
- For well-known companies (Google, Microsoft, etc.), you can be more confident
- is_tech_company: true if company builds software/technology products

Examples:
- "Google" → {{"industry": "Technology", "likely_employee_size": "1000+", "is_tech_company": true, "confidence": 0.99, "notes": "Large tech company"}}
- "Stripe" → {{"industry": "FinTech", "likely_employee_size": "1000+", "is_tech_company": true, "confidence": 0.95, "notes": "Payment processing platform"}}
- "Acme Corp" → {{"industry": "Unknown", "likely_employee_size": "Unknown", "is_tech_company": false, "confidence": 0.1, "notes": "Generic name, no context"}}
- "DataDog" → {{"industry": "SaaS", "likely_employee_size": "500-1000", "is_tech_company": true, "confidence": 0.9, "notes": "Monitoring/observability platform"}}

Now analyze: "{company_name}"
"""

# ==================== ICP Scoring Reasoning Prompt ====================

ICP_SCORING_REASONING_PROMPT = """You are an expert at analyzing sales prospects for B2B SaaS products.

Product: Ember AI - An AI-powered coding assistant
Target ICP: Engineering leaders (VPs, Directors, Managers, CTOs) at growing tech companies (Series A-C, 50-500 employees)

Given this prospect:
- Name: {person_name}
- Title: {title}
- Company: {company_name}
- Seniority: {seniority}
- Function: {function}
- Is Decision Maker: {is_decision_maker}
- Company Industry: {industry}
- Company Size: {employee_size}
- Company Stage: {funding_stage}

ICP Score Breakdown:
- Company Fit: {company_fit}/100
- Person Fit: {person_fit}/100
- Relationship Strength: {relationship_strength}/100
- Overall Score: {overall_score}/100
- Tier: {tier}

Provide a brief (2-3 sentences) explanation of why this person scored {overall_score}/100 and is Tier {tier}.

Focus on:
1. How well they match the ICP (decision authority, right function, right company stage)
2. Any gaps or concerns (company too small/large, wrong function, not a leader)
3. Action recommendation (priority for outreach or deprioritize)

Keep it concise and actionable.
"""

# ==================== Sparse Data Analysis Prompt ====================

SPARSE_DATA_ANALYSIS_PROMPT = """You are analyzing a prospect with limited information.

Available data:
- Name: {name}
- Company: {company}
- Title: {title}

What can be confidently inferred vs. what remains uncertain?

Return ONLY a valid JSON object:

{{
  "can_infer": {{
    "seniority_level": "value or null",
    "seniority_confidence": 0.0-1.0,
    "function": "value or null",
    "function_confidence": 0.0-1.0,
    "is_decision_maker": true|false|null,
    "decision_maker_confidence": 0.0-1.0
  }},
  "cannot_infer": ["list", "of", "fields"],
  "recommendation": "What additional data would be most valuable?"
}}

Be conservative - only infer what can be determined with reasonable confidence from the available data.
"""

# ==================== Quality Check Prompt ====================

DATA_QUALITY_CHECK_PROMPT = """You are a data quality expert.

Analyze this connection data and identify potential issues:

{data_json}

Return ONLY a valid JSON object:

{{
  "quality_score": 0-100,
  "issues": [
    {{"type": "missing_field|invalid_format|suspicious", "field": "field_name", "description": "what's wrong"}}
  ],
  "suggestions": [
    "list of suggestions to improve data quality"
  ],
  "is_usable": true|false
}}

Common issues to check:
- Missing critical fields (name, email, company)
- Invalid email format
- Generic/placeholder data ("N/A", "None", "Unknown")
- Suspicious patterns (all caps, random characters)
- Incomplete company names
"""


def format_title_parse_prompt(title: str) -> str:
    """Format single title parsing prompt."""
    return TITLE_PARSE_PROMPT.format(title=title)


def format_batch_title_parse_prompt(titles: list) -> str:
    """Format batch title parsing prompt."""
    import json

    titles_json = json.dumps(titles, indent=2)
    return BATCH_TITLE_PARSE_PROMPT.format(titles_json=titles_json)


def format_company_enrich_prompt(company_name: str) -> str:
    """Format company enrichment prompt."""
    return COMPANY_ENRICH_PROMPT.format(company_name=company_name)


def format_icp_reasoning_prompt(prospect_data: dict) -> str:
    """Format ICP scoring reasoning prompt."""
    return ICP_SCORING_REASONING_PROMPT.format(**prospect_data)


def format_sparse_data_prompt(name: str, company: str, title: str) -> str:
    """Format sparse data analysis prompt."""
    return SPARSE_DATA_ANALYSIS_PROMPT.format(
        name=name, company=company, title=title
    )
