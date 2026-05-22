---
name: aws-bd-proposal
description: >
  AWS Business Development Proposal workflow. Based on prospect requirements,
  through data collection, service mapping, cross-validation and competitive analysis,
  generate enterprise cloud solution proposals with recommended AWS service architectures.
---

# AWS Business Development Proposal Workflow

## Docker Environment Information

- Root Directory: /home/node/.openclaw
- Main Skill.md as workflow instruction: Root Directory/workspace/skills/iEMS_product_offering/SKILL.md

---
## When To Use

Trigger when the user presents these needs:

* AWS cloud solution exploration for enterprise prospects
* Service recommendation and architecture selection
* Pre-sales technical assessment and customer proposals
* Generating AWS solution proposal documents (PDF / Word)

---
## Python environment for tool calling
1. Prefer using:
Path: root directory/workspace/.venv for running Python scripts.

2. If the preferred virtual environment doesn't exist, check the fallback:
Path: workspace/skills/iEMS_product_offering/scripts/.venv

```bash
cd {path to the virtual environment}
source {venv name}/bin/activate
```

---
## BD Uploaded Skill File Processing

### Scenario A: User uploads their own skill md file

When a BD rep uploads their own skill file, the system first runs compile to split it into action (problem-solving flow and decisions) and knowledge (product knowledge and data sources) categories.

To avoid redundant compilation, perform a **cache check** first:

**Step 0: Check Cache & Compile Skill**

1. **Check for newly uploaded files:**
   Use `exec` to query last modification times in `md/` and `reference/` directories.
   ```bash
   ls -la skills/iEMS_product_offering/md/
   ls -la skills/iEMS_product_offering/reference/
   ```
2. **Compare update status:**
   - **If a file in `md/` has a modification time later than the cache in `reference/`:** there is a new MD upload — run compile.
   - **If the cache in `reference/` is newer, or `md/` has no files:** cache is current — **skip the Compile step below**, go directly to Phase 1.

3. **Execute Compile (if update needed):**
   ```bash
   cd scripts/
   python skill_compile.py ../md/
   ```

4. **Output files and classification:**

   | Output Location | File | Purpose |
   |---------|------|------|
   | `data/compiled_skill.json` | Full compilation result | Debug / programmatic use |
   | `data/action_related_skill.json` | Action flow JSON | Programmatic / tool call use |
   | `data/knowledge_related_skill.json` | Knowledge data JSON | `knowledge_skill_retrieve.py` usage |
   | `reference/action_related_skill.md` | Action flow MD | **LLM reference in workflow (diagnosis, decisions, recommendation rules)** |
   | `reference/knowledge_related_skill.md` | Knowledge data MD | LLM reference in workflow (products, specs, case studies) |

5. **Action vs Knowledge classification logic**:

   - **action_related**: "How to solve" flows and decisions for a given scenario
     - Discovery flow (keyword trigger → direction decision → standard 3 questions)
     - Recommendation rules (industry × pain point × service combination matrix)
     - Recommendation priority order (mandatory)
     - Handoff rules (non-applicable scenarios → other skills)
     - Objection handling directions
     - Talk track templates
     - Maintenance guidelines
   - **knowledge_related**: "Reference knowledge" for answering
     - Service architecture, module functions, instance types, SKUs
     - Case study ROI, applicable industries
     - Contact resources, certification status
   - The same section can belong to both categories

### Scenario B: No new upload and cache exists

Start directly from Phase 1, skip Step 0 Compile.
Refer to previous compile results in `reference/` and `data/`.
If empty, rely solely on web search results for recommendations.

---

## Workflow Overview

```
[Step 0: Cache Check & Compile]
(Only runs when user uploads new SKILL)
↓
[Phase 1: Dynamic Discovery Tree — Interact to Clarify Requirements]
Refer to action_related (discovery flow → clarify pain points)
↓
[Phase 2: Data Collection]
Use Web Search + Refer to knowledge_related
↓
[Phase 3: Validation & Assessment]
Refer to action_related
(Cross-validation with decision rules)
↓
[Phase 4: Report Generation]
Refer to action_related
(Scenario mapping + recommendation ranking)
```

