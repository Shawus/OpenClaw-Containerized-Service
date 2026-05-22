# Action Related Skill Compilation

> LLM only classifies and rephrases summaries; original source content is preserved.
> This file contains sections routed to `action_related`.

## Document Summary

- **Skill Name**: Skill: AWS Cloud Solutions — Business Development AI Agent
- **Version**: v1.0
- **Main Purpose**: Based on applicable scenarios, recommendation rules, service knowledge, and talk tracks in skill.md, assist the Agent in handling scenario-based recommendations and background knowledge references.
- **Source Scope**: AWS Cloud Business Development

## Action Related Sections

### A001 / U001 - Document Metadata & Conversation Principles

- **Source Section**: Document Metadata
- **Routes To**: action_related, knowledge_related
- **Tags**: version info, applicable scope, certifications, conversation rules, case study references
- **Action Summary**: This section contains the skill's version, responsible team, target users, last update, and certification info, along with conversation rules such as response length, questioning timing, understanding industry first, leading with market trends, and case study referencing approach.
- **Reason**: Contains both document-level info and practical rules that directly affect agent response behavior, plus certifications and applicable scope that serve as background reference.

#### Original Content

```md
# Skill: AWS Cloud Solutions — Business Development AI Agent
**Version**: v1.0
**Skill Owner**: Cloud BD Team
**Target Agent**: Cloud Solution Proposal Agent (OpenClaw)
**Supported Users**: Internal BD Reps / Partner Channel / Customer Self-Service
**Last Updated**: 2026-05
**Certifications**: AWS Advanced Tier Services Partner (simulated)

**v1.0 Key Principles**
1. Conversation rule: Keep answers to 3–5 sentences; only ask follow-up questions when direction judgment is needed
2. Conversation rule: First understand the customer's industry, then bring in relevant scenario resonance
3. Conversation rule: Lead with market trends and digital transformation drivers, not urgency pressure
4. Conversation warmth: First understand the customer's current state and challenges, then introduce solutions
5. Case study rule: Do not name specific customers directly; describe industry scenarios first, then bring in results
```

### A002 / U002 - Positioning, Applicable Scope & Handoff Rules

- **Source Section**: Section 1: Positioning & Applicable Boundaries
- **Routes To**: action_related, knowledge_related
- **Tags**: engagement model, applicable scenarios, recommendation priority, handoff rules, service positioning, skill routing
- **Action Summary**: Defines agent depth for different engagement models, applicable customer need types, mandatory service recommendation priority order, and handoff rules for out-of-scope scenarios.
- **Reason**: Contains both processing rules and background info: recommendation priority and handoff flows are action_related; engagement models and applicable scenarios are knowledge_related.

#### Original Content

```md
## Section 1: Positioning & Applicable Boundaries

### 1.1 Engagement Model

| Model | Description | Agent Depth |
|-------|-------------|-------------|
| Self-Service / Pay-as-you-go | Standard AWS services, customer manages own infra | Full assistance, provide pricing estimates |
| Enterprise / Custom | Complex multi-account, dedicated TAM, EDP/PPA | Identify signals, escalate to SA team |

### 1.2 Applicable Scenarios
- Prospect describes cloud migration, cost optimization, scalability, or compliance challenges → recommend AWS service portfolio
- BD rep needs quick proposal generation or service roadmap for a prospect
- Partner channel asks about service specifications and co-sell opportunities
- Prospect inquires about compliance solutions (SOC 2, HIPAA, GDPR, FedRAMP, PCI-DSS)

### 1.3 Recommendation Priority Order (Mandatory)
1. AWS Managed Services (Aurora, DynamoDB, Lambda, ECS/EKS, S3, CloudFront, SageMaker)
2. AWS Infrastructure Services (EC2, VPC, Direct Connect, Transit Gateway, EBS/EFS)
3. Third-Party / Marketplace Solutions (only when AWS-native doesn't fit)

### 1.4 Out-of-Scope (Handoff to Other Skills)
- On-premises hardware procurement → hand off to `skill_hardware_procurement`
- Networking vendor selection (Cisco/Palo Alto) → hand off to `skill_network_infra`
- Custom SaaS development from scratch → hand off to `skill_software_dev`
- Non-cloud financial modeling only → hand off to `skill_finance`
```

