import os
import json
import time
from typing import Any, Dict, List

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, APITimeoutError, AzureOpenAI, RateLimitError

from prompts import SKILLCOMPILE_PROMPT
from utils import (
    read_md_file,
    safe_json_loads,
    markdown_to_h2_section_units,
    batch_units,
    infer_document_summary,
    normalize_routes,
    render_rephrased_md_by_source_order,
    build_related_json_payload,
    render_related_md,
    build_related_outputs,
    verify_original_coverage,
)

load_dotenv()


def build_llm_client() -> AzureOpenAI:
    return AzureOpenAI(
        api_version=os.getenv("SALES_COMPASS_ROUTER_API_VERSION"),
        api_key=os.getenv("SALES_COMPASS_ROUTER_API_KEY"),
        azure_endpoint=os.getenv("SALES_COMPASS_ROUTER_AZURE_ENDPOINT"),
        timeout=120,
        max_retries=1,
    )


def get_env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if not value:
        return default
    try:
        return int(value)
    except ValueError:
        print(f"[warn] invalid int env {name}={value!r}; using {default}", flush=True)
        return default


def get_env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if not value:
        return default
    try:
        return float(value)
    except ValueError:
        print(f"[warn] invalid float env {name}={value!r}; using {default}", flush=True)
        return default


def get_retry_after_seconds(error: Exception) -> float:
    response = getattr(error, "response", None)
    headers = getattr(response, "headers", None)
    if not headers:
        return 0.0

    retry_after_ms = headers.get("retry-after-ms")
    if retry_after_ms:
        try:
            return max(float(retry_after_ms) / 1000.0, 0.0)
        except ValueError:
            pass

    retry_after = headers.get("retry-after")
    if retry_after:
        try:
            return max(float(retry_after), 0.0)
        except ValueError:
            pass

    return 0.0


