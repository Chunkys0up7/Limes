# Limes: same borders, different travellers

### A Swiss sovereign AI layer for secrecy-bound professions and SMEs, delivered as a copilot

Version 0.4, 25 August 2026. This document consolidates the private-banking research (v0.1), the law-firm and SME extension (v0.2) and the copilot experience (v0.4) into one proposal. Companion file: `limes_workflow_explorer.html`, which opens with one request crossing the seven borders, then walks through usage scenarios by client type and maps every layer to an open-source or pay-as-you-go technology stack.

**The name.** A limes was the Roman frontier: not a wall that stopped everything, but a guarded line with gates that let trade through under control. That is what the layer does to data. The full phrase, *same borders, different travellers*, is the insight the product rests on: a bank's client file, a lawyer's matter, a doctor's note and a shop's loyalty data cross the same seven borders; only the stamps differ. Limes is a common word, so trademark (swissreg.ch) and domain checks come before any external use.

Items marked **(verify)** rest on knowledge that may have moved since early 2026 and should be confirmed before any external use.

---

## 1. Executive summary

Swiss organisations bound by criminal-law secrecy (banks under Art. 47 Banking Act; lawyers, notaries, doctors, pharmacists and auditors under Art. 321 Swiss Criminal Code) and the wider SME economy want chat agents and agentic workflows. They cannot let secret or personal data reach models controlled from the United States or China, and they cannot prove to a supervisor what their AI did with which data. Around half of Swiss financial institutions already use AI, most of them generative AI, and the legal and SME segments are following through Microsoft Copilot, Harvey-style tools and Swiss-hosted assistants. Nobody sells the layer that makes any of this defensible under Swiss law.

The proposal is a **sovereignty control plane** sold as a layer beneath any model and any agent platform:

1. A machine-readable **Swiss data-sovereignty ontology** (built on W3C DPV, ODRL, PROV-O, FIBO and Gaia-X) with pluggable **obligation packs** per profession: private bank, EAM, law firm, in-house legal, fiduciary, medical practice, retail SME, hospitality, exporter.
2. **AI-native classification and leak guarding** (contextual PII/CID detection, semantic secrecy tagging, LLM-as-judge on ambiguous cases) with **deterministic enforcement** at every egress and tool boundary, following the CaMeL pattern of capability-based information-flow control around probabilistic models.
3. **SLM-first routing** on Swiss-hosted open-weight models (Apertus, Phi-4, Mistral Small, Gemma 3), with frontier APIs used only for de-identified or abstracted work.
4. **Regulator-grade provenance**: every AI action recorded as a PROV-O activity with policy version, data classes, endpoint jurisdiction and egress decision, mapped to FINMA Guidance 08/2024 and to the record-keeping duties of bar associations and the FDPIC.
5. **Verifiable-credential and zero-knowledge primitives** for sanctions and PEP screening, conflict checks, KYC and in-country sharability, riding the Swiss e-ID (swiyu) and SIX bLink rails rather than a bank blockchain. A permissioned ledger stays optional and personal data never goes on chain.
6. **A copilot experience, not a portal.** Limes arrives as a sidebar inside the tools people already use (CRM, matter workspace, practice system, shop admin), built on the open AG-UI protocol and a self-hosted CopilotKit surface, so every border decision is something the user can see, approve or stop.

**What changed with the legal and SME extension**

- Art. 47 and Art. 321 are the same shape of problem: criminal liability on a named person for disclosure, binding domestically as well as cross-border. Secrecy therefore becomes a first-class dimension of the ontology, and the product becomes a "secrecy-bound professions" platform rather than a banking tool with add-ons.
- The in-house counsel privilege introduced by Art. 167a Civil Procedure Code (1 January 2025) opens the corporate legal segment, which is larger than the law-firm segment.
- The contested extension of AMLA due diligence to advisers (lawyers, notaries, fiduciaries) and the new beneficial-ownership register give the credential layer a concrete buyer beyond banks **(verify final scope and dates)**.
- SMEs need a lighter, channel-distributed tier: shared sovereign hosting, pre-built packs, no ontology authoring, priced for a shop, sold through fiduciaries, ERP vendors and telcos rather than direct.

**Key judgments**

- Keep the AI-first philosophy for classification and judgement, but invert it for enforcement: deterministic, capability-based control at the boundary is what delivers provable guarantees. Position this openly as "AI-native classification, deterministic enforcement."
- The SLM-versus-frontier gap is task-specific: small models are close on extraction, classification, summarisation and routing; the gap remains on long-document reasoning and hard agentic tasks. Hybrid routing with de-identification before any frontier call is the right default.
- The on-chain idea is strongest when it is not a chain: verifiable credentials and ZK proofs solve sanctions, PEP, KYC and sharability with less privacy risk, and the EDPB's 2025 blockchain guidelines make client-linkable data on any ledger untenable.
- The chat and agent UI layer is crowded (Unique, Squirro, Copilot, in-house builds). The open niche is the policy plane beneath them.

---

## 2. Why now: market and demand

### 2.1 Private banks and wealth managers

FINMA surveyed around 400 licensed institutions between late November 2024 and mid-January 2025 and reported on 24 April 2025 that about 50% use AI or have first applications in development, a further 25% intend to within three years, and 91% of AI users use generative AI. Respondents average five applications live and nine in development. Of the 187 institutions using AI, 100 are banks or securities firms; smaller institutions rely heavily on external providers, which FINMA flags as an outsourcing and concentration risk. About half have a formal AI strategy.

The Swiss Bankers Association published an expert report on generative AI in April 2025 (co-authored with practitioners including Julius Baer) and has run public sessions on whether Swiss banking can shape "sovereign AI", discussing Apertus, federated learning and federated RAG, and a proposed "Hive" architecture for sharing non-confidential expert datasets while retaining sovereignty.

Named activity: Pictet rolled out an internal GenAI tool to all employees in 2023 and prefers full rollout over proofs of concept; Julius Baer uses GenAI for translation and tone alignment; SIX uses it to transcribe and analyse calls; UBS has a proprietary assistant. Unique (Zurich) reports deployment at more than 40 Swiss banks and insurers including Pictet, UBP, LGT and SIX, and raised a USD 30 million Series A in February 2025. Apertus hackathons in autumn 2025 were hosted by Swisscom, AXA, Swiss Re and UBS among others.

### 2.2 Law firms, in-house legal and fiduciaries

Large Zurich and Geneva firms (Homburger, Lenz & Staehelin, Bär & Karrer, Walder Wyss, Niederer Kraft Frey, Vischer, Kellerhals Carrard, Pestalozzi, Schellenberg Wittmer) have the budgets and the exposure; the long tail of small firms behaves like SMEs. Local legal-AI players are DeepJudge (Zurich, firm-internal knowledge search) and Legartis (Zurich, contract review); Swisslex and Weblaw own legal research and are adding AI; Harvey, Legora and Luminance are courting the large firms **(verify which firms have adopted what)**. Microsoft 365 Copilot is the quiet default in many firms, with the Swiss data-boundary and US-control question unresolved. Since 1 January 2025, Art. 167a CPC gives bar-led in-house legal departments a procedural privilege in civil proceedings, creating a new segment of corporate legal teams that need privilege-preserving AI.

