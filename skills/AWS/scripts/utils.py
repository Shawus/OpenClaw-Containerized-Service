import json
import re
from typing import Any, Dict, List, Iterable


def read_md_file(file_path: str) -> str:
    print(f"[read] loading file: {file_path}", flush=True)
    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()
    print(f"[read] loaded chars={len(content)}", flush=True)
    return content


def safe_json_loads(text: str) -> Dict[str, Any]:
    text = text.strip()

    # Remove markdown fences if model accidentally adds them.
    text = re.sub(r"^```json\s*", "", text)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end <= start:
        with open("debug_raw_response.txt", "w", encoding="utf-8") as f:
            f.write(text)
        raise ValueError("No valid JSON object found. Raw text saved to debug_raw_response.txt")

    json_text = text[start:end + 1]

    try:
        return json.loads(json_text)
    except json.JSONDecodeError as e:
        with open("debug_raw_response.txt", "w", encoding="utf-8") as f:
            f.write(text)

        with open("debug_json_text.txt", "w", encoding="utf-8") as f:
            f.write(json_text)

        left = max(0, e.pos - 500)
        right = min(len(json_text), e.pos + 500)

        print("[error] JSON parse failed.", flush=True)
        print("[error] Raw response saved to debug_raw_response.txt", flush=True)
        print("[error] Extracted JSON saved to debug_json_text.txt", flush=True)
        print("[json error]", e, flush=True)
        print("========== JSON ERROR CONTEXT START ==========", flush=True)
        print(json_text[left:right], flush=True)
        print("========== JSON ERROR CONTEXT END ==========", flush=True)

        raise


def markdown_to_h2_section_units(md: str) -> List[Dict[str, Any]]:
    """
    Split skill.md by ## sections.

    Why:
    - Keep original text complete.
    - Do not split tables into rows.
    - Do not split bullets.
    - Do not split code blocks.
    - Reduce LLM calls and avoid losing context.
    """

    lines = md.splitlines()
    units: List[Dict[str, Any]] = []

    unit_no = 1
    current_title = "Document Metadata"
    current_lines: List[str] = []

    def add_unit(title: str, section_lines: List[str]) -> None:
        nonlocal unit_no

        text = "\n".join(section_lines).strip()
        if not text:
            return

        units.append({
            "unit_id": f"U{unit_no:03d}",
            "markdown_type": "section",
            "section_path": title,
            "unit_title": title,
            "unit_text": text,
        })

        unit_no += 1

    for line in lines:
        h2_match = re.match(r"^##\s+(.*)$", line)

        if h2_match:
            add_unit(current_title, current_lines)

            current_title = h2_match.group(1).strip()
            current_lines = [line]
        else:
            current_lines.append(line)

    add_unit(current_title, current_lines)

    return units


def batch_units(units: List[Dict[str, Any]], batch_size: int = 1) -> Iterable[List[Dict[str, Any]]]:
    for i in range(0, len(units), batch_size):
        yield units[i:i + batch_size]


def infer_document_summary(units: List[Dict[str, Any]]) -> Dict[str, str]:
    summary = {
        "skill_name": "",
        "version": "",
        "main_purpose": "",
        "source_scope": "",
    }

    for unit in units:
        text = unit.get("unit_text", "")

        title_match = re.search(r"^#\s+(.+)$", text, flags=re.MULTILINE)
        if title_match and not summary["skill_name"]:
            summary["skill_name"] = title_match.group(1).strip()

        version_match = re.search(r"\*\*版本\*\*:\s*(.+)", text)
        if not version_match:
            version_match = re.search(r"\*\*Version\*\*:\s*(.+)", text)
        if version_match and not summary["version"]:
            summary["version"] = version_match.group(1).strip()

        source_match = re.search(r"\*\*產品來源\*\*:\s*(.+)", text)
        if not source_match:
            source_match = re.search(r"\*\*Source Scope\*\*:\s*(.+)", text)
        if source_match and not summary["source_scope"]:
            summary["source_scope"] = source_match.group(1).strip()

        if ("適用場景" in text or "Applicable Scenarios" in text) and not summary["main_purpose"]:
            summary["main_purpose"] = (
                "Based on applicable scenarios, recommendation rules, service knowledge, and talk tracks "
                "in skill.md, assist the Agent in handling scenario-based recommendations and background knowledge references."
            )

    return summary


VALID_ROUTES = {
    "action_related",
    "knowledge_related",
    "warnings",
    "metadata_or_ignore",
}


def normalize_routes(routes: Any, unit_title: str = "") -> List[str]:
    if not isinstance(routes, list):
        routes = []

    normalized = []
    for route in routes:
        if route in VALID_ROUTES and route not in normalized:
            normalized.append(route)

    if not normalized:
        # User preference: uncertain should go to both.
        if unit_title == "Document Metadata":
            return ["metadata_or_ignore"]
        return ["action_related", "knowledge_related"]

    # If warning appears alone for business content, keep warning but also preserve content in both.
    if normalized == ["warnings"]:
        normalized = ["action_related", "knowledge_related", "warnings"]

    return normalized


