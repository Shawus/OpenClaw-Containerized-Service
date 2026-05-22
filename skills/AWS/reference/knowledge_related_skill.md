# Knowledge Related Skill Compilation

> LLM only classifies and rephrases summaries; original source content is preserved.
> This file contains sections routed to `knowledge_related`.

## Document Summary

- **Skill Name**: Skill: AWS Cloud Solutions — Business Development AI Agent
- **Version**: v1.0
- **Main Purpose**: Based on applicable scenarios, recommendation rules, service knowledge, and talk tracks in skill.md, assist the Agent in handling scenario-based recommendations and background knowledge references.
- **Source Scope**: AWS Cloud Business Development

## Knowledge Related Sections

### K001 / U001 - Document Metadata & Conversation Principles

- **Source Section**: Document Metadata
- **Routes To**: action_related, knowledge_related
- **Tags**: version info, applicable scope, certifications, conversation rules, case study references
- **Knowledge Summary**: Contains the skill version, responsible team, target users, last update, and certification info. Also includes conversation rules affecting response style.
- **Reason**: Contains document-level info and certifications that serve as background reference, plus conversation rules.

#### Original Content

```md
# Skill: AWS Cloud Solutions — Business Development AI Agent
**Version**: v1.0
**Skill Owner**: Cloud BD Team
**Target Agent**: Cloud Solution Proposal Agent (OpenClaw)
**Supported Users**: Internal BD Reps / Partner Channel / Customer Self-Service
**Last Updated**: 2026-05
**Certifications**: AWS Advanced Tier Services Partner (simulated)
```

### K002 / U002 - Service Positioning & Applicable Scope

- **Source Section**: Section 1: Positioning & Applicable Boundaries
- **Routes To**: action_related, knowledge_related
- **Tags**: engagement model, applicable scenarios, recommendation priority, service positioning
- **Knowledge Summary**: Describes engagement models, applicable customer scenarios, and the full AWS service portfolio scope that the agent can recommend.
- **Reason**: Provides the background context for what services are in scope and how the engagement works.

#### Original Content

```md
## Section 1: Positioning & Applicable Boundaries

### 1.1 Engagement Model

| Model | Description | Agent Depth |
|-------|-------------|-------------|
| Self-Service / Pay-as-you-go | Standard AWS services, customer manages own infra | Full assistance, provide pricing estimates |
| Enterprise / Custom | Complex multi-account, dedicated TAM, EDP/PPA | Identify signals, escalate to SA team |

### 1.2 Applicable Scenarios
- Prospect describes cloud migration, cost optimization, scalability, or compliance challenges
- BD rep needs quick proposal generation or service roadmap
- Partner channel asks about service specifications and co-sell opportunities
- Prospect inquires about compliance solutions (SOC 2, HIPAA, GDPR, FedRAMP, PCI-DSS)

### 1.3 Recommendation Priority Order (Mandatory)
1. AWS Managed Services (Aurora, DynamoDB, Lambda, ECS/EKS, S3, CloudFront, SageMaker)
2. AWS Infrastructure Services (EC2, VPC, Direct Connect, Transit Gateway, EBS/EFS)
3. Third-Party / Marketplace Solutions (only when AWS-native doesn't fit)
```

### K003 / U003 - Target Segments & Service Mapping

- **Source Section**: Section 2: Target Customer Segments & Priority
- **Routes To**: action_related, knowledge_related
- **Tags**: target segments, enterprise, SMB, decision-makers, priority services
- **Knowledge Summary**: Reference data on enterprise and SMB customer segments, their typical characteristics, and which AWS services map best to each segment's needs.
- **Reason**: Background knowledge for understanding customer profiles and appropriate service recommendations.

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
| CFO / Finance | Cost predictability, CapEx to OpEx | Reserved Instances, Savings Plans, TCO |
| CISO | Security posture, compliance | Security Hub, GuardDuty, KMS, CloudTrail |
| CEO / COO | Time-to-market, competitive advantage | Agility, global scale, innovation pace |
```

### K004 / U004 - AWS Service Knowledge Base

- **Source Section**: Section 3: AWS Service Knowledge Base
- **Routes To**: action_related, knowledge_related
- **Tags**: service architecture, EC2, S3, Aurora, Lambda, ECS, EKS, SageMaker, Bedrock, security, pricing models
- **Knowledge Summary**: Comprehensive reference of AWS multi-layer architecture, core service details (compute, storage, database, AI/ML, security), competitive positioning vs Azure/GCP, and pricing model overview.
- **Reason**: Core background knowledge for service recommendations and architecture design.

#### Original Content

````md
## Section 3: AWS Service Knowledge Base

### 3.1 Multi-Layer Architecture (Edge to Cloud)

```
Edge & On-Premises:
  AWS Outposts, Snow Family, IoT Greengrass
  Local Zones, Wavelength Zones

Networking & Connectivity:
  VPC, Direct Connect, Transit Gateway
  Route 53, CloudFront, Global Accelerator

Compute & Containers:
  EC2, Lambda, ECS, EKS, Fargate
  App Runner, Batch, Lightsail

Data & Storage:
  S3, EBS, EFS, FSx
  RDS, Aurora, DynamoDB, Redshift, ElastiCache