Fiduciaries (Treuhänder) are the trusted advisers to most Swiss SMEs and are financial intermediaries under the AMLA when they hold or manage client assets. They are both a buyer (their own confidentiality and AML duties) and the best channel into SMEs.

### 2.3 SMEs

AI adoption among Swiss SMEs remains a minority activity and depends heavily on external providers **(verify current Federal Statistical Office and ZHAW/HSG figures)**. Sovereign offers aimed at SMEs include Swisscom's platform with Apertus, Infomaniak's Swiss-hosted assistant, Alpine AI / SwissGPT, and Copilot with Swiss data residency. The revised FADP puts criminal fines of up to CHF 250,000 on the responsible natural person, not the company, which is the most effective hook in this segment. Channel structure matters more than product: fiduciaries, ERP and accounting vendors (Abacus, bexio, KLARA), telcos and Raiffeisen reach SMEs; direct sales do not.

### 2.4 The sovereignty pressure

- Swisscom's own banking material states that a Swiss financial provider running on American cloud providers is automatically subject to the US CLOUD Act.
- In June 2025 a Microsoft France executive conceded under oath before the French Senate that Microsoft cannot guarantee French or European data would never be accessed under US legal process, despite the EU Data Boundary. This is now widely cited in Swiss legal commentary.
- Parliament approved CHF 246.9 million (December 2024) within a CHF 319.4 million programme for the Swiss Government Cloud, rolling out 2025 to 2032.
- DeepSeek stores prompts and uploads on servers in China per its own privacy policy and was restricted or banned through 2025 by Italy, Taiwan, Australia, South Korea, the Netherlands, the Czech Republic, Germany (Berlin commissioner, 27 June 2025) and US federal devices. Most restrictions target the hosted app, not self-hosted weights, which matters for on-prem deployment decisions.
- Apertus (8B and 70B, Apache 2.0, released 2 September 2025 by ETH Zurich, EPFL and CSCS) is available on Swisscom's Sovereign Swiss AI Platform and gives Swiss organisations a fully open, multilingual, compliance-documented base model.

---

## 3. Regulatory map

### 3.1 Cross-cutting instruments (apply to every segment)

| Instrument | Core content | Implication for the layer |
|---|---|---|
| Revised FADP (in force 1 Sept 2023) | GDPR-aligned but distinct; profiling and high-risk profiling (Art. 5 lit. f); automated individual decisions; DPIA (Art. 22); processing register (Art. 12, SMEs under 250 staff exempt unless high-risk); breach notification; cross-border transfer only to adequate countries or with safeguards; Swiss-US Data Privacy Framework (2024); Art. 62 criminal professional confidentiality for anyone processing secret personal data by profession; fines up to CHF 250,000 on natural persons | Ontology must encode data category, purpose, consent, retention, transfer status and profiling flags; automated decisions need notice and human review; the audit trail is the personal defence of the responsible individual |
| Swiss Criminal Code Art. 271 | Unauthorised acts for a foreign state on Swiss soil | Complying with a foreign order (e.g. CLOUD Act) outside mutual legal assistance can be criminal; the Federal Supreme Court has upheld a conviction for disclosing client data to the US DOJ. Model and provider jurisdiction is therefore a policy variable, not a preference |
| Swiss Criminal Code Art. 273 | Economic espionage: disclosing business or trade secrets to foreign authorities, organisations or persons; worldwide jurisdiction claimed (ATF 141 IV 155) | Sending confidential data to a foreign-controlled model can implicate Art. 273; reinforces in-country hosting and de-identification |
| Swiss Criminal Code Art. 162 | Violation of manufacturing or business secrets (on complaint) | Gives every company, regulated or not, a criminal-law reason to control where supplier, pricing and product data go |
| Embargo Act and SECO sanctions ordinances | Every person in Switzerland must not make funds or economic resources available to listed persons; dual-use export controls under the Goods Control Act | Sanctions screening is a universal duty; a shared "sanctions-clear" attestation service is a cross-sector utility |
| EU GDPR, EU AI Act, DORA | Extraterritorial reach for Swiss entities serving EU clients; high-risk AI obligations; operational resilience | Packs for EU-facing clients map to DPV's EU-GDPR and EU-AIAct extensions |

### 3.2 Private banks and financial intermediaries

| Instrument | Core content | Implication for the layer |
|---|---|---|
| Art. 47 Banking Act | Criminal liability for disclosure of client data; protects client identifying data (CID) domestically as well as abroad | CID must not leave the confidentiality perimeter, including to a US-controlled endpoint; drives de-identification before any external call and machine-readable sharability attestations for domestic sharing |
| FinIA Art. 69 | Professional secrecy for financial institutions (EAMs, trustees, managers of collective assets) | Same design consequence as Art. 47 for EAMs and trustees |
| FINMA Guidance 08/2024 (18 Dec 2024) | Governance and risk management for AI: inventory, roles, data quality, robustness, explainability, testing, monitoring, independent review, due diligence for outsourced AI; technology-neutral | The ontology and audit layer produce the inventory, explainability and documentation FINMA expects |
| FINMA Circular 2023/1 | Operational risks and resilience; "critical data" requiring enhanced protection; outsourcing; Guidance 05/2025 (10 Nov 2025) restated resilience expectations from 1 Jan 2026 | Sovereignty tiering (critical data, CID) maps to the ontology's obligation classes |
| SBA Cloud Guidelines (3rd ed.) | Cloud use consistent with banking secrecy, FADP and the Information Security Act; BYOK becoming de facto standard; documented risk analysis of provider, sensitivity, location and cross-border exposure | The layer generates that risk analysis per data class and endpoint |
| AMLA (GwG), AMLO-FINMA | KYC, beneficial ownership, PEP and sanctions due diligence, transaction monitoring | Credential and ZK layer; audit trail of screening decisions |
| DLT Act (2021), FINMA DLT practice | DLT trading facilities; first licensed 18 March 2025 with smart-contract code checks | Relevant only if a consortium ledger is ever pursued |

### 3.3 Law firms, notaries, in-house legal, patent attorneys, auditors