def get_safe_code_fence(text: str) -> str:
    """
    Return a markdown code fence longer than any backtick run in text.
    This prevents original markdown code blocks from closing the outer fence.
    """
    matches = re.findall(r"`+", text or "")
    max_len = max((len(match) for match in matches), default=2)
    return "`" * max(3, max_len + 1)


def append_original_content_block(lines: List[str], original_text: str) -> None:
    """
    Append original markdown safely.

    Important:
    The original skill.md may contain ``` code blocks.
    If we wrap it with a fixed ```md fence, the inner ``` closes it early.
    Therefore we dynamically choose a longer fence, usually ````md.
    """

    fence = get_safe_code_fence(original_text)

    lines.append("#### Original Content")
    lines.append("")
    lines.append(f"{fence}md")
    lines.append(original_text or "")
    lines.append(fence)
    lines.append("")


def render_rephrased_md_by_source_order(compiled_skill: Dict[str, Any]) -> str:
    """
    Render by original ## section order.
    This avoids making the user think original content disappeared because action/knowledge grouping changed the order.
    """

    units = compiled_skill["markdown_units"]
    summary = compiled_skill.get("document_summary", {})

    lines: List[str] = []

    lines.append("# Rephrased Skill Compilation")
    lines.append("")
    lines.append("> LLM only classifies and rephrases summaries; original source content is preserved by the program.")
    lines.append("> This file outputs in original Markdown ## section order to avoid breaking context by action/knowledge grouping.")
    lines.append("")

    lines.append("## Document Summary")
    lines.append("")
    lines.append(f"- **Skill Name**: {summary.get('skill_name', '')}")
    lines.append(f"- **Version**: {summary.get('version', '')}")
    lines.append(f"- **Main Purpose**: {summary.get('main_purpose', '')}")
    lines.append(f"- **Source Scope**: {summary.get('source_scope', '')}")
    lines.append("")

    lines.append("## Rephrased Sections")
    lines.append("")

    for unit in units:
        original_text = unit.get("unit_text", "")

        lines.append(f"### {unit['unit_id']} — {unit.get('rephrased_title') or unit.get('unit_title')}")
        lines.append("")
        lines.append(f"- **Source Section**: {unit.get('section_path', '')}")
        lines.append(f"- **Markdown Type**: {unit.get('markdown_type', '')}")
        lines.append(f"- **Routes To**: {', '.join(unit.get('routes_to', []))}")
        lines.append(f"- **Tags**: {', '.join(unit.get('tags', []))}")
        lines.append(f"- **Rephrased Summary**: {unit.get('rephrased_summary', '')}")
        lines.append(f"- **Reason**: {unit.get('reason', '')}")
        lines.append("")

        append_original_content_block(lines, original_text)

    return "\n".join(lines)


RELATED_MD_CONFIG = {
    "action_related": {
        "title": "Action Related Skill Compilation",
        "section_title": "Action Related Sections",
        "id_key": "action_id",
        "text_key": "action_text",
        "text_label": "Action Summary",
    },
    "knowledge_related": {
        "title": "Knowledge Related Skill Compilation",
        "section_title": "Knowledge Related Sections",
        "id_key": "knowledge_id",
        "text_key": "knowledge_text",
        "text_label": "Knowledge Summary",
    },
}


RELATED_JSON_CONFIG = {
    "action_related": {
        "id_key": "action_id",
        "summary_key": "action_text",
    },
    "knowledge_related": {
        "id_key": "knowledge_id",
        "summary_key": "knowledge_text",
    },
}


def build_related_json_payload(compiled_skill: Dict[str, Any], related_key: str) -> Dict[str, Any]:
    config = RELATED_JSON_CONFIG.get(related_key)
    if not config:
        raise ValueError(f"Unsupported related output: {related_key}")

    summary = compiled_skill.get("document_summary", {})
    units_by_id = {
        unit.get("unit_id"): unit
        for unit in compiled_skill.get("markdown_units", [])
        if unit.get("unit_id")
    }

    chunks: List[Dict[str, Any]] = []

    for item in compiled_skill.get(related_key, []):
        source_unit_id = item.get("source_unit_id", "")
        unit = units_by_id.get(source_unit_id, {})
        chunk_id = item.get(config["id_key"], "")
        original_content = item.get("original_text", "")

        chunks.append({
            "chunk_id": chunk_id,
            "source_unit_id": source_unit_id,
            "section_path": item.get("section_path", ""),
            "title": (
                unit.get("rephrased_title")
                or unit.get("unit_title")
                or item.get("section_path", "")
            ),
            "summary": item.get(config["summary_key"], ""),
            "tags": item.get("tags", []),
            "routes_to": unit.get("routes_to", []),
            "reason": item.get("reason", ""),
            "original_content": original_content,
            "original_text": original_content,
            "metadata": {
                "markdown_type": unit.get("markdown_type", ""),
                "unit_title": unit.get("unit_title", ""),
            },
        })

    return {
        "schema_version": "1.0",
        "related_key": related_key,
        "document_summary": summary,
        "chunk_count": len(chunks),
        "chunks": chunks,
    }


