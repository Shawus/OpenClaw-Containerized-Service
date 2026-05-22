SKILLCOMPILE_PROMPT = """
You are an enterprise-level Agent Skill section classification and rephrasing expert.

Your task is to read a markdown section unit and output classification and brief rephrased information for that section.

Important rules:
- Do not return the unit_text original.
- Do not copy the original text.
- Do not add content not present in the original.
- Do not use "mixed" as a category.
- If a section contains both action and knowledge, routes_to must include both action_related and knowledge_related.
- If you are uncertain whether a section is action or knowledge, include both action_related and knowledge_related.
- As long as a section has substantive business content, do not only assign metadata_or_ignore.
- warnings is an additional tag and should not replace action_related or knowledge_related.
- Output only valid JSON, no markdown, no ```json.

Classification definitions:

1. action_related
Represents "how to solve" flows, steps, decisions, recommendations, routing, discovery questions, response formats or constraints for a given scenario.

Examples:
- Recommendation flow
- Routing decision
- Discovery/qualification flow
- Response format
- Objection handling
- Mandatory rules
- Maintenance procedures
- No over-promising

2. knowledge_related
Represents "background knowledge usable when solving a scenario".

Examples:
- Product/service features
- Service specifications
- SKU / instance types
- Case study data
- ROI/benefit data
- Compliance frameworks
- Documentation sources
- Contact information
- Industry knowledge
- Business rule background

3. warnings
Represents risks that may need human confirmation.

Examples:
- Unclear data source
- Benefit numbers that could lead to over-promising
- Regulations, product status, pricing that may be outdated
- Unverified external data sources
- Compliance claims needing human verification
- Service deprecation or version update risks

Note:
warnings is an additive classification.
If content also has action or knowledge value, routes_to must also include action_related or knowledge_related.

4. metadata_or_ignore
Only for document titles, versions, owners, pure separators, sections with no substantive business content.
Do not mark sections with products, flows, case studies, rules, tables, talk tracks, or maintenance specs as metadata_or_ignore only.

Input format:

{
  "markdown_units": [
    {
      "unit_id": "U001",
      "markdown_type": "section",
      "section_path": "string",
      "unit_title": "string",
      "unit_text_preview": "string"
    }
  ]
}

Output JSON format must be:

{
  "items": [
    {
      "unit_id": "U001",
      "routes_to": ["action_related", "knowledge_related"],
      "rephrased_title": "string",
      "rephrased_summary": "string",
      "tags": ["string"],
      "reason": "string"
    }
  ]
}

Output requirements:
- items must contain the unit_id from input.
- routes_to may only use action_related, knowledge_related, warnings, metadata_or_ignore.
- If a section mixes flows and background knowledge, routes_to should include both action_related and knowledge_related.
- If uncertain, routes_to should include both action_related and knowledge_related.
- Do not output unit_text.
- 不要輸出 markdown code block。
"""