| Instrument | Core content | Implication for the layer |
|---|---|---|
| Art. 321 Swiss Criminal Code | Professional secrecy for clergy, lawyers, defence counsel, notaries, patent attorneys, auditors bound under the CO, doctors, dentists, pharmacists, psychologists, nurses and others, plus their auxiliaries; up to three years custodial sentence; personal liability; prosecuted on complaint | No privileged content to foreign-controlled endpoints; de-identification before any external call; every processor in the chain bound as an auxiliary by contract; the professional, not the firm, carries the exposure |
| Art. 12 and 13 BGFA (Lawyers Act) | Duty of care and conscientiousness (12 lit. a); avoidance of conflicts of interest (12 lit. c); secrecy without time limit toward everyone over all matters entrusted (13); lawyers ensure staff and auxiliaries comply; supervision by cantonal commissions | Conflict checks and ethical walls become an information-flow-control use case; hallucination risk maps to the duty of care; cantonal supervisory commissions are the effective regulator |
| Art. 167a Civil Procedure Code (1 Jan 2025) | A company may refuse to produce in-house legal work in civil proceedings if the legal department head holds a bar licence and the activity would count as lawyer's work if performed externally | A distinct privilege class scoped to civil proceedings; in-house legal must be segregated from business users to keep the privilege credible |
| SAV/FSA cloud guidance and generative AI guidance; cantonal bar guidance (Zurich, Geneva) | Cloud and AI use permitted with contractual, technical and organisational safeguards; foreign hosting is the risk factor **(verify current SAV AI document and date)** | The layer is the mechanism that makes "permitted with safeguards" demonstrable to a supervisory commission |
| AMLA revision and Federal Act on the Transparency of Legal Entities (beneficial-owner register) | Lawyers, notaries and fiduciaries acting as financial intermediaries already have due diligence duties; the Federal Council's May 2024 package sought to extend duties to advisers for company formation and real-estate transactions and to create a federal beneficial-owner register; Parliament narrowed the adviser extension amid privilege objections **(verify final scope and entry into force)** | If adviser duties land even partially, lawyers and fiduciaries need KYC, sanctions and PEP tooling they do not have today, the most credible driver for the credential layer |
| Justitia.Swiss / BEKJ, ZertES | Mandatory electronic filing for professional users phasing in **(verify timing)**; qualified electronic signatures | Court-submission disclosure, citation verification and signing belong in the law-firm pack |
| Retention (CO Art. 958f, professional rules) | Ten-year retention of business records; matter files typically retained ten years | Long retention and legal hold are audit-layer features, not afterthoughts |
| Courts and AI | No Swiss sanction for hallucinated citations known to the author, unlike US cases **(verify)** | Deterministic citation verification against Swisslex/Weblaw before any court-bound output |

### 3.4 SMEs, health practices, fiduciaries and brokers

| Instrument | Core content | Implication for the layer |
|---|---|---|
| Revised FADP as applied to SMEs | No DPO requirement; register exemption under 250 staff unless high-risk profiling or large-scale sensitive data; privacy notices; DPIA for high risk; breach notification; personal fines | SME tier ships with pre-built notices, DPIA templates and automatic classification; no ontology authoring exposed |
| UCA Art. 3(1)(o), Telecommunications Act, Price Display Ordinance | Mass advertising without consent is unfair competition; opt-out and sender rules; price transparency | Customer-facing agents must not generate outbound marketing without a consent check; marketing consent status is an ontology property |
| Loyalty profiling (Cumulus, Supercard precedents) | Loyalty analytics is profiling; high-risk profiling needs explicit consent | Retail pack flags loyalty and POS data for profiling and links each subject's consent |
| Art. 26 Ordinance 3 to the Labour Act; Art. 328b CO | No systems monitoring employee behaviour; employee data limited to suitability and contract performance | Any agent touching scheduling, CCTV or productivity data needs an employee-data guard |
| Art. 321 SCC, cantonal health laws, EPD/EPR law, Swissmedic | Medical and dental practices and pharmacies are under professional secrecy and health-sector rules; AI in a diagnostic path can be a medical device | Medical pack is closer to the law-firm pack than to retail; HIN is a candidate trust anchor; patient-facing agents must not diagnose |
| AMLA Art. 8a and SRO affiliation | Dealers accepting cash above CHF 100,000 and fiduciary intermediaries have due diligence duties | Fiduciary pack includes KYC and sanctions primitives |
| Revised Insurance Supervision Act (1 Jan 2024) | Broker registration, disclosure and training duties | Broker pack with FINMA-facing record-keeping |
| Cantonal guest-registration rules | Hospitality must collect and retain guest registration data | Hospitality pack: registration data classified and retained per canton |

### 3.5 Direction of Swiss AI regulation

On 12 February 2025 the Federal Council decided to ratify the Council of Europe Framework Convention on AI (signed March 2025) and to legislate sectorally rather than adopt a horizontal AI Act; an implementation bill is due for consultation by the end of 2026, focused on transparency, data protection, non-discrimination and supervision. The SBA welcomed the technology-neutral approach. On 28 September 2025 voters approved the e-ID Act by 50.4%; the state-run e-ID via the federal swiyu wallet is expected from Q3 2026 at the earliest, decentralised with no central data store. Design the ontology to be versioned against both developments.

---

## 4. The Swiss data-sovereignty ontology

### 4.1 Design principles

Reuse and extend, do not reinvent. Anchor on the W3C Data Privacy Vocabulary (DPV 2.x, with the OWL2-PL profile for efficient reasoning and the EU-GDPR and EU-AIAct extensions), express permissions, prohibitions and duties in W3C ODRL 2.2, use PROV-O for provenance, FIBO for financial party and instrument concepts, and align with Gaia-X self-descriptions and IDSA usage-control policies for cross-organisational sharing. Secrecy, personal-data category, supervisory criticality and transfer status are orthogonal dimensions, never a single label. Policies are authored in natural language and compiled to ODRL so that both LLM agents and deterministic engines consume one source of truth.

### 4.2 Core classes (namespace `limes:`)