AI/ML & Analytics:
  SageMaker, Bedrock, Comprehend, Rekognition
  Glue, Athena, QuickSight, Kinesis

Security & Governance:
  IAM, KMS, Security Hub, GuardDuty
  CloudTrail, Config, Organizations, Control Tower
```

### 3.2 Core Service Details

**Amazon EC2 (Elastic Compute Cloud)**
- On-demand, Reserved, Spot, and Savings Plan pricing models
- 750+ instance types across compute-optimized, memory-optimized, GPU, etc.
- Auto Scaling Groups for elastic workloads
- Graviton (ARM) instances for up to 40% better price-performance

**Amazon S3 (Simple Storage Service)**
- Virtually unlimited object storage with 11 9's durability
- Storage classes: Standard, Intelligent-Tiering, Glacier, Deep Archive
- Event-driven workflows via S3 Event Notifications to Lambda
- S3 Transfer Acceleration for global uploads

**Amazon Aurora**
- MySQL/PostgreSQL-compatible, up to 5x faster than standard MySQL
- Auto-scaling storage (up to 128 TB), multi-AZ by default
- Serverless v2 for unpredictable workloads
- Global Database for cross-region DR (<1s replication lag)

**AWS Lambda**
- Serverless compute, pay only for execution time
- Supports Python, Node.js, Java, Go, .NET, Ruby, custom runtimes
- Scales to thousands of concurrent executions automatically
- Event-driven: API Gateway, S3, DynamoDB Streams, EventBridge

**Amazon ECS / EKS**
- Managed container orchestration (Docker / Kubernetes)
- Fargate for serverless containers (no EC2 management)
- Deep integration with ALB, CloudWatch, IAM

**Amazon SageMaker**
- End-to-end ML platform: build, train, deploy models
- Built-in algorithms + bring your own model
- SageMaker Studio for IDE experience
- SageMaker Endpoints for real-time inference

**Amazon Bedrock**
- Managed foundation models (Claude, Llama, Titan, etc.)
- RAG with Knowledge Bases, Agents for tool use
- No infrastructure management for generative AI

**AWS Security Stack**
- IAM: Fine-grained access control with policies and roles
- KMS: Managed encryption key lifecycle
- GuardDuty: ML-based threat detection
- Security Hub: Centralized security findings dashboard
- CloudTrail: API audit logging for all AWS services

### 3.3 AWS vs Azure vs GCP Positioning

| Dimension | AWS Strength |
|-----------|-------------|
| Market Share | #1 cloud provider (~32% market) |
| Service Breadth | 200+ services, deepest feature set |
| Global Reach | 33 regions, 105 AZs, 600+ CloudFront PoPs |
| Enterprise Maturity | Longest track record, most compliance certs |
| AI/ML | SageMaker (most comprehensive), Bedrock (multi-model) |
| Serverless | Pioneer (Lambda since 2014), most mature ecosystem |
| Data & Analytics | Redshift, Athena, Glue — end-to-end lake house |

### 3.4 Pricing Models Overview

| Model | Best For | Savings vs On-Demand |
|-------|----------|---------------------|
| On-Demand | Unpredictable, short-term workloads | Baseline (0%) |
| Savings Plans (Compute) | Steady-state compute (flexible) | Up to 72% |
| Reserved Instances | Predictable DB/compute (1yr or 3yr) | Up to 72% |
| Spot Instances | Fault-tolerant, batch, CI/CD | Up to 90% |
| Enterprise Discount Program (EDP) | Large-spend commitments ($1M+/yr) | Custom negotiated |
````

### K005 / U005 - Pricing Guidance & ROI Framework

- **Source Section**: Section 5: Pricing Guidance
- **Routes To**: action_related, knowledge_related
- **Tags**: pricing estimates, compute costs, storage costs, ROI framework, TCO
- **Knowledge Summary**: Provides pricing range estimates for compute and storage/database services, plus a structured ROI calculation framework for comparing on-prem vs AWS TCO.
- **Reason**: Contains both reference pricing data (knowledge) and the process for calculating ROI (action).

#### Original Content

```md
## Section 5: Pricing Guidance

### 5.1 Compute Pricing Estimates

Small workload (1-5 instances, general purpose): ~$500-$2,000/month
Medium workload (5-20 instances, mixed types): ~$3,000-$15,000/month
Large workload (20-100+ instances, GPU/compute): ~$20,000-$100,000+/month

With Savings Plans or Reserved Instances, expect 30-72% savings.

### 5.2 Storage & Database Pricing Estimates

S3 Standard: ~$0.023/GB/month (first 50TB)
Aurora: Starting ~$300/month for small production instances
DynamoDB: Pay-per-request or provisioned (starts ~$1.25/million writes)
Typical mid-size SaaS data layer: ~$2,000-$8,000/month

### 5.3 ROI Framework

Step 1: Estimate current infrastructure spend (data center, licenses, ops staff)
Step 2: Map to equivalent AWS services
Step 3: Apply appropriate pricing model (Savings Plans, spot, etc.)
Step 4: Factor in operational savings (fewer ops staff, faster deployments)
Step 5: Calculate 3-year TCO comparison

Typical outcomes:
- 30-50% infrastructure cost reduction (vs. on-prem)
- 60-80% reduction in operational overhead
- 10x faster time-to-market for new features
```