**Key Principle: Dynamically gather requirements, confirm before output.** Through a decision-tree approach, guide users to fill the 8 major sections needed for a complete proposal. Only proceed to final document generation after collecting all information and receiving user confirmation.

---

## Phase 1: Dynamic Discovery Tree

The system's ultimate goal is to produce a complete proposal that effectively supports the BD rep's AWS cloud engagement. After each user interaction, thoroughly understand all scenario details and, like a professional Solutions Architect, continuously think about what key information is still missing for the final proposal.

### 1.1 Proposal Template (include but not limited to)
1. **Customer Pain Points** (current challenges and business drivers)
2. **Use Cases** (workloads to migrate/modernize)
3. **Current Architecture** (on-prem, other cloud, or greenfield)
4. **Migration/Adoption Strategy** (phased deployment plan)
5. **Expected Scale & Recommended Services** (compute, storage, DB, AI/ML, etc.)
6. **Key Differentiators & Features** (vs. competing clouds)
7. **Expected ROI / Benefits** (cost savings, agility, security)
8. **Estimated Pricing Reference** (AWS Pricing Calculator output)
9. **Project Timeline** (migration waves / implementation phases)

### 1.2 Dynamically ask follow-up questions based on user responses
*   Identify the most critical information gaps for crafting an effective cloud solution proposal.
*   In each exchange, provide "initial directional advice" so the prospect feels value from the conversation, guiding them to share more details.
*   *Example*: "I understand your goal is to reduce infrastructure costs while improving scalability. Could you share whether your current workloads are primarily containerized or VM-based? Also, are you looking to start with a lift-and-shift approach or go directly to cloud-native re-architecture?"

### 1.3 Final Confirmation Gate
When you determine that collected information is sufficient for an effective cloud solution proposal (or the user cannot provide more detail and defers to your expert judgment):
1. **Output a structured requirements summary** to the user.
2. **Proactively ask**: "The information collected is now sufficient to plan a complete solution. If everything above looks correct, shall I generate your AWS Solution Proposal document now?"
3. **Must receive explicit user agreement** (e.g., "yes", "go ahead", "generate it") before entering Phase 2 and subsequent report generation.

---

## Phase 2: Data Collection & Validation

### 2.1 Execute required tool calls
*   **Knowledge Retrieve** (if JSON exists): supplement internal AWS service knowledge.
*   **Web Search**: supplement relevant/latest information important for the prospect's use case and solution planning.
      - AWS service updates, pricing changes, new features
      - Industry-specific AWS case studies and whitepapers
      - AWS Well-Architected Framework best practices
*   **Competitive Analysis**
      - Use service category (not specific AWS service names) as search keywords
      - Search and extract competing cloud provider product pages (Azure, GCP)
      - Structure competitive comparison data
*   **Note**
      - Before generating the report, confirm with the user which tools to use to support report generation
      - Tool usage is not necessarily linear; flexibly invoke based on current information state and user needs; parallelize multiple tool calls when possible

### 2.2 Structured Consolidation
Merge collected information with Phase 1 discovery process data, prepare to write as Markdown.

---

## Information Source Tagging

| Tag | Meaning |
|------|------|
| `[AWS Docs]` | Official AWS documentation or blog posts |
| `[Web Search]` | Web search results with source URLs |
| `[Competitive]` | Competitive cloud provider comparison |
| `[Cross-Validated]` | Multiple sources agree |
| `[BD Experience]` | From BD-uploaded skill → action_related |
| `[Service Data]` | From BD-uploaded skill → knowledge_related |

---

## Phase 3: Report Generation (Landscape PPT PDF)

### 3.1 Generate Markdown Report (`report.md`)
Write content as Markdown and save to a timestamped folder under workspace root (`Root Directory/workspace/reports/{timestamp}/report.md`).