- **DataAsset** (subclass of `dpv:PersonalData` where applicable). Properties: `hasSecrecyClass`, `hasCIDStatus` (CID | CID-lite | pseudonymisedCID | nonCID), `hasFADPCategory` (ordinaryPersonalData | sensitivePersonalData | highRiskProfile | nonPersonal), `hasFINMACriticality` (critical | non-critical | n/a), `hasClassification` (public | internal | confidential | secret), `hasPrivilegeStatus`, `matterId`, `ethicalWallGroup`, `employeeData` (boolean), `consumerFacing` (boolean), `profilingFlag`, `marketingConsentStatus`, `retentionMinimum`, `derivedFrom` (PROV-O; derived artefacts such as summaries and embeddings inherit the strictest class of their sources).
- **SecrecyClass** hierarchy: `Art47BankingSecret`; `FinIA69Secret`; `Art321ProfessionalSecret` with subclasses `LawyerPrivilege` (BGFA 13), `NotarySecret`, `PatentAttorneySecret`, `AuditorSecret` (CO 730b), `MedicalSecret`, `PharmacySecret`, `PsychologistSecret`; `InHouseCounselPrivilege` (CPC 167a, `scope = civilProceedings`); `Art320OfficialSecret`; `Art162BusinessSecret`; `Art273TradeSecret`; `TelecomSecret`; `PostalSecret`; `FADP62ProfessionalConfidentiality`; `none`.
- **Obligation** (aligns `dpv:Duty` / `odrl:Duty`): purpose limitation, retention, consent, DPIA required, human review required, citation verification, AI disclosure to consumers, auxiliary-contract required.
- **Permission / Prohibition** (ODRL): for example, permit `summarise` on an asset when `ModelEndpoint.deploymentType in {onPrem, swissSovereignCloud}`; prohibit `transfer` when `ModelEndpoint.isUSControlledEntity = true` unless `asset.deidentified = true`.
- **Purpose** (`dpv:Purpose`): `PortfolioAdvice`, `AMLScreening`, `ClientReporting`, `DueDiligenceReview`, `ContractDrafting`, `ConflictCheck`, `ClinicalDocumentation`, `CustomerService`, `MarketingCampaign`, `StaffScheduling`, `SanctionsScreening`.
- **ProcessingContext**: `hasLegalBasis`, `hasDataSubjectConsent` (link to a verifiable credential), `hasCrossBorderStatus` (inCH | adequateCountry | nonAdequate), `hasTransferMechanism` (SCC | DPF | adequacy), `hasClientHostingInstruction` (CHonly | EUallowed | any).
- **Party** (FIBO / `dpv:Entity`): `Bank`, `EAM`, `LawFirm`, `InHouseLegal`, `Fiduciary`, `MedicalPractice`, `RetailSME`, `ClientNaturalPerson`, `Employee`, `ThirdPartyProcessor`, `ModelProvider`, each with `hasJurisdiction` and `isUSControlledEntity`.
- **ModelEndpoint**: `hasDeploymentType` (onPrem | swissSovereignCloud | hyperscalerCHRegion | frontierAPI), `hasDataResidency`, `hasZeroRetention`, `hasConfidentialComputing`, `hasJurisdiction`, `modelOrigin` (CH | EU | US | CN), `licence`.
- **ObligationPack**: bundles ODRL policies, DPV purposes, required audit fields, retention and disclosure rules per profession (see 4.4).
- **SharabilityAttestation** (PROV-O + VC): who may share which asset class with whom inside Switzerland, `validFrom`, `validUntil`, `basedOnConsent`, `signedBy`.
- **AIUsageRecord** (`prov:Activity`): links DataAsset, Purpose, ModelEndpoint, Agent, policy version, egress decision, human reviewer if any.

### 4.3 Why secrecy is a first-class dimension

Art. 47, FinIA 69, Art. 321 and CPC 167a all attach criminal or procedural consequences to disclosure by a named person, and all bite on domestic sharing as well as cross-border egress. Modelling them as one hierarchy lets a single policy engine answer the only question that matters at every boundary: may this asset, with this secrecy class, be processed by this endpoint, in this jurisdiction, for this purpose, by this agent?

### 4.4 Obligation packs

| Pack | Secrecy classes | Distinctive rules | Typical purposes |
|---|---|---|---|
| PrivateBank | Art47BankingSecret, FADP | FINMA 08/2024 inventory; Circular 2023/1 critical data; SBA cloud risk analysis; AMLA screening; automated-decision notice | PortfolioAdvice, ClientReporting, AMLScreening, CustomerService |
| EAM | FinIA69Secret, FADP | Multi-custodian data via bLink/OpenWealth; FINMA licence conditions; sharability attestations with custodians | ClientReporting, PortfolioAdvice |
| LawFirm | LawyerPrivilege, Art321 | Matter segregation; ethical walls; conflict check before access; auxiliary contracts; citation verification; ten-year retention; client hosting instruction | DueDiligenceReview, ContractDrafting, ConflictCheck, LegalResearch |
| InHouseLegal | InHouseCounselPrivilege | Privilege scoped to civil proceedings; segregation from business users; bar-licence credential of department head | ContractDrafting, LegalResearch |
| Fiduciary | AuditorSecret where applicable, FADP62 | AMLA SRO duties; KYC and sanctions; client accounting data from bexio/Abacus/KLARA; beneficial-owner lookups | Bookkeeping, TaxAdvice, AMLScreening |
| MedicalPractice | MedicalSecret | No egress of patient data at all; EPD/EPR interfaces; HIN transport; Swissmedic boundary (no diagnosis by patient-facing agents); cantonal health law | ClinicalDocumentation, PatientCommunication |
| RetailSME | Art162BusinessSecret, FADP | UCA consent-gated marketing; loyalty profiling consent; employee-data guard; AI disclosure to consumers; PCI scope kept out of the model path | CustomerService, MarketingCampaign, StaffScheduling |
| Hospitality | FADP | Cantonal guest registration and retention; multilingual guest comms | GuestCommunication, Registration |
| Exporter | Art162, Embargo Act | SECO, EU and OFAC list screening; dual-use classification; audit of screening decisions | SanctionsScreening, ExportCompliance |

### 4.5 Example instances

**Bank portfolio document.** `clientPortfolioDoc_123` a `limes:DataAsset`; `hasSecrecyClass Art47BankingSecret`; `hasCIDStatus CID`; `hasFADPCategory ordinaryPersonalData`; `hasFINMACriticality critical`. ODRL: `permit summarise constraint = (ModelEndpoint.deploymentType in {onPrem, swissSovereignCloud})`; `prohibit transfer constraint = (ModelEndpoint.isUSControlledEntity = true AND asset.deidentified = false)`.

**Law-firm matter file.** `matterFile_M-2026-0412` a `limes:DataAsset`; `hasSecrecyClass LawyerPrivilege`; `matterId M-2026-0412`; `ethicalWallGroup EW-7`; `hasClientHostingInstruction CHonly`; `retentionMinimum 10y`. ODRL: `prohibit access` for agents outside `EW-7`; `prohibit transfer` where `ModelEndpoint.isUSControlledEntity = true` unless `deidentified = true`; `duty citationVerification` before any court-bound output.

**Retail loyalty dataset.** `loyaltyEvents_2026Q3` a `limes:DataAsset`; `hasFADPCategory ordinaryPersonalData`; `profilingFlag highRisk`; `marketingConsentStatus perSubject`; `employeeData false`. ODRL: `permit analyse constraint = (consent present)`; `prohibit generate marketingMessage constraint = (consent absent)`; `permit transfer` only for aggregated, k-anonymised statistics.

**Patient consultation note.** `consultNote_P-8841` a `limes:DataAsset`; `hasSecrecyClass MedicalSecret`; `hasFADPCategory sensitivePersonalData`. ODRL: `prohibit transfer` to any `ModelEndpoint` with `deploymentType = frontierAPI` regardless of de-identification; `permit draft` only on `onPrem`; `duty humanReview` before the note is filed.

### 4.6 How an AI-first system uses the ontology

1. **Semantic classification.** A local SLM classifier (fine-tuned Apertus 8B or Phi-4-mini) and GLiNER-style detectors tag incoming data with ontology labels. This is where AI-native beats rules, especially for multilingual free text.
2. **Policy reasoning.** An OWL2-PL reasoner or ODRL evaluator computes permitted operations and endpoints per asset and purpose; OPA or Cedar hold the compiled deterministic decisions; OpenFGA holds relationship-based rules such as ethical walls.
3. **Judgement.** An LLM-as-judge evaluates ambiguous egress cases and proposes classifications, but the allow/deny at the boundary is deterministic and capability-based.
4. **Provenance.** Every decision is a PROV-O `AIUsageRecord`.

---

## 5. Reference architecture