def render_related_md(compiled_skill: Dict[str, Any], related_key: str) -> str:
    config = RELATED_MD_CONFIG.get(related_key)
    if not config:
        raise ValueError(f"Unsupported related output: {related_key}")

    summary = compiled_skill.get("document_summary", {})
    related_items = compiled_skill.get(related_key, [])
    units_by_id = {
        unit.get("unit_id"): unit
        for unit in compiled_skill.get("markdown_units", [])
        if unit.get("unit_id")
    }

    lines: List[str] = []

    lines.append(f"# {config['title']}")
    lines.append("")
    lines.append("> LLM only classifies and rephrases summaries; original source content is preserved.")
    lines.append(f"> This file contains sections routed to `{related_key}`.")
    lines.append("")

    lines.append("## Document Summary")
    lines.append("")
    lines.append(f"- **Skill Name**: {summary.get('skill_name', '')}")
    lines.append(f"- **Version**: {summary.get('version', '')}")
    lines.append(f"- **Main Purpose**: {summary.get('main_purpose', '')}")
    lines.append(f"- **Source Scope**: {summary.get('source_scope', '')}")
    lines.append("")

    lines.append(f"## {config['section_title']}")
    lines.append("")

    if not related_items:
        lines.append("_No sections routed to this output._")
        lines.append("")
        return "\n".join(lines)

    for item in related_items:
        source_unit_id = item.get("source_unit_id", "")
        unit = units_by_id.get(source_unit_id, {})
        title = (
            unit.get("rephrased_title")
            or unit.get("unit_title")
            or item.get("section_path")
            or source_unit_id
        )
        item_id = item.get(config["id_key"], "")
        original_text = item.get("original_text", "")

        lines.append(f"### {item_id} / {source_unit_id} - {title}")
        lines.append("")
        lines.append(f"- **Source Section**: {item.get('section_path', '')}")
        lines.append(f"- **Routes To**: {', '.join(unit.get('routes_to', []))}")
        lines.append(f"- **Tags**: {', '.join(item.get('tags', []))}")
        lines.append(f"- **{config['text_label']}**: {item.get(config['text_key'], '')}")
        lines.append(f"- **Reason**: {item.get('reason', '')}")
        lines.append("")

        append_original_content_block(lines, original_text)

    return "\n".join(lines)


def verify_original_coverage(compiled_units: List[Dict[str, Any]]) -> Dict[str, Any]:
    empty_units = []

    for unit in compiled_units:
        unit_id = unit.get("unit_id", "")
        unit_text = unit.get("unit_text", "")

        if not unit_text.strip():
            empty_units.append(unit_id)

    return {
        "total_units": len(compiled_units),
        "empty_original_text_units": empty_units,
        "has_empty_original_text": len(empty_units) > 0,
    }


def build_related_outputs(compiled_units: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    action_related: List[Dict[str, Any]] = []
    knowledge_related: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    action_no = 1
    knowledge_no = 1
    warning_no = 1

    for unit in compiled_units:
        routes = unit.get("routes_to", [])

        if "action_related" in routes:
            action_related.append({
                "action_id": f"A{action_no:03d}",
                "source_unit_id": unit["unit_id"],
                "section_path": unit["section_path"],
                "action_text": unit.get("rephrased_summary", ""),
                "original_text": unit["unit_text"],
                "tags": unit.get("tags", []),
                "reason": unit.get("reason", ""),
            })
            action_no += 1

        if "knowledge_related" in routes:
            knowledge_related.append({
                "knowledge_id": f"K{knowledge_no:03d}",
                "source_unit_id": unit["unit_id"],
                "section_path": unit["section_path"],
                "knowledge_text": unit.get("rephrased_summary", ""),
                "original_text": unit["unit_text"],
                "tags": unit.get("tags", []),
                "reason": unit.get("reason", ""),
            })
            knowledge_no += 1

        if "warnings" in routes:
            warnings.append({
                "warning_id": f"W{warning_no:03d}",
                "source_unit_id": unit["unit_id"],
                "section_path": unit["section_path"],
                "warning_text": unit.get("rephrased_summary", ""),
                "original_text": unit["unit_text"],
                "tags": unit.get("tags", []),
                "reason": unit.get("reason", ""),
                "severity": "medium",
            })
            warning_no += 1

    return {
        "action_related": action_related,
        "knowledge_related": knowledge_related,
        "warnings": warnings,
    }