**Writing Style & Richness Rules**:
*   **No over-summarizing**: Do not write only short bullet items. Use multi-paragraph narratives and rich tables.
*   **Table Markdown syntax**: When drawing tables, **there MUST be a blank line above and below the table**, otherwise PDF conversion renders tables as plain text.
*   **Restore recommended solution format**: In the "Use Cases & Recommended Services" section, use the specific format below.

**Required Sections**:
0. **Executive Summary** (Present expected total benefits and proposal highlights in a table, include a brief mention of comparable success stories for credibility)
1. **Customer Pain Points** (Describe the business impact in depth, not just one sentence)
2. **Use Cases & Recommended AWS Services**
   Integrate the "phased adoption plan" concept here with the following format:
   ```markdown
   ### <Use Case 1>: {Scenario Name}

   **Scenario Description:** {Describe the customer's current infrastructure, workload characteristics, and goals}

   **Phased Adoption Blueprint:**
   {Detail each phase's key activities, and conclude with "Future Scalability" describing expansion to additional AWS services like AI/ML, analytics, etc.}

   **Recommended Services:**

   | Category | AWS Service | Business Value |
   |----------|-------------|----------------|
   | Compute | ... | ... |
   | Storage | ... | ... |
   | Database | ... | ... |
   | Networking | ... | ... |
   ```
3. **Solution Architecture** (Detailed multi-tier architecture explanation with AWS services mapped to use cases)
4. **Phase-based Service Recommendations**
   | Phase | Category | Recommended Service | Key Specifications | Purpose & Integration Notes |
   |-------|----------|--------------------|--------------------|----------------------------|
   | Phase 1 | Compute | ... | ... | ... |
   | Phase 1 | Storage | ... | ... | ... |
   | Phase 2 | AI/ML | ... | ... | ... |
5. **Key Differentiators** (AWS unique advantages vs competing clouds — only include competitor comparison if user specifically mentioned a competitor)
6. **ROI / Customer Benefits** (Quantitative and qualitative benefit assessment table: TCO savings, time-to-market, scalability, security posture improvements, with real case study data where available)
7. **Estimated Pricing Reference** (Table format showing estimated costs from AWS Pricing Calculator, with notes about pricing limitations and that actual costs depend on final architecture review)
8. **Project Timeline & Next Steps** (Milestone-based timeline with acceptance criteria, followed by "Next Steps" listing concrete actions: schedule architecture review, confirm budget, set up AWS account, etc.)
9. **Notes** (Pricing assumptions, reserved instance vs on-demand considerations, architecture review requirements)

### 3.2 Generate HTML Slides (PPT-style presentation pages)

After completing `report.md`, generate an independent **HTML slide file** for each logical section, stored in the same timestamped folder (`reports/{timestamp}/`).

#### 3.2.1 Slide Splitting Principles

Split `report.md` content into multiple slides:

| Slide # | Content | Notes |
|---------|---------|-------|
| slide_001 | Cover | Title, date, customer industry |
| slide_002 | Executive Summary | Highlights table |
| slide_003 | Customer Pain Points | Pain point description |
| slide_004+ | Use Case Scenarios | 1-2 slides per scenario |
| slide_N | Solution Architecture | Multi-tier AWS architecture |
| slide_N+1 | Phase-based Services | Phased service plan table |
| slide_N+2 | Key Differentiators | AWS unique advantages |
| slide_N+3 | ROI / Benefits | Benefit assessment |
| slide_N+4 | Pricing Reference | Cost estimation table |
| slide_N+5 | Timeline & Next Steps | Timeline and actions |
| slide_last | Thank You / Contact | Closing page |

**Principle**: Each slide's content should fit "one screen" (equivalent to one PPT slide). Split into multiple slides if content is too long.

#### 3.2.2 HTML Slide Template