**Layer 0: Sovereign substrate.** On-prem GPU, Swiss sovereign cloud (Swisscom Sovereign Swiss AI Platform, Infomaniak, Exoscale), or hyperscaler Swiss regions with the explicit caveat that a Swiss region run by a US-controlled entity remains within CLOUD Act reach unless customer-held keys make provider-held data ciphertext only. Confidential computing (Intel TDX/SGX, AMD SEV-SNP, NVIDIA GPU-CC) protects data in use; independent research notes H100 GPU-CC relies on access control rather than full runtime memory encryption, so it is one control among several. US-controlled "sovereign" clouds reduce but do not close the corporate-control gap.

**Layer 1: Sovereignty ontology and policy.** The ontology of Section 4, an ODRL policy store, a reasoner, and the compiled policy engines. Single source of truth for what may be done with each data class, by whom, on which endpoint.

**Layer 2: AI-first classification and leak guard.** A local privacy gateway in front of every model, retrieval, tool and logging path: minimise fields; detect with deterministic recognisers (Presidio) plus contextual models (GLiNER, fine-tuned SLM); replace with stable typed placeholders; keep the encrypted re-identification map outside the model path; scan responses; re-identify only at the final delivery boundary. Hybrid beats pure regex: regex for structured identifiers (IBAN, card numbers with checksum, AHV numbers), contextual models for semantically dependent PII.

**Layer 3: Model tier and routing.** SLM-first: the smallest model that clears the measured quality bar. Local tier: Apertus 8B/70B, Phi-4 and Phi-4-mini, Mistral Small, Gemma 3, Llama 3.x, SmolLM. Frontier tier (Anthropic, OpenAI, Google, Mistral API) only for de-identified, abstracted or synthetic tasks, under zero-retention terms. Chinese-origin open weights (Qwen) may run on-prem but carry perception risk; hosted Chinese endpoints are excluded.

**Layer 4: Agent runtime with information-flow control.** CaMeL-style design (Google DeepMind, arXiv:2503.18813): a Privileged planner works from the trusted request, a Quarantined model reads untrusted content with no tool access, and a deterministic interpreter tracks provenance and enforces capability policies before every tool call. Reported: 77% of AgentDojo tasks solved with provable security versus 84% undefended. LangGraph provides the orchestration spine; Parlant provides guideline-driven behaviour for customer-facing conversations; MCP tool connections are treated as untrusted boundaries.

**Layer 5: Audit and provenance.** PROV-O records, hash-chained or immudb-backed logs, policy-version stamping, entity-count logging rather than raw content, legal hold and long retention. Maps to FINMA 08/2024, ISO/IEC 42001, NIST AI RMF and Gartner AI TRiSM.

**Layer 6: Credentials and attestations (optional ledger).** Verifiable credentials and ZK proofs on swiyu and bLink rails for sanctions, PEP, KYC, bar admission, consent and sharability; a permissioned ledger only for genuine multi-party shared state, with personal data always off-chain.

**The counter: copilot surface.** Above the seven borders sits the place where the traveller meets the layer. It is not an eighth border and it is not trusted: it is a client. LangGraph streams AG-UI events to a CopilotKit surface embedded in the host application; the surface renders borders as a run timeline, passport stamps as live shared state, tool calls with their capability tokens, interrupts as approval cards, and the final answer as text that was scanned by Layer 2 and re-identified only inside the user's session. Section 9.1 specifies it.

### 5.1 Deltas for legal professions

- The **matter** is the information-flow compartment: separate vector indexes or row-level security per matter; privilege marks propagate to summaries and embeddings; conflict check enforced as a capability gate before an agent can read a matter; ethical walls as OpenFGA relationships.
- Quarantined reading of data-room and opposing-party documents (injection-prone by nature).
- Citation verification as a deterministic tool call against Swisslex or Weblaw before any court-bound output; AI disclosure where a court requires it.
- Legal hold, ten-year retention and client hosting instructions enforced in Layer 5 and Layer 1.
- In-house legal: separate tenant from business users so the CPC 167a privilege is credible; department-head bar credential verified as a VC.

### 5.2 Deltas for SMEs

- Multi-tenant "lite" tier on shared sovereign hosting; packs pre-configured; no ontology authoring exposed; connectors to bexio, Abacus, KLARA, webshop and POS systems.
- Consumer-facing guardrails: AI disclosure, consent-gated marketing, no employee-monitoring inferences, no medical or legal advice.
- Frontier APIs permitted for non-personal product and content tasks, local models for anything touching customer, employee or supplier data.
- The bank-grade stack is overkill here; the lite tier keeps the same policy plane but hides it.

### 5.3 Where deterministic rules remain the backstop

Egress allow/deny, capability enforcement at tool calls, structured-identifier detection, transfer-jurisdiction checks, citation verification and sanctions-list matching are deterministic. AI handles semantic classification, contextual redaction proposals and judgement on ambiguous cases.

---

## 6. Model strategy

The gap between small and frontier models is task-specific. On structured extraction, JSON output, intent classification and short generation, 8B to 14B models are within a few points of frontier models, and a fine-tuned SLM on a firm's own document types can beat a prompted frontier model on those documents. NVIDIA Research (arXiv:2506.02153, June 2025) found that roughly 40% to 70% of large-model calls in agentic systems could be handled by well-tuned small models today. On long-document analysis, multi-step reasoning and hard agentic tasks the gap remains large.

Patterns:

- SLM-first routing with quality-gated escalation to frontier only after de-identification.
- Fine-tune or distil per task: compliance triage, KYC document QA, client-report drafting, contract clause extraction, clinical note structuring.
- Federated RAG so professionals query shared non-confidential expert datasets without moving secret data (the SBA "Hive" idea).
- Never send raw CID, privileged or medical content to a frontier endpoint; send abstracted, pseudonymised or synthetic representations, or nothing.
- Pin model provenance and scan weights; malicious open-weight models have appeared on public hubs.
- Benchmark Apertus on DE/FR/IT financial, legal and clinical documents before committing; independent evidence is still thin **(verify)**.

---

## 7. Compliance primitives: credentials, proofs and the ledger question

**Lead with verifiable credentials and zero-knowledge proofs; use a ledger only for genuine consortium shared state; keep personal data off-chain always.**

- **Sanctions and PEP screening.** ZK proofs and VCs let a client prove "not on a sanctions list" or "not a PEP" without revealing identity (the zkKYC concept, IACR ePrint 2021/907; commercial zkMe, Privado ID). W3C Verifiable Credentials with a ZK extension let a person prove they passed KYC at a regulated institution without revealing which one. The Swiss e-ID (swiyu) and EU eIDAS 2.0 wallets provide the rails.
- **On-chain sanctions oracles.** The Chainalysis sanctions oracle (March 2022) returns a boolean for a wallet address. Useful for crypto-asset flows, but it carries no screening evidence or list-management record, so it is not a complete control for a regulated bank.
- **Sharability, consent and residency.** Signed, machine-readable attestations referenced by the ontology. A signed hash-chained log or a permissioned ledger can anchor them; the ledger only helps if several institutions need tamper-evident shared state.
- **AI-usage audit trail.** A signed, hash-chained log satisfies FINMA 08/2024. A blockchain adds value only where independent multi-party verification is required.
- **Conflict checks and bar admission (legal).** Bar-admission and department-head credentials as VCs from cantonal registers or the SAV; conflict checks against a firm-internal graph, never against a shared ledger.
- **Age verification, KYC for fiduciaries, exporter screening (SME).** e-ID age predicates for online sales of restricted goods; KYC VCs for fiduciary onboarding; a shared sanctions-clear attestation service for exporters.