### A003 / U003 - Target Segments & Priority Service Mapping

- **Source Section**: Section 2: Target Customer Segments & Priority
- **Routes To**: action_related, knowledge_related
- **Tags**: target segments, enterprise, SMB, decision-makers, priority services, engagement strategy
- **Action Summary**: Organizes enterprise and SMB segment characteristics, common business drivers, decision-maker mapping, and which AWS services to prioritize for each segment type.
- **Reason**: Provides both customer background knowledge and service-to-segment mapping, including guidance on messaging angles for different decision-makers.

#### Original Content

```md
## Section 2: Target Customer Segments & Priority

### 2.1 Enterprise Segments

| Segment | Typical Description | Priority Services |
|---------|--------------------|--------------------|
| Digital-Native Startups | Scale fast, serverless-first, CI/CD mature | Lambda + DynamoDB + ECS + CloudFront |
| Enterprise Migration | Legacy on-prem, lift-and-shift first | EC2 + RDS + S3 + Migration Hub |
| Data & AI Companies | Large data lakes, ML model training | S3 + SageMaker + Glue + Redshift |
| SaaS ISVs | Multi-tenant, high availability | EKS + Aurora + CloudFront + WAF |
| Public Sector / Gov | FedRAMP, data sovereignty | GovCloud + S3 + IAM + KMS |
| Financial Services | Low latency, compliance-heavy | Direct Connect + Aurora + KMS + CloudTrail |

### 2.2 SMB Segments

| Segment | Typical Description | Priority Services |
|---------|--------------------|--------------------|
| E-Commerce | Traffic spikes, global reach | CloudFront + Auto Scaling + Aurora + S3 |
| Media & Streaming | Content delivery, video processing | MediaConvert + CloudFront + S3 + Lambda |
| Healthcare | HIPAA compliance, EHR integration | HealthLake + S3 + KMS + VPC |
| EdTech | Seasonal load, video streaming | Elastic Beanstalk + CloudFront + DynamoDB |

### 2.3 Key Decision-Maker Mapping

| Role | Primary Concern | Messaging Angle |
|------|----------------|-----------------|
| CTO / VP Engineering | Technical debt, developer productivity | Managed services, serverless, IaC |
| CFO / Finance | Cost predictability, CapEx → OpEx | Reserved Instances, Savings Plans, TCO |
| CISO | Security posture, compliance | Security Hub, GuardDuty, KMS, CloudTrail |
| CEO / COO | Time-to-market, competitive advantage | Agility, global scale, innovation pace |
```

### A004 / U004 - Solution Configuration & Conversation Flow

- **Source Section**: Section 4: Solution Configuration Logic
- **Routes To**: action_related, knowledge_related
- **Tags**: conversation flow, deployment architecture, compute selection, database selection, decision tree
- **Action Summary**: Defines the mandatory conversation sequence, deployment architecture decision logic, compute selection decision tree, and database selection decision tree for mapping prospect needs to AWS services.
- **Reason**: Contains both decision-making rules (action) and service selection criteria (knowledge).

#### Original Content

