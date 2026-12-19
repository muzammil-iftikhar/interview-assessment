# Part 3 — Experience Stories (STAR) & Rapid Q&A

Grounded strictly in resume facts. Use each story in ~90 seconds; lead with the Result if the interviewer asks “tell me about a time…”.

## Story 1 — Viafone: Azure platform for an agentic AI application

- **Situation:** Viafone needed production Azure infrastructure for an agentic AI application: a greenfield platform with strict security, governance and delivery-speed expectations.
- **Task:** As Senior Systems Architect, design the Azure landing zone and end-to-end platform for the AI app, and remove manual delivery toil.
- **Action (trade-offs):** Chose AKS for portable, workload-controlled orchestration; Azure AI Foundry for managed model access; Application Gateway + WAF and Azure Firewall for layered edge/egress security; Postgres, Redis, Blob and Key Vault for state/cache/documents/secrets; Flux CD for GitOps; built a Pi AI harness to automate repetitive manual work. Trade-off: AKS adds ops overhead vs PaaS simplicity, accepted for control/portability; managed AI Foundry vs self-hosted models, accepted for speed/compliance.
- **Result:** Delivered a secure, GitOps-managed foundation for agentic AI on Azure; reduced manual work via the Pi AI harness; integrated identity/secrets/network controls from day one.
- **What I’d do differently:** Define SLOs, cost guardrails (per-workload budgets/alerts) and an AI evaluation/guardrail harness before build, and prototype prompt-injection/tool-permission threat modeling earlier.
- **SA competencies:** Cloud architecture (Azure), AI platform design, security/network segmentation, GitOps/IaC, delivery automation.

## Story 2 — Oracle (Telenor): OpenShift modernization & agentic delivery

- **Situation:** Telenor’s platform needed modernization onto OpenShift while running Kubernetes estates across AWS, Azure and OCI with audit and compliance requirements.
- **Task:** As Senior Principal Consultant, modernize delivery (Jenkins CI/CD), standardize Kubernetes operations (Helm, Argo CD, RBAC, audit) and raise engineering velocity.
- **Action (trade-offs):** Standardized Helm + Argo CD for declarative releases; implemented RBAC and audit controls for multi-team clusters; introduced Claude Code, Codex and MCP into the delivery workflow. Trade-off: GitOps + policy controls slow one-off hotfixes vs repeatable, auditable releases; invested early in platform automation vs manual pipeline work.
- **Result:** CI/CD 35% faster; repo fetch 40% faster; agent-assisted delivery with Claude Code/Codex/MCP ~80% faster; standardized K8s operations across AWS/Azure/OCI.
- **What I’d do differently:** Add developer self-service golden paths and cost/namespace policies up front; measure adoption and DORA metrics earlier to prove value beyond pipeline speed.
- **SA competencies:** Kubernetes/OpenShift, multi-cloud, CI/CD & GitOps, security/RBAC/audit, developer productivity with AI tooling.

## Story 3 — Arcana Info: Migrating WSO2 to ~150 Kubernetes microservices

- **Situation:** Arcana had a WSO2-based integration platform and needed a scalable Kubernetes microservices architecture, including air-gapped environments.
- **Task:** Lead migration of WSO2 integrations to ~150 Kubernetes microservices and build the deployment/platform tooling to run them.
- **Action (trade-offs):** Migrated integrations into ~150 containerized microservices on Kubernetes (VMware TKG and air-gapped kubeadm); standardized infrastructure with Terraform/Vagrant; built CI/CD with Jenkins/GitLab, Helm, Argo CD and JFrog; added Prometheus/Grafana/EFK/OpenTelemetry/Jaeger. Trade-off: Kubernetes operational complexity vs portability and consistency; 150 small services improved team autonomy/release cadence at the cost of observability and service-mesh/routing maturity.
- **Result:** WSO2 migration delivered to ~150 K8s microservices; repeatable CI/CD and GitOps workflow; observability stack in place across cloud and air-gapped clusters.
- **What I’d do differently:** Define service ownership, API contracts and SLOs before splitting services; add cost/capacity baselining and a phased strangler cutover earlier to reduce integration risk.
- **SA competencies:** Microservices decomposition, migration strategy, Kubernetes platforms, IaC, CI/CD, air-gapped/on-prem design.