**Privacy verdict.** EDPB Guidelines 02/2025 on blockchain (draft 8 April 2025, final adopted July 2026) state that erasure may be technically impracticable when personal data is stored on a blockchain and recommend against registering clear-text, encrypted or hashed personal data on chain; both metadata and content data may be personal data, including encrypted and hashed data. Persuasive rather than binding in Switzerland, but no FINMA or FDPIC text addresses the immutability-versus-erasure conflict, so it is the closest authoritative reference. Client-linkable data on chain conflicts with Art. 47, Art. 321 and FADP erasure.

**Adoption verdict.** Swiss shared-KYC efforts have repeatedly struggled on governance, liability and competitive sensitivity. The successful Swiss pattern is industry-led infrastructure with a uniform participation contract (SIX bLink, launched 2020; OpenWealth APIs; retail multibanking from 25 November 2025). A consortium ledger would need the same governance and a neutral operator (SIX or Swisscom). The realistic near-term play is VCs and signed attestations riding on bLink and swiyu, not a new bank blockchain.

---

## 8. Segments, packs and tiers

| Tier | Who | What they get | How it is sold |
|---|---|---|---|
| **Sovereign (bank-grade)** | Private banks, EAMs, large and mid-size law firms, in-house legal at listed companies, auditors, medical groups | Dedicated tenant on-prem or Swiss sovereign cloud; full ontology authoring; CaMeL-style agent runtime; matter or client compartments; VC/ZK primitives; regulator-facing audit exports; custom packs | Direct sales and partners (Swisscom, SIX, integrators); annual platform licence plus usage |
| **Professional** | Small law firms, notaries, fiduciaries, medical and dental practices, insurance brokers | Shared sovereign hosting with tenant isolation; pre-built profession packs; no ontology authoring; matter or patient compartments; e-ID credential flows; supervisory-commission-ready audit | Sold through professional bodies and their preferred IT partners; per-seat monthly |
| **SME lite** | Retail, e-commerce, hospitality, trades, exporters | Multi-tenant; sector packs pre-configured; consumer-facing guardrails; connectors to bexio, Abacus, KLARA, shop and POS systems; frontier APIs allowed for non-personal tasks | Sold through fiduciaries, ERP vendors, telcos and Raiffeisen; low monthly fee bundled with existing software |

The differentiator (secrecy ontology, deterministic egress, regulator-grade audit) is something the Sovereign and Professional tiers must have and will pay for. The SME lite tier keeps the same policy plane and hides it; it is a distribution play, not a product play.

---

## 9. Technology stack (summary)

The companion explorer lists every component by layer with licence, hosting model and pay-as-you-go alternatives. The default open-source spine:

| Layer | Open-source default | Pay-as-you-go option |
|---|---|---|
| L0 Substrate | Kubernetes, vLLM (Apache 2.0), Ollama (MIT) for dev, PostgreSQL with pgvector, Keycloak (Apache 2.0), OpenBao (MPL 2.0) for secrets, Kata Containers for confidential VMs | Swisscom Sovereign Swiss AI Platform, Infomaniak AI, Exoscale GPU (all Swiss); Azure OpenAI Switzerland North only for de-identified work |
| L1 Ontology and policy | RDFLib or Oxigraph, Apache Jena Fuseki, OWL-RL, DPV and ODRL vocabularies, Open Policy Agent (Apache 2.0) or Cedar (Apache 2.0), OpenFGA (Apache 2.0) for ethical walls | none required |
| L2 Leak guard | Microsoft Presidio (MIT), GLiNER (Apache 2.0), spaCy (MIT), LLM Guard (MIT), NeMo Guardrails (Apache 2.0), fine-tuned Apertus 8B classifier | Private AI, Protecto, Lakera Guard, Azure AI Language PII |
| L3 Models and routing | Apertus 8B/70B (Apache 2.0), Phi-4 (MIT), Mistral Small (Apache 2.0), Gemma 3 (Gemma terms), BGE-M3 embeddings (MIT), LiteLLM (MIT) or Portkey Gateway (MIT) as router | Anthropic Claude API, OpenAI API, Google Gemini API, Mistral La Plateforme (EU), Swisscom Apertus API, Infomaniak API |
| L4 Agent runtime | LangGraph (MIT) as orchestration spine, Parlant (Apache 2.0) for customer-facing guideline-driven conversations, Pydantic AI (MIT), CaMeL reference implementation (Apache 2.0), AgentDojo (MIT) for red-teaming, MCP SDKs (MIT), gVisor or Firecracker sandboxes | LangGraph Platform, E2B cloud sandboxes |
| L5 Audit | Langfuse (MIT core), OpenTelemetry, immudb (Apache 2.0), Sigstore Rekor, ClickHouse, DeepEval, Ragas, promptfoo, Inspect | Langfuse Cloud, LangSmith, Arize |
| L6 Credentials | swiyu open-source components, walt.id (Apache 2.0), ACA-Py or Credo (Apache 2.0), Noir or Circom for ZK circuits (Circom and snarkjs are GPL-3), Hyperledger Besu or Fabric only if a consortium ledger forms; SECO, EU and OFAC lists (free), OpenSanctions (CC BY-NC, paid commercial licence) | OpenSanctions commercial API, TRM, Chainalysis |
| Documents and retrieval | Docling (MIT), Unstructured (Apache 2.0), Apache Tika, Tesseract, Qdrant (Apache 2.0), Weaviate (BSD-3), OpenSearch | Swisscom/Infomaniak embeddings APIs |
| Copilot surface | AG-UI protocol (MIT), CopilotKit (MIT) with the Copilot Runtime self-hosted in the perimeter, `copilotkit` Python middleware or `ag-ui-langgraph` for the LangGraph bridge, assistant-ui (MIT) as an alternative UI kit, parlant-chat-react for Parlant surfaces, Chainlit or Streamlit for internal tools; Open WebUI carries a custom licence since 2025 **(verify)** | CopilotKit Cloud / Intelligence (US-hosted, not used for secret data); Microsoft 365 Copilot licences where Limes is exposed through an MCP server |

### 9.1 The copilot experience: AG-UI and CopilotKit

**Principle.** Nobody switches to a "Limes portal". The relationship manager sees a sidebar in the CRM, the associate sees it in the matter workspace, the physician in the practice system, the shop owner in the webshop admin. The surface is a thin, untrusted client of the runtime; every decision still happens at the borders.