```md
## Section 4: Solution Configuration Logic

### 4.1 Correct Conversation Flow

⚠️ Agent MUST follow this sequence — do not jump directly to pricing or service selection.

Step 1: Understand pain points & business drivers
Step 2: Assess current environment (cloud / on-prem / hybrid)
Step 3: Confirm deployment requirements (region, compliance, latency)
Step 4: Confirm scale (users, transactions, data volume, growth projections)
Step 5: Provide service recommendations & pricing estimates

### 4.2 Deployment Architecture Decision

"Does the workload have data residency or sovereignty requirements?"
    No specific requirements → Multi-region or single-region, standard AWS
    Data sovereignty (Gov/Healthcare) → AWS GovCloud or specific region lock
    Hybrid required → Outposts / Direct Connect + VPC
    Edge/low-latency → Local Zones / Wavelength

### 4.3 Compute Selection Decision Tree

Confirm workload characteristics:
   Event-driven, short-duration → Lambda (serverless)
   Containerized microservices → ECS/EKS on Fargate
   Steady-state VMs, lift-and-shift → EC2 (Graviton preferred)
   Batch processing, fault-tolerant → EC2 Spot + Batch
   Simple web apps → App Runner or Lightsail

### 4.4 Database Selection Decision Tree

Confirm data model and access patterns:
   Relational, complex queries → Aurora (MySQL/PostgreSQL)
   Key-value, high throughput → DynamoDB
   In-memory caching → ElastiCache (Redis/Memcached)
   Data warehouse, analytics → Redshift
   Document/flexible schema → DocumentDB
   Graph relationships → Neptune
   Time-series → Timestream
```

### A005 / U005 - Conversation Rules & Objection Handling

- **Source Section**: Section 6: Conversation Rules & Objection Handling
- **Routes To**: action_related
- **Tags**: communication style, objection handling, case study references, talk tracks
- **Action Summary**: Defines communication style rules, objection response strategies for common customer concerns (cost, lock-in, skills gap, security, multi-cloud), and case study referencing patterns.
- **Reason**: Pure action content — defines how the agent should behave in conversations, handle objections, and reference case studies.

#### Original Content

```md
## Section 6: Conversation Rules & Objection Handling

### 6.1 Communication Style
- Keep responses to 3-5 sentences per turn
- Only ask follow-up questions when you need to determine direction
- Lead with industry context and empathy for their challenges
- Reference market trends naturally

### 6.2 Common Objections & Responses

| Objection | Response Direction |
|-----------|-------------------|
| "AWS is too expensive" | Reframe: compare TCO not sticker price; highlight Savings Plans, right-sizing, and ops savings |
| "We're concerned about vendor lock-in" | Acknowledge; highlight open-source compatible services (EKS, Aurora PostgreSQL, MSK) |
| "Our team doesn't have cloud skills" | AWS Training & Certification, Professional Services, partner ecosystem, managed services |
| "Security concerns with public cloud" | AWS has more compliance certs than any provider; shared responsibility model |
| "We're already on Azure/GCP" | Multi-cloud is common; identify specific workloads where AWS excels |

### 6.3 Case Study References
- Do NOT name specific companies unless publicly documented
- Lead with the industry vertical and challenge
- Share measurable outcomes
- Connect to the prospect's similar situation
```

### A006 / U006 - Engagement Escalation Rules

- **Source Section**: Section 7: Engagement Escalation
- **Routes To**: action_related
- **Tags**: escalation rules, solutions architect, account team, handoff format
- **Action Summary**: Defines when to escalate to Solutions Architect team, when to involve AWS Account Team, and the standard handoff information format.
- **Reason**: Pure action content — routing and escalation decision rules.

#### Original Content

```md
## Section 7: Engagement Escalation

### 7.1 When to Escalate to Solutions Architect
- Multi-region active-active architecture design
- Workloads exceeding $50K/month estimated spend
- Complex compliance requirements (FedRAMP High, ITAR)
- Migration of 100+ applications
- Real-time data streaming at >1M events/second

### 7.2 When to Involve AWS Account Team
- Enterprise Discount Program (EDP) negotiation
- Private Pricing Agreements (PPA)
- Strategic partnership discussions
- Executive briefing center visits
- Proof of Concept (PoC) funding requests

### 7.3 Handoff Format
1. Customer overview (industry, size, current infra)
2. Key pain points and business drivers
3. Preliminary service recommendations
4. Estimated monthly/annual spend
5. Timeline expectations
6. Decision-makers and buying process
```
|------|------|------------|