## Story 4 — Arcana Info: Observability-driven reliability, performance and mentoring

- **Situation:** After migrating to Kubernetes microservices, incident detection/resolution was slow and a key workload needed higher throughput.
- **Task:** Improve reliability and performance, and grow team capability across the new platform.
- **Action (trade-offs):** Instrumented services with Prometheus, Grafana, EFK, OpenTelemetry and Jaeger; introduced Redis caching for hot data; mentored 15+ engineers on Kubernetes/operations. Trade-off: caching adds invalidation/staleness risk vs latency/throughput gain; observability tooling cost vs faster diagnosis.
- **Result:** Incident resolution reduced from hours to <10 minutes; throughput improved ~60% with Redis caching; mentored 15+ engineers.
- **What I’d do differently:** Establish SLOs/error budgets and alerting on burn rate before incidents; load-test cache invalidation and failure modes early.
- **SA competencies:** Observability/SRE, performance optimization, incident response, technical mentoring, reliability design.

## Story 5 — Telenor: Large-scale BSS integration, core swap & security governance

- **Situation:** Telenor operated BSS for 30M+ subscribers and needed modernization across integration, core billing and identity security.
- **Task:** Contribute across ESB/SOA/REST integration modernization (TIBCO/JBoss migration), CBS swap, biometric re-verification for 30M+ subscribers, Project Fusion security, and RFP/RFQ vendor selection.
- **Action (trade-offs):** Modernized service/integration patterns from TIBCO/JBoss toward SOA/REST APIs; executed the CBS swap and nationwide biometric re-verification with minimal customer disruption; applied security architecture for Project Fusion; ran structured RFP/RFQ evaluations. Trade-off: phased migration and compatibility layers vs big-bang cutover; vendor scoring balanced cost vs capability/risk.
- **Result:** Supported BSS at 30M+ subscriber scale; completed migration, CBS swap and 30M+ biometric re-verification; drove security requirements and vendor selection decisions.
- **What I’d do differently:** Formalize non-functional requirements and rollback/reconciliation gates earlier; add automated canary and data-reconciliation dashboards for core swaps and identity migrations.
- **SA competencies:** Enterprise integration, telecom/BSS scale, transformation delivery, security architecture, vendor evaluation.

## Part 3 rapid Q&A notes

- **Why Systems Limited?** Right fit for enterprise-scale transformation: strong Azure/AI, integration and managed-services footprint, plus a culture of learning; my background in telecom/AI platforms and multi-cloud K8s maps directly to client outcomes.
- **Role fit:** Senior Solutions Architect: translate business goals into secure, scalable, cost-aware architectures; hands-on across Azure, K8s, GitOps/CI-CD, observability and AI platforms; comfortable in pre-sales/RFP and delivery governance.
- **Reflections on the exercise:** The item-tags slice is small but tests the full vertical: schema/migration, API contract, authz scoping, generated client, UI/Playwright and judge/security gates. I focus on the smallest correct change, explicit contracts and automated verification; trade-offs are documented in ADR/feature spec.
- **What I valued in the process:** Clear scope, ADR/spec artifacts, security gate and human merge approval; shows how the team uses agents responsibly.
- **Questions to ask the interviewer:**
  1. What does success look like for this SA role in the first 90 days?
  2. Which clients/industries and cloud platforms dominate the portfolio (Azure-first vs multi-cloud)?
  3. How does pre-sales solutioning hand off to delivery engineering?
  4. How are architecture decisions governed (ADRs, review boards, security gates)?
  5. What is the team’s current maturity with Kubernetes, GitOps and agentic AI tooling?
  6. What are the biggest architecture/legacy constraints clients bring?
- **Next steps:** Ask about timeline/feedback; offer to walk through the demo repo architecture and ADR; confirm any follow-up technical deep-dive.