**Wire protocol: AG-UI.** The Agent-User Interaction Protocol is an open, event-based standard (MIT) developed by CopilotKit with agent-framework partners. Agents emit typed events, seventeen at the time of writing, in five groups: lifecycle (RUN_STARTED, RUN_FINISHED, RUN_ERROR, STEP_STARTED, STEP_FINISHED), text messages (TEXT_MESSAGE_START, CONTENT, END), tool calls (TOOL_CALL_START, ARGS, END, RESULT), state (STATE_SNAPSHOT, STATE_DELTA, MESSAGES_SNAPSHOT) and special events (RAW, CUSTOM). Transport is Server-Sent Events by default, with WebSockets and webhooks supported through the middleware layer. First-party integrations include LangGraph, Pydantic AI, Mastra, CrewAI, Google ADK and LlamaIndex. AG-UI is complementary to MCP (tools) and A2A (agent-to-agent), and to Google's A2UI generative-UI specification. For Limes it is the only channel between the Layer 4 runtime and any screen.

**Surface: CopilotKit.** MIT-licensed React (and Angular, mobile) components and a Copilot Runtime that Limes self-hosts inside the perimeter; the hosted CopilotKit Cloud / Intelligence service is not used. On the LangGraph side the `copilotkit` Python package (LangChain documents a `CopilotKitMiddleware`) or the `ag-ui-langgraph` integration turns a graph into an AG-UI endpoint. The capabilities that matter map onto the borders as follows **(hook names as of CopilotKit 1.x, verify against the current release)**:

- **Shared state** (`useCoAgent`, `useCoAgentStateRender`): the graph state carries a provenance label on every field; STATE_DELTA events render the passport stamps live as data crosses each border. State never carries raw CID beyond the session's need; placeholders and counts travel, names do not.
- **Human in the loop** (`useCopilotAction` with `renderAndWaitForResponse`, or the current HITL hook): a LangGraph `interrupt()` becomes an approval card with a payload preview, for example "Send this abstracted market question to a frontier API? 0 identifiers, not derived from client data." The run resumes only on the user's choice, and the choice is written to the PROV-O record.
- **Generative UI**: briefings, red-flag reports and reconciliation tables arrive as structured components, not prose to be re-parsed; the components are rendered after the Layer 2 output guard.
- **Frontend actions and readables** (`useCopilotAction`, `useCopilotReadable`): the host application can expose actions and context, but Limes treats both as untrusted input. An action still needs a Layer 1 capability token; a readable is data, never an instruction.
- **Channels**: the Channels SDK can put the same agent into Slack or Microsoft Teams (the OpenTag reference application shows the pattern) provided the runtime stays self-hosted; the hosted delivery service that CopilotKit offers is not used for secret data.

**Surface rules.** Every TEXT_MESSAGE_CONTENT chunk passes the Layer 2 output guard before it streams; re-identification happens at the edge, inside the authenticated session, never in the runtime's traces; STATE_SNAPSHOT payloads are minimised; TOOL_CALL events show the capability token id so the user can see what authority a tool ran under; CUSTOM events (`limes.egress`, `limes.blocked`) tell the user exactly what left the perimeter and why something stopped; RUN_FINISHED carries the audit record id.

**Parlant surfaces.** Customer-facing assistants keep Parlant's own open-source React widget (`parlant-chat-react`) or a custom front end on the Parlant client SDKs, with the rule that the UI displays what Parlant's session events say and never updates optimistically. Bringing Parlant sessions onto AG-UI needs a thin adapter that maps session events to AG-UI events **(to build; verify whether a native integration has appeared)**.

**Alternatives.** assistant-ui (MIT) with its `@assistant-ui/react-ag-ui` adapter if a composable, headless kit is preferred; Vercel AI SDK UI (Apache 2.0) for teams already on it; plain `@ag-ui/client` with bespoke components for the most controlled surfaces.

**Where users already live in Microsoft 365.** For law firms and in-house teams standardised on Copilot, Limes can be exposed to Copilot Studio agents as an MCP server offering governed tools (retrieve from the matter compartment, verify a citation, screen a counterparty), so the Copilot conversation happens in Microsoft's surface while data retrieval and egress remain behind the Limes borders. This is an integration pattern to validate, not a substitute for the CopilotKit surface: Microsoft's model endpoints remain US-controlled, so only de-identified or non-secret content may flow into the Copilot conversation itself.

**LangGraph or Parlant?** Both, in different places. LangGraph is the stateful, checkpointed orchestration spine for back-office and agentic workflows (onboarding, due diligence, screening, reporting) and is where the CaMeL split is implemented as graph nodes with a deterministic capability interpreter. Parlant is a guideline-driven conversational engine: behaviour is written as natural-language "when X, then Y" guidelines that the runtime matches and enforces per turn, with journeys for structured flows and explanations of why the agent said what it said. That is a strong fit for customer-facing agents in regulated settings (e-banking assistant, patient-facing scheduling, webshop service) and is consistent with the AI-first stance: guidelines are semantic, not regex. Both talk to the same policy plane (L1) and leak guard (L2). Alternatives such as Pydantic AI, CrewAI, AutoGen/AG2, Semantic Kernel, Haystack, Google ADK and the OpenAI Agents SDK are listed in the explorer with a one-line fit each.

---

## 10. Positioning, objections and go-to-market

**Positioning.** "The sovereignty control plane for Swiss AI in secrecy-bound professions": an ontology-driven policy layer plus AI-native classification plus deterministic, CaMeL-style egress and agent control plus credential-based compliance primitives. It makes any model (Apertus, on-prem Llama, or a de-identified frontier call) and any agent platform (Unique, Copilot, in-house) defensible under Art. 47, Art. 321, the FADP and FINMA 08/2024, with an audit trail regulators and supervisory commissions accept.

**Crowded versus open.** The chat and agent UI layer is crowded (Unique, Squirro, Copilot, in-house builds at Pictet and UBS; Harvey, Legora and DeepJudge in legal). The AI-security and guardrail layer is competitive globally (Lakera, Prompt Security, productised CaMeL). The open niche is the integrated policy plane wired to Swiss identity and attestation rails and offering provable information-flow control for agents. No incumbent owns that position.

**Objections and responses.**

- CISO: "another egress control?" Deterministic capability-based enforcement with provable guarantees, not a classifier.
- CDO: "do not slow our Unique or Copilot rollout." A complementary policy plane beneath existing platforms, not a competing UI.
- Compliance and FINMA-facing risk: "show me the audit trail." PROV-O records, policy-version stamping, mappings to 08/2024 and Circular 2023/1.
- Legal counsel: "does this solve the CLOUD Act and Art. 271/273?" In-country processing for secret data, de-identification across any jurisdiction boundary, BYOK/HYOK and confidential computing in the substrate, and a documented auxiliary-contract chain.
- Law-firm partners: "who is criminally liable if the layer fails?" The audit trail and the auxiliary chain are the partner's defence; the layer never makes a disclosure decision the partner cannot inspect.
- Large firms: "we already have Harvey or Copilot." Position beneath them as the policy plane that makes their use defensible.
- SMEs: "is this over-engineering for a shop?" The lite tier and the personal-fine hook; the shop never sees the ontology.
- Procurement: "why not wait for the hyperscaler sovereign cloud?" Sovereign cloud addresses hosting, not information-flow governance, and US-controlled sovereign clouds do not close the CLOUD Act gap.