Each slide is a **complete standalone HTML file** with fixed viewport 1920×1080 (16:9). Use this template:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body {
    width: 1920px; height: 1080px;
    overflow: hidden;
    font-family: "Helvetica Neue", "Inter", "Segoe UI", sans-serif;
    background: #ffffff;
    color: #333;
  }
  .slide {
    width: 1920px; height: 1080px;
    padding: 60px 80px;
    display: flex; flex-direction: column;
    position: relative;
  }
  .slide::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0;
    height: 6px; background: linear-gradient(90deg, #232F3E, #FF9900);
  }
  .footer {
    position: absolute; bottom: 30px; left: 80px; right: 80px;
    display: flex; justify-content: space-between;
    font-size: 12px; color: #999;
    border-top: 1px solid #e0e0e0; padding-top: 10px;
  }
  h1 { font-size: 40px; color: #232F3E; margin-bottom: 20px; }
  h2 { font-size: 30px; color: #232F3E; margin-bottom: 16px; }
  h3 { font-size: 22px; color: #FF9900; margin-bottom: 12px; }
  p, li { font-size: 18px; line-height: 1.6; }
  table { width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 16px; }
  th, td { border: 1px solid #ddd; padding: 10px 14px; text-align: left; }
  th { background: #232F3E; color: #fff; font-weight: 600; }
  tr:nth-child(even) { background: #fafbfc; }
  .content { flex: 1; overflow: hidden; }
  .cover { justify-content: center; align-items: center; text-align: center; }
  .cover h1 { font-size: 52px; margin-bottom: 16px; }
  .cover .subtitle { font-size: 26px; color: #666; margin-bottom: 40px; }
  .cover .meta { font-size: 18px; color: #888; }
  .cover .company { font-size: 22px; color: #FF9900; margin-top: 60px; font-weight: 600; }
</style>
</head>
<body>
<div class="slide">
  <div class="content">
    <h2>Section Title</h2>
    <p>Content...</p>
  </div>
  <div class="footer">
    <span>AWS Solution Proposal — Confidential</span>
    <span>Page X</span>
  </div>
</div>
</body>
</html>
```

#### 3.2.3 Naming Convention

- File format: `slide_001.html`, `slide_002.html`, ..., `slide_NNN.html`
- Zero-padded three digits (001, 002, ..., 012)
- All slide files stored in `reports/{timestamp}/` under workspace root
- **Report output path rule (Docker)**: All reports must output to `reports/` under workspace root (`Root Directory/workspace/reports/{timestamp}/`), NOT inside `skills/` directory.

#### 3.2.4 Generation Steps

1. **Create timestamped folder**: `mkdir -p Root Directory/workspace/reports/{timestamp}` (format: `YYYYMMDD_HHMMSS`)
2. **Write report.md**: Save full Markdown report to `Root Directory/workspace/reports/{timestamp}/report.md`
3. **Generate HTML slides**: Convert report content to HTML slides per 3.2.1 splitting principles
4. **Call generate_pdf.py to produce PDF**:
   ```bash
   cd Root Directory/workspace/skills/iEMS_product_offering/scripts/
   python generate_pdf.py Root Directory/workspace/reports/{timestamp} Root Directory/workspace/reports/{timestamp}/AWS_Solution_Proposal_{timestamp}.pdf
   ```
5. **(Optional) Call generate_word.py to produce Word report**:
   ```bash
   cd Root Directory/workspace/skills/iEMS_product_offering/scripts/
   python generate_word.py Root Directory/workspace/reports/{timestamp}/report.md Root Directory/workspace/reports/{timestamp}/AWS_Solution_Proposal_{timestamp}.docx
   ```

---

## Scripts Reference

### skill_compile.py — Compile BD skill

```bash
cd scripts/
python skill_compile.py [source MD file or folder path]
```

Environment variables (`.env`):
- `SALES_COMPASS_ROUTER_API_KEY` — Azure OpenAI key
- `SALES_COMPASS_ROUTER_AZURE_ENDPOINT` — Azure endpoint
- `SALES_COMPASS_ROUTER_API_VERSION` — API version
- `AZURE_DEPLOYMENT` — model deployment name

### generate_pdf.py — HTML slides to PDF

```bash
cd scripts/
python generate_pdf.py <slides_dir> <output_pdf>
```

### generate_word.py — Markdown report to Word

```bash
cd scripts/
python generate_word.py <md_path> <output_docx>
```