class SkillCompiler:
    def __init__(self, system_prompt: str = SKILLCOMPILE_PROMPT):
        self.llm_client = build_llm_client()
        self.system_prompt = system_prompt
        self.deployment = os.getenv("AZURE_DEPLOYMENT")
        self.llm_max_attempts = get_env_int("SKILL_COMPILE_LLM_MAX_ATTEMPTS", 8)
        self.llm_initial_backoff_seconds = get_env_float(
            "SKILL_COMPILE_LLM_INITIAL_BACKOFF_SECONDS",
            10.0,
        )
        self.llm_max_backoff_seconds = get_env_float(
            "SKILL_COMPILE_LLM_MAX_BACKOFF_SECONDS",
            120.0,
        )
        self.llm_section_pause_seconds = get_env_float(
            "SKILL_COMPILE_LLM_SECTION_PAUSE_SECONDS",
            2.0,
        )
        self.llm_request_timeout_seconds = get_env_float(
            "SKILL_COMPILE_LLM_TIMEOUT_SECONDS",
            90.0,
        )

        if not self.deployment:
            raise RuntimeError("Missing env var: AZURE_DEPLOYMENT")

    def create_chat_completion_with_retry(
        self,
        payload: Dict[str, Any],
        section_label: str,
    ) -> Any:
        retryable_errors = (
            APIConnectionError,
            APITimeoutError,
            RateLimitError,
        )

        for attempt in range(1, self.llm_max_attempts + 1):
            try:
                return self.llm_client.chat.completions.create(
                    model=self.deployment,
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
                    ],
                    temperature=0,
                    max_completion_tokens=1200,
                    timeout=self.llm_request_timeout_seconds,
                )
            except APIStatusError as e:
                is_retryable_status = e.status_code == 429 or e.status_code >= 500
                if not is_retryable_status or attempt >= self.llm_max_attempts:
                    raise

                wait_seconds = self.get_backoff_seconds(e, attempt)
                print(
                    f"[retry] {section_label} failed with status={e.status_code}; "
                    f"attempt={attempt}/{self.llm_max_attempts}, wait={wait_seconds:.1f}s",
                    flush=True,
                )
                time.sleep(wait_seconds)
            except retryable_errors as e:
                if attempt >= self.llm_max_attempts:
                    raise

                wait_seconds = self.get_backoff_seconds(e, attempt)
                print(
                    f"[retry] {section_label} failed with {type(e).__name__}; "
                    f"attempt={attempt}/{self.llm_max_attempts}, wait={wait_seconds:.1f}s",
                    flush=True,
                )
                time.sleep(wait_seconds)

        raise RuntimeError(f"LLM request failed after {self.llm_max_attempts} attempts: {section_label}")

    def get_backoff_seconds(self, error: Exception, attempt: int) -> float:
        exponential_backoff = min(
            self.llm_initial_backoff_seconds * (2 ** (attempt - 1)),
            self.llm_max_backoff_seconds,
        )
        retry_after = get_retry_after_seconds(error)
        return max(exponential_backoff, retry_after)

    def pause_before_next_section(self, batch_index: int, total_units: int) -> None:
        if self.llm_section_pause_seconds > 0 and batch_index < total_units:
            time.sleep(self.llm_section_pause_seconds)

    def classify_and_rephrase_units(self, units: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        all_items: List[Dict[str, Any]] = []

        # One ## section per LLM call.
        for batch_index, batch in enumerate(batch_units(units, batch_size=1), 1):
            unit = batch[0]
            section_label = f"section {batch_index}/{len(units)} {unit['unit_id']}"

            print(
                f"[llm] classify section {batch_index}/{len(units)} "
                f"{unit['unit_id']} - {unit['unit_title']} "
                f"chars={len(unit['unit_text'])}",
                flush=True,
            )

            payload = {
                "markdown_units": [
                    {
                        "unit_id": unit["unit_id"],
                        "markdown_type": unit["markdown_type"],
                        "section_path": unit["section_path"],
                        "unit_title": unit["unit_title"],
                        # LLM uses this to classify/rephrase.
                        # LLM must not return this text.
                        "unit_text_preview": unit["unit_text"][:8000],
                    }
                ]
            }

            t0 = time.time()

            response = self.create_chat_completion_with_retry(payload, section_label)

            elapsed = time.time() - t0
            finish_reason = response.choices[0].finish_reason

            print(
                f"[llm] section {batch_index}/{len(units)} done, "
                f"seconds={elapsed:.2f}, finish_reason={finish_reason}",
                flush=True,
            )

            content = response.choices[0].message.content or ""

            debug_path = f"debug_section_{batch_index:02d}_{unit['unit_id']}.txt"
            with open(debug_path, "w", encoding="utf-8") as f:
                f.write(content)

            try:
                parsed = safe_json_loads(content)
                items = parsed.get("items", [])
            except Exception as e:
                print(f"[warn] failed to parse LLM result for {unit['unit_id']}: {repr(e)}", flush=True)
                items = []

            if not items:
                # If uncertain or failed, put into both action and knowledge.
                fallback_routes = (
                    ["metadata_or_ignore"]
                    if unit["unit_title"] == "Document Metadata"
                    else ["action_related", "knowledge_related"]
                )

                all_items.append({
                    "unit_id": unit["unit_id"],
                    "routes_to": fallback_routes,
                    "rephrased_title": unit["unit_title"],
                    "rephrased_summary": (
                        "LLM did not return a parseable classification result; original text preserved."
                        if unit["unit_title"] != "Document Metadata"
                        else "Document title and version metadata."
                    ),
                    "tags": ["fallback"],
                    "reason": "No valid LLM item returned; fallback applied to preserve content.",
                })
                self.pause_before_next_section(batch_index, len(units))
                continue

            # Normally only one item because batch_size=1.
            for item in items:
                item["routes_to"] = normalize_routes(
                    item.get("routes_to", []),
                    unit_title=unit.get("unit_title", ""),
                )
                all_items.append(item)

            self.pause_before_next_section(batch_index, len(units))

        return all_items

    def compile_skill(self, skill_md: str) -> Dict[str, Any]:
        print("[compile] split markdown by ## sections", flush=True)

        units = markdown_to_h2_section_units(skill_md)
        print(f"[compile] section units={len(units)}", flush=True)

        llm_items = self.classify_and_rephrase_units(units)
        llm_map = {item.get("unit_id"): item for item in llm_items if item.get("unit_id")}

        compiled_units: List[Dict[str, Any]] = []

        for unit in units:
            item = llm_map.get(unit["unit_id"], {})

            routes_to = normalize_routes(
                item.get("routes_to", []),
                unit_title=unit.get("unit_title", ""),
            )

            compiled_units.append({
                **unit,
                "routes_to": routes_to,
                "rephrased_title": item.get("rephrased_title", unit["unit_title"]),
                "rephrased_summary": item.get(
                    "rephrased_summary",
                    "No LLM rephrased summary obtained; original text preserved."
                ),
                "tags": item.get("tags", []),
                "reason": item.get(
                    "reason",
                    "No LLM classification returned; fallback classification applied."
                ),
            })

        related = build_related_outputs(compiled_units)

        result: Dict[str, Any] = {
            "document_summary": infer_document_summary(units),
            "markdown_units": compiled_units,
            "action_related": related["action_related"],
            "knowledge_related": related["knowledge_related"],
            "warnings": related["warnings"],
            "coverage_check": {
                "total_markdown_units": len(compiled_units),
                "units_routed_to_action": [
                    x["source_unit_id"] for x in related["action_related"]
                ],
                "units_routed_to_knowledge": [
                    x["source_unit_id"] for x in related["knowledge_related"]
                ],
                "units_routed_to_warnings": [
                    x["source_unit_id"] for x in related["warnings"]
                ],
                "units_metadata_or_ignore": [
                    unit["unit_id"]
                    for unit in compiled_units
                    if "metadata_or_ignore" in unit.get("routes_to", [])
                ],
                "unrouted_units": [
                    unit["unit_id"]
                    for unit in compiled_units
                    if not unit.get("routes_to")
                ],
            },
            "original_coverage_check": verify_original_coverage(compiled_units),
        }

        result["rephrased_markdown"] = render_rephrased_md_by_source_order(result)

        return result


if __name__ == "__main__":
    import sys

    print("[main] start", flush=True)

    # --- Resolve paths relative to the skill root (one level above scripts/) ---
    script_dir = os.path.dirname(os.path.abspath(__file__))
    skill_root = os.path.dirname(script_dir)

    # Accept optional CLI arg for input md path; default to md/ folder
    if len(sys.argv) > 1:
        input_path = sys.argv[1]
    else:
        input_path = os.path.join(skill_root, "md", "skill_wise_energy_domain_v2.md")

    # Output directories
    data_dir = os.path.join(skill_root, "data")
    reference_dir = os.path.join(skill_root, "reference")
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(reference_dir, exist_ok=True)

    output_json_path = os.path.join(data_dir, "compiled_skill.json")
    output_action_json_path = os.path.join(data_dir, "action_related_skill.json")
    output_knowledge_json_path = os.path.join(data_dir, "knowledge_related_skill.json")
    output_action_md_path = os.path.join(reference_dir, "action_related_skill.md")
    output_knowledge_md_path = os.path.join(reference_dir, "knowledge_related_skill.md")

    compiler = SkillCompiler()
    skill_md_content = read_md_file(input_path)

    compiled_skill = compiler.compile_skill(skill_md_content)

    print("[main] compile done", flush=True)

    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(compiled_skill, f, indent=2, ensure_ascii=False)

    with open(output_action_json_path, "w", encoding="utf-8") as f:
        json.dump(
            build_related_json_payload(compiled_skill, "action_related"),
            f,
            indent=2,
            ensure_ascii=False,
        )

    with open(output_knowledge_json_path, "w", encoding="utf-8") as f:
        json.dump(
            build_related_json_payload(compiled_skill, "knowledge_related"),
            f,
            indent=2,
            ensure_ascii=False,
        )

    with open(output_action_md_path, "w", encoding="utf-8") as f:
        f.write(render_related_md(compiled_skill, "action_related"))

    with open(output_knowledge_md_path, "w", encoding="utf-8") as f:
        f.write(render_related_md(compiled_skill, "knowledge_related"))

    print(f"[main] output saved to {output_json_path}", flush=True)
    print(f"[main] output saved to {output_action_json_path}", flush=True)
    print(f"[main] output saved to {output_knowledge_json_path}", flush=True)
    print(f"[main] output saved to {output_action_md_path}", flush=True)
    print(f"[main] output saved to {output_knowledge_md_path}", flush=True)
    print("[main] original coverage:", compiled_skill["original_coverage_check"], flush=True)