**Go-to-market wedges.** Land with the leak-guarding gateway plus ontology for EAMs and small-to-mid private banks (fast, concrete value), expand to agent information-flow control, then to the law-firm pack through one or two large Zurich or Geneva firms, then to fiduciaries as the channel into SMEs. Secure an anchor partnership (SBA, SIX, Swisscom, SAV or EXPERTsuisse) early to make the ontology a de facto standard. The AMLA adviser extension is the swing factor: if it lands, lawyers and fiduciaries need KYC and sanctions tooling, and the credential layer has a concrete buyer.

---

## 11. Roadmap and gates

**Stage 1 (0 to 3 months): leak-guarding gateway and ontology core.** Build the Layer 2 gateway (Presidio plus GLiNER plus a fine-tuned SLM), a minimal ontology (DataAsset, secrecy classes, ModelEndpoint, ODRL egress policies), PROV-O logging, and a first copilot sidebar (CopilotKit over AG-UI, runtime self-hosted) that shows the passport stamps live for the RM briefing scenario. Prove that secret data never leaves the perimeter un-pseudonymised, and that the user can see it. Benchmark on real DE/FR/IT bank documents and one law-firm matter set. Gate: if AI-based classification cannot beat a strong regex baseline by a clear margin on the customer's own multilingual data, keep AI advisory and lean on deterministic recognisers.

**Stage 2 (3 to 9 months): SLM-first routing, CaMeL-style agents, law-firm pack.** Stand up local Apertus, Phi-4 and Mistral inference; implement quality-gated escalation with mandatory de-identification; wrap agents in a Privileged/Quarantined split with a deterministic capability interpreter on LangGraph; add Parlant for the first customer-facing assistant; ship matter compartments, conflict-check gate and citation verification. Gate: escalate to frontier only when the SLM tier falls below the measured quality bar and the payload is de-identified; if AgentDojo-style red-teaming shows any exfiltration path, restrict tool capabilities further.

**Stage 3 (9 to 18 months): credential primitives, professional and SME tiers, ledger only if a consortium forms.** Pilot non-PEP and sanctions-clear ZK proofs, bar-admission and consent VCs on swiyu and bLink; launch the Professional tier with fiduciary and medical packs; launch SME lite through one ERP or telco partner. Introduce a permissioned ledger only if two or more institutions commit to shared tamper-evident state with a neutral operator, and keep all personal data off-chain. Kill criterion: if the only requirement is single-institution audit integrity, a signed hash-chained log is sufficient and the ledger is dropped.

---

## 12. Risks, open questions and items to verify

- Frontier-provider retention and no-training terms are moving; contractual zero retention does not neutralise Art. 271/273 or the CLOUD Act analysis for secret data.
- No Swiss regulatory text on blockchain versus erasure; EDPB guidance is persuasive only.
- Apertus capability on banking, legal and clinical tasks in DE/FR/IT is not independently benchmarked in depth.
- No canonical Swiss data-sovereignty ontology exists; adoption needs an anchor body (SBA, SAV, EXPERTsuisse or a Swiss data-space initiative).
- ZK and VC operational maturity: proof cost, trusted setups, verifier privacy for list matching.
- Confidential-computing assurance limits on current GPUs.
- Regulatory timing: the Swiss AI implementation bill (consultation by end 2026), the AMLA adviser extension and beneficial-owner register, the e-ID rollout, the EPD revision and Justitia.Swiss phasing.
- Items to verify before external use: the Limes name against swissreg.ch and domain registries; current CopilotKit hook names and whether a native Parlant-to-AG-UI integration exists; final AMLA and transparency-register outcome and dates; the SAV's current generative-AI guidance; which Swiss firms have adopted Harvey, Legora or DeepJudge; current SME adoption figures; the licence status of Open WebUI, MinIO and Privado ID components; any Swiss court sanction for hallucinated citations; the exact Anthropic and OpenAI retention terms in force.

---

## 13. Key sources

- FINMA, press release on the AI survey, 24 April 2025; FINMA Guidance 08/2024 (18 December 2024); FINMA Circular 2023/1; FINMA Guidance 05/2025 (10 November 2025); FINMA press release on the first DLT trading facility (18 March 2025), https://www.finma.ch/en/news/2025/03/20250318-mm-dlt-handelssystem/
- Swiss Bankers Association, expert report on generative AI in Swiss banking (April 2025); SBA Cloud Guidelines (3rd edition); Digital Finance Day 2025 session on sovereign AI.
- Unique AG, Series A press release, 27 February 2025.
- Federal Council, dispatch on the Swiss Government Cloud (22 May 2024); decision on the AI regulatory approach (12 February 2025); dispatch on the Transparency of Legal Entities Act and AMLA revision (22 May 2024).
- Revised Federal Act on Data Protection (in force 1 September 2023) and Data Protection Ordinance; Swiss Criminal Code Art. 162, 271, 273, 320, 321; Banking Act Art. 47; FinIA Art. 69; BGFA Art. 12 and 13; Civil Procedure Code Art. 167a (1 January 2025); Ordinance 3 to the Labour Act Art. 26; Code of Obligations Art. 328b and 958f; AMLA Art. 8a; Embargo Act; e-ID Act (referendum 28 September 2025).
- Google DeepMind, "Defeating Prompt Injections by Design" (CaMeL), arXiv:2503.18813, v2 24 June 2025.
- Belcak et al. (NVIDIA Research), "Small Language Models are the Future of Agentic AI", arXiv:2506.02153, June 2025.
- "Open Challenges in Multi-Agent Security", arXiv:2505.02077, 2025.
- EDPB Guidelines 02/2025 on processing personal data through blockchain (draft 8 April 2025; final July 2026); Bird & Bird analysis (2026).
- zkKYC, IACR ePrint 2021/907; Open Security Architecture pattern SP-053 on zero-knowledge proofs.
- Chainalysis sanctions oracle (10 March 2022) and third-party analyses of its limits.
- W3C Data Privacy Vocabulary (DPV 2.x), ODRL 2.2, PROV-O, Verifiable Credentials; FIBO; Gaia-X and IDSA usage-control specifications.
- AG-UI protocol documentation and repository (ag-ui-protocol/ag-ui, MIT); CopilotKit repository and documentation (MIT); LangChain documentation on the CopilotKit integration (June 2026); Parlant documentation on custom front ends and the parlant-chat-react widget; assistant-ui repository (AG-UI adapter).
- ETH Zurich, EPFL and CSCS, Apertus release (2 September 2025); Swisscom Sovereign Swiss AI Platform materials.
- Reuters and national regulator statements on DeepSeek restrictions (2025); American Banker, 11 February 2025.
- French Senate hearing of Microsoft France, June 2025, as reported in Swiss legal commentary.
