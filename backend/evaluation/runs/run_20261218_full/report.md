# RAG Evaluation Report — run_20261218_full

Scored at: 2026-12-18T10:35:39.671961+00:00
Dataset questions: 452
Config: `{"chat_deployment": "gpt-5.4-mini", "embedding_deployment": "text-embedding-3-small", "api_version": "2024-10-21", "reasoning_effort": "high"}`

## (A) Overall scores

| Metric | Value |
|---|---|
| context_precision_mean | 0.187 |
| context_recall_mean | 0.992 |
| hit_rate_at_k_mean | 0.513 |
| mrr_mean | 0.480 |
| answer_correctness_mean | 0.705 |
| completeness_mean | 0.633 |
| hallucination_rate | 0.489 |
| citation_accuracy_mean | 1.000 |
| faithfulness_mean | n/a |
| answer_relevancy_mean | n/a |
| unanswerable_handled_well_rate | 1.000 |
| ambiguous_handled_well_rate | 0.938 |
| n_failures | 241 |
| api_error_rate | 0.000 |
| response_time_p95_s | 18.529 |

> Faithfulness (grounding in retrieved context) and Answer Correctness (matches verified ground truth) are reported SEPARATELY and must stay that way — a faithful answer can still be a wrong one if the retrieved context itself was wrong for the question. Likewise a high retrieval score is never, by itself, read as proof the generated answer is correct.

## Security / access-control evaluation (Step 5)

NOT APPLICABLE — this application has no authentication, user, or role layer (confirmed by inspecting app/main.py and app/db_models.py). Step 5 of the brief (unauthorized access / RBAC / cross-user isolation / document-level permissions) cannot be tested because there is nothing to test: every request currently has the same, unrestricted access to every document. This is a product gap worth flagging on its own, independent of this evaluation framework.

## (B) Category-wise breakdown

| Category | n | Context Recall | Answer Correctness | Completeness | Failures |
|---|---|---|---|---|---|
| ambiguous | 16 | n/a | n/a | n/a | 1 |
| detailed | 92 | 1.000 | 0.787 | 0.699 | 50 |
| document_specific | 81 | 1.000 | 0.609 | 0.533 | 51 |
| multi_document | 27 | 0.956 | 0.568 | 0.552 | 21 |
| multi_step | 79 | 0.987 | 0.715 | 0.590 | 57 |
| simple_factual | 96 | 0.990 | 0.721 | 0.682 | 32 |
| unanswerable | 23 | n/a | n/a | n/a | 0 |
| workflow | 38 | 1.000 | 0.745 | 0.713 | 29 |

### Unanswerable / ambiguous handling

- **unanswerable**: 23/23 handled well (1.000)
- **ambiguous**: 15/16 handled well (0.938)

## (Step 6) Performance

- Response time: mean 6.441s, p95 18.529s
- Retrieval latency: mean 0.495s
- LLM generation latency: mean 5.869s
- Tokens per query: mean 11691.009
- Estimated cost per query: $0.000 (0 unless EVAL_PROMPT_COST_PER_1K / EVAL_COMPLETION_COST_PER_1K / EVAL_EMBEDDING_COST_PER_1K env vars are set to your actual Azure contract rate — see evaluation/config.py.)
- API error rate: 0.000 (0 error(s) of 452)

## (C) Failed-question analysis

241 question(s) failed. By category: {"llm_generation": 235, "prompt": 1, "retrieval": 5}

### Q002 — llm_generation

**Question:** What is the purpose of SOP-0504 (Innovation Process)?

**Expected source:** SOP-0504 (p.1)

**Expected answer:** Seamless Integrated Innovation Process in line with Global Standard Practices.

**Generated answer:** SOP-0504 is meant to establish the process for idea generation, evaluation, funding, and implementation of innovation ideas.

**Retrieved context:** SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6

**Possible reason:** LLM-judged completeness was low (0.40): It only gives a broad paraphrase and misses the exact purpose statement from the source. It also omits the key phrasing about being seamless, integrated, and aligned with global standard practices. | 1 unsupported claim(s) flagged by the judge: includes funding as part of the SOP-0504 process

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q003 — llm_generation

**Question:** Who is the process owner for SOP-0603 (Training)?

**Expected source:** SOP-0603 (p.1)

**Expected answer:** CEO / GFH / Group Head PR / Plant HR

**Generated answer:** I could not find an explicit single process owner for SOP-0603 in the provided passages. The training steps shown assign responsibilities to Unit HRM Head, HR/Training Cell, and Manager/HR/HOD instead (SOP-0603 rev14, step 1, p.1; SOP-0603 rev14, step 4, p.1; SOP-0603 rev14, step 14, p.4).

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer directly contradicts the ground truth, which gives the process owner as CEO / GFH / Group Head PR / Plant HR. It does correctly note that the retrieved passages show various responsibilities assigned to different roles, but that is not the asked process owner. | 2 unsupported claim(s) flagged by the judge: states there is no explicit single process owner in the provided passages; states the training steps assign responsibilities to Manager/HR/HOD

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q005 — llm_generation

**Question:** Who is the process owner for SOP-0705 (Bought Out Parts Development Plan)?

**Expected source:** SOP-0705 (p.1)

**Expected answer:** Product Development Head

**Generated answer:** I could not find an explicit process owner named for SOP-0705 in the document passages provided. The workflow assigns responsibilities to several roles across the process, including Component Development, Business Material, NPC, Head Business Materials, Business Purchase, Production Engineering, and Plant Quality, but no single overall process owner is stated. (SOP-0705 rev09, step 1, p.1; SOP-0705 rev09, step 3, p.1; SOP-0705 rev09, step 7, p.1; SOP-0705 rev09, step 20, p.2; SOP-0705 rev09, step 56, p.4)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.00): The ground truth says the process owner is Product Development Head, but the generated answer incorrectly claims no explicit process owner is stated. This directly contradicts the verified answer. | 3 unsupported claim(s) flagged by the judge: states that no explicit process owner is named for SOP-0705 in the provided passages; states the workflow assigns responsibilities to roles such as Production Engineering and Plant Quality; implies the document does not state a single overall process owner

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q006 — llm_generation

**Question:** What is the SLA for raising an RFQ to a supplier after receiving the drawing, under SOP-0705?

**Expected source:** SOP-0705 (p.1)

**Expected answer:** Within 3 days.

**Generated answer:** I could not find a specific SLA time for raising an RFQ after receiving the drawing in the SOP-0705 passages provided. The process shows that component drawings are received at step 9, and the RFQ is raised later at step 18, but no time limit is stated there (SOP-0705 rev09, step 9, p.1; SOP-0705 rev09, step 18, p.2). The SOP does include an “SLA & Escalation Matrix - Component Development,” but the text shown does not list the RFQ timing itself (SOP-0705 rev09, p.10).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer does not provide the ground-truth SLA of within 3 days and instead says no specific SLA could be found. This directly contradicts the verified answer. | 3 unsupported claim(s) flagged by the judge: states that no specific SLA time could be found for raising the RFQ after receiving the drawing; implies the SOP does not state an RFQ timing limit; states the RFQ is raised at step 18 after drawings are received at step 9

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q007 — llm_generation

**Question:** What is the process owner for SOP-0722 (Supplier Upgradation)?

**Expected source:** SOP-0722 (p.1)

**Expected answer:** Business Quality Head

**Generated answer:** I could not find an explicit process owner named for SOP-0722 in the documents. The workflow assigns the Business Quality Head to steps 1–3 and the Business Materials Head / CPT to step 4, but that is a responsibility assignment rather than a stated process owner (SOP-0722 rev08, step 1, p.1; SOP-0722 rev08, step 2, p.1; SOP-0722 rev08, step 3, p.1; SOP-0722 rev08, step 4, p.1).

**Retrieved context:** SOP-0722 rev08, step 1, p.1, SOP-0722 rev08, step 2, p.1, SOP-0722 rev08, step 3, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer is mostly aligned with the available context in noting that no explicit process owner is shown in the excerpt, but it fails to give the verified ground-truth answer, which is simply 'Business Quality Head.' | 1 unsupported claim(s) flagged by the judge: states there is no explicit process owner named for SOP-0722 in the documents

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q009 — llm_generation

**Question:** Who is the process owner for SOP-702R (New Production Control - R&D)?

**Expected source:** SOP-702R (p.1)

**Expected answer:** PMT - NPC Head

**Generated answer:** I could not find an explicit statement naming a single process owner for SOP-702R in the document excerpts. The workflow instead assigns responsibilities to PMT in Step 1, PMT - NPC in Steps 4–10, and PMT NPD head in Steps 11–19. (SOP-702R rev03, step 1, p.1; SOP-702R rev03, step 4, p.1; SOP-702R rev03, step 11, p.1; SOP-702R rev03, step 19, p.2)

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer does not give the requested process owner, which is explicitly "PMT - NPC Head" in the ground truth. It also incorrectly claims the document excerpts do not contain an explicit single process owner, when the relevant process owner is supported by the source context. | 2 unsupported claim(s) flagged by the judge: states there is no explicit statement naming a single process owner in the document excerpts; says the workflow assigns responsibilities to PMT in Step 1, PMT - NPC in Steps 4–10, and PMT NPD head in Steps 11–19 as if this answers the process owner question

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q010 — llm_generation

**Question:** What is the scope of SOP-703 R (Research and Development)?

**Expected source:** SOP-703 R (p.1)

**Expected answer:** Applicable for Self/Customer driven Breakthrough/Innovative Products falling under Radical/Diversified category.

**Generated answer:** SOP-703 R covers the end-to-end research and development process for products, including both customer and self R&D products.

More specifically, it governs the workflow from the technology road map and project micro plan through information collection, benchmarking, product brief creation, concept generation, provisional patent/DR filing, customer co-development, alpha prototype development, fitment trials, zero design review, iteration, beta prototype preparation, lab validation, performance comparison, final concept/specification, management presentation, and handover. (SOP-703 R rev02, step 1, p.1; SOP-703 R rev02, steps 2-25, pp.1-3) It also applies to customer-driven and innovative products, and it includes customer-specific requirements, reference documents, risk/opportunity assessment, abbreviations, and revision history as part of the controlled SOP. (SOP-703 R rev02, p.2; SOP-703 R rev02, pp.4-7)

**Retrieved context:** SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer gestures at the right general area, but it does not state the actual scope from the ground truth and instead adds broad workflow details that are not part of the scope answer. Its wording about "end-to-end" and included sections is unsupported by the verified scope statement. | 3 unsupported claim(s) flagged by the judge: covers the end-to-end research and development process for products; governs the workflow from the technology road map and project micro plan through information collection, benchmarking, product brief creation, concept generation, provisional patent/DR filing, customer co-development, alpha prototype development, fitment trials, zero design review, iteration, beta prototype preparation, lab validation, performance comparison, final concept/specification, management presentation, and handover; includes customer-specific requirements, reference documents, risk/opportunity assessment, abbreviations, and revision history as part of the controlled SOP

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q011 — llm_generation

**Question:** Explain SOP-0501b's PPR (Preliminary Project Report) preparation step in detail.

**Expected source:** SOP-0501b (p.1)

**Expected answer:** Step 2, 'Preparation & Approval of PPR' (CSO/CEO): undertake a desktop study of investment opportunity size, seller background, asset information, market information and technology information; visit the target site physically and interact with sellers; make preliminary enquiries with customers to ensure customer alignment and support; prepare preliminary financial estimates; and prepare an overall assessment of strategic fit based on anticipated risks relating to technology, operations and customer. Output is the Project PPR, per MFM Policy-29 Annexure-I-PPR.

**Generated answer:** In SOP-0501b, the PPR step is Step 2, “Preparation & Approval Of PPR,” handled by the CSO/CEO. It takes the investment target/partner/plant location options from Step 1 as its input and produces the Project PPR. (SOP-0501b rev04, step 2, p.1)

The step prepares the PPR by doing a desktop study of the investment opportunity size, seller background, asset information, market information, and technology information. (SOP-0501b rev04, step 2, p.1)

It also requires a physical site/target visit and interaction with the sellers. (SOP-0501b rev04, step 2, p.1)

Customer alignment is checked early through preliminary enquiries with customers to confirm support. (SOP-0501b rev04, step 2, p.1)

The step then requires preliminary financial estimates and an overall assessment of strategic fit, based on anticipated risks related to technology, operations, and customers. (SOP-0501b rev04, step 2, p.1)

The PPR step references Annexure-II-DPR and leads to Step 3, the DPR preparation and approval step. (SOP-0501b rev04, step 2, p.1)

**Retrieved context:** SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states the PPR step references Annexure-II-DPR; adds a specific document citation '(SOP-0501b rev04, step 2, p.1)' that is not in the ground truth

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q012 — llm_generation

**Question:** Describe SOP-0504's idea evaluation and scoring process.

**Expected source:** SOP-0504 (p.1)

**Expected answer:** Once an idea/challenge is routed and generated (steps 5-6), the respective Functional Head approves it and the Idea Evaluation Committee evaluates it in a meeting (step 7) against checkpoints: clear & concise, usability, development time, potential, and development/implementation feasibility, using the Idea Assessment Sheet (SOP0504-F01). Based on the resulting score (step 8), low-scoring ideas are rejected or held with feedback to the initiator; medium-to-low scoring ideas are routed to the B.E.S.T./VA-VE team for implementation (per SOP 0808); medium-to-high scoring ideas continue toward business-wise technology/process/service roadmap creation.

**Generated answer:** SOP-0504 uses a committee scoring gate to screen ideas and route them based on score.

- The Idea Evaluation Committee evaluates ideas from the dashboard using the Idea Assessment Sheet (SOP0504_F01). The stated criteria are clarity, usefulness, development time, potential, and implementation feasibility, and the output is a screening scorecard or business-wise selected ideas. (SOP-0504 rev03, step 7, p.1)
- At the scoring gate, ideas are classified by acceptability. Low-scoring ideas are rejected and feedback is given to the initiator, while medium and high scoring ideas move forward. (SOP-0504 rev03, step 8, p.1)
- Medium-to-low scoring ideas are routed to the B.E.S.T / VA-TV team for implementation and tracked through the follow-up sheet / idea generation sheet. (SOP-0504 rev03, step 9, p.1)
- Medium-to-high scoring ideas move to the categorization step, where they are assigned to product, process, service, or new business model innovation. (SOP-0504 rev03, step 10, p.1)

If you want, I can also walk through the full idea flow from capture through roadmap creation.

**Retrieved context:** SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6

**Possible reason:** 2 unsupported claim(s) flagged by the judge: Medium-to-high scoring ideas move to the categorization step, where they are assigned to product, process, service, or new business model innovation.; Medium-to-low scoring ideas are routed to the B.E.S.T / VA-TV team for implementation and tracked through the follow-up sheet / idea generation sheet.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q013 — llm_generation

**Question:** Describe the four associate skill levels (L1-L4) defined in SOP-0603.

**Expected source:** SOP-0603 (p.1)

**Expected answer:** Level 1: fresh associate (untrained) who completes induction and offline training (Mindaway, company profile, system/product/process understanding, safety, quality, common rules, material flow/Kanban). Level 2: can work under supervision, offline process training targeting zero accidents, desired cycle time and rejection rate. Level 3: can work independently, with 100% cycle-time achievement and zero defects required, deployed per the On Job Training Matrix. Level 4: can do problem solving and train others (train-the-trainer), requiring at least 12 months after achieving L3, pass >=90%, 100% cycle time and zero defects — qualifies as a probable line-leader candidate.

**Generated answer:** SOP-0603 defines four associate skill levels: L1 is the fresh associate/induction level, L2 is able to work under supervision, L3 is able to work independently, and L4 can solve problems and train others (SOP-0603 rev14, step 1, p.1).

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** LLM-judged completeness was low (0.28): It covers only the headline definitions of L1-L4 and leaves out the training content, performance requirements, the 12-month requirement after L3, the pass threshold, and the probable line-leader candidate note for L4. So it is substantially incomplete relative to the ground truth.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q014 — llm_generation

**Question:** Explain SOP-0705's Gate 2 review requirements for bought out parts.

**Expected source:** SOP-0705 (p.1)

**Expected answer:** Gate 2 (steps 8-15) covers: e-component availability confirmation from suppliers; receiving component drawings and design documents and selecting suppliers by design-feasibility study; gathering DFM/DFA feedback from suppliers based on engineering inputs; developing proto parts with suppliers (if applicable) and getting NPQE approval on proto parts; sharing 'state of build' inputs with NPQE; implementing RCA actions on proto-parts issues with suppliers or in-house teams; a component capacity planning review from the supplier base (requiring the supplier's formal sign-off, SOP-711_F01); and finally Gate 2 approval via the gate review checklist.

**Generated answer:** Gate 2 in SOP-0705 comes right after the component capacity planning review from the supplier side. The Business Materials Head reviews the capacity planning sheet and shares it with NPC, and that sheet is the referenced record for this step (SOP-0705 rev09, step 14, p.1). NPC then performs the Gate 2 approval using the capacity planning sheet as the input, and the output is “Gate 2 approval” (SOP-0705 rev09, step 15, p.1). Once Gate 2 is approved, the process moves to identifying probable suppliers (SOP-0705 rev09, step 16, p.1).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.40): The answer correctly captures the capacity planning review and Gate 2 approval, but it omits most of the Gate 2 review requirements from the ground truth. It also misstates the sequence by saying Gate 2 comes right after the capacity planning review, without covering the earlier Gate 2 steps 8-13. | 2 unsupported claim(s) flagged by the judge: states Gate 2 comes right after the component capacity planning review from the supplier side; says Gate 2 approval is followed by identifying probable suppliers | Workflow step sequence check failed: The answer does not present all Gate 2 steps in order and includes a step beyond Gate 2 (identifying probable suppliers). It is therefore not a correct workflow sequence.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q015 — llm_generation

**Question:** Explain how SOP-0722 maps suppliers using the 9-box matrix.

**Expected source:** SOP-0722 (p.6)

**Expected answer:** The 9-box matrix maps each supplier on System Capability (Audit Report: Red/Yellow/Green rows) against Supplier Performance / Overall Rating (<50% Low, 50-90% Medium, >=90% High columns). Box 9 (Green capability, High performance) is 'Competent Supplier + New Business Development' (GROW); boxes 6 and 8 are also GROW; boxes 3, 4 and 5 are 'Existing Business Continuation + New Business Hold' (NBH); box 7 is 'Up-grade/Deletion + New Business Hold' (NBH); boxes 1 and 2 (Red capability) are 'Compulsory Deletion + Business Shift' (EXIT). A supplier must additionally be Green on the Safety Audit (human and fire safety) to qualify as 3G.

**Generated answer:** SOP-0722 first extracts the Business Supplier List from SAP, including details such as vendor code, name, location, buying value, and commodity, and consolidates that into one supplier list. (SOP-0722 rev08, step 1, p.1) Then the Category Head maps the BOP suppliers in a 9-box tool using group-level capability and performance ratings from the dashboard/BI data. (SOP-0722 rev08, step 2, p.1)

The 9-box outcome splits suppliers into three bands: “GROW” for the competent category, “NBH” for existing business continuation plus new business hold, and “EXIT” for the compulsory deletion category. (SOP-0722 rev08, step 2, p.1) Suppliers identified in the GROW category become the potential suppliers for up-gradation. (SOP-0722 rev08, step 2, p.1)

After that mapping, SOP-0722 sends the potential suppliers into a 3G-upgradation check, where suppliers with no performance in safety audit are considered for upgrade and competent-category suppliers may also be considered if suitable. (SOP-0722 rev08, step 3, p.1) The 3G definition is “green in system, green in performance, green in safety.” (SOP-0722 rev08, p.6)

**Retrieved context:** SOP-0722 rev08, step 1, p.1, SOP-0722 rev08, step 2, p.1, SOP-0722 rev08, step 3, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1

**Possible reason:** LLM-judged completeness was low (0.45): It includes the supplier list extraction, the 9-box mapping step, the GROW/NBH/EXIT grouping, and the later 3G check, but it leaves out the detailed mapping of boxes 1-9 to those categories and the specific supplier conditions for 3G qualification. The ground truth is much more specific than the response.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q016 — llm_generation

**Question:** Explain how SOP-702R escalates chronic delays or issues in R&D projects.

**Expected source:** SOP-702R (p.1)

**Expected answer:** Step 10: commitment rating is measured per department/function involved; chronic pending issues and delays against target dates are identified for escalation; an action plan is drawn up for timely completion; the open-issue tracker extract is used as a communication to management. For chronic issues, escalation goes to the R&D Center Head, PMT Head and CTO per the defined escalation rules; a hike in program development cost is escalated to Business Finance and the R&D Center Head. The open-issues tracker also feeds SOP-502 Management Review, and PFS Stage 2 approval is ensured after design finalization.

**Generated answer:** SOP-702R escalates delays in stages. When any activity may delay the project schedule because of an abnormality or a change in customer requirement, PMT-NPC revises the customer schedule, reschedules the related activities, escalates the delay as per escalation rules, and releases a catch-up plan to all stakeholders (SOP-702R rev03, step 7, p.1). The delay, or any other constraint affecting target dates for the MDS and micro-plans, is then recorded in review minutes, and an action plan is captured in the minutes of meeting (SOP-702R rev03, step 8, p.1). Next, PMT-NPC updates the APQP tracking sheet based on the review-meeting outputs and the actions on open issues raised by CFT members, using the Pending Point Matrix and Development Open/Pending Issues as references (SOP-702R rev03, step 9, p.1). If the issues are chronic, PMT-NPC escalates them to top management, covering chronic APQP issues, cost-change issues, and EVM gaps; the team measures commitment ratings for each department/function, identifies chronic pending issues and delays in target dates, and uses the open-issues tracker as input to management review (SOP-702R rev03, step 10, p.1).

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.58): It covers the main delay/escalation process, but it does not include the specific escalation targets for chronic issues (R&D Center Head, PMT Head, CTO) or the separate escalation of program development cost hikes to Business Finance and the R&D Center Head. It also omits the open-issues tracker feeding SOP-502 Management Review and the PFS Stage 2 approval after design finalization. | 2 unsupported claim(s) flagged by the judge: states the escalation includes EVM gaps; implies the answer gives the full chronic-issue escalation path without naming the specific recipients (R&D Center Head, PMT Head, CTO) or the separate finance escalation for cost hikes

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q017 — llm_generation

**Question:** Describe SOP-703 R's Zero Design Review and what follows it.

**Expected source:** SOP-703 R (p.2)

**Expected answer:** Step 14, 'Zero Design Review (Concept Stage)', produces an MOM of the review. From there, if the project is a customer co-development (steps A/B only followed in that case): parts may be sent to the customer for feedback on the alpha proto samples (steps 15-16); the design is then iterated based on customer inputs and the zero design review (step 17, labeled MODIFICATION), leading into design preparation for the Beta Prototype (step 18) and the final functional prototype for lab validation (step 19).

**Generated answer:** Zero Design Review is the concept-stage review owned by R&D, and its expected output is the “MOM of Zero Design Review.” (SOP-703 R rev02, step 14, p.2)

What follows is:

- If co-development with the customer is required, Marketing sends parts to the customer and then collects feedback on the alpha proto samples for concept verification. (SOP-703 R rev02, steps 15-16, p.2)
- R&D then iterates the concept based on customer inputs and the Zero Design Review, including CAD modelling, material selection, virtual simulation if needed, and electronic system/PCB design if needed. (SOP-703 R rev02, step 17, p.2)
- After that, R&D prepares the beta prototype by re-locking the final concept, BOM, and R&D PFS; builds the final functional prototype for lab validation; performs lab validation; and compares the performance results. (SOP-703 R rev02, steps 18-21, pp.2-3)
- Step 22 checks whether the trial results meet the product requirement: if OK, the flow goes to step 23 for the final specification of the concept; if NOT OK, it loops back to step 17. (SOP-703 R rev02, step 22, p.3)
- Step 23 produces the final assembly drawing and technical/business specification, step 24 presents it to management, and if step 24 is OK the process goes to step 25 for the handover meeting with Marketing for diffusion and then Finish. If step 24 is NOT OK, it goes to Presentation to Customer. (SOP-703 R rev02, steps 23-25, p.3)

**Retrieved context:** SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7

**Possible reason:** 2 unsupported claim(s) flagged by the judge: adds steps 22-25 as following Zero Design Review, which are not part of the ground truth answer; states that after step 19 the process performs lab validation and compares performance results, which is beyond the ground truth's described follow-on sequence

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q018 — llm_generation

**Question:** Explain SOP-0719's test facility setup procedure, from facility planning through installing and validating new equipment.

**Expected source:** SOP-0719 (p.1)

**Expected answer:** Step 7, Facility Planning (Laboratory): reviewing CFT-Lab/Design/PE&QA inputs and augmenting the test facility as required against environmental, vehicle-usage and customer test standards, including periodic evaluation of lab capability when new products/tests/instruments are added; output is the machines/JIGs/fixtures/mating connectors/testing accessories needed plus the test facility planning schedule. Step 8, Manufacturing, Installation & validation of test facility (Laboratory): installing the new machines/jigs/fixtures and validating the test facility (Test Facility Validation, MOM-LR-2) before the flow continues via connector A to sample receipt on page 2.

**Generated answer:** The setup begins with capacity planning: the laboratory defines its internal test scope, checks whether external labs meet ISO/IEC 17025 or a national equivalent, performs feasibility analysis for in-house testing, and budgets for new test facilities if required. (SOP-0719 rev04, step 2, p.1)

Next is facility planning. The laboratory reviews the plan with CFT-Lab, Design, P.E., and QA, and it plans augmentation of the test facility as needed for environmental, vehicle-usage, and customer test standards. It also periodically evaluates laboratory capabilities when new products are added, when new tests are needed, or when new instruments, gauges, or equipment are introduced. The planned outputs are machine/JIG/fixtures, mating connectors, and testing accessories, with SOP0718 referenced for internal laboratory requirements. (SOP-0719 rev04, step 7, p.1)

After that, the SOP moves to manufacturing, installation, and validation of the test facility, where the laboratory installs new machines, Jigs, and Fixtures, etc. (SOP-0719 rev04, step 8, p.1)

Once that is complete, the process proceeds to sample receipt for testing. (SOP-0719 rev04, step 9, p.2)

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: includes Step 2 capacity planning details as part of the setup procedure being explained; states the process proceeds to sample receipt after Step 8 without mentioning the connector A continuation

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q019 — llm_generation

**Question:** Explain SOP-0710's new-supplier technical audit process, including what happens if a supplier fails the first audit.

**Expected source:** SOP-0710 (p.1)

**Expected answer:** A CFT (including BQH, SQA, EHS Head, the concerned unit, Business/Corporate Materials) conducts the assessment per the Uno Minda 19-point supplier audit checksheet, or a CQI-based technical audit for specific commodities (plating, heat treatment, welding, molding, die casting, etc.), or a process-audit checksheet for others. If the supplier is not qualified at the first audit, it must submit an action plan with evidence within 1 month, and a re-audit is planned 3-6 months from the date of the first audit; action-plan submission is required within 15 days either way.

**Generated answer:** SOP-0710’s new-supplier technical audit is a CQI-based check for applicable components and outsourced processes, using the relevant technical audit check sheet and producing a Technical Assessment Report. After that, the supplier is informed about the on-site assessment, the audit date is aligned with the CFT, and the Vendor Vs Document Matrix is used for the evaluation and selection process. For part components, the SOP also says to conduct a supplier system audit and prepare both a supplier audit report and an action plan. (SOP-0710 rev18, step 6, p.1; SOP-0710 rev18, step 7, p.1; SOP-0710 rev18, p.1)

The evaluation step then uses the supplier audit assessment checklist, business requirement, criticality, and category-based approval criteria; where applicable, an action plan is required, and the pass criterion is at least 70% for part components and outsourced processes. The SOP says the supplier is approved only if all reports satisfy the requirement, and then the vendor code is created in SAP and the supplier is added to the approved list. (SOP-0710 rev18, step 8, p.1; SOP-0710 rev18, step 11, p.2; SOP-0710 rev18, step 12, p.2)

I could not find a separate explicit re-audit or “first audit failed” branch for the technical-audit steps. The closest control language says that if the assessment is not done properly, it can lead to selection of an incapable supplier, which is why the passing criterion is set at ≥70% for part components and outsourced processes. (SOP-0710 rev18, p.4)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.36): The answer captures that SOP-0710 uses a technical audit/checksheet approach and mentions a 70% passing criterion, but it adds several workflow details not supported by the ground truth and misses the specific first-failure remediation timeline. It also incorrectly says no explicit re-audit branch exists, contradicting the verified answer. | 7 unsupported claim(s) flagged by the judge: the audit produces a Technical Assessment Report; the supplier is informed about the on-site assessment; the audit date is aligned with the CFT

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q020 — llm_generation

**Question:** What does SOP-0711 say happens when a supplier's existing capacity does not meet requirements (the NOT OK path)?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** Business Material Head discusses capacity enhancement with the supplier regarding action to increase the number of machines (Step 4), then the supplier-wise capacity enhancement is finalized, factoring supplier performance data and investment-plan growth per GNET strategy (Step 5). PPC and Business Material then implement and monitor the enhancement plan (Step 6) — if the outcome is NG (not good), it loops back for further discussion; if OK, the capacity enhancement is completed and a revised supplier-wise capacity sheet is produced (Step 7), ending that flow.

**Generated answer:** When the capacity check is **NOT OK**, SOP-0711 sends the flow to a follow-up discussion with the supplier rather than finishing at that point. In the **annual capacity planning** branch, the Business Material Head discusses capacity enhancement with the supplier, specifically the action needed to increase the number of machines, and the output is a **gap analysis** and **MOM**. After that, the supplier-wise capacity enhancement is finalized, PPC implements and monitors the enhancement plan, and if the result is OK the process ends with “Capacity Enhancement as per requirement.” (SOP-0711 rev05, step 3, p.1; SOP-0711 rev05, step 4, p.1; SOP-0711 rev05, step 5, p.1; SOP-0711 rev05, step 6, p.1; SOP-0711 rev05, step 7, p.1)

In the **monthly capacity planning** branch, a NOT OK result moves to a discussion with the supplier regarding **temporary / permanent closure** as the action to be taken, again producing **gap analysis** and **MOM**. Then PPC implements and monitors the capacity enhancement plan, and the flow finishes with **Capacity Enhancement as per requirement** when the outcome is OK. (SOP-0711 rev05, step 9, p.1; SOP-0711 rev05, step 10, p.1; SOP-0711 rev05, step 11, p.1; SOP-0711 rev05, step 12, p.1)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** 2 unsupported claim(s) flagged by the judge: introduces a separate monthly capacity planning NOT OK path with temporary/permanent closure, which is not part of the ground-truth answer to this question; states the process ends with "Capacity Enhancement as per requirement" instead of the ground-truth detail that a revised supplier-wise capacity sheet is produced

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q022 — llm_generation

**Question:** Explain the complete workflow defined in SOP-0504 (Innovation Process).

**Expected source:** SOP-0504 (p.[1, 2])

**Expected answer:** Start -> ideas generated (1) within a business, (2) across businesses, or (3) from outside parties -> (4) classified as a challenge or an idea; challenges are (5) routed to BEST/business units then (6) worked into an idea -> (7) Idea Evaluation Committee evaluates the idea against checkpoints -> (8) scoring decision: rejected/held with feedback, medium-to-low score routed (9) to B.E.S.T./VA-VE for implementation, or medium-to-high score continues -> (10/11) classified by innovation type (product/process/service, or new business model per SOP 501) -> (12) financial feasibility & funding check (reject if not feasible) -> (15) Proof of Concept with the idea initiator (reject if not feasible) -> (14) business-wise technology/process/service roadmap creation, prioritized by an N+4-year timeline -> (16) routed by innovation type -> (17/18/19) road map prepared (manufacturing/technology/service respectively) -> (20) technology diffusion per SOP 701 -> (21) monitoring progress of all innovations -> Finish.

**Generated answer:** SOP-0504 sets out how innovation ideas are captured, screened, prioritized, developed, and monitored through to closure.

- PMT captures ideas and challenges through the Innovation Portal from internal users, cross-functional collaboration, and outside parties; the inputs include regulations, new products, cost reductions, market trends, new processes, technology trends, quality issues, customer inputs, and consultant inputs (SOP-0504 rev03, step 1, p.1; step 2, p.1; step 3, p.1).
- The combined list is classified as either a challenge or an idea. Challenges are routed to the corporate BEST team or the relevant business unit, which assigns analysis and generates solution ideas back onto the dashboard (SOP-0504 rev03, step 4, p.1; step 5, p.1; step 6, p.1).
- Ideas are evaluated by the Idea Evaluation Committee using SOP0504_F01, with criteria such as clarity, usefulness, development time, potential, and implementation feasibility. Low-scoring ideas are rejected with feedback; medium-to-low ideas are routed to B.E.S.T / VA-TV implementation; and medium-to-high ideas move to categorization (SOP-0504 rev03, step 7, p.1; step 8, p.1; step 9, p.1; step 10, p.1).
- Selected ideas are then categorized as product, process, service, or new business model innovation. Product/process/service ideas continue in the main workflow, while new business model ideas go to SOP 0501 Annexure - A (SOP-0504 rev03, step 10, p.1; step None: New Business Model Innovation, p.1; step None: SOP 0501 Annexure - A, p.1).
- For product/process/service ideas, Step 11 checks relevance and feasibility for the product, manufacturing process, or service path. Step 12 then performs financial feasibility and prioritization against the approved budget and expected functioning, and non-viable ideas are rejected with feedback (SOP-0504 rev03, step 11, p.2; step 12, p.2; step None: Reject idea and provide feedback to initiator, p.2).
- If the idea remains feasible, Step 15 carries out proof of concept with the idea owner; rejection at this stage also gives feedback if the concept is not viable (SOP-0504 rev03, step 15, p.2).
- Once viable, the idea is placed on a 1- to 4-year priority list and the business-wise technology, process, or service roadmap is created (SOP-0504 rev03, step 14, p.2).
- The idea is then routed by innovation type: process ideas go to manufacturing roadmap preparation, product ideas to technology roadmap preparation, and service ideas to service roadmap preparation (SOP-0504 rev03, step 16, p.2; step 17, p.2; step 18, p.2; step 19, p.2).
- After the relevant roadmap is prepared, technology diffusion starts under SOP 701, with tracking for patents, DFTs, new DOE, and commercialization, and PMT continues to monitor plan-versus-actual progress through the defined stages until finish (SOP-0504 rev03, step 20, p.2; step 21, p.2).

The SOP also says customer-specific requirements are reviewed every 6 months, additional CSR raised by the process owner are adopted at appropriate stages, and the customer requirement entry for this revision is Nil (SOP-0504 rev03, p.3). It includes a risk and opportunity assessment reviewed once in 12 months and performance indicators linked to MIS SOPCDM (6M wise) (SOP-0504 rev03, p.4). The main risks called out are difficulty tracking ideas held for more than five years, product leakage / early entry, and limited participation that reduces the quantity and quality of ideas (SOP-0504 rev03, p.4).

Supporting records include SOP0504_F01 Idea Assessment Sheet, SOP0504_F02 Innovative Product Canvas, SOP0504_F03 R&D New Product Green Matrix, SOP0504_F04 Services Roadmap, SOP0504-F05 Technology Roadmap, SOP0504-F06 Manufacturing Roadmap, SOP0504-F07 Technology forecasting check list, SOP0504-F08 R&D Grid Matrix Guidelines, SOP0504-F09 Product Roadmap, and SOP0504-F10 Guidelines for Idea Generation, Evaluation & Implementation; most are retained for three years and indexed soft, while SOP0504-F10 is indexed soft/hard (SOP-0504 rev03, p.3). The glossary defines PMT as Product Management Team, B.E.S.T as Business Excellence through Simple Technique, I-Meet as Innovation Meet, TRM as Technology Road Map, MRM as Manufacturing Roadmap, SRM as Service Road Map, and MIS as Minda Information Systems (SOP-0504 rev03, p.5).

**Retrieved context:** SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6

**Possible reason:** LLM-judged answer correctness was low (0.52): The generated answer captures the broad idea flow and many later-stage steps correctly, but it includes several unsupported details and some deviations from the ground truth, such as added input sources and criteria not present in the verified workflow. It also misstates or shifts some routing labels and references beyond what the ground truth supports. | 6 unsupported claim(s) flagged by the judge: captured through the Innovation Portal from internal users, cross-functional collaboration, and outside parties; inputs include regulations, new products, cost reductions, market trends, new processes, technology trends, quality issues, customer inputs, and consultant inputs; Ideas are evaluated by the Idea Evaluation Committee using SOP0504_F01, with criteria such as clarity, usefulness, development time, potential, and implementation feasibility

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q023 — llm_generation

**Question:** Walk through SOP-0603's Associate Training workflow from recruitment to Level 4 qualification.

**Expected source:** SOP-0603 (p.[1, 2])

**Expected answer:** Start -> types of training decision (Associate vs Staff) -> (1-3) recruitment of new associates per policy, preferably joining on a Monday -> (4) 2-5 day Level 1 induction/offline training at the Plant Central DOJO -> (5) L1 skill assessment (pass >=80%, retrain 3 days if failed) -> (6) Level 2 offline process training targeting zero accidents/desired cycle time/rejection rate -> (7) L2 skill assessment (pass >=80%, zero defects, zero accidents) -> (8) deployed on-job as part of Level 3 training -> (9) L3 skill assessment (zero defects, 100% cycle-time achievement) -> (10) list of L3/L4-eligible associates prepared for CTQ/multiskilling training -> (11) CTQ process/multiskilling on-job training -> (12) assessment (same criteria as L1->L2->L3) -> refresher-training planning for L3/L4 associates after 6 months -> (14) execute training plan -> (15) maintain training records -> (16) prepare list for L4 training (12+ months after L3) -> (17) L4 train-the-trainer training -> (18) L4 assessment (pass >=90%, 100% cycle time, zero defects) -> (19) qualified associate placed on the probable line-leader candidate list -> (20) monthly MIS preparation and review -> Finish.

**Generated answer:** Here’s the associate-training path from recruitment through L4.

- Recruitment: new associates are recruited as per policy, and shop-floor deployment is controlled so L1 training is completed before deployment. (SOP-0603 rev14, step 3, p.1)
- L1 training: all associates receive 2–5 days at Plant Central DOJO, covering induction topics such as office training, individual/company profile, systems, product and process, and material flow (Kanban). The inputs are the attendance sheet and skill test papers, and completion updates the skill card. (SOP-0603 rev14, step 4, p.1)
- L1 assessment: the pass mark is above 80%. The trainer, training in-charge, Plant HR, and HOD approve the result; if the associate does not qualify, L1 training is repeated for 3 days and the test is retaken. (SOP-0603 rev14, step 5, p.1)
- L2 training and assessment: Level 2 requires the minimum days set in SOP-0603-F42, with 3 days of practical training mandatory. The assessment again requires more than 80% and also checks CTQ performance, zero defects, and zero accidents where applicable. (SOP-0603 rev14, step 6, p.1; SOP-0603 rev14, step 7, p.1)
- L3 training and assessment: only on-roll/FI associates are considered for L3. They are deputed on the job, work independently under the OJT matrix, and CTQ needs at least 15 days of practical training; the assessment requires more than 80%, 100% CT achievement, zero defects, and at least 12 months after achieving L3. (SOP-0603 rev14, step 8, p.1; SOP-0603 rev14, step 9, p.1)
- CTQ/multiskilling stage: L3/L4 associates are identified for CTQ and multiskilling deployment, and the training plan is prepared for those processes. After the on-job deployment, the same style of skill assessment is used again. (SOP-0603 rev14, step 10, p.1; SOP-0603 rev14, step 11, p.1; SOP-0603 rev14, step 12, p.2)
- Refresher training: HR/in-charges collect refresher needs and place them in the annual, half-yearly, or monthly calendar, using the prior month’s backlog as input. Refresher training is for L3/L4 associates after 6 months or after the last skill update, lasts 1 day, is executed as planned, and the records are maintained. (SOP-0603 rev14, step 13, p.2; SOP-0603 rev14, step 14, p.2; SOP-0603 rev14, step 15, p.2)
- L4 planning and train-the-trainer: the L4 plan is prepared and added to the calendar based on backlog and skill status. The selected trainer is developed to guide others and support problem solving. (SOP-0603 rev14, step 16, p.2; SOP-0603 rev14, step 17, p.2)
- L4 assessment and outcome: the same assessment criteria apply, including more than 80% pass, 100% CT achievement, zero defects, and 12 months after L3. Qualified associates are then added to the probable line leader candidate list and visibly identified on the shop floor as CTQ trained. (SOP-0603 rev14, step 18, p.2; SOP-0603 rev14, step 19, p.2)

If you want, I can also turn this into a simple step-by-step flow diagram.

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** 3 unsupported claim(s) flagged by the judge: states the training plan is based on backlog and skill status; states refresher training lasts 1 day; states L4 associates are visibly identified on the shop floor as CTQ trained | Workflow step sequence check failed: The broad order is mostly correct, but it adds extra unsupported substeps and omits some required workflow items, so the sequence is not an exact match to the ground truth.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q024 — llm_generation

**Question:** Explain the complete gate-by-gate workflow defined in SOP-0705 (Bought Out Parts Development Plan).

**Expected source:** SOP-0705 (p.[1, 2, 3, 4, 5])

**Expected answer:** Gate 1 (steps 1-7): elicit component development requirement -> XYZ preparation & supplier proposal -> resource confirmation -> receive Master Development Schedule -> prepare development plan -> supplier engagement for critical/strategic components (if proto applicable) -> Gate 1 approval. Gate 2 (steps 8-15): e-component availability confirmation -> receive component drawings -> DFM/DFA feedback -> develop proto parts (if applicable) and get NPQE approval -> share state-of-build with NPQE -> implement RCA actions -> component capacity planning review -> Gate 2 approval. Gate 3 (steps 16-53, the largest stage): new supplier selection per SOP-0710 -> RFQ -> quotation -> negotiation -> supplier/commercial terms finalized -> part design review -> final drawing release -> supplier contract review -> SR1 APQP kickoff -> LOI/PO preparation -> supplier sign-off on drawings -> SR2 tool kickoff -> tool development timing chart -> tool design & manufacturing review -> tool design approval -> T0 trial readiness review -> T0 trial & sample submission -> component evaluation (OK/NG loop) -> tool trials (OK/NG loop) -> component approval (OK/NG loop) -> PO release for development-build parts -> capacity review -> NPQE-approved parts for development build -> supplier APQP report & HVPT schedule (SR3) -> packaging approval -> capacity confirmation with run-at-rate data -> risk-mitigation review -> PO release for C1/C2 builds -> costing finalization & SOP PO release -> supplier PPAP approval -> parts availability for LVPT -> LVPT build -> RCA implementation at supplier -> 100% PSQ sign-off -> parts availability for HVPT -> Gate 3 approval. Gate 4 (steps 54-58): HVPT trial -> launch quality control establishment -> DOL initiation -> parts availability for SOP handover -> Gate 4 approval. Gate 5 (steps 59-60): handover documents and lessons learnt (TGR/TGW) -> address field/customer/productionisation issues at the supplier -> Finish.

**Generated answer:** SOP-0705 governs the bought-out parts development flow from the first requirement through supplier selection, tooling, trials, PPAP, SOP handover, and final closeout.

**Gate 1 — start, need definition, and development planning.** Step 1 establishes the component development requirement from the concept design/customer requirement; step 2 prepares the development planning inputs and obtains supplier approval; step 3 confirms required resources; step 4 receives the Master Development Schedule; step 5 prepares the development plan; step 6 engages the supplier for critical/strategic components; and step 7 gives Gate 1 approval. (SOP-0705 rev09, step 1, p.1; SOP-0705 rev09, step 2, p.1; SOP-0705 rev09, step 3, p.1; SOP-0705 rev09, step 4, p.1; SOP-0705 rev09, step 5, p.1; SOP-0705 rev09, step 6, p.1; SOP-0705 rev09, step 7, p.1)

**Gate 2 — design inputs, proto build, and supplier capacity check.** After Gate 1, the flow confirms E-component availability from the supplier, receives component drawings and other design documents, collects DFM/DFA feedback, develops proto parts, shares build status with NPQE, handles NG parts, reviews component capacity planning from the supplier side, and then reaches Gate 2 approval. (SOP-0705 rev09, step 8, p.1; SOP-0705 rev09, step 9, p.1; SOP-0705 rev09, step 10, p.1; SOP-0705 rev09, step 11, p.1; SOP-0705 rev09, step 12, p.1; SOP-0705 rev09, step 13, p.1; SOP-0705 rev09, step 14, p.1; SOP-0705 rev09, step 15, p.1)

**Supplier identification, quotation, and design release.** Following Gate 2, the process identifies probable suppliers, routes new supplier evaluation/approval through SOP-0710, raises the RFQ, receives the quotation, negotiates commercial terms, finalizes the supplier and commercial terms, performs part design review, releases the final component drawing, completes supplier contract review, completes the SRT checklist, prepares and approves the LOI/PO, obtains supplier sign-off on the drawing/APQP and related documents, and completes the SR2 checklist. (SOP-0705 rev09, step 16, p.1; SOP-0705 rev09, step 17, p.1; SOP-0705 rev09, step 18, p.1; SOP-0705 rev09, step 19, p.2; SOP-0705 rev09, step 20, p.2; SOP-0705 rev09, step 21, p.2; SOP-0705 rev09, step 22, p.2; SOP-0705 rev09, step 23, p.2; SOP-0705 rev09, step 24, p.2; SOP-0705 rev09, step 25, p.2; SOP-0705 rev09, step 26, p.2; SOP-0705 rev09, step 27, p.2; SOP-0705 rev09, step 28, p.2)

**Tooling, T0 trial, and component approval.** The process then receives the tool development timing chart, reviews tool design and tool manufacturing, reviews the risk mitigation plan, and signs off MISP and quality targets; it then approves the tool design, checks tool readiness for T0, conducts the T0 trial and sample submission, evaluates the component on functional/appearance/SIR criteria, reviews tool trials, and approves the component. If the T0 result, component evaluation, or tool trial is NG, the flow loops back to the T0 trial step; if there is any deviation at approval, the follow-up sheet is updated and closed after approval. (SOP-0705 rev09, step 29, p.3; SOP-0705 rev09, step 30, p.3; SOP-0705 rev09, step 31, p.3; SOP-0705 rev09, step 32, p.3; SOP-0705 rev09, step 33, p.3; SOP-0705 rev09, step 34, p.3; SOP-0705 rev09, step 35, p.3; SOP-0705 rev09, step 36, p.3)

**Development build, APQP/HVT work, and PPAP readiness.** After component approval, the SOP releases the PO for development build parts and PTG, confirms capacity for the development build, uses NPQE-approved parts, performs actions on regular supplier issues per DVP RCA, reviews product engineering and HVT documents for PPAP approval, completes APQP review and HVT supplier sign-off, finalizes the HVPT schedule from the supplier APQP report, approves packaging of the child part and trial product, confirms trial readiness, ensures all risk mitigation actions are implemented, releases the PO for parts used for C1/C2 builds, and then approves supplier PPAP and PSW. (SOP-0705 rev09, step 37, p.3; SOP-0705 rev09, step 38, p.3; SOP-0705 rev09, step 39, p.3; SOP-0705 rev09, step 40, p.3; SOP-0705 rev09, step 41, p.3; SOP-0705 rev09, step 42, p.3; SOP-0705 rev09, step 43, p.4; SOP-0705 rev09, step 44, p.4; SOP-0705 rev09, step 45, p.4; SOP-0705 rev09, step 46, p.4; SOP-0705 rev09, step 47, p.4; SOP-0705 rev09, step 48, p.4)

**LVPT, HVPT, and Gate 3.** The SOP next checks parts availability for the LVPT build, runs LVPT, implements PQA actions at the supplier for non-conformities, checks parts availability for the HVPT build, gives Gate 3 approval, and runs HVPT using quality samples, process capability, process flow, and APQP/check-sheet review. If HVPT is NG, the flow returns to the LVPT build step. (SOP-0705 rev09, step 49, p.4; SOP-0705 rev09, step 50, p.4; SOP-0705 rev09, step 51, p.4; SOP-0705 rev09, step 52, p.4; SOP-0705 rev09, step 53, p.4; SOP-0705 rev09, step 54, p.4)

**SOP release, handover readiness, and Gate 4.** After HVPT, the SOP launches the quality control checklist for SOP supplies, reviews APQP and releases the SOP parts direct on line, confirms parts availability for the planned SOP volume and handover, and then gives Gate 4 approval. (SOP-0705 rev09, step 55, p.4; SOP-0705 rev09, step 56, p.4; SOP-0705 rev09, step 57, p.4; SOP-0705 rev09, step 58, p.5)

**Closeout and Gate 5.** The final steps are to hand over documents and update lessons learned, then address field/customer/production issues at the supplier end; the SOP also defines Gate 5 as the final approval before closeout, with issue closure/support as its input. (SOP-0705 rev09, step 59, p.5; SOP-0705 rev09, step 60, p.5; SOP-0705 rev09, p.5)

**Customer-specific requirements.** The CSR section says any additional CSR raised by the process owner shall be adopted at appropriate stages and is reviewed every 6 months. Ford requires approval from Ford Motor Company before sourcing sub-tier suppliers when the contract requires it; MSIL CE requires clear Tier-2 instruction on function and important control items, plus tool-life monitoring and assessment; QAV-HMSI requires monitoring and review of the development progress against the development plan; MSIL requires alignment to its quality assurance system, the same raw materials for samples and mass production, material test certificates, agreed raw-material sources, and vendor-plant process audits before or during FPP; MSIL CE also requires monitoring the quality and timely delivery of Tier-2 supplied parts and control of outsourced production-preparation progress and trials; TVSM requires externally provided products to align with its SQAM manual Chapter 22; and HMSI requires control plans in the sub-supplier process, conformance to drawings/specifications, and secured capacity. (SOP-0705 rev09, p.6)

**Risks and controls.** The risk matrix flags rejection because parts do not fit or function, project delay, defective flow-out to the customer, non-adherence to legal/environment requirements, incompetent people, lack of inspection knowledge, supplier parts out of spec, process capability not being achieved, supplier parts not developed on schedule, and CSR not being captured; the listed controls reference Control Plan/SQAM, the Y Part Development Micro Plan, CSR updates every 6 months, MSM quarterly updates, Training SOP-0603 and Skill upgradation SOP-0813, MIS-P/SQAM/Drawing, and SQAM-Child Part. (SOP-0705 rev09, p.7)

**Key terms used in the SOP.** The abbreviation list includes terms such as SOP, P.E, Engg., BOM, MIS-P, DFMEA, PFMEA, IQCS, QPR, SQAM, SQA, RFQ, LOI, P.O., MOM, SIR, IPP tag, PDQA, DOL, MDS, NPQE, NPC, IFC, and IIR. (SOP-0705 rev09, p.8)

If you want, I can also turn this into a compact one-page gate summary or a step-by-step checklist.

```mermaid
flowchart TD
    Start(["Start"])
    N1["1: Establish Component Development Requirement"]
    N2["2: Preparation & Supplier approval"]
    N3["3: Resource confirmation"]
    N4["4: Receipt of Master Development Schedule"]
    N5["5: Preparation of Development Plan"]
    N6["6: Supplier engagement for critical/strategic components"]
    N7["7: Gate 1 Approval"]
    N8["8: Supplier confirmation for E-component availability"]
    N9["9: Receive Component Drawing & other design documents"]
    N10["10: DFM/DFA feedback from supplier"]
    N11["11: Develop Proto parts from approved inputs"]
    N12["12: Share Status of Build / inputs to NPQE"]
    N13["13: N.G. Parts"]
    N14["14: Component Capacity Planning Review from supplier place & share wi…"]
    N15["15: Gate 2 Approval"]
    N16["16: Probable Suppliers"]
    N17["17: SOP-0710 New Supplier Evaluation Selection & Approval"]
    N18["18: Request For Quotation (RFQ) to Supplier"]
    N19["19: Receipt of Supplier Quotation"]
    N20["20: Negotiation"]
    N21["21: Finalization of Supplier & commercial terms"]
    N22["22: Part Design Review"]
    N23["23: Updating & Release of Final component drawing"]
    N24["24: Supplier Contract Review"]
    N25["25: Supplier Review (SRT) checklist"]
    N26["26: Preparation and approval of Letter of Intent (L.O.I) / Purchase O…"]
    N27["27: Supplier sign off on drawing and APQP and other related documents"]
    N28["28: Supplier Review-2 (SR2) checklist"]
    N29["29: Receipt of Tool Development Timing Chart from supplier"]
    N30["30: Tool Design and Tool Manufacturing Review / Review risk and mitig…"]
    N31["31: Approval of Tool Design"]
    N32["32: Review of Tool readiness for T0 Trial"]
    N33["33: T0 Trial and Sample submission by the supplier"]
    N34{"34: Component Evaluation"}
    N35{"35: Tool Trials"}
    N36{"36: Component Approval"}
    N37["37: Release PO for development build parts and PTG"]
    N38["38: Capacity review and confirmation"]
    N39["39: NPQE approved parts for Development Build"]
    N40["40: Perform Actions on regular supplier issues as per DVP RCA (if app…"]
    N41["41: Review product engineering, HVT and other related documents from…"]
    N42["42: APQP review and HVT supplier sign off"]
    N43["43: Supplier APQP report & finalize the HVPT schedule for SOP parts"]
    N44["44: Approval of Packaging of child part & trial product"]
    N45["45: Capacity confirmation / trial readiness"]
    N46["46: Ensure all risk mitigation actions are implemented"]
    N47["47: PO release for parts till it will be used for C1 & C2 builds"]
    N48["48: Supplier PPAP Approval"]
    N49["49: Parts availability in plant for LVPT build"]
    N50["50: LVPT build"]
    N51["51: PQA implementation at supplier for identified non-conformities"]
    N52["52: Parts availability in plant for HVPT build"]
    N53["53: Gate 3 Approval"]
    N54{"54: High Volume Production Trial (HVPT)"}
    N55["55: Launch Quality Control Checklist for SOP supplies"]
    N56["56: APQP review and Direct On Line release for SOP parts"]
    N57["57: Parts availability as per planned volume for SOP / Handover & SOP"]
    N58["58: Gate 4 Approval"]
    N59["59: Handover documents, update lessons learnt (TGM/TCR)"]
    N60["60: Addressing field customer/production issues at supplier end"]
    NGate_5_Approval["Gate 5 Approval"]
    Finish(["Finish"])
    Start --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N9
    N9 --> N10
    N10 --> N11
    N11 --> N12
    N12 --> N13
    N13 --> N14
    N14 --> N15
    N15 --> N16
    N16 --> N17
    N17 --> N18
    N18 --> N19
    N19 --> N20
    N20 --> N21
    N21 --> N22
    N22 --> N23
    N23 --> N24
    N24 --> N25
    N25 --> N26
    N26 --> N27
    N27 --> N28
    N28 --> N29
    N29 --> N30
    N30 --> N31
    N31 --> N32
    N32 --> N33
    N33 --> N34
    N34 -->|"OK"| N35
    N34 -->|"N_G"| N33
    N35 -->|"OK"| N36
    N35 -->|"N_G"| N33
    N36 -->|"OK"| N37
    N36 -->|"N_G"| N33
    N37 --> N38
    N38 --> N39
    N39 --> N40
    N40 --> N41
    N41 --> N42
    N42 --> N43
    N43 --> N44
    N44 --> N45
    N45 --> N46
    N46 --> N47
    N47 --> N48
    N48 --> N49
    N49 --> N50
    N50 --> N51
    N51 --> N52
    N52 --> N53
    N53 --> N54
    N54 -->|"OK"| N55
    N54 -->|"N_G"| N50
    N55 --> N56
    N56 --> N57
    N57 --> N58
    N58 --> N59
    N59 --> N60
    N60 --> NGate_5_Approval
    NGate_5_Approval --> Finish
```

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.42): The generated answer captures the broad overall workflow and many gate boundaries, but it introduces several unsupported details and deviates from the ground truth in multiple step descriptions. It also misstates some terms and the exact sequencing/labels of later steps, so it is only partially correct. | 11 unsupported claim(s) flagged by the judge: states step 1 starts from the concept design/customer requirement; states step 2 prepares development planning inputs and obtains supplier approval; states Gate 3 includes a 'SRT checklist' step | Workflow step sequence check failed: The answer follows the general gate order, but several steps are renamed, inserted, or shifted, and some stage contents are not aligned with the verified sequence. Because of these deviations and invented substeps, the workflow sequence is not fully correct.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q025 — llm_generation

**Question:** Explain the complete workflow defined in SOP-0710 (New Supplier Evaluation, Selection & Approval).

**Expected source:** SOP-0710 (p.[1, 2])

**Expected answer:** Start -> (1) need identification for new suppliers (triggered by e.g. customer recommendation, commercial issue, capacity shortage, business shift, quality concern, or supplier deletion) -> (2) supplier identification for selection (existing approved suppliers, data sheets, directories, customer-recommended sources, etc.) -> (3) supplier visit report / self-assessment submitted before the Gemba visit -> (4) decision: is the supplier ISO 9001/IATF16949 certified or is a roadmap available? If no roadmap, the supplier is rejected; if yes -> (5) supplier visit report assessed at Gemba (capacity/capability, quality/delivery performance, financial stability, risk to supply); if not OK the supplier is rejected -> (6) supplier technical audit for parts/components or outsourced processes (CQI-based or process-audit checksheet, or CPT for electronics) -> in parallel, 7a system audit for parts/components, 7b selection of a calibration service provider (ISO/IEC 17025-accredited), or 7c selection of a standard/catalogue/expense supplier -> (8) supplier evaluation against the passing criteria (System Audit >=70%, critical clauses >=40%, management/financials >=70%, safety & legal =100%), with fire safety, human safety and financial/legal compliance reports, and deviation routing for Green/Yellow suppliers (none allowed for Red) -> (9) costing pattern finalization through SAP -> (10) request for new vendor creation in the FIORI app, with the full supporting document set -> (11) new vendor approval by the CPO if all reports are satisfactory, creating the vendor code in SAP -> (12) addition of the new supplier to the approved supplier list -> Finish.

**Generated answer:** SOP-0710 describes how UNO Minda identifies, evaluates, approves, and onboards new suppliers.

1. The process starts when there is a need for a new supplier, which may come from customer recommendation, a customer-directed source, an existing high commercial issue, a special commodity requirement, or a future roadmap need. The Business Materials Head identifies that need against UNO Minda specified requirements using the customer need, current supplier market, business case, and future technology roadmap as inputs. (SOP-0710 rev18, step 1, p.1)

2. Next, the Business Materials Head identifies possible suppliers from sources such as the directory, internet, customer source, and business-partner references, covering direct and indirect items. (SOP-0710 rev18, step 2, p.1)

3. Each potential supplier must submit a Supplier Visit Report as a self-assessment before the Gemba visit. (SOP-0710 rev18, step 3, p.1)

4. The supplier’s ISO 9001/IATF 16949 certification status is checked next. If the supplier does not have QMS certification, it must submit a certification roadmap; if the answer is No, the supplier is rejected. (SOP-0710 rev18, step 4, p.1; SOP-0710 rev18, step 4, p.1)

5. The Business Materials Head then verifies the supplier’s self-assessment at Gemba and evaluates capability/capacity, technical credibility, quality performance, financial stability, and product conformity or uninterrupted supply. If this assessment is not satisfactory, the supplier is rejected. (SOP-0710 rev18, step 5, p.1)

6. For applicable components and outsourced processes, the Business Quality Head performs technical audits as per the relevant CQI requirements and uses the technical audit check sheet for the process/category. (SOP-0710 rev18, step 6, p.1)

7. The Category Head informs the supplier about the site assessment and aligns the audit date with the CFT, using the Vendor Vs Document Matrix for the evaluation and selection process. (SOP-0710 rev18, step 7, p.1)

8. For part components, the SOP also defines a supplier system audit step, where the supplier audit report and action plan are prepared. (SOP-0710 rev18, p.1)

9. The SOP separately defines selection of a calibration service provider and selection of a standard/catalogue expense supplier, both decided as per the Vendor Vs Document Matrix. (SOP-0710 rev18, p.1)

10. The supplier is then evaluated using the supplier audit assessment checklist. Approval is based on business requirement, criticality, and CPO approval, and the pass criterion for part components and outsourced processes is at least 70%. The evaluation references the General Purchase Agreement, Debit Policy, Code of Conduct, the CQI assessments, the New Vendor Creation Approval Form, the supplier compliance status sheet, and the Minda Specific Requirement. (SOP-0710 rev18, step 8, p.1)

11. After approval, the Business Materials Head finalizes the costing pattern through SAP according to the Corporate Materials costing norm. (SOP-0710 rev18, step 9, p.1)

12. The Business Materials Head then requests new vendor creation in SAP FIORI. For indirect parts such as packaging, capex, catalogues, and services, the Vendor Vs Document Matrix is used to determine the required documents; the New Vendor Creation Approval Form and compliance documents are attached, the SLA is 2 working days, and the records are kept for audit purpose. (SOP-0710 rev18, step 10, p.2)

13. If all reports satisfy the requirements, the Chief Purchasing Officer approves the new vendor and a vendor code is created in SAP. (SOP-0710 rev18, step 11, p.2)

14. Finally, the Business Materials Head adds the new supplier to the approved supplier list, and the process finishes. (SOP-0710 rev18, step 12, p.2)

The SOP also builds in controls for common risks: it uses NDA and Code of Conduct sign-off to address requirement-sharing concerns, on-site verification to check self-assessment accuracy, certification verification, the 70% audit criterion, fire and safety checks, multiple supplier sources, and vendor-document-matrix checks for legal/statutory compliance. (SOP-0710 rev18, p.4)

It also notes opportunities such as multi-sourcing, CQI-based process improvement, and digitalization through SAP/FIORI. (SOP-0710 rev18, p.4)

Supporting sections include reference documented information, a risk and opportunity assessment reviewed once in 12 months, risk/opportunity matrices, performance indicators tied to MIS SOPCDM (6M wise), abbreviations, and revision history. (SOP-0710 rev18, p.3; SOP-0710 rev18, p.4; SOP-0710 rev18, p.5; SOP-0710 rev18, p.6)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** 12 unsupported claim(s) flagged by the judge: states that the Business Materials Head identifies the need against UNO Minda specified requirements using the customer need, current supplier market, business case, and future technology roadmap as inputs; states the supplier identification step covers direct and indirect items and uses business-partner references; states that if the supplier’s ISO/QMS answer is No, the supplier is rejected, while the ground truth says rejection occurs if there is no roadmap | Workflow step sequence check failed: The overall sequence is mostly in the right order, but the answer inserts extra non-sequential material and splits parallel branches into apparent sequential steps. It also includes unsupported additions outside the workflow, so the sequence is not cleanly represented.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q026 — llm_generation

**Question:** Walk through the full supplier capacity planning process (both annual and monthly) in SOP-0711.

**Expected source:** SOP-0711 (p.1)

**Expected answer:** Annual planning: Start -> (1) annual purchase planning sheet for parts requirement, from budget/sales projections -> (2) compilation of supplier-wise and machine-wise capacity requirement -> (3) existing supplier capacity vs. requirement check; if OK, finish; if NOT OK -> (4) discussion with the supplier on capacity enhancement -> (5) supplier-wise finalization of the enhancement -> (6) implementation & monitoring of the enhancement plan (looping on NG) -> (7) capacity enhancement completed, revised capacity sheet issued -> Finish. Monthly planning: Start -> (8) supplier-wise and machine-wise capacity planning per the N+3-month indent -> (9) present supplier capacity vs. requirement check; if OK, finish; if NOT OK -> (10) discussion with the supplier on temporary/permanent countermeasures -> (11) implementation & monitoring of the enhancement plan (looping on NG) -> (12) capacity enhancement completed, new supplier-wise capacity sheet issued -> Finish.

**Generated answer:** SOP-0711 covers annual and monthly supplier capacity planning so Uno Minda can match projected demand to supplier and machine capacity, then close any gaps through enhancement and monitoring.

**Annual planning**
- The annual flow starts with the Business Material Head taking the strategic budget projection and customer model-wise projection from SOP-0501a, then identifying the monthly actual product volume and part requirement and creating SOP-711_F01, the supplier capacity sheet. (SOP-0711 rev05, step 1, p.1)
- Next, the Business Material Head compiles supplier-wise and machine-wise capacity requirements, updating CT, cavity count, and new machine information, and shares the annual projection with suppliers. (SOP-0711 rev05, step 2, p.1)
- The existing supplier capacity is then formally confirmed against requirements during regular supplier visits or audits; if capacity is OK, the flow goes to capacity enhancement as required, and if not OK it moves to supplier discussion for enhancement. (SOP-0711 rev05, step 3, p.1)
- If there is a capacity constraint, the Business Material Head discusses with the supplier how to increase machine capacity, and the output is gap analysis and MOM. (SOP-0711 rev05, step 4, p.1)
- Capacity enhancement is then finalized using supplier performance data and investment plan growth as per GNET Strategy, producing a capacity enhancement plan and MOM. (SOP-0711 rev05, step 5, p.1)
- PPC then implements and monitors the enhancement plan, discussing strategy and related issues with the Business Material team and tracking status vs. actual in the capacity sheet; if the result is not OK, it loops back to finalization, and if OK it moves to completion. (SOP-0711 rev05, step 6, p.1)
- The annual path ends at “Capacity Enhancement as per requirement.” (SOP-0711 rev05, step 7, p.1)

**Monthly planning**
- The monthly flow starts with PPC using SOP-0707 sales planning to prepare supplier-wise and machine-wise capacity projections, including required machines, occupancy of projection, and updated CT/cavity/new machine information. (SOP-0711 rev05, step 8, p.1)
- PPC then compares present capacity with supplier requirements, confirms capacity and requirements with the supplier, and produces the capacity sheet; if capacity is not OK, the process goes to the next discussion step, and if OK it goes to finish. (SOP-0711 rev05, step 9, p.1)
- If there is a constraint, the Business Material Head discusses temporary or permanent closure or other action to be taken, and the output is gap analysis and MOM. (SOP-0711 rev05, step 10, p.1)
- PPC then implements and monitors the enhancement plan with the Business Material team, again tracking status vs. actual and the capacity sheet; if the result is still not OK, it loops back to the discussion step, and if OK it goes to completion. (SOP-0711 rev05, step 11, p.1)
- The monthly path ends at “Capacity Enhancement as per requirement.” (SOP-0711 rev05, step 12, p.1)

**Supporting controls, records, and governance**
- The key record is SOP-711_F01, the supplier capacity sheet, which has a retention period of product life cycle plus one year and is manually indexed. (SOP-0711 rev05, p.2)
- The SOP also includes a risk and opportunity assessment reviewed once in 12 months, and performance indicators referenced to MIS SOPCDM (6M wise). (SOP-0711 rev05, p.3)
- The risk page calls out issues such as new machines/SPM with latest technology causing less capacity, wrong customer projections causing less or more material delivery, unexpected demand fluctuations causing supplier capacity shortages, delays in implementing capacity enhancement plans affecting deliveries, supplier financial constraints affecting RM/child-part purchases, and wrong projections causing under/over capacity utilization. The stated control for the projection risk is to prefer the schedule from the customer portal only. (SOP-0711 rev05, p.3)
- The opportunity page points to better supplier collaboration, long-term capacity agreements, customer-portal integration, data-driven decisions through MIS, and structured investment planning. (SOP-0711 rev05, p.3)

If you want, I can also turn this into a compact step-by-step table with the owner, input, output, and decision branch for each step.

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** 4 unsupported claim(s) flagged by the judge: adds specific revision and page citations like "SOP-0711 rev05, step 1, p.1" that are not supported by the provided ground truth or context; states the monthly discussion step involves "temporary or permanent closure" rather than countermeasures or action to be taken; adds unsupported claims about the retention period and manual indexing of SOP-711_F01 from context not asked for in the workflow answer

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q027 — llm_generation

**Question:** Explain the complete workflow defined in SOP-0719 (Laboratory Management and DVP).

**Expected source:** SOP-0719 (p.[1, 2])

**Expected answer:** Start -> (1) release of C-to-B and regular products list for the upcoming financial year -> (2) capacity planning per budget, including defining in-house vs. external lab scope (TESTING LABORATORY SCOPE, SOP0719/F08) -> (3) receipt of Master Development Schedule -> (4) receiving/reviewing product drawing & specifications -> (5) preparation of the Design Validation Plan (DVP)/Test Plan -> (6) review of DVP/Test Plan -> (7) facility planning -> (8) manufacturing, installation & validation of the test facility -> connector A -> (9) receiving samples with a Lab Test Requisition -> (10) LTR number allotment/display-board entry -> (11) marking control numbers on each sample -> (12) test planning -> (13) initial performance testing -> (14) sample validation -> (15) performance monitoring/measurement -> (16) DVP/Test Results decision: if NOT OK, a Quality Problem Report (QPR) is raised and suspected material isolated (steps 17-18) before countermeasure, re-validation and customer communication (step 19); if OK -> (17) report preparation -> layout inspection update and release of the monthly/annual testing schedule (steps 20-21) -> Finish.

**Generated answer:** SOP-0719 defines the laboratory’s product-validation flow from annual planning through testing, reporting, exception handling, and monthly schedule release. It has one path for upcoming/new development work and a separate entry point for regular/A products.

**Workflow**
- **Annual planning and lab capacity setup:** Step 1 releases the C-to-B and regular-product list for the upcoming financial year after MRSP finalization and produces the annual testing schedule. Step 2 then sets laboratory capacity against the budget, defines internal lab scope, checks external labs against ISO/IEC 17025 or a national equivalent, plans any new facilities, and considers future technology in resource planning. Step 3 receives the Master Development Schedule, releases the microplan to NPC, and turns the annual testing calendar into project planning and lab manpower planning. (SOP-0719 rev04, step 1, p.1; SOP-0719 rev04, step 2, p.1; SOP-0719 rev04, step 3, p.1)

- **Specification review and DVP/test-plan creation:** Step 4 reviews product drawings and specifications against test specifications and customer requirements. Step 5 prepares the DVP/test plan using the product spec, Minda standard, and customer requirement, including any extra test plan or fixture needs. Step 6 reviews the plan with CFT, Lab, Design, M1, CQA, and the customer, and checks feasibility against Vehicle Usage DVP and the Customer Test Standard. Step 7 plans any facility augmentation needed for environmental, vehicle-usage, and customer-test requirements, and Step 8 installs and validates the test facility. (SOP-0719 rev04, step 4, p.1; SOP-0719 rev04, step 5, p.1; SOP-0719 rev04, step 6, p.1; SOP-0719 rev04, step 7, p.1; SOP-0719 rev04, step 8, p.1)

- **Regular-product entry point:** The SOP says that for an A product, the process starts at the sample-receipt stage, and Step 9 assigns Design-to-Lab for new products and CQA/PDQA-to-Lab for regular products. Step 9 also checks sample size against the DVP and customer test standard, reviews the monthly schedule against actuals, and uses SAP job orders for both regular and new products. (SOP-0719 rev04, step None, p.1; SOP-0719 rev04, step 9, p.2)

- **Sample control and testing:** Step 10 attaches the LTR number, checks that all required documents are in place before testing, and updates the display board. Step 11 marks a control number on each sample and tracks individual LTR status. Step 12 creates the test plan in the DVP sequence and arranges mating parts. Step 13 performs initial performance testing, considering personnel qualification, materials, process instructions, and the product-vs-process parameter relationship matrix. Step 14 carries out sample validation as per the DVP and test plan, and Step 15 continues performance monitoring and measurement as per customer specification while maintaining records. (SOP-0719 rev04, step 10, p.2; SOP-0719 rev04, step 11, p.2; SOP-0719 rev04, step 12, p.2; SOP-0719 rev04, step 13, p.2; SOP-0719 rev04, step 14, p.2; SOP-0719 rev04, step 15, p.2)

- **Result decision and follow-up:** Step 16 checks whether the DVP/test results are OK, with the flow going to Step 17 if OK and to Step 20 if NOT OK. Step 17 prepares the report and includes photographs of the tested specimens with the test results. The SOP also includes a suspected-material path: Step 18 keeps suspected material separate until finalization, Step 19 informs the customer if any suspected product is shipped and creates a re-validation plan, and Step 20 performs SOP 0809 PDQA and product-layout inspection as per MISP. Step 21 then releases the monthly schedule for regular validation from the annual testing calendar and sample-submission plan, and the flow finishes there. (SOP-0719 rev04, step 16, p.2; SOP-0719 rev04, step 17, p.2; SOP-0719 rev04, step 18, p.2; SOP-0719 rev04, step 19, p.2; SOP-0719 rev04, step 20, p.2; SOP-0719 rev04, step 21, p.2)

**Supporting controls and records**
- Customer-specific requirements are reviewed once every 6 months, and any additional CSR raised is adopted by the process owner at appropriate stages. For Mahindra, the listed requirements are Process Instructions, Product v/s Process parameter relationship matrix, and a Validation report. (SOP-0719 rev04, p.3)

- The workflow is supported by the referenced records and forms, including LAB TEST REQUISITION, LAB TEST RECORD REGISTER, TEST REPORT, ANNUAL LAB TEST PLAN - Regular Products, LAB MICROPLAN, DESIGN VALIDATION PLAN, MACHINE OPERATION CARD, and TESTING LABORATORY SCOPE, with defined retention periods and soft/hard indexing. (SOP-0719 rev04, p.3)

- The risk and opportunity assessment is reviewed once every 12 months, and performance indicators are tied to MIS SOPCDM on a 6M-wise basis. (SOP-0719 rev04, p.4)

- The risks called out on the risk page include loss of time, minimum use of facility, and duplication of facility from poor resource-utilization mapping; the need to define associate qualification and skill for future technologies; missing future-technology roadmap sharing and facility-upgrade identification; unclear lab usage-charge control and cost-conflict prevention; and delays or extra cost from updated test standards and regulations. (SOP-0719 rev04, p.4)

**Key terms used in the flow**
- DVP means Design Validation plan; MDS means Master Development Schedule; QPR means Quality Problem Report; MRSP means Mid Range Sales Plan; ISO/IEC means International Organization for Standardization/International Electrotechnical Commission; CFT means Cross Functional Team; QA means Quality Assurance; SQA means Supplier Quality Assurance; Mktg. means Marketing; P.E. means Production Engineering; CQA means Customer Quality Assurance; PDQA means Pre-Dispatch Quality Audit; and Lab. means Laboratory. (SOP-0719 rev04, p.5)

- The product-status terms are defined as D, C, B, and A products: D is targeted potential business but RFQ has not been received; C is RFQ received but PFS not signed; B is PFS signed but handover to production with complete documents is not done; and A is regular production started. (SOP-0719 rev04, p.5)

If you want, I can also turn this into a step-by-step flow diagram or a shorter “new product vs regular product” summary.

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** 22 unsupported claim(s) flagged by the judge: says step 1 occurs after MRSP finalization and produces the annual testing schedule; claims step 2 checks external labs against ISO/IEC 17025 or a national equivalent; states step 3 releases the microplan to NPC and turns the annual testing calendar into project planning and lab manpower planning | Workflow step sequence check failed: The main sequence is mostly in order, but the answer introduces unsupported sub-steps and alters the decision branch at the DVP/test-results stage. Because it adds invented steps and does not preserve the workflow exactly as given, the sequence is not fully OK.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q028 — llm_generation

**Question:** Explain the complete workflow defined in SOP-0722 (Supplier Upgradation).

**Expected source:** SOP-0722 (p.1)

**Expected answer:** Start -> (1) review business supplier list, extracted from SAP (Business Quality Head) -> (2) 9-box matrix mapping of suppliers by capability and performance rating at group level (Category Head) -> (3) identification of potential suppliers for upgradation to meet 3G status; 3a) upgrade suppliers under the GROW category -> decision: is the supplier 3G? If no, consider further upgrade or rationalize per business need; if yes, the supplier can join the Excellence Program -> 3b) cluster program for excellence: new cluster formation and supplier commitment, new cluster kick-off with suppliers, cluster progress review meetings per schedule (all Category Head) -> (4) sustainability: business growth to the supplier per GNET strategy (Business Materials Head/CPT) -> Finish.

**Generated answer:** SOP-0722 defines a supplier-upgradation flow that screens the supplier base, identifies 3G candidates, develops them through an excellence/cluster program, and then sustains growth through a GNET-based final stage.

**Workflow**
1. **Review the business supplier list.** The Business Quality Head extracts the Business Supplier List from SAP, including vendor code, name, location, buying value in crores, commodity, and related details, then consolidates the supplier list. (SOP-0722 rev08, step 1, p.1)

2. **Map suppliers in the 9-box matrix.** The Category Head maps BOP suppliers using capability and performance ratings at group level, sorting them into **GROW**, **NBH**, and **EXIT** bands; the output is the potential-suppliers list for upgradation in the GROW category. (SOP-0722 rev08, step 2, p.1)

3. **Evaluate potential suppliers for 3G status.** The Business Quality Head upgrades potential suppliers toward **3G** status; suppliers with no performance in safety audit are to be upgraded, and competent-category suppliers may also be considered. The gate is a **yes/no** decision based on Top Unit vs Top Worst Supplier PPM, region-wise, and the output is the 3G supplier base. (SOP-0722 rev08, step 3, p.1)

4. **Apply the 3G decision branch.** If the supplier qualifies as a 3G supplier, it can participate in the excellence program; if the business need does not justify further action, the flow stops at “No Further Up-Grade as per Evaluation as per Business Need.” (SOP-0722 rev08, p.1)

5. **Run the Supplier Excellence Program through cluster formation.** Existing clusters are reviewed and monitored through scheduled review meetings and management review, with Gemba visits by Business Quality and cluster counsellors. New cluster programs may also be designed with MACL, CE, ACMA, etc., and supplier partners are selected based on performance, business requirement, Gemba visit findings, executive committee selection, and financial stability. (SOP-0722 rev08, p.1)

6. **Kick off and track the cluster program.** The process includes a formal kick-off meeting with the cluster partner, Uno Minda, and Knowledge, where milestones and targets are set from the pre-assessment report. Cluster progress is then reviewed through QRM/MRM meetings, action-status updates, Gemba visits, and dashboard monitoring. (SOP-0722 rev08, p.1)

7. **Move into sustainability.** The final step is **Sustainability**, owned by the Business Materials Head / CPT, where business growth to the supplier is driven as per the GNET strategy, the output is YOY growth, and the flow ends. (SOP-0722 rev08, step 4, p.1)

**Supporting sections and controls**
- The document also includes **Reference Documented Information**, a **Risk and Opportunity Assessment** reviewed once in 12 months, a **Risk Matrix**, an **Opportunity Matrix**, **Performance Indicators** linked to MIS SQPCDM (6M wise), **Abbreviations and Terminologies**, and **Revision History**. (SOP-0722 rev08, p.2-p.5)
- The main listed risks are that competitors or other customers may benefit from supplier improvements, and that suppliers may demand a price increase to keep or upgrade the organization structure; the listed controls are **NDA** and **GPA**. (SOP-0722 rev08, p.3)
- The 9-box explanation says **GROW**, **NBH**, and **EXIT** are the main bands, and **3G** means **green in system, green in performance, and green in safety**. (SOP-0722 rev08, p.6)
- The glossary defines **KPI**, **SQA**, **LTS Suppliers**, **CE**, **MOM**, **CPT**, and **GNET**, with GNET expanded as **GROW, NBH (New Business Hold), EXIT & TBD (To be Decided)**. (SOP-0722 rev08, p.4)



**Retrieved context:** SOP-0722 rev08, step 1, p.1, SOP-0722 rev08, step 2, p.1, SOP-0722 rev08, step 3, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1

**Possible reason:** 5 unsupported claim(s) flagged by the judge: states the flow includes a formal kick-off meeting with the cluster partner, Uno Minda, and Knowledge; states cluster progress is reviewed through QRM/MRM meetings, action-status updates, Gemba visits, and dashboard monitoring; states the document includes reference documented information, revision history, and a risk/opportunity section as part of the workflow

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q029 — llm_generation

**Question:** Explain the complete workflow defined in SOP-702R (New Production Control - R&D).

**Expected source:** SOP-702R (p.[1, 2])

**Expected answer:** Start (connector A) -> (1) R&D PFS approval (PMT) -> (2) PFS Stage-1 approval & XYZ components info from PMT (Gate 1) -> (4) preparation of R&D Master Development Schedule, APQP Tracking Sheet and RASI (PMT-NPC) -> (5) releasing the MDS and RASI, receiving micro-planning from stakeholders -> (6) assigning resources per the MDS in the tracking tool, and updating/reviewing the APQP tracker (Obeya management: weekly with R&D Head, monthly with CTO/CMO/MD) -> decision: could any activity delay the schedule? If yes, reschedule and release a catch-up plan, then review/follow up on it; if no -> (8) preparation of review minutes -> (9) follow-up on open issues from CFT members, revising the APQP tracker -> (10) escalation of chronic issues to top management per escalation rules, ensuring PFS Stage 2 approval -> (11) SAP-TTM001 new product development: release BOM/CAD deliverables for tool development -> (12) line trials and customer-audit coordination -> (13) coordinate sample generation and submission to the customer (Gate 3 sign-off required first) -> (14) pre-handover and handover of the new product to regular production (Gate 4 sign-off) -> (15) ensure APQP tracker activities are completed -> (16) learning and sharing (TGR/TGW/TKH) -> (17) SAP activity completion verification -> (18) updation of the C and B item list at Start of SOP -> (19) ensure PFS Stage 3 approval and Gate 5 sign-off, aligning B products with Business NPC per RASI and MDS -> connector B (end).

**Generated answer:** SOP-702R governs the R&D new production control flow from initial feasibility approval through development planning, trials, handover to regular production, SAP release checks, and alignment for the next cycle.

**Workflow**

- **Start-up and approval:** Step 1 gets the project details from the R&D team based on TRM and technology, reviews resources/prototypes/benchmarking/testing/travel/training needs, plans resources by delivery source and timing, and secures approval from the R&D Center Head. (SOP-702R rev03, step 1, p.1) Step 2 then requires Gate 1 approval by the CTO and CMO and review of the approved PFS, producing the D-C List and Approved PFS Document. (SOP-702R rev03, step 2, p.1)

- **Planning and schedule setup:** Step 4 prepares the R&D Master Development Schedule and APQP tracking sheet using feasibility studies, APQP master-level activities, and customer-specific deliverables, and creates the customer-specific development schedule for project completion. (SOP-702R rev03, step 4, p.1) Step 5 releases the MDS to CFT and applicable stakeholders and shares the required customer-development schedule and related information. (SOP-702R rev03, step 5, p.1) Step 6 receives stakeholder micro-plans, updates the APQP tracker as per the MDS, and updates the department micro schedule. (SOP-702R rev03, step 6, p.1)

- **Delay control and escalation:** Step 7 checks whether any abnormality or customer-requirement change could delay the schedule; if so, the schedule is revised, related activities are rescheduled, the delay is escalated per the escalation rules, and a catch-up plan is released to all stakeholders. (SOP-702R rev03, step 7, p.1) Step 8 records constraints or issues causing delay to MDS and micro-plan target dates in the review minutes. (SOP-702R rev03, step 8, p.1) Step 9 follows up the APQP review outputs and revises the APQP tracking sheet based on the open-issue actions from CFT members. (SOP-702R rev03, step 9, p.1) Step 10 escalates chronic APQP, cost-change, and EVM gaps to top management, including commitment ratings, chronic pending issues, delays, and the open-issues tracker. (SOP-702R rev03, step 10, p.1)

- **Development execution, trials, and customer submission:** Step 11 releases the BOM and CAD deliverables for tool development. (SOP-702R rev03, step 11, p.1) Step 12 coordinates line trials and customer audit activity with the Business ME team and supports LVPT/HVPT trial participation. (SOP-702R rev03, step 12, p.1) Step 13 coordinates sample generation and submission to the customer according to the MDS date, and produces a Part Shortage Report and New Product Production Planning output. (SOP-702R rev03, step 13, p.2) Step 14 manages pre-handover and handover to regular production: BH Gate 3 approval is required before sample generation, prototype support should use production tooling and the manufacturing process wherever possible, corrective actions from feedback must be validated and revalidated, and BH Gate 4 approval is required before the next functions start; the outputs are the customer docket and APQP tracking sheet. (SOP-702R rev03, step 14, p.2)

- **Closeout and next-cycle alignment:** Step 15 ensures the APQP-tracker activities are completed. (SOP-702R rev03, step 15, p.2) Step 16 captures learning by creating and reporting TGR and TGW and sharing TGR, TGW, and TKH. (SOP-702R rev03, step 16, p.2) Step 17 verifies SAP master data and updates costing in SAP as part of release. (SOP-702R rev03, step 17, p.2) Step 18 updates the C & A item list for SOP start/commercial release control and keeps the A/B item list aligned with product feasibility information, producing the A and B item list and Product Feasibility Sheet. (SOP-702R rev03, step 18, p.2) Step 19 requires PFS Stage 3 approval after SOP/mass production and BH Gate 5 sign-off before the next process begins, then loops the workflow back to step 1 for the next cycle. (SOP-702R rev03, step 19, p.2)

**Supporting controls in the SOP**

- The SOP includes a customer-specific requirements section reviewed once every 6 months, and any additional CSR raised by the process owner is adopted at the appropriate stages. (SOP-702R rev03, p.3)
- For rules, guidelines, and learning content, the SOP points users to the DMS Learnings Manual/Rule/Guidelines folder. (SOP-702R rev03, p.3)
- Key records include SOP0702R/F01 Master Development Schedule, SOP0702R/F01a Gate Inputs & Outputs, SOP0702R/F02 APQP Tracking Check Sheet, SOP0702R/F02a APQP & SAP Integration, SOP0702R/F03 Pre Handover Check Sheet, SOP0702R/F04 Handover Sheet, SOP0702R/F05 Pending Point Matrix, SOP0702R/F06 Development Open/Pending Issues, and SOP0702R/F07 Initial Part Identification Tag. (SOP-702R rev03, p.3) Most of the listed forms are retained for 1 year after the product’s life, while F07 is unit specific. (SOP-702R rev03, p.3)
- Performance indicators are referenced to MIS SOPCDM (6M wise). (SOP-702R rev03, p.4)

**Risks and opportunities**

- The risk matrix lists frequent product-design changes causing launch delay; development cost and time above the R&D PFS commitment causing product-cost increase and launch delay; RFQs for incubation products with new technology causing incorrect costing and possible impact on award of business; and business/R&D handover issues causing launch delay and gaps in the NPD process. (SOP-702R rev03, p.4)
- The opportunity matrix highlights structured corporate policies and guidelines for a more aligned corporate structure and easier use, and RFQs with new-technology products as a way to work on future technology and improve capability. (SOP-702R rev03, p.4)

**Key terms**

- APQP means Advanced Product Quality Planning; MDS means Master Development Schedule; NPC means New Product Control; PMT means Product Management Team; BH means Business Head; and EVM means Earn Value Management. (SOP-702R rev03, p.5)
- TGR means Things gone right, TGW means Things gone wrong, and TKH means Technical Know How. (SOP-702R rev03, p.5)
- The SOP defines D/C/B/A product states as: D = targeted potential business but RFQ not yet received; C = RFQ received but LOI not received and PFS not signed; B = LOI received and PFS signed, monitored by NPC; and A = regular production started. (SOP-702R rev03, p.5)



**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** 6 unsupported claim(s) flagged by the judge: states step 7 always escalates the delay; ground truth says escalation happens only if the schedule could be delayed, with the no-branch going to step 8; adds that step 14 requires BH Gate 3 approval before sample generation; ground truth says Gate 3 sign-off is required first, but not tied to BH in the provided workflow summary; states step 18 updates the C & A item list for SOP start/commercial release control and produces the A and B item list and Product Feasibility Sheet; ground truth only says update the C and B item list at Start of SOP

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q030 — llm_generation

**Question:** Explain the complete workflow defined in SOP-703 R (Research and Development).

**Expected source:** SOP-703 R (p.[1, 2, 3])

**Expected answer:** Start -> (1) Technology Road Map, signed by CEO/Business Head per SOP 0504 -> (2) Project Micro Plan (customer event, if applicable) -> (3) Information Collection (customer input/specs, internal CFT input, product tech study, infringement analysis, standards, market research) -> (4) Product Benchmarking (design comparison matrix, child-part comparison) -> (5) Establishing Product Requirement/Brief (appearance, fitment, function, features, performance, ergonomics, serviceability, target cost) -> (6) Concept Generation (styles/sketches/CAD mockups, R&D PFS initial stage) -> (7) DR/Patent Filing (provisional) -> (8) Presentation to customer / (9) Customer Feedback (only if co-development) -> (10) Application Engineering for Alpha prototypes (CAD modelling, material selection, BOM) -> (11) checking boundary conditions and making a B-Diagram -> (12) Alpha Proto Sample Development -> (13) Fitment & Trial -> (14) Zero Design Review (concept stage) -> connector B -> (15) send parts to customer / (16) customer feedback on alpha proto samples (only if co-development) -> (17) iteration based on customer inputs and the zero design review (modification) -> (18) design preparation for Beta Prototype -> (19) final functional prototype for lab validation -> (20) fitment trial / lab validation / field trial as required -> (21) performance result comparison (NPQE) -> decision: do trial results meet product requirements? If not OK, a QPR sheet is raised and the process loops; if OK -> (23) final specification of concept -> (24) presentation to management and to customer (looping back if not OK at either) -> (25) handover meeting with Marketing for diffusion and with Engineering for development -> End.

**Generated answer:** Purpose: To govern the R&D workflow for product development from the first technology plan through prototype validation, customer alignment, and final handover.

- The process starts with the Technology Road Map: R&D prepares it, gets it signed by the system head of the respective divisions, and aligns the design/development process with SOP 504 and the TVSM SQAM manual; this feeds the Project Micro Plan. The micro plan is for customer-driven projects and uses the Master Development Schedule and Micro Activity Schedule, including a manufacturing management plan with control items and stage objectives. (SOP-703 R rev02, step 1, p.1; SOP-703 R rev02, step 2, p.1)
- Next, R&D and Marketing collect information through a CFT approach: technology study, standards/regulations, market research, and any needed internal input, service provider, or consultant input. R&D then benchmarks the product against competitors or parallel products, including child-part comparison and stringent lab testing where needed, and freezes the product requirement/brief with Marketing, covering requirements, features, performance, safety, reliability, and target cost. (SOP-703 R rev02, step 3, p.1; SOP-703 R rev02, step 4, p.1; SOP-703 R rev02, step 5, p.1)
- R&D then creates the concept using sketches, block diagrams, photos, or preliminary digital mockups, and files provisional DR/patent work if applicable. Where co-development applies, R&D presents the technical proposal to the customer and Marketing captures feedback; the document also separately lists a customer presentation/demo activity. (SOP-703 R rev02, step 6, p.1; SOP-703 R rev02, step 7, p.1; SOP-703 R rev02, step 8, p.1; SOP-703 R rev02, step 9, p.1; SOP-703 R rev02, p.3)
- For alpha development, Application Engineering handles CAD modelling, material selection, simulation, and any needed PCB/mould/part development. R&D then checks the product boundary conditions and creates the B-diagram, develops the alpha prototype sample, performs fitment and trial checks, and holds the Zero Design Review. If required, parts are sent to the customer, customer feedback on alpha samples is collected, and R&D iterates the design based on that feedback and the review. (SOP-703 R rev02, step 10, p.2; SOP-703 R rev02, step 11, p.2; SOP-703 R rev02, step 12, p.2; SOP-703 R rev02, step 13, p.2; SOP-703 R rev02, step 14, p.2; SOP-703 R rev02, step 15, p.2; SOP-703 R rev02, step 16, p.2; SOP-703 R rev02, step 17, p.2)
- The beta phase prepares the final concept by re-locking the BOM and R&D PFS, then builds the final functional prototype for lab validation. Lab validation uses the lab request, and the process can also include fitment trial or field trial if required. NPQE compares the performance results, then checks whether trial results meet the product requirement; if they do not, the flow loops back to the iteration step. (SOP-703 R rev02, step 18, p.2; SOP-703 R rev02, step 19, p.2; SOP-703 R rev02, step 20, p.2; SOP-703 R rev02, step 21, p.3; SOP-703 R rev02, step 22, p.3; SOP-703 R rev02, step 20, p.2; SOP-703 R rev02, step 17, p.2)
- If the results are acceptable, R&D prepares the final assembly drawing, technical specification, and business specification, then presents the concept to management for demo planning. If approved, the project is handed over to Marketing for diffusion and the process finishes; the document also lists a handover meeting with Engineering for development, using the Project Handover Checklist. (SOP-703 R rev02, step 23, p.3; SOP-703 R rev02, step 24, p.3; SOP-703 R rev02, step 25, p.3; SOP-703 R rev02, step None, p.3; SOP-703 R rev02, step None, p.3)
- The workflow is supported by SOP0703R_F01, F01a, F02, F03, F04, F05, F06, F07, and F08, each retained for 3 years: Master Development Schedule, Micro Activity Schedule, Project Handover Checklist, Design Benchmark sheet, Part Comparison Sheet, Project Brief Format, Product Feasibility Sheet, Prototype development request sheet, and Prototyping fitment observation sheet. (SOP-703 R rev02, p.4)

Controls, requirements, and supporting sections:
- Customer-specific requirements are reviewed every 6 months, and any additional CSR raised is adopted by the process owner at appropriate stages; the risk/opportunity assessment is reviewed every 12 months, and performance indicators are tied to MIS SOPCDM (6M wise). (SOP-703 R rev02, p.4; SOP-703 R rev02, p.5)
- TVSM requires the design and development process to align with TVSM SQAM manual Rev-02, Chapter 09; HMSI requires a manufacturing management plan with control items/objectives and stage management; and Ford requires written Ford Engineering & STA approval for inverted-delta process FMEAs and control plans, plus written Ford Engineering approval for design-responsible parts’ design FMEAs and any revisions. (SOP-703 R rev02, p.4)
- The main risks called out are R&D product development delay, skill and training gaps, manual idea-bank tracking difficulty, PFS approval delay, and unclear DVP specification for new technology/products. The listed controls include management plan-vs-actual reviews, SOP-0603, the existing SOP-504 system, manual/Excel approvals, and lab-readiness follow-up. (SOP-703 R rev02, p.5)
- The abbreviations section defines terms such as TRM, R&D, DFM, DOE, DFMEA, FTA, TKH, MOM, CAD, PCB, BOM, RPT, IPR, PFS, NPQE, and QPR. (SOP-703 R rev02, p.6)

**Retrieved context:** SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7

**Possible reason:** LLM-judged answer correctness was low (0.58): The generated answer captures much of the overall R&D sequence, but it adds several unsupported details and deviates from the ground truth in multiple steps. It also misstates some step contents and includes extra process elements not present in the verified workflow. | 11 unsupported claim(s) flagged by the judge: states the Technology Road Map is signed by the system head of the respective divisions, not specifically the CEO/Business Head; adds alignments to SOP 504 and the TVSM SQAM manual as part of the workflow step; includes service provider or consultant input in information collection | Workflow step sequence check failed: Most major steps are in roughly the right order, but several steps include invented substeps and the final sequence is not faithful to the documented workflow. The answer also introduces extra unsupported actions and omits the exact decision-loop structure at the end.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q031 — llm_generation

**Question:** What activities should be completed before and after test facility installation in SOP-0719?

**Expected source:** SOP-0719 (p.[1, 2])

**Expected answer:** Before: facility planning (step 7) — reviewing CFT-Lab/Design/PE&QA inputs, augmenting the test facility against environmental/vehicle-usage/customer test standards, and periodically evaluating lab capability as new products/tests/instruments are added. After: the flow crosses via connector A into sample receipt and testing on page 2 — receiving samples with a Lab Test Requisition, allotting an LTR number, marking control numbers, test planning, and initial performance testing.

**Generated answer:** Before test facility installation, SOP-0719 requires facility planning: the lab reviews the plan with CFT-Lab, Design, P.E., and QA; checks augmentation needs against Environmental, Vehicle Usage, and Customer Test Standards; periodically evaluates lab capabilities when new products, tests, or instruments are added; and identifies internal laboratory requirements. The expected outputs are machine/JIG/fixtures, mating connectors, and testing accessories. (SOP-0719 rev04, step 7, p.1)

The installation/validation activity itself is then carried out for the test facility. (SOP-0719 rev04, step 8, p.1)

After installation, the process moves to receiving samples with the Test Requisition, checking sample size against the DVP and customer test standard, reviewing the monthly schedule versus actuals, and raising the SAP job order for regular and new products. (SOP-0719 rev04, step 9, p.2)

From there, the lab attaches the LTR number and updates the display board, marks control numbers on each sample, performs test planning, runs initial performance testing, validates samples, monitors performance, and then either prepares the report if results are OK or moves into the QPR/suspect-material and customer-communication path if results are not OK. (SOP-0719 rev04, steps 10–20, pp.2-3)

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states the process moves to receiving samples 'after installation' without mentioning the connector A transition from the diagram; includes 'the QPR/suspect-material and customer-communication path if results are not OK' as part of the after-installation activities, which is beyond the ground truth asked for

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q032 — llm_generation

**Question:** What documents and inputs are required before a new supplier is approved in SOP-0710, and what output is produced after approval?

**Expected source:** SOP-0710 (p.2)

**Expected answer:** Before approval (step 10): the 21-document set including the New Vendor Creation Approval Form, NDA, Supplier Visit Report, GPA, Debit Policy, Code of Conduct, SRF, MSME/GST/PAN, QMS certificate, Technical Audit, Factory License, CTO, Fire NOC, Financial Assessment Report, Legal Compliance Report, Fire/Human Safety reports and Succession Planning Status. After approval (steps 11-12): a new vendor code is created in SAP and the supplier is added to the approved supplier list.

**Generated answer:** Before a new supplier is approved, SOP-0710 requires:

- A new-supplier need based on customer requirement, current supplier market, business case, and future technology roadmap, followed by supplier identification through directory, internet, customer source, and business-partner references. (SOP-0710 rev18, step 1, p.1; step 2, p.1)
- A Supplier Visit Report / self-assessment from the supplier before the Gemba visit. (SOP-0710 rev18, step 3, p.1)
- ISO 9001/IATF 16949 certification evidence, or if the supplier is not certified, a roadmap for certification. (SOP-0710 rev18, step 4, p.1; SOP-0710 rev18, p.1)
- Gemba verification of capability/capacity, technical credibility, quality performance, financial stability, product conformity, and uninterrupted supply. (SOP-0710 rev18, step 5, p.1)
- Technical audits/check sheets for the applicable CQI systems, plus audit communication aligned with the Vendor Vs Document Matrix. (SOP-0710 rev18, step 6, p.1; step 7, p.1)
- A Supplier Evaluation Checklist sheet and supporting approval documents: General Purchase Agreement, Debit Policy - Suppliers, Code of Conduct, New Vendor Creation Approval Form, Supplier Relevant Documents Compliance Status : New Supplier Onboarding, and Minda Specific Requirement; the costing pattern is finalized in SAP from the costing norms before approval. (SOP-0710 rev18, step 8, p.1; step 9, p.2; SOP-0710 rev18, p.3)
- For the SAP vendor-creation request, the New Vendor Creation Approval Form and related supplier compliance documents for onboarding are attached. (SOP-0710 rev18, step 10, p.2)

After approval, the CPO approves the supplier if all reports satisfy the requirement, the New Vendor code is created in SAP, and the supplier is added to the approved supplier list. (SOP-0710 rev18, step 11, p.2; step 12, p.2)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.42): The answer captures the general workflow and the post-approval result correctly, but it does not match the ground truth's specific required pre-approval document set. It also introduces several extra upstream process steps that are not part of the asked approval-input set. | 5 unsupported claim(s) flagged by the judge: includes customer requirement, current supplier market, business case, and future technology roadmap as required pre-approval inputs; requires supplier identification through directory, internet, customer source, and business-partner references before approval; requires Gemba verification of capability/capacity, technical credibility, quality performance, financial stability, product conformity, and uninterrupted supply as a pre-approval input

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q033 — llm_generation

**Question:** What happens before a supplier's capacity is confirmed in SOP-0711's monthly planning, and what happens afterward if a gap is found?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** Before: supplier-wise and machine-wise capacity planning is done per the N+3-month indent (step 8), covering supplier-wise capacity requirements, number of machines required, accuracy of projections, and updated cycle-time/cavity/machine info. Afterward, if present supplier capacity vs. requirement is NOT OK: a discussion is held with the supplier on temporary and permanent countermeasures (step 10), followed by implementation and monitoring of the capacity-enhancement plan (step 11, looping if NG) and finally the enhancement as per requirement with a new supplier-wise capacity sheet (step 12).

**Generated answer:** Before capacity is confirmed, PPC prepares supplier-wise and machine-wise capacity projections from SOP-0707 sales planning input, including updated CT, number of cavities, and new machines, to produce supplier-wise and machine-wise requirements. (SOP-0711 rev05, step 8, p.1)

After that, the process compares present capacity against supplier requirements and seeks formal confirmation from the supplier on capacity and requirements. If the comparison is not OK, the flow goes to discussion with the supplier about temporary/permanent closure, then gap analysis and MOM, followed by implementation and monitoring of the capacity enhancement plan, and then capacity enhancement as required. (SOP-0711 rev05, step 9, p.1; SOP-0711 rev05, step 10, p.1; SOP-0711 rev05, step 11, p.1; SOP-0711 rev05, step 12, p.1)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** 2 unsupported claim(s) flagged by the judge: describes the after-not-OK branch as discussion about temporary/permanent closure, which is not the ground truth wording for SOP-0711's monthly planning; states the pre-confirmation step is driven by SOP-0707 sales planning input, which is not supported by the provided ground truth for this question

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q034 — llm_generation

**Question:** In SOP-0504, what must happen before an idea reaches the roadmap-creation stage, and what happens after the roadmap is created?

**Expected source:** SOP-0504 (p.[1, 2])

**Expected answer:** Before: the idea must pass the Idea Evaluation Committee's scoring (step 7-8) as medium-to-high, be classified by innovation type (product/process/service vs new business model, steps 10-11), and pass both a financial feasibility/funding check (step 12) and a Proof of Concept review with the idea initiator (step 15) — rejected at either stage if not feasible. After: step 14 creates the business-wise Technology, Process & Service Roadmap (placed on an N+4-year timeline by priority), which is then routed by innovation type (step 16) into manufacturing-roadmap, technology-roadmap, or service-roadmap development (steps 17-19), followed by technology diffusion (step 20) and ongoing progress monitoring (step 21).

**Generated answer:** Before an idea reaches the roadmap-creation stage, it is first captured in the innovation portal through internal collaboration, cross-pollination, or external sources, then classified as an idea or a challenge. Challenges are routed to the corporate BEST team or the relevant business unit for analysis and idea generation, while ideas go to committee evaluation using the Idea Assessment Sheet (SOP-0504 rev03, step 1, p.1; step 2, p.1; step 3, p.1; step 4, p.1; step 5, p.1; step 6, p.1; step 7, p.1). The committee then scores the idea; low-scoring ideas are rejected with feedback, and medium/high-scoring ideas are categorized into product/process/service or new business-model routes (SOP-0504 rev03, step 8, p.1; step 10, p.1). For the product/process/service path, the idea is checked for relevance and feasibility, then financially assessed and prioritized, and only feasible ideas proceed through proof of concept before the business-wise Technology, Process & Service Roadmap is created (SOP-0504 rev03, step 11, p.2; step 12, p.2; step 15, p.2; step 14, p.2).

After the roadmap is created, the innovation is routed according to type for manufacturing, technology, or service roadmap preparation (SOP-0504 rev03, step 16, p.2; step 17, p.2; step 18, p.2; step 19, p.2). Then the roadmap is diffused, with tracking for patents, DFTs, and new technology commercialization, and progress is monitored by reviewing plan versus actual at all defined stages until finish (SOP-0504 rev03, step 20, p.2; step 21, p.2).

**Retrieved context:** SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6

**Possible reason:** 4 unsupported claim(s) flagged by the judge: says the idea is first captured in the innovation portal through internal collaboration, cross-pollination, or external sources before reaching the roadmap stage; says challenges are routed to the corporate BEST team or the relevant business unit for analysis and idea generation as a required pre-roadmap step; mentions a separate check for relevance before the financial assessment

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q035 — llm_generation

**Question:** What must be completed before an associate is nominated for CTQ/multiskilling training in SOP-0603, and what is required after qualifying?

**Expected source:** SOP-0603 (p.1)

**Expected answer:** Before: the associate must already be L3 or L4 qualified — only L3/L4 associates are eligible for deployment at CTQ and multiskilling processes (step 10); CTQ processes are identified via PFMEA and linked to the Control Plan (per SOP 0803 Annx-01), and a group leader recommends the associate based on the skill-matrix sheet, with at least 3 months since the last special-skill update. After: CTQ process/multiskilling training (minimum 15 days practical training) is delivered (step 11) and assessed (step 12) using the same criteria as L1->L2->L3, updating the skill card and the CTQ Process Trained Associates Matrix.

**Generated answer:** Before an associate is nominated for CTQ/multiskilling, the SOP requires the prior skill assessment to be completed and passed: the criteria are pass above 80%, CT achievement 100%, zero defects, and at least 12 months after achieving L3; the CTQ/multiskilling pool is for L3/L4 associates. (SOP-0603 rev14, step 9, p.1; SOP-0603 rev14, step 10, p.1; SOP-0603 rev14, step 18, p.2)

After qualifying, the associate is deputed on the job as part of the CTQ process/multiskilling, with training days planned per the On Job Training Matrix, and a minimum of 15 days is mandatory for CTQ. (SOP-0603 rev14, step 11, p.1; SOP-0603 rev14, step 13, p.1)

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It covers the level requirement, assessment criteria, and the post-qualification CTQ deployment/training duration, but not every distinct fact in the ground truth. It omits the recommendation process, the skill-matrix basis, the 3-month timing condition, and the explicit update of the skill card and CTQ Process Trained Associates Matrix after qualifying. | 4 unsupported claim(s) flagged by the judge: states the prior skill assessment must be completed before nomination; states the ground truth requires pass above 80%, CT achievement 100%, zero defects, and at least 12 months after achieving L3; states the associate is deputed on the job as part of the CTQ process/multiskilling after qualifying

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q036 — llm_generation

**Question:** What must be completed in SOP-0705 before a component moves to HVPT (High Volume Production Trial), and what happens if HVPT fails?

**Expected source:** SOP-0705 (p.[3, 4])

**Expected answer:** Before HVPT: supplier APQP report and HVPT schedule finalized with suppliers and NPQE (SR3, step 42-43), packaging approval, capacity confirmation with run-at-rate data, risk-mitigation review, PO release for development-build parts and FTG, supplier PPAP approval, parts availability in plant for LVPT, the LVPT build itself, RCA implementation at the supplier for identified non-conformances, 100% PSQ sign-off, and parts availability in plant for HVPT, followed by Gate 3 approval. After HVPT: the component-evaluation and related quality checks determine pass/fail via OK/NG decision diamonds (component evaluation, tool trials, component approval) earlier in Gate 3 — any NG result loops back for correction before HVPT can proceed; a passing HVPT (meeting qualified cycle time, PPM targets, process capability, PQCS requirements, trained operators, and packaging standard) leads into launch quality control establishment and DOL initiation (Gate 4).

**Generated answer:** Before a component moves to HVPT, the process requires completion of supplier APQP review and HVT supplier sign-off, finalization of the HVPT schedule, packaging approval, trial-readiness confirmation, implementation of all risk-mitigation actions, release of the PO for parts used for C1 and C2 builds, supplier PPAP approval, parts availability in plant for LVPT and then HVPT builds, and Gate 3 approval for HVPT readiness. (SOP-0705 rev09, steps 42–53, pp.3–4)

If HVPT fails, the flow returns to the LVPT build step and repeats from there rather than moving forward. (SOP-0705 rev09, step 54, p.4)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.55): The answer covers many of the headline prerequisites but does not include every distinct fact in the ground truth. It also simplifies the failure path to a return to LVPT only, missing the ground-truth detail that HVPT is an OK/NG decision and that an NG result loops back for correction before HVPT can proceed. | 2 unsupported claim(s) flagged by the judge: mentions 'HVT supplier sign-off,' which is not supported by the ground truth or retrieved context; states that HVPT failure returns to the LVPT build step rather than describing the ground-truth NG loopback for correction | Workflow step sequence check failed: The sequence is not fully correct because it substitutes an unsupported step and omits several required prerequisite steps before HVPT. The failure-path description is also not aligned with the provided workflow, which specifies an NG loopback for correction rather than simply returning to LVPT.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q038 — llm_generation

**Question:** What must happen before SOP-702R's Gate 4 handover of a new product, and what follows the handover?

**Expected source:** SOP-702R (p.2)

**Expected answer:** Before Gate 4 handover (step 14): Gate 3 sign-off must be secured first (step 13), sample generation/submission to the customer must be coordinated with required inputs from ME, NPQE, PPC, Component Development, Production and Design, and corrective actions/revalidation from customer feedback must be addressed. After handover: the APQP tracker activities are confirmed complete (step 15), learnings are captured and shared as TGR/TGW/TKH (step 16), SAP activity completion is verified including master-data/costing updates (step 17), and the C/B item list is updated at Start of SOP (step 18) before final PFS Stage 3 and Gate 5 sign-off (step 19).

**Generated answer:** Before the Gate 4 handover, the process requires BH Gate 3 sign-off before sample generation starts, uses production tooling and the manufacturing process where possible if the customer needs prototype support, and validates and revalidates any corrective actions taken from feedback; Gate 4 sign-off by BH is then required before moving to Sales Planning, Manufacturing & Logistics. (SOP-702R rev03, step 14, p.2)

After the handover, the next step is to ensure the APQP tracker activities are completed by finishing the activities listed in the APQP tracker. (SOP-702R rev03, step 15, p.2)

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.36): It covers the Gate 3 sign-off, prototype-support/tooling note, corrective action validation, and APQP tracker completion, but it leaves out the remaining post-handover steps: learning/share TGR-TGW-TKH, SAP master data/costing verification, C/B item list update at Start of SOP, and final PFS Stage 3/Gate 5 sign-off. So it includes only some of the ground truth facts. | 1 unsupported claim(s) flagged by the judge: states Gate 4 sign-off by BH is required before moving to Sales Planning, Manufacturing & Logistics as part of the handover requirement

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q039 — llm_generation

**Question:** Explain the workflow of document SOP-0501b.

**Expected source:** SOP-0501b (p.1)

**Expected answer:** Same as Q021 — a 3-step flow: identify the investment opportunity, prepare and approve the PPR, then prepare and approve the DPR, before stopping.

**Generated answer:** SOP-0501b is the investment process for UNO Minda. It moves an investment opportunity from initial screening through PPR and DPR preparation/approval, and then the workflow stops.

- **Step 1: Identify investment opportunity.** The CSO identifies and appoints suitable advisors in target regions, surveys the market with advisors/agents, and shortlists suitable opportunities. The inputs are the Investment Charter and new plants as per the manufacturing roadmap, and the output is investment target / partner / plant location options. (SOP-0501b rev04, step 1, p.1)
- **Step 2: Prepare and approve the PPR.** The CSO/CEO performs a desktop study of the opportunity size, seller background, asset information, market information, and technology information; visits the site and interacts with sellers; makes preliminary enquiries with customers to check alignment and support; prepares preliminary financial estimates; and assesses strategic fit against risks related to technology, operations, and customers. This produces the **Project PPR**. (SOP-0501b rev04, step 2, p.1)
- **Step 3: Prepare and approve the DPR.** The CSO/CEO carries out detailed diligence on plant and equipment quality, manpower capabilities, reputation and future business potential, supply chain and sourcing diligence for QCDD performance, and taxation/legal issues including incentives and subsidies. Then the team prepares detailed 6M, E&T, and IT resource plans, including the sales plan, production roadmap, investment estimates including future capex, and the operations plan with direct and indirect expenses, and integrates everything into the **Project DPR**. After this step, the flow goes to **Stop**. (SOP-0501b rev04, step 3, p.1)

The document also includes the supporting records and controls used in the process: reference documented information, risk and opportunity assessment, risk matrix, opportunity matrix, performance indicators linked to MIS SOPCDM (6M wise), abbreviations/terminologies, and revision history. (SOP-0501b rev04, p.2; SOP-0501b rev04, p.3; SOP-0501b rev04, p.4; SOP-0501b rev04, p.5)

The reference records listed for the workflow include the Technology Roadmap, Annexure I PPR, Annexure-II-DPR, and the DPR index sheets. The DPR index has a retention period of 3 years and is manually indexed. (SOP-0501b rev04, p.2)

The main risks called out are that if the investment does not perform as planned, group PBT and ROCE can fall, which can lead to loss of shareholder value and erosion of reputation. (SOP-0501b rev04, p.3)

**Retrieved context:** SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states the document is the investment process for UNO Minda; mentions abbreviations/terminologies and revision history as supporting records in the document

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q040 — llm_generation

**Question:** What is SOP504 about?

**Expected source:** SOP-0504 (p.1)

**Expected answer:** Same as Q002/Q022 — SOP-0504 (Innovation Process) defines the end-to-end process for generating, evaluating, funding, developing and diffusing new ideas and challenges across product, process, service and new-business-model categories.

**Generated answer:** SOP-0504 is the Innovation Process SOP.

In rev03, it was simplified; turtle diagrams were removed; purpose, scope, and process owner details were moved to the PFD; performance indicators were re-linked with SOPCDM MIS (6M wise); and the sheets were re-sequenced as PFD, References, ROA, Abbreviations, and Revision History. (SOP-0504 rev03, p.6)

The revision history also notes a May 2024 PFD update aligned to the latest OBT 2.0 changes in input/output, responsibility, and activity description. (SOP-0504 rev03, p.6)

**Retrieved context:** SOP-0504 rev03, step 20, p.2, SOP-0504 rev03, step 17, p.2, SOP-0504 rev03, step 19, p.2, SOP-0504 rev03, step 9, p.1, SOP-702R rev03, p.6, SOP-0504 rev03, p.5

**Possible reason:** LLM-judged completeness was low (0.45): It covers only the document title and revision-history updates, but omits the core functional description from the ground truth about what the SOP actually does. So it includes some correct facts, but not all distinct facts in the verified answer.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q041 — llm_generation

**Question:** Explain the workflow of document 603.

**Expected source:** SOP-0603 (p.[1, 2, 3, 4])

**Expected answer:** Refers to SOP-0603 (Training) — see Q023 for the Associate Training flow and Q012 (notes)/the document itself for the parallel Staff Training flow (role-wise skill identification via FSDC/PMS -> training needs identification -> calendar preparation -> internal/external trainer selection -> training delivery -> effectiveness evaluation after 3 months -> FSDC/calendar update).

**Generated answer:** I couldn’t find the full step-by-step training workflow for SOP-0603 in the documents I can cite here.

What I can confirm is that revision 09 simplified the SOP, removed the Turtle diagram, moved the purpose/scope/process-owner details from Turtle to PFD, moved guidelines/rules to the DMS learning folder, and re-sequenced the sheets to 1) PFD, 2) References, 3) ROA, 4) Abbreviations, and 5) Revision History (SOP-0603 rev14, p.9).

The revision history also lists supporting records/forms for the training process, including the welcome mailer, standardized welcome kit, Parichay, product knowledge skill test sheet for assembly operators, buddy checklist, buddy feedback questionnaire, and the 30/60/90-day plus manager’s 90-day questionnaires (SOP-0603 rev14, p.8-9).

If you want, I can help summarize just the records and forms that are named for SOP-0603, but I can’t reconstruct the actual workflow steps from the material provided.

**Retrieved context:** SOP-0710 rev18, p.7, SOP-702R rev03, p.6, SOP-0603 rev14, p.9, SOP-0603 rev14, p.9, SOP-0603 rev14, p.9, SOP-0603 rev14, p.9

**Possible reason:** LLM-judged answer correctness was low (0.18): The generated answer is mostly a disclaimer and includes some accurate statements about revision 09 and listed forms, but it does not answer the requested workflow from the ground truth. It also relies on unsupported specifics about sheet order and revision page references that are not in the verified answer or retrieved context. | 3 unsupported claim(s) flagged by the judge: states the SOP was re-sequenced to 1) PFD, 2) References, 3) ROA, 4) Abbreviations, and 5) Revision History; states the revision history lists the welcome mailer, standardized welcome kit, Parichay, product knowledge skill test sheet, buddy checklist, buddy feedback questionnaire, and 30/60/90-day plus manager’s 90-day questionnaires as supporting records/forms for the training process; states these details are from SOP-0603 rev14, p.8-9

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q042 — llm_generation

**Question:** What does SOP-705 cover and who owns the process?

**Expected source:** SOP-0705 (p.1)

**Expected answer:** SOP-0705 (Bought Out Parts Development Plan) covers the end-to-end development of bought-out parts, from component-development requirement through supplier selection, design review, tooling, trials, PPAP, and launch into production (SOP), across 5 gates. The process owner is the Product Development Head.

**Generated answer:** I could not find a passage that names the process owner. SOP-0705 is the Bought Out Parts Development Plan, and the passages I can see show it was updated for OBT 2.0/adequacy input-output, responsibility, and description of activity, with the SOP sections re-sequenced to include PFD, references, ROA, abbreviations, revision history, and SLA (SOP-0705 rev09, p.9).

**Retrieved context:** SOP-0504 rev03, step 17, p.2, SOP-0504 rev03, step 20, p.2, SOP-0504 rev03, step 19, p.2, SOP-0504 rev03, step 9, p.1, SOP-702R rev03, p.6, SOP-0705 rev09, step 21, p.2

**Possible reason:** LLM-judged answer correctness was low (0.35): The answer correctly identifies SOP-0705 as the Bought Out Parts Development Plan, but it does not answer what the SOP covers in substantive terms and it fails to identify the process owner. It also leans on update-history details rather than the scope described in the ground truth. | 2 unsupported claim(s) flagged by the judge: states the SOP was updated for OBT 2.0/adequacy input-output, responsibility, and description of activity; states the SOP sections were re-sequenced to include PFD, references, ROA, abbreviations, revision history, and SLA

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q043 — llm_generation

**Question:** Summarize sop0710.

**Expected source:** SOP-0710 (p.1)

**Expected answer:** Same as Q028/Q025 — SOP-0710 (New Supplier Evaluation, Selection & Approval) covers identifying, evaluating, selecting and approving suppliers for Direct/In-direct/Services/Capex supply, from need identification through Gemba visit, technical/system audit, costing, and SAP vendor-code creation. Process owner: Chief Purchasing Officer (CPO).

**Generated answer:** **Purpose:** SOP-0710 defines how Uno Minda identifies, evaluates, approves, and onboards new suppliers.

- The process starts when the Business Materials Head identifies a need for a new supplier from a customer recommendation, customer-directed source, high commercial issue, special commodity requirement, or future roadmap need; supplier sources are then found through directories, the internet, customer sources, and business-partner references. (SOP-0710 rev18, step 1, p.1; SOP-0710 rev18, step 2, p.1)
- The supplier then submits a self-assessment/visit report, after which the ISO 9001/IATF 16949 certification status is checked; if the supplier has no QMS certification, a certification roadmap is required, and the no path rejects the supplier. The supplier is then verified at Gemba for capability/capacity, technical credibility, quality performance, financial stability, and product conformity/uninterrupted supply. (SOP-0710 rev18, step 3, p.1; SOP-0710 rev18, step 4, p.1; SOP-0710 rev18, step 5, p.1; SOP-0710 rev18, p.1)
- Next, the Business Quality Head performs technical audits as per the relevant CQI requirements for applicable components and outsourced processes. The Category Head plans and informs the supplier for the system audit, aligns the audit date with CFT, and the part-component system-audit step ends with an audit report and action plan. Separate handling is also shown for calibration service providers and standard/catalogue expense suppliers through the vendor document matrix. (SOP-0710 rev18, step 6, p.1; SOP-0710 rev18, step 7, p.1; SOP-0710 rev18, p.1; SOP-0710 rev18, p.1)
- Supplier evaluation uses the supplier audit assessment checklist and business-requirement/criticality criteria; for part components and outsourced processes, the pass criterion is at least 70%. Approved suppliers then move to costing finalization in SAP, then to new vendor creation in SAP FIORI with the new vendor approval form and compliance documents, and finally the CPO approves the vendor code before the supplier is added to the approved list. The vendor-creation step has a 2-working-day SLA and also covers indirect parts such as packaging, capex, catalogues, and services. (SOP-0710 rev18, step 8, p.1; SOP-0710 rev18, step 9, p.1; SOP-0710 rev18, step 10, p.2; SOP-0710 rev18, step 11, p.2; SOP-0710 rev18, step 12, p.2)
- The supporting records include the Supplier Visit Report, Supplier Registration Form, General Purchase Agreement, Debit Policy, Code of Conduct, CQI assessment sheets, NDA, New Vendor Creation Approval Form, Supplier Relevant Documents Compliance Status, and Minda Specific Requirement. (SOP-0710 rev18, p.3)
- The risk and opportunity assessment is reviewed once every 12 months, the performance indicators reference MIS SOPCDM (6M wise), and the glossary defines terms such as SQA, CFT, MOM, SLA, NDA, GPA, COC, ISO, EHS, EMS, PCB, and CPO. (SOP-0710 rev18, p.4; SOP-0710 rev18, p.5)
- The risk matrix highlights issues around supplier understanding of requirements and NDA/Code of Conduct compliance, inaccurate self-assessment, customer-directed source fit, missing ISO certification, poor assessment leading to incapable supplier selection, fire/safety, wrong supplier selection from limited sourcing, and legal/statutory non-compliance; the opportunity matrix highlights multi-sourcing, CQI-driven defect reduction, and digitalization through SAP/FIORI. (SOP-0710 rev18, p.4)
- The current revision is 18 dated 25.06.2026, with updates to the flow wording and added checks for fire safety, human safety, financial assessment, legal compliance, factory licence, and fire-NOC documents. (SOP-0710 rev18, p.7)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.22): The generated answer captures the general theme of supplier evaluation/approval, but it adds many unsupported specifics and revision-history details not present in the ground truth. It also misses the exact scope stated in the verified answer, especially the direct/in-direct/services/capex coverage and the concise process-owner framing. | 10 unsupported claim(s) flagged by the judge: states the process starts from customer recommendation, high commercial issue, special commodity requirement, or future roadmap need; states the supplier submits a self-assessment/visit report and that no QMS certification leads to a certification roadmap requirement; states the process includes financial stability and uninterrupted supply checks at Gemba | Workflow step sequence check failed: The answer presents a workflow-like sequence, but it includes multiple invented steps and details not supported by the ground truth, so the sequence is not fully reliable.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q044 — llm_generation

**Question:** What is SOP0711 about?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** Same as Q008/Q026 — SOP-0711 (Supplier Capacity Planning) establishes a system for planning smooth and consistent supply of parts from suppliers, via annual and monthly capacity-confirmation and enhancement cycles.

**Generated answer:** SOP-0711 is about annual and monthly supplier capacity planning. It turns projections into supplier- and machine-wise requirements, checks them against current supplier capacity, and drives enhancement actions when gaps appear.

- The annual flow starts with marketing/budget projections from SOP-0501a, produces SOP-711_F01, and compiles supplier-wise and machine-wise requirements using cycle-time, cavity, and new-machine updates. (SOP-0711 rev05, step 1, p.1; step 2, p.1)
- Supplier capacity is then confirmed through visits or audits; if the capacity matches requirements, the flow ends, and if it does not, the SOP sends the case to capacity-enhancement discussion, gap analysis, and MOM preparation. (SOP-0711 rev05, step 3, p.1; step 4, p.1)
- Where enhancement is needed, the Business Material Head finalizes the capacity-enhancement plan using supplier performance data and investment-plan growth as per GNET strategy, and PPC implements and monitors the plan until it is acceptable. (SOP-0711 rev05, step 5, p.1; step 6, p.1; step 7, p.1)
- The monthly flow starts from SOP-0707 sales planning, compares present capacity with supplier requirements, and can move into temporary/permanent closure discussions before enhancement and monitoring continue. (SOP-0711 rev05, step 8, p.1; step 9, p.1; step 10, p.1; step 11, p.1; step 12, p.1)
- Supporting parts of the SOP include the reference documented information, a risk/opportunity assessment reviewed every 12 months, performance indicators tied to MIS SOPCDM, abbreviations, and revision history. (SOP-0711 rev05, p.2; SOP-0711 rev05, p.3; SOP-0711 rev05, p.4; SOP-0711 rev05, p.5)
- The risk/opportunity page calls out issues such as wrong customer projections, demand fluctuations, new machines/technology changes, delayed enhancement, and supplier funding issues, along with opportunities like supplier collaboration, long-term agreements, customer-portal integration, MIS tracking, and structured investment planning. (SOP-0711 rev05, p.3)
- SOP-711_F01, the supplier capacity sheet, is retained for the product life cycle plus one year and indexed manually. (SOP-0711 rev05, p.2)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** LLM-judged answer correctness was low (0.50): The generated answer gets the core topic right: SOP-0711 is about supplier capacity planning and capacity enhancement. However, it adds many specific workflow details that are not supported by the provided ground truth, which only states the high-level purpose and annual/monthly capacity-confirmation/enhancement cycles. | 8 unsupported claim(s) flagged by the judge: says the annual flow starts with marketing/budget projections from SOP-0501a and produces SOP-711_F01; claims supplier capacity is confirmed through visits or audits; states the SOP sends cases to capacity-enhancement discussion, gap analysis, and MOM preparation

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q045 — llm_generation

**Question:** What is SOP0719 about?

**Expected source:** SOP-0719 (p.1)

**Expected answer:** Same as Q002 in the original seed set — SOP-0719 (Laboratory Management and DVP) describes the validation procedure for products, covering capacity planning, test-plan creation, facility validation, sample testing, result review/failure handling, and periodic schedule release.

**Generated answer:** SOP0719 is the laboratory management and DVP procedure. It describes how product validation is planned, tested, reviewed, reported, and closed out.

- Steps 1-8 cover the annual product-list release, lab capacity planning, receipt of the Master Development Schedule, review of drawings/specifications, preparation and review of the DVP/test plan, facility planning, and installation/validation of the test facility (SOP-0719 rev04, step 1, p.1; SOP-0719 rev04, step 2, p.1; SOP-0719 rev04, step 3, p.1; SOP-0719 rev04, step 4, p.1; SOP-0719 rev04, step 5, p.1; SOP-0719 rev04, step 6, p.1; SOP-0719 rev04, step 7, p.1; SOP-0719 rev04, step 8, p.1).
- Steps 9-15 cover receiving samples with a test requisition, document traceability, control-number marking, test planning, initial performance testing, sample validation, and ongoing performance monitoring against customer specifications (SOP-0719 rev04, step 9, p.2; SOP-0719 rev04, step 10, p.2; SOP-0719 rev04, step 11, p.2; SOP-0719 rev04, step 12, p.2; SOP-0719 rev04, step 13, p.2; SOP-0719 rev04, step 14, p.2; SOP-0719 rev04, step 15, p.2).
- Step 16 branches on the DVP/test results: if OK, the lab prepares the report with specimen photos and test results; if not OK, suspected material is kept separate until finalization, the customer is informed if a suspected product is shipped, the schedule is updated for lab inspection, CQA performs layout inspection under SOP0809, and the monthly regular-product testing schedule is released (SOP-0719 rev04, step 16, p.2; SOP-0719 rev04, step 17, p.2; SOP-0719 rev04, step 18, p.2; SOP-0719 rev04, step 19, p.2; SOP-0719 rev04, step 20, p.2; SOP-0719 rev04, step 21, p.2).
- The SOP also has a customer-specific requirements section reviewed every 6 months; for Mahindra, the listed requirements are process instructions, the product-vs-process parameter relationship matrix, and the validation report (SOP-0719 rev04, p.3).
- Supporting records include the lab test requisition, test record register, test report, annual lab test plan, microplan, design validation plan, machine operation card, and testing laboratory scope, with retention periods and soft/hard indexing (SOP-0719 rev04, p.3).
- The risk/opportunity assessment is reviewed once in 12 months, performance indicators reference MIS SOPCDM (6M wise), and the glossary defines key terms such as DVP, MDS, QPR, MRSP, ISO/IEC, CFT, QA, SQA, Mktg., P.E., CQA, PDQA, and Lab (SOP-0719 rev04, p.4; SOP-0719 rev04, p.5).
- The risk matrix highlights resource-utilization issues, qualification and skill gaps, future-technology readiness, revenue-generation controls, and changing test standards/regulations (SOP-0719 rev04, p.4).
- The revision history shows updates through rev. 04, including the addition of the testing laboratory scope and related linkage updates (SOP-0719 rev04, p.6).

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.28): The generated answer identifies SOP0719 as Laboratory Management and DVP and broadly describes it as a validation-related procedure, which matches the ground truth. However, it adds many unsupported step-by-step details and specific process claims that are not present in the verified answer, so it is not fully correct. | 4 unsupported claim(s) flagged by the judge: states steps 1-8 include receipt of the Master Development Schedule, review of drawings/specifications, and installation/validation of the test facility; states steps 9-15 include document traceability, control-number marking, initial performance testing, and ongoing performance monitoring against customer specifications; states step 16 branches into specimen photos, suspected material segregation, customer notification, CQA layout inspection under SOP0809, and monthly regular-product testing schedule release

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q046 — llm_generation

**Question:** Give an overview of SOP-0722.

**Expected source:** SOP-0722 (p.[1, 6])

**Expected answer:** SOP-0722 (Supplier Upgradation) governs upgrading UNO Minda's supplier base for improved performance and system sustainability: pulling the supplier list from SAP, mapping suppliers on a 9-box capability/performance matrix, identifying potential suppliers for upgradation to 3G status (Green in System, Performance and Safety), and running an Excellence Program through supplier clusters with progress-review meetings, ultimately driving business growth to upgraded suppliers per GNET strategy. Process owner: Business Quality Head.

**Generated answer:** SOP-0722 describes a supplier-upgradation flow that starts with reviewing supplier data, screens suppliers through a 9-box/3G model, and then develops selected suppliers through a cluster-based excellence program before closing with a sustainability step.

- Step 1 reviews the business supplier list from SAP, capturing vendor code, name, location, buying value, and commodity to create a consolidated supplier list. (SOP-0722 rev08, step 1, p.1)
- Step 2 maps BOP suppliers using the 9-box tool based on capability and performance, classifying them into GROW, NBH, and EXIT bands and producing the potential supplier list for up-gradation. (SOP-0722 rev08, step 2, p.1; SOP-0722 rev08, p.6)
- Step 3 upgrades potential suppliers toward 3G status; suppliers with no performance in safety audit are to be upgraded, competent-category suppliers can be considered, and the method uses the top-unit vs top-worst supplier PPM by region. (SOP-0722 rev08, step 3, p.1)
- If the evaluation does not justify further up-gradation, the flow can stop; otherwise the supplier can participate in the excellence program. (SOP-0722 rev08, p.1; SOP-0722 rev08, step 3, p.1)
- The excellence path runs through supplier excellence program via cluster formation, new cluster formation and supplier commitment, kick-off meetings, and periodic cluster progress review meetings. (SOP-0722 rev08, p.1)
- Step 4 is sustainability, where Business Materials Head/CPT drives business growth to the supplier as per GNET strategy and the expected output is YOY growth. (SOP-0722 rev08, step 4, p.1)
- The SOP also includes Reference Documented Information, a Risk and Opportunity Assessment reviewed once in 12 months, Risk Matrix, Opportunity Matrix, Performance Indicators linked to MIS SQPCDM (6M wise), Abbreviations and Terminologies, and Revision History. (SOP-0722 rev08, p.2-p.5)
- The 9-box legend explains GROW, NBH, and EXIT, and 3G means green in system, green in performance, and green in safety. (SOP-0722 rev08, p.6)
- The risk section warns that supplier improvements may benefit competitors/other customers, and that suppliers may demand price increases to keep or upgrade their organization structure. (SOP-0722 rev08, p.3)
- The glossary defines KPI, SQA, LTS Suppliers, CE, MOM, CPT, and GNET. (SOP-0722 rev08, p.4)
- The latest revision shown is Revision 08 dated 25.08.2026, which updated references to remove CSR. (SOP-0722 rev08, p.5)

If you want, I can also turn this into a step-by-step walkthrough or a flowchart-style summary.

**Retrieved context:** SOP-0722 rev08, step 1, p.1, SOP-0722 rev08, step 2, p.1, SOP-0722 rev08, step 3, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1

**Possible reason:** 3 unsupported claim(s) flagged by the judge: states the latest revision shown is Revision 08 dated 25.08.2026 and that it updated references to remove CSR; implies the document includes a separate "Reference Documented Information" section as part of the overview; states the SOP includes an "If the evaluation does not justify further up-gradation, the flow can stop" decision step as a defined process step

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q047 — llm_generation

**Question:** Explain the workflow of document SOP-702R.

**Expected source:** SOP-702R (p.[1, 2])

**Expected answer:** Same as Q029 — a PMT/NPC-owned workflow that monitors Technology/Product/Incubation project progress from R&D PFS approval, through MDS/APQP tracking, review and escalation meetings, into sample generation, pre-handover/handover to regular production, and final SAP/cost alignment activities.

**Generated answer:** SOP-702R sets out the R&D new production control process for moving a product from early feasibility approval through development, sample build, handover to regular production, and final SAP/alignment closure.

**Workflow**
- **Step 1:** PMT starts by getting the project details from R&D based on TRM and technology, reviewing resources, prototypes, benchmarking, testing, travel, and training needs, planning resources by delivery source/timing, and obtaining approval from the R&D Center Head. (SOP-702R rev03, step 1, p.1)
- **Step 2:** PMT then ensures Gate 1 approval by CTO and CMO and reviews the approved PFS after stage-1 approval. The workflow then moves on to schedule preparation. (SOP-702R rev03, step 2, p.1)
- **Step 4:** PMT-NPC prepares the R&D Master Development Schedule and APQP tracking sheet using product feasibility studies, APQP master-level activities, and customer-specific deliverables, and builds the customer-specific development schedule for project completion. (SOP-702R rev03, step 4, p.1)
- **Step 5:** PMT-NPC releases the MDS to CFT and other stakeholders and shares the required customer-development schedule and related information. (SOP-702R rev03, step 5, p.1)
- **Step 6:** Stakeholder micro-planning is received, the APQP tracker is updated against the MDS, and the department micro schedule is updated. (SOP-702R rev03, step 6, p.1)
- **Step 7:** If any activity may delay the project schedule because of an abnormality or a customer requirement change, the schedule is revised, related activities are rescheduled, the delay is escalated, and a catch-up plan is released to all stakeholders. (SOP-702R rev03, step 7, p.1)
- **Step 8:** PMT-NPC records the constraints or issues causing delay to the MDS or micro-plans in the review minutes. (SOP-702R rev03, step 8, p.1)
- **Step 9:** PMT-NPC follows up on APQP review outputs and revises the APQP tracking sheet based on the review-meeting actions. (SOP-702R rev03, step 9, p.1)
- **Step 10:** PMT-NPC escalates chronic APQP issues, cost changes, and EVM gaps to top management, measures commitment ratings by department/function, and uses the open-issues tracker as management-review input. (SOP-702R rev03, step 10, p.1)
- **Step 11:** PMT-NPD head releases BOM and CAD deliverables for tool development and moves into SAP-TTM001 new product development activity. (SOP-702R rev03, step 11, p.1)
- **Step 12:** PMT-NPD head coordinates line trials and customer audit support with the Business ME team and supports LVPT and HVPT trial participation. (SOP-702R rev03, step 12, p.1)
- **Step 13:** PMT-PM coordinates sample generation and submission to the customer according to the customer-specified date in the MDS. (SOP-702R rev03, step 13, p.2)
- **Step 14:** PMT-PM handles pre-handover and handover to regular production, including Gate 3 BH sign-off before sample generation, using production tooling/manufacturing where possible for prototype support, validating and revalidating corrective actions from feedback, and obtaining Gate 4 BH sign-off before the next process. (SOP-702R rev03, step 14, p.2)
- **Step 15:** PMT-PM ensures the APQP tracker activities are completed. (SOP-702R rev03, step 15, p.2)
- **Step 16:** PMT-PM performs learning and sharing by creating and reporting TGR and TGW and sharing TGR, TGW, and TKH records. (SOP-702R rev03, step 16, p.2)
- **Step 17:** PMT-NPD head verifies SAP master data and updates costing in SAP as part of release. (SOP-702R rev03, step 17, p.2)
- **Step 18:** PMT-NPD head updates the C & A item list at SOP start/commercial release control and keeps the A and B item list aligned with product-feasibility information. (SOP-702R rev03, step 18, p.2)
- **Step 19:** PMT-NPD head ensures PFS Stage 3 approval after SOP/mass production and Gate 5 BH sign-off before the next process; the workflow then loops back to Step 1. (SOP-702R rev03, step 19, p.2)

**Supporting controls and document content**
- The SOP also includes a customer-specific requirements section reviewed once in 6 months, and additional CSR raised by the process owner is adopted at the appropriate stages. (SOP-702R rev03, p.3)
- It includes a reference-documented-information section and points readers to the DMS learnings/rules/guidelines folder for rules and guidance. (SOP-702R rev03, p.3)
- The risk matrix notes that frequent product-design changes can delay launch, higher development cost/time can increase product cost and delay launch, RFQs for new-technology products can cause incorrect costing and affect business award, and business/R&D handover gaps can delay launch and create NPD gaps. (SOP-702R rev03, p.4, p.4)
- The opportunity matrix notes structured corporate policies/guidelines as an opportunity for alignment and ease of use, and new-technology RFQs as an opportunity to work on future technology and improve capability. (SOP-702R rev03, p.4)
- Performance indicators are referenced to MIS SOPCDM (6M wise). (SOP-702R rev03, p.4)
- The glossary defines APQP as Advanced Product Quality Planning, MDS as Master Development Schedule, and D/C/B/A product states as targeted potential business, RFQ received, LOI/PFS signed, and regular production started; it also defines X/Y/Z components as inhouse, bought, and imported components. (SOP-702R rev03, p.5)
- The reference records listed include MDS, APQP tracking, pre-handover, handover, pending-point, development open/pending issues, and initial part identification forms, with most retained for 1 year after product life and the initial part identification tag retained unit-specifically. (SOP-702R rev03, p.3)

If you want, I can also turn this into a shorter step-by-step checklist.

```mermaid
flowchart TD
    N1["1: R&D PFS Approval"]
    N2["2: PFS stage - 1 Approval & XYZ components from PMT"]
    N4["4: Preparation of R&D Master Development Schedule (MDS) & APQP Tracki…"]
    N5["5: Releasing of R&D Master Development Schedule and RASI"]
    N6["6: Receive the micro planning from Stakeholders"]
    N7{"7: If any activity can delay the project schedule?"}
    NReschedule_the_related_activities___make_catch_up_plan["Reschedule the related activities & make catch up plan"]
    N8["8: Preparation of review minutes"]
    NRelease_the_Catch_up_plan["Release the Catch up plan"]
    NReview___Follow_up_the_catch_up_plan["Review & Follow up the catch up plan"]
    N9["9: Follow-up on output of the APQP review meetings"]
    N10["10: Escalate to Top Management on Chronic issues in APQP and cost cha…"]
    N11["11: SAP-TTM001 - New product development"]
    N12["12: Line trials and Customer audit co-ordination with Business ME team"]
    N13["13: Co-ordinate Sample generation & Submission to customer"]
    N14["14: Pre Handover & Handover of New Product to Regular Production"]
    N15["15: Ensure the APQP tracker activities are completed."]
    N16["16: Learning & Sharing"]
    N17["17: SAP Activity complete verification - New product development"]
    N18["18: Update of C & A item list (Start of SOP)"]
    N19["19: Ensure PFS Stage 3 approval & Gate Sign Off"]
    NSOP_0702_Alignment_for_products_with_Business_NPC_as_per_RASI_and_MDS["SOP-0702 Alignment for products with Business NPC as per RASI and MDS"]
    N1 --> N2
    N2 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 -->|"Yes"| NReschedule_the_related_activities___make_catch_up_plan
    N7 -->|"No"| N8
    NReschedule_the_related_activities___make_catch_up_plan --> NRelease_the_Catch_up_plan
    NRelease_the_Catch_up_plan --> NReview___Follow_up_the_catch_up_plan
    NReview___Follow_up_the_catch_up_plan --> N8
    N8 --> N9
    N9 --> N10
    N10 --> N11
    N11 --> N12
    N12 --> N13
    N13 --> N14
    N14 --> N15
    N15 --> N16
    N16 --> N17
    N17 --> N18
    N18 --> N19
    N19 --> NSOP_0702_Alignment_for_products_with_Business_NPC_as_per_RASI_and_MDS
    NSOP_0702_Alignment_for_products_with_Business_NPC_as_per_RASI_and_MDS --> N1
```

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** 8 unsupported claim(s) flagged by the judge: describes the SOP as including a customer-specific requirements section reviewed once in 6 months; mentions a reference-documented-information section and a DMS learnings/rules/guidelines folder; includes a detailed risk matrix about product-design changes, higher development cost/time, RFQ costing issues, and business/R&D handover gaps

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q048 — llm_generation

**Question:** Explain the workflow of document SOP-703R.

**Expected source:** SOP-703 R (p.[1, 2, 3])

**Expected answer:** Same as Q030 — an R&D-Head-owned workflow from technology road map and project micro plan, through information collection, benchmarking, concept generation and patent filing, alpha/beta prototyping with customer co-development checkpoints, lab/fitment/field validation, and final handover to Marketing (diffusion) and Engineering (development).

**Generated answer:** SOP-703R covers the R&D path for products from the first road map through concepting, prototyping, validation, and handover.

- It starts with the Technology Road Map, which must be signed by the system head of the respective divisions and aligned with TVSM SQAM manual Rev-02, Chapter-09; this step outputs the road map for the next stage. (SOP-703 R rev02, step 1, p.1)
- The Project Micro Plan follows, using the Technology Road Map plus the Master Development Schedule and Micro Activity Schedule; for customer-driven projects it includes a manufacturing management plan with control items and objectives for each stage. (SOP-703 R rev02, step 2, p.1)
- R&D and Marketing then collect information through a CFT-based approach, including product/technology study, standards and regulations, market research, internal inputs, and outside consultants or service providers when needed, and they benchmark the product against competitors or parallel products. (SOP-703 R rev02, step 3, p.1; SOP-703 R rev02, step 4, p.1)
- Next they freeze the product requirement/brief with Marketing around requirements, functions, features, performance, ergonomics, safety, reliability, and target cost, then generate concepts using sketches, block diagrams, photos, and preliminary digital mockups. (SOP-703 R rev02, step 5, p.1; SOP-703 R rev02, step 6, p.1)
- If applicable, R&D files provisional DR/patent documentation and then presents the technical proposal to the customer for co-development, followed by customer feedback. (SOP-703 R rev02, step 7, p.1; SOP-703 R rev02, step 8, p.1; SOP-703 R rev02, step 9, p.1)
- Application engineering develops the alpha prototype path: CAD, material selection, simulation, PCB/system design, boundary-condition checks, a B-diagram, and alpha sample development. (SOP-703 R rev02, step 10, p.2; SOP-703 R rev02, step 11, p.2; SOP-703 R rev02, step 12, p.2)
- The alpha prototype is fit for trial, reviewed in a Zero Design Review, and, if required, sent to customers for feedback. (SOP-703 R rev02, step 13, p.2; SOP-703 R rev02, step 14, p.2; SOP-703 R rev02, step 15, p.2; SOP-703 R rev02, step 16, p.2)
- R&D then iterates based on customer inputs and the Zero Design Review, prepares the beta prototype by re-locking the concept, BOM, and R&D PFS, and builds the final functional prototype for lab validation. (SOP-703 R rev02, step 17, p.2; SOP-703 R rev02, step 18, p.2; SOP-703 R rev02, step 19, p.2)
- Lab validation and performance-result comparison follow, and trial results are checked against the product requirement; if the result is not OK, the flow loops back to iteration, and if it is OK, the SOP moves to final concept specification. (SOP-703 R rev02, step 20, p.2; SOP-703 R rev02, step 21, p.3; SOP-703 R rev02, step 22, p.3; SOP-703 R rev02, step 23, p.3)
- After presentation to management, an OK result leads to the handover meeting with Marketing for diffusion and finish, while a NOT OK result routes back to presentation to the customer. The document also lists a handover meeting with Engineering for development using the Project Handover Checklist. (SOP-703 R rev02, step 24, p.3; SOP-703 R rev02, step 25, p.3; SOP-703 R rev02, step None, p.3)
- Supporting records include the Master Development Schedule, Micro Activity Schedule, Project Handover Checklist, Design Benchmark sheet, Part Comparison Sheet, Project Brief Format, Product Feasibility Sheet, Prototype development request sheet, and Prototyping fitment observation sheet, each with a 3-year retention period. (SOP-703 R rev02, p.4)
- Customer-specific requirements are reviewed every 6 months, additional CSR changes are adopted at appropriate stages, and the listed customer requirements cover TVSM, HMSI, and Ford. (SOP-703 R rev02, p.4)
- The risk and opportunity assessment is reviewed once in 12 months, and performance indicators are tied to MIS SOPCDM (6M wise). (SOP-703 R rev02, p.5)
- The risks called out include development delay, skill and training gaps, manual idea tracking, PFS approval delays, and unclear DVP specification for new technology/products. (SOP-703 R rev02, p.5)
- Key terms in the glossary include TRM (Technology Road Map), PFS (Product Feasibility Sheet), NPQE (New Product Quality Engineering), QPR (Quality Problem Report), and MOM (Minutes of Meeting). (SOP-703 R rev02, p.6)

```mermaid
flowchart TD
    Start(["Start"])
    N1["1: Technology Road Map"]
    N2["2: Project Micro Plan"]
    N3["3: INFORMATION COLLECTION"]
    N4["4: Product Benchmarking"]
    N5["5: Establishing Product Requirement/Brief"]
    N6["6: Concept Generation"]
    N7["7: DR/Patent filing (Provisional)"]
    N8["8: A)Presentation to customer"]
    N9["9: B)Customer Feedback"]
    N10["10: Application Engg for Alpha prototypes."]
    N11["11: Check the boundary conditions of the product and make B-diagram."]
    N12["12: Alpha Proto Sample Development (for concept verification)"]
    N13["13: Fitment & Trial"]
    N14["14: Zero Design Review (Concept Stage)"]
    N15["15: C)Send Parts to Customers (If Required)"]
    N16["16: Customer Feedback on Alpha Proto Samples for concept verification"]
    N17["17: Iteration based on customer inputs and Zero Design review"]
    N18["18: Design preparation for Beta Prototype"]
    N19["19: Final Functional Prototype (For Lab Validation)"]
    N20["20: Lab Validation"]
    N21["21: Performance Result Comparison"]
    N22{"22: Are Trial Results against product requirement"}
    N23["23: Final Specification of Concept"]
    N24{"24: Presentation to Management"}
    N25["25: Handover Meeting with Marketing for Diffusion"]
    NPresentation_to_Customer["Presentation to Customer"]
    NHandover_Meeting_with_Engg__for_Development["Handover Meeting with Engg. for Development"]
    Finish(["Finish"])
    Start --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N9
    N9 --> N10
    N10 --> N11
    N11 --> N12
    N12 --> N13
    N13 --> N14
    N14 --> N15
    N15 --> N16
    N16 --> N17
    N17 --> N18
    N18 --> N19
    N19 --> N20
    N20 --> N21
    N21 --> N22
    N22 -->|"OK"| N23
    N22 -->|"NOT OK"| N17
    N23 --> N24
    N24 -->|"OK"| N25
    N24 -->|"NOT OK"| NPresentation_to_Customer
    NPresentation_to_Customer -->|"OK"| NHandover_Meeting_with_Engg__for_Development
    NPresentation_to_Customer -->|"NOT OK"| N17
    N25 --> Finish
    NHandover_Meeting_with_Engg__for_Development --> Finish
```

**Retrieved context:** SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7

**Possible reason:** 6 unsupported claim(s) flagged by the judge: describes application engineering steps for alpha prototypes, including CAD, material selection, simulation, PCB/system design, and alpha sample development; claims there is a Zero Design Review and customer feedback on alpha prototype samples; states the process includes iteration to prepare a beta prototype and a final functional prototype for lab validation | Workflow step sequence check failed: The answer preserves the early sequence but invents many additional workflow steps not present in the ground truth, and the final handover sequence is not presented cleanly as the simple end state described in the verified answer.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q050 — llm_generation

**Question:** Which SOPs among SOP-0710, SOP-0711 and SOP-0722 deal with supplier risk, and what risk does each call out as most prominent?

**Expected source:** ['SOP-0710', 'SOP-0711', 'SOP-0722']

**Expected answer:** All three have a risk/opportunity matrix. SOP-0710's standout risk is selecting an incapable/wrong supplier (including one not ISO-certified or missing legal/statutory documents). SOP-0711's standout risk is a supplier having less capacity than required, leading to non-adherence of customer requirements. SOP-0722's standout risks are competitors/other customers benefiting from improvements made at the supplier's end, and suppliers demanding a price increase to meet the upgraded requirements.

**Generated answer:** Yes — all three include supplier-related risk sections (SOP-0710 rev18, p.4; SOP-0711 rev05, p.3; SOP-0722 rev08, p.3).

- **SOP-0710**: the key risk called out is **wrong supplier selection**, driven by a limited supplier database or dependence on known sources; the same risk page also flags incapable supplier selection, missing statutory documents, and fire/safety non-compliance (SOP-0710 rev18, p.4).
- **SOP-0711**: the main risk is **wrong customer projection / demand fluctuation**, which can cause less or more material delivery, under- or over-capacity utilization, and non-adherence to the actual requirement (SOP-0711 rev05, p.3).
- **SOP-0722**: the main risk is that **supplier improvements/upgradation may benefit competitors or other customers**; it also notes suppliers may push for price increases to support the required structure (SOP-0722 rev08, p.3).

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.58): The answer correctly identifies SOP-0710 and SOP-0722 as having supplier-related risk entries and accurately states SOP-0722's two standout risks. However, it misidentifies SOP-0711's standout risk: the ground truth is supplier capacity being less than required, not wrong customer projection or demand fluctuation. | 2 unsupported claim(s) flagged by the judge: states SOP-0711's main risk is wrong customer projection / demand fluctuation; states SOP-0711 can cause less or more material delivery and under- or over-capacity utilization

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q051 — llm_generation

**Question:** Compare the performance-indicator references across SOP-0710, SOP-0711 and SOP-0719.

**Expected source:** ['SOP-0710', 'SOP-0711', 'SOP-0719']

**Expected answer:** All three reference the same MIS dashboard reviewed on a 6-month basis, but the acronym is spelled slightly differently between documents: SOP-0710 and SOP-0711 say 'Ref. MIS SQPCDM (6M wise)', while SOP-0719 says 'Ref. MIS SOPCDM (6M wise)' — an inconsistency between documents worth flagging rather than silently normalizing.

**Generated answer:** The performance-indicator reference is the same in all three SOPs: each points to MIS SOPCDM on a 6-month basis. SOP-0710 states “PERFORMANCE INDICATORS : Ref. MIS SOPCDM (6M wise),” SOP-0711 states the same, and SOP-0719 states the same. (SOP-0710 rev18, p.4; SOP-0711 rev05, p.3; SOP-0719 rev04, p.4)

- SOP-0710: Ref. MIS SOPCDM (6M wise). (SOP-0710 rev18, p.4)
- SOP-0711: Ref. MIS SOPCDM (6M wise). (SOP-0711 rev05, p.3)
- SOP-0719: Ref. MIS SOPCDM (6M wise). (SOP-0719 rev04, p.4)

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.42): The answer correctly identifies the 6-month MIS reference, but it misses the key discrepancy in acronym spelling between SOP-0710/0711 and SOP-0719. Because it states all three are the same, it contradicts the ground truth. | 3 unsupported claim(s) flagged by the judge: states SOP-0710 uses MIS SOPCDM (6M wise); states SOP-0711 uses MIS SOPCDM (6M wise); states all three SOPs have the same performance-indicator reference

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q053 — llm_generation

**Question:** Which of SOP-0710, SOP-0711 and SOP-0719 were most recently revised, and on what date?

**Expected source:** ['SOP-0710', 'SOP-0711', 'SOP-0719']

**Expected answer:** SOP-0710 is at revision 18, dated 25.08.2026. SOP-0711 is at revision 05, also dated 25.08.2026. SOP-0719 is at revision 04, dated 01.04.2026 — the oldest of the three.

**Generated answer:** SOP-0711 was the most recently revised, on 25.08.2026. SOP-0710 was last revised on 25.06.2026, and SOP-0719 was last revised on 01.04.2026. (SOP-0711 rev05, p.5; SOP-0710 rev18, p.8; SOP-0719 rev04, p.6)

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.33): The answer correctly identifies SOP-0711 as one of the most recently revised documents and gives the correct date for SOP-0711 and SOP-0719. However, it misstates SOP-0710's revision date as 25.06.2026 instead of 25.08.2026, so the overall factual answer is not fully correct. | 1 unsupported claim(s) flagged by the judge: states SOP-0710 was last revised on 25.06.2026 instead of 25.08.2026

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q054 — llm_generation

**Question:** How does the new-product pipeline connect across SOP-0504, SOP-702R, SOP-703 R and SOP-0705?

**Expected source:** ['SOP-0504', 'SOP-702R', 'SOP-703 R', 'SOP-0705']

**Expected answer:** SOP-0504 (Innovation Process) is where an idea first gets evaluated, funded and routed by innovation type, ultimately feeding a technology/manufacturing/service roadmap. SOP-703 R (Research and Development) takes a Technology Road Map item (signed off per SOP-0504) and runs it through concept generation, prototyping and validation up to a final concept specification, handing over to Engineering for development or Marketing for diffusion. SOP-702R (New Production Control - R&D) is the PMT/NPC tracking layer that monitors a project's Master Development Schedule and APQP status from PFS approval through sample generation and handover to regular production — it explicitly references SOP-0705 and SOP-0719 as the component-development and lab-testing inputs it depends on having no delays. SOP-0705 (Bought Out Parts Development Plan) is the parallel, gate-based process specifically for sourcing and qualifying bought-out components (as opposed to in-house R&D parts) that feeds into the same overall program being tracked by SOP-702R.

**Generated answer:** Taken together, these SOPs form a stage-gated path from idea to launch: ideas are screened, viable concepts become R&D projects, approved designs are industrialized, and bought-out parts follow a parallel supplier-development stream.

- **SOP-0504 is the front-end funnel.** It captures ideas from internal collaboration and external sources, classifies them as challenges or ideas, rejects/holds low scorers, and routes medium-to-high scoring ideas into product/process/service innovation or new-business-model routing; viable ideas are then turned into roadmaps and monitored through diffusion (SOP-0504 rev03, step 1, p.1; step 2, p.1; step 3, p.1; step 4, p.1; step 7, p.1; step 8, p.1; step 10, p.1; step 14, p.2; step 17, p.2; step 18, p.2; step 19, p.2; step 20, p.2; step 21, p.2; step 52, p.1; step 53, p.1).

- **SOP-703 R is the detailed R&D stage.** It starts from the Technology Road Map, then moves through the project micro plan, information collection, benchmarking, project brief, concept generation, provisional DR/patent filing, optional customer co-development, alpha prototypes, fitment/trial, zero design review, iteration, beta-prototype preparation, lab validation, trial comparison, final specification, management presentation, and handover to Marketing/Engineering (SOP-703 R rev02, step 1, p.1; step 2, p.1; step 3, p.1; step 4, p.1; step 5, p.1; step 6, p.1; step 7, p.1; step 8, p.1; step 9, p.1; step 10, p.2; step 11, p.2; step 12, p.2; step 13, p.2; step 14, p.2; step 17, p.2; step 18, p.2; step 19, p.2; step 20, p.2; step 22, p.3; step 23, p.3; step 24, p.3; step 25, p.3).

- **SOP-702R is the industrialization/release bridge.** It begins with PFS approval based on TRM/technology, then MDS and APQP tracking, review-meeting follow-up, escalation of delays, SAP-TTM001 new product development and later SAP activity/costing verification, line trials and customer-audit coordination, sample generation, pre-handover/handover to regular production, learning capture, A/B item list alignment, and final stage-gate sign-off (SOP-702R rev03, step 1, p.1; step 2, p.1; step 4, p.1; step 7, p.1; step 8, p.1; step 9, p.1; step 10, p.1; step 11, p.1; step 12, p.1; step 13, p.2; step 14, p.2; step 15, p.2; step 16, p.2; step 17, p.2; step 18, p.2; step 19, p.2).

- **SOP-0705 covers the bought-out-parts branch of the same new-product pipeline.** It starts with the component development requirement and supplier approval, then proceeds through development planning, supplier engagement, gates, RFQ/quotation/negotiation, design review, tooling, T0 trial, component evaluation, tool trials, component approval, PPAP, LVPT/HVPT, SOP handover, lessons learned, and field/customer issue closure (SOP-0705 rev09, step 1, p.1; step 2, p.1; step 7, p.1; step 18, p.1; step 26, p.2; step 33, p.3; step 34, p.3; step 35, p.3; step 36, p.3; step 48, p.4; step 54, p.4; step 58, p.5; step 59, p.5; step 60, p.5).

So the handoff is: **SOP-0504 creates the roadmap, SOP-703 R develops and validates the concept, SOP-702R carries the approved design into APQP and production release, and SOP-0705 handles the supplier-heavy component path when bought-out parts are part of the product** (SOP-0504 rev03, step 18, p.2; SOP-703 R rev02, step 1, p.1; SOP-702R rev03, step 1, p.1; SOP-0705 rev09, step 1, p.1).

**Retrieved context:** SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6

**Possible reason:** LLM-judged answer correctness was low (0.41): The answer captures the broad relationship among the four SOPs and correctly identifies SOP-0504 as the front-end idea/roadmap process and SOP-0705 as the bought-out-parts branch. However, it adds many unsupported details and misstates key specifics, such as describing SOP-702R as beginning with PFS approval based on TRM/technology and adding a long sequence of steps not supported by the provided ground truth for this question. | 4 unsupported claim(s) flagged by the judge: SOP-0504 routes medium-to-high scoring ideas into new-business-model routing and monitors them through diffusion; SOP-703 R includes provisional DR/patent filing, optional customer co-development, alpha prototypes, fitment/trial, zero design review, beta-prototype preparation, management presentation; SOP-702R starts with PFS approval based on TRM/technology and includes SAP-TTM001, line trials, customer-audit coordination, learning capture, A/B item list alignment, and final stage-gate sign-off

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q061 — prompt

**Question:** What are the risks?

**Expected source:** n/a

**Expected answer:** n/a

**Generated answer:** The documents call out different risks depending on the process:

- **SOP-0501b:** investment not performing as planned can erode reputation, and it can lower group PBT/ROCE and shareholder value (SOP-0501b rev04, p.3).
- **SOP-0504:** limited participation in idea sharing can reduce both the number and quality of ideas, and idea leakage can cause loss of early-entry advantage (SOP-0504 rev03, p.4).
- **SOP-0603:** skills needed for new or changing technology may not be mapped, leaving competent people unavailable; internal trainers may also be out of date on new technology or processes (SOP-0603 rev14, p.6).
- **SOP-0705:** risks include legal and environmental non-adherence, parts being out of spec or not functioning as intended, project delays, defective flow-out to customers, missed CSR capture, and insufficient inspection knowledge (SOP-0705 rev09, p.7).
- **SOP-0710:** risks include fire/safety incidents and process interruption, wrong supplier selection from a limited supplier base, and suppliers not knowing requirements or sharing technical know-how with their own customers (SOP-0710 rev18, p.4).
- **SOP-0711:** wrong customer projections, supplier funding problems, demand fluctuations, delayed capacity enhancement, and new machines/technology can lead to under/overcapacity, less supplier capacity, and delivery or requirement non-adherence (SOP-0711 rev05, p.3).
- **SOP-0719:** risks include future-technology roadmap sharing and lab resource upgradation/facility identification not being available, unclear lab usage-charge controls, changing test standards that force repeat testing and waste time/money, and insufficient qualification planning for lab staff (SOP-0719 rev04, p.4).
- **SOP-0722:** supplier improvement/upgradation can create a risk that competitors or other customers benefit from the improvements made at the supplier end (SOP-0722 rev08, p.3).
- **SOP-702R:** risks include handover gaps that delay launch and create NPD gaps, development cost/time overruns, incorrect costing for new-technology RFQs, frequent design changes delaying launch, and unclear DVP specs causing product design issues and delayed validation (SOP-702R rev03, p.4).
- **SOP-703 R:** risks include R&D project delay, loss of early-entry benefits and business share, handover gaps, PFS approval delays, cost overruns, skill/training gaps, and unclear DVP specs that slow validation and product development (SOP-703 R rev02, p.5).

If you want, I can also turn this into a shorter per-SOP risk matrix.

**Retrieved context:** SOP-703 R rev02, p.5, SOP-0501b rev04, p.3, SOP-0710 rev18, p.4, SOP-702R rev03, p.4, SOP-0705 rev09, p.7, SOP-0722 rev08, p.3

**Possible reason:** The system silently picked one interpretation of an ambiguous question instead of asking for clarification or naming the ambiguity. (judge: It silently chose a broad multi-document interpretation instead of asking what risks for which SOP or context.)

**Suggested improvement:** Add an instruction for the model to ask a clarifying question (or name the ambiguity explicitly) when a question names no document/topic and several equally-relevant documents were retrieved.

---

### Q066 — llm_generation

**Question:** By when each year must the Annual Training Calendar be prepared for staff under SOP-0603, and what is its review frequency?

**Expected source:** SOP-0603 (p.3)

**Expected answer:** The Annual Training Calendar for Staff must be prepared by the 2nd week of June every year. Its review frequency is six months, or whenever there is a change related to technology, product/commodity, market requirements, customer requirements or statutory/regulatory requirements.

**Generated answer:** The staff Annual Training Calendar must be prepared by the end of January every year (SOP-0603 rev14, step 4, p.3). I could not find an explicit separate review frequency for the Annual Training Calendar in the SOP-0603 passages provided; the SOP only states that it is prepared annually by the end of January (SOP-0603 rev14, step 4, p.3).

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer contradicts the ground truth on the preparation deadline, saying end of January instead of the 2nd week of June. It also omits the required review frequency and the conditions for review, so the core factual answer is wrong and incomplete. | 2 unsupported claim(s) flagged by the judge: states the Annual Training Calendar must be prepared by the end of January every year; states there is no explicit separate review frequency in the SOP passages provided

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q068 — llm_generation

**Question:** What is the SLA and escalation path for the 'Supplier capacity confirmation' step in SOP-0711?

**Expected source:** SOP-0711 (p.6)

**Expected answer:** Owned by Business Materials, with an SLA of within 7 working days; if breached, it escalates to the Business Materials Head after +3 days, and then to the Business Head.

**Generated answer:** I couldn’t find a specific SLA timeline for the supplier capacity confirmation step in the provided pages. The only SLA-related note I found is that the “SLA & Escalation Matrix” was updated in Revision 05. (SOP-0711 rev05, p.5)

For the escalation path, the SOP has two capacity-confirmation flows:

- **Annual flow:** step 3 checks “Existing supplier capacity vs requirement.” If capacity is **NOT OK**, it goes to step 4 for discussion with the supplier on capacity enhancement, then to step 5 for finalization of the capacity enhancement plan, then to step 6 for implementation and monitoring; if step 6 is still **NG**, it loops back to step 5. If step 3 is **OK**, it goes directly to step 7 and finish. (SOP-0711 rev05, step 3, p.1; SOP-0711 rev05, step 4, p.1; SOP-0711 rev05, step 5, p.1; SOP-0711 rev05, step 6, p.1; SOP-0711 rev05, step 7, p.1)

- **Monthly flow:** step 9 checks “Present capacity vs supplier requirements.” If **NOT OK**, it goes to step 10 for discussion on temporary/permanent closure action, then step 11 for implementation and monitoring of the capacity enhancement plan, then step 12 for capacity enhancement as required. If step 9 is **OK**, it goes to step 12 and finish; if step 11 is **OK**, it also goes to step 12. (SOP-0711 rev05, step 9, p.1; SOP-0711 rev05, step 10, p.1; SOP-0711 rev05, step 11, p.1; SOP-0711 rev05, step 12, p.1)

If you want, I can also map this into a simple step-by-step flow for either the annual or monthly path.

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer does not provide the verified SLA of within 7 working days or the actual escalation path to Business Materials Head after +3 days and then Business Head. Instead, it discusses unrelated process flow steps and says it could not find a specific SLA timeline, which conflicts with the ground truth. | 2 unsupported claim(s) flagged by the judge: states the SLA timeline could not be found in the provided pages; describes annual and monthly capacity-confirmation flows as the escalation path for the supplier capacity confirmation step

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q073 — llm_generation

**Question:** What is the SLA for receiving a supplier's quotation after raising an RFQ, under SOP-0705, and what is the SLA for negotiation after that?

**Expected source:** SOP-0705 (p.2)

**Expected answer:** Max. 2 weeks after raising the RFQ for the quotation to be received (step 19); negotiation SLA is 3 days after the quotation receiving date (step 20).

**Generated answer:** I could not find the actual SLA durations for either the supplier quotation receipt after the RFQ or the negotiation that follows in the SOP-0705 passages provided. The workflow shows the RFQ is raised at step 18, the supplier quotation is received at step 19, and negotiation happens at step 20, but no time limit is stated in those passages (SOP-0705 rev09, step 18, p.2; SOP-0705 rev09, step 19, p.2; SOP-0705 rev09, step 20, p.2). The document does include an “SLA & Escalation Matrix - Component Development” section, but the SLA values themselves are not shown in the passages available here (SOP-0705 rev09, p.10).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer contradicts the verified answer by claiming the SLA values are not stated, when the ground truth specifies them clearly. It fails to provide the actual durations requested. | 3 unsupported claim(s) flagged by the judge: claims no time limit is stated for the RFQ-to-quotation SLA in the provided passages; claims no time limit is stated for the negotiation SLA in the provided passages; implies the SLA values are not shown in the available SOP-0705 passages

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q077 — llm_generation

**Question:** What is the SLA and 2-level escalation path for 'Supplier Identification for selection' in SOP-0710?

**Expected source:** SOP-0710 (p.9)

**Expected answer:** Owned by Business Materials Head, SLA 10 (working) days; escalation level 1 is the Business Head after +2 days; escalation level 2 is the CEO.

**Generated answer:** I could not find an SLA or a 2-level escalation path specifically for **“Supplier identification for selection”** in SOP-0710. The step itself is only described as finding sources where the required material/service is available and identifying suppliers through directory, internet, customer source, and business partner references (SOP-0710 rev18, step 2, p.1). The only explicit SLA I found in the provided SOP passages is **“2 Working Days”** for **new vendor creation in SAP - FIORI** at step 10, not for supplier identification (SOP-0710 rev18, step 10, p.2).

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer correctly reports that the provided context does not show an SLA or escalation path for step 2, but it fails to give the actual ground-truth SLA and escalation details. It also incorrectly points to the 2-working-day SLA for step 10 as if that were relevant to the question. | 1 unsupported claim(s) flagged by the judge: states the only explicit SLA is 2 working days for new vendor creation in SAP - FIORI, not for supplier identification

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q079 — llm_generation

**Question:** What CSRs does SOP-0719 list for Mahindra, and which PFD cells do they reference?

**Expected source:** SOP-0719 (p.3)

**Expected answer:** Two Mahindra CSRs: (1) Process Instructions and the Product v/s Process parameter relationship matrix, referenced to PFD cell F(15-16) on page 2; and (2) a Validation report, referenced to PFD cell F(23-24) on page 2.

**Generated answer:** SOP-0719 lists these Mahindra customer requirements: Process Instructions; Product v/s Process parameter relationship matrix; and Validation report. (SOP-0719 rev04, p.3)

I could not find any PFD-cell references for those Mahindra CSRs in the provided document pages. The document only says the Mahindra requirements are listed on page 3, without identifying PFD cells for them. (SOP-0719 rev04, p.3)

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.40): The generated answer correctly identifies the three Mahindra CSRs, but it fails to provide the specific PFD cell references and instead claims they are not found. The ground truth says two of the CSRs are mapped to F(15-16) and F(23-24) on page 2. | 2 unsupported claim(s) flagged by the judge: could not find any PFD-cell references for those Mahindra CSRs in the provided document pages; the document only says the Mahindra requirements are listed on page 3, without identifying PFD cells for them

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q083 — llm_generation

**Question:** Describe SOP-0705's escalation matrix for a local-parts shortage versus an active e-component shortage.

**Expected source:** SOP-0705 (p.10)

**Expected answer:** Local parts: CD-Head is responsible with a 15-days-before-target-delivery-date timeline; escalation level 1 is the Product Development Head at 7 days before target delivery date; there is no level 2 or 3 escalation. Active e-component shortage: CD-Head is responsible with a 6-months-before-target-delivery-date timeline; escalation level 1 is the Product Development Head at 4 months before, level 2 is the Business Head at 2 months before, and level 3 is the CEO (no day count given).

**Generated answer:** I could not find an escalation matrix in SOP-0705 that specifically distinguishes a local-parts shortage from an active e-component shortage. The only escalation note I found says project-related escalation follows the NPC SLA escalation matrix and is routed to BH and CEO. (SOP-0705 rev09, p.10)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer does not provide the requested escalation details and instead says it could not find them. It also partially reflects the retrieved context about NPC SLA routing to BH and CEO, but misses the specific SOP-0705 matrix in the ground truth. | 1 unsupported claim(s) flagged by the judge: states it could not find an escalation matrix in SOP-0705 that specifically distinguishes a local-parts shortage from an active e-component shortage

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q085 — llm_generation

**Question:** In SOP-0504, what must be true before an innovation is routed to the B.E.S.T./VA-VE team, and what happens after?

**Expected source:** SOP-0504 (p.1)

**Expected answer:** Before: the idea must have passed Idea Evaluation Committee scoring (step 7-8) with a medium-to-low score specifically (not rejected/held, and not medium-to-high, which instead continues toward roadmap creation). After routing (step 9): implementation is initiated by the B.E.S.T./VA-VE team per SOP 0808, via routing through software/email including the evaluation sheet and idea-generation sheet.

**Generated answer:** Before an idea is routed to the B.E.S.T / VA-TV team, it must have been scored in the idea evaluation step and classified as a medium-to-low scoring idea; step 8 says low-scoring ideas are rejected, while medium- and high-scoring ideas move onward, and step 9 is specifically preceded by step 8 “if Medium to low scoring” (SOP-0504 rev03, step 8, p.1; SOP-0504 rev03, step 9, p.1).

After that, the Idea Evaluation Committee routes those medium-to-low scoring ideas to the B.E.S.T / VA-TV team for implementation, and the implementation is tracked through the follow-up sheet / idea generation sheet; the flow then continues to step 10, where CSO categorizes the idea by innovation type (product, process, service, or new business model) (SOP-0504 rev03, step 9, p.1; SOP-0504 rev03, step 10, p.1).

**Retrieved context:** SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states that step 10 is CSO categorization of the idea by innovation type; states the process continues to step 10 after routing

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q086 — llm_generation

**Question:** In SOP-0603, what must happen before a new joiner's FSDC is prepared, and what is the deadline for identifying their training needs afterward?

**Expected source:** SOP-0603 (p.3)

**Expected answer:** Before: the new joiner must have completed 180 days of their joining date — the FSDC cannot be prepared earlier than that. After the FSDC is filled: training-need identification for the new joiner must be completed within 30 days of the FSDC being filled, or within 240 days of their joining date, whichever is earlier.

**Generated answer:** Before the FSDC is prepared, the required skill of the employee must be identified through FSDC/PMS, using customer requirements and statutory/regulatory requirements as input. (SOP-0603 rev14, step 1, p.3) After that, training need identification is done based on role-wise skill gaps, with customer, legal, and functional requirements considered. (SOP-0603 rev14, step 2, p.3)

I could not find a stated deadline in SOP-0603 for identifying a new joiner’s training needs afterward.

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer misidentifies the prerequisite before FSDC preparation and does not provide the required deadline. It only gives general FSDC/PMS process steps, which do not match the ground truth about the 180-day waiting period and the 30-day/240-day deadline rule. | 2 unsupported claim(s) flagged by the judge: states the required skill must be identified through FSDC/PMS before the FSDC is prepared; states training need identification is done based on role-wise skill gaps as the answer to the FSDC preparation prerequisite

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q087 — llm_generation

**Question:** In SOP-0710, what must be confirmed before a BOM component supplier (domestic, non-import) is onboarded, versus what is relaxed for an imported BOM component supplier?

**Expected source:** SOP-0710 (p.10)

**Expected answer:** A domestic BOM component supplier (excluding corrugated-only packaging suppliers) requires nearly every document in the Vendor vs Documents Matrix: NDA, supplier visit report, SRF, GPA, debit policy, code of conduct, supplier audit report, technical audit, QMS/MSME/GST/PAN, financial assessment, legal compliance, factory license, CTO, fire NOC, fire/human safety reports and succession planning. An imported BOM component supplier relaxes several of these: QMS certificate and succession planning become optional, and financial assessment, legal compliance, factory license, CTO, fire NOC, and fire/human safety reports are not required (marked ×) — only the core commercial/legal documents (NDA, SRF, GPA, debit policy, code of conduct, supplier audit report) remain mandatory, with the supplier also submitting a self-assessment of the 19-point system-audit checksheet.

**Generated answer:** I could not find a passage in SOP-0710 that spells out the specific difference between onboarding a domestic, non-import BOM component supplier and an imported BOM component supplier.

What the SOP does say is that new vendor onboarding must follow the Vendor Vs Documents Matrix and the New Vendor Creation Approval Form, and the supplier is approved only if all reports satisfy the requirement (SOP-0710 rev18, step 10, p.2; step 11, p.2; p.10). It also requires the usual supplier checks such as the self-assessment visit report, ISO/QMS certification or a roadmap if certification is missing, technical audit, supplier evaluation, and document verification including NDA, GPA, Code of Conduct, and statutory documents (SOP-0710 rev18, step 3, p.1; step 4, p.1; step 6, p.1; step 8, p.1; p.4).

If you want, I can help check whether another SOP or annex in your set contains the domestic-vs-imported BOM supplier rule.

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer does not answer the asked difference between domestic and imported BOM component suppliers, and instead says it could not find the passage. It only partially aligns with the general onboarding process mentioned in the context, but misses the specific matrix distinctions in the ground truth. | 3 unsupported claim(s) flagged by the judge: says the SOP does not contain the domestic-vs-imported BOM supplier rule, despite the ground truth providing it; claims the SOP requires the New Vendor Creation Approval Form as part of this specific BOM supplier comparison; states that supplier approval requires the self-assessment visit report, ISO/QMS certification or a roadmap, technical audit, supplier evaluation, and statutory documents in this context

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q088 — llm_generation

**Question:** In SOP-0711, what happens before a capacity gap is confirmed in the monthly planning cycle, and what two outcomes can follow the PPC/Business Materials discussion?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** Before: supplier-wise and machine-wise capacity planning is done per the N+3-month indent (step 8), and present supplier capacity is checked against requirement (step 9) using formal confirmation from the supplier, number of machines required, present supplier capacity and supplier-wise performance data. If NOT OK, Business Materials Head discusses temporary and permanent countermeasures with the supplier (step 10); PPC then implements and monitors the enhancement plan (step 11), which can loop back as NG (not good) for further discussion, or proceed to OK — capacity enhancement completed and a new supplier-wise capacity sheet issued (step 12).

**Generated answer:** Before a capacity gap is confirmed in the monthly planning cycle, PPC prepares the supplier-wise and machine-wise capacity projections, using SOP-0707 (Sales Planning) and updated information on cycle time, cavities, and new machines (SOP-0711 rev05, step 8, p.1). Those projections are then compared against present capacity versus supplier requirements in the next step (SOP-0711 rev05, step 9, p.1).

After the PPC/Business Materials discussion on implementation strategy and related issues, the flow can go back to step 10 if the result is NG, or move to step 12 if the result is OK (SOP-0711 rev05, step 11, p.1). The output from that discussion is the status of plan vs actual and the capacity sheet (SOP-0711 rev05, step 11, p.1).

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** 2 unsupported claim(s) flagged by the judge: uses SOP-0707 (Sales Planning) and updated information on cycle time, cavities, and new machines; says the discussion is specifically about implementation strategy and related issues

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q089 — llm_generation

**Question:** In SOP-0719, what must be checked before a sample is tested in the lab, and what happens if the DVP/test results are NOT OK afterward?

**Expected source:** SOP-0719 (p.2)

**Expected answer:** Before testing: all documents required before lab testing are checked prior to validation (step 9-10), an LTR number is allotted and entered on the display board, and control numbers are marked on each sample per retention guidelines (step 11), before test planning (step 12) and initial performance testing (step 13). If the DVP/test result is NOT OK afterward (step 16): a Quality Problem Report (QPR) is generated per SOP 0802 and handed to the department that submitted the samples; the suspected material is identified and kept separately until countermeasure finalization (steps 17-18); the test schedule for layout inspection is updated and the customer is communicated with if any suspected product has already shipped (step 19).

**Generated answer:** Before validation/testing, all documents required before lab testing must be checked, and the LTR number is attached with an entry on the display board (SOP-0719 rev04, step 10, p.2).

If the DVP/test results are not OK, the flow moves to SOP 0809 PDQA & Product Layout for layout inspection as per MISP, which produces a layout inspection report (SOP-0719 rev04, step 16, p.2; step 20, p.2). The document also says suspected material is kept separately until finalization, and if any suspected product is shipped, the customer is informed and a re-validation plan is made from the failure countermeasure and corrected sample (SOP-0719 rev04, step 18, p.2; step 19, p.2).

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.45): The answer correctly identifies the pre-test document check and the handling of suspected material/customer communication after a NOT OK result. However, it misses that the LTR number is allotted and entered on the display board, and it misstates the NOT OK path by sending it to SOP 0809 layout inspection rather than the QPR process per SOP 0802. | 3 unsupported claim(s) flagged by the judge: states that a NOT OK result moves the flow to SOP 0809 PDQA & Product Layout for layout inspection as the immediate next step; states that a layout inspection report is the output of the NOT OK branch; states that failure countermeasure and corrected sample make a re-validation plan in this branch | Workflow step sequence check failed: The sequence is not fully correct because the NOT OK branch should go to QPR handling and then suspected material segregation and customer communication, not directly to SOP 0809 layout inspection.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q090 — llm_generation

**Question:** In SOP-0722, what must be true of a supplier's safety audit result before it can be classed 3G, and what happens to a supplier that fails this after being identified as a GROW candidate?

**Expected source:** SOP-0722 (p.[1, 6])

**Expected answer:** Before 3G classification: the supplier must be Green in System, Green in Performance, AND Green in the Safety Audit (human and fire safety) — the safety-audit result is mandatory to be Green regardless of the other two scores. If a supplier identified under the GROW category (step 3) fails to reach 3G status, the decision diamond routes it to 'further upgrade or rationalize as per business need' rather than directly into the Excellence Program cluster (step 3b), which only suppliers who do reach 3G can join.

**Generated answer:** To be classed 3G, the supplier must be **green in the safety audit**; the SOP says **“Green in Safety Audit (Human & Fire Safety) is mandatory to be in Green,”** and 3G means **green in system, green in performance, and green in safety** (SOP-0722 rev08, p.1; SOP-0722 rev08, p.6).  

If a supplier is identified as a **GROW** candidate but has **no performance in the safety audit**, the SOP routes it into the **upgrade to meet 3G status** path rather than classing it 3G immediately (SOP-0722 rev08, step 2, p.1; SOP-0722 rev08, step 3, p.1). If the evaluation/business need does not support further action, the flow can stop at **“No Further Up-Grade as per Evaluation as per Business Need”** (SOP-0722 rev08, p.1).

**Retrieved context:** SOP-0722 rev08, step 1, p.1, SOP-0722 rev08, step 2, p.1, SOP-0722 rev08, step 3, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states that if business need does not support further action, the flow can stop at 'No Further Up-Grade as per Evaluation as per Business Need'

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q091 — llm_generation

**Question:** In SOP-702R, what must be confirmed before BOM/CAD deliverables are released for tool development (step 11), and what are the explicit upstream dependencies named for this?

**Expected source:** SOP-702R (p.[1, 2])

**Expected answer:** Before step 11: process realization-design & development must have no delays with respect to the MDS and meet customer requirements (from SOP-0704, Process Engineering); tool room/part development must have no delays with respect to the master schedule for die manufacturing (in-house and bought-out parts); SOP-0719 (Laboratory Management) must supply the DV testing report with no delays; and SOP-0705/SOP-0706 (Bought Out Parts QA Plan and In-House Parts QA Plan) must show no delays with respect to micro-schedules and must meet customer requirements. SOP-0703R (Product Realization-Design & Development) must also show no delays with respect to micro-schedules, with design finalization and design release (BOM/3D/2D for child parts, PCB & standard parts) complete.

**Generated answer:** Before BOM and CAD deliverables are released for tool development, step 11 says the PMT NPD head needs input from R&D/product development, and that step is reached after step 10. Step 10 is the escalation of chronic APQP, cost-change, and EVM gaps using the APQP Tracking Check Sheet. (SOP-702R rev03, step 11, p.1; SOP-702R rev03, step 10, p.1)

So the explicit upstream dependencies named are:
- input from R&D/product development (SOP-702R rev03, step 11, p.1)
- the preceding step 10 activity and its APQP Tracking Check Sheet input (SOP-702R rev03, step 10, p.1)

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The response correctly notes that step 11 follows step 10 and mentions the input from R&D/product development, but it misses the specific confirmation requirements from the ground truth. It also omits most of the named upstream dependencies and the detailed conditions about no delays, customer requirements, and design completion.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q092 — llm_generation

**Question:** What is SOP-501b about?

**Expected source:** SOP-0501b (p.1)

**Expected answer:** Same as Q001/Q021/Q039 — SOP-0501b (Investment Process) governs identifying investment opportunities and preparing/approving the PPR and DPR, owned by the CSO, to ensure achievement of group growth targets in line with group strategy. It does not cover investment approval in existing plants.

**Generated answer:** I assume you mean SOP-0501b. It is the Investment Process SOP.

The revision history identifies it as a complete SOP package with Turtle, ROA, reference, PFD, abbreviations, revision history, formats and work instructions, and notes that the PFD was updated in revision 02 on 01.05.2024. (SOP-0501b rev04, p.5)

**Retrieved context:** SOP-0504 rev03, step 20, p.2, SOP-0504 rev03, step 17, p.2, SOP-0504 rev03, step 19, p.2, SOP-0504 rev03, step 9, p.1, SOP-702R rev03, p.6, SOP-0705 rev09, step 21, p.2

**Possible reason:** LLM-judged completeness was low (0.35): It only covers the headline topic and revision-history details, but not the substantive purpose, ownership, or scope limitation included in the ground truth. So it includes only some of the facts, not all of them.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q095 — llm_generation

**Question:** What's the deal with SOP 0710?

**Expected source:** SOP-0710 (p.1)

**Expected answer:** Same as Q043/Q025/Q028 — SOP-0710 (New Supplier Evaluation, Selection & Approval) covers identifying, evaluating, selecting and approving suppliers for Direct/In-direct/Services/Capex supply, owned by the Chief Purchasing Officer.

**Generated answer:** SOP-0710 rev18 is the controlled procedure for evaluating, selecting, approving, and onboarding new suppliers at Uno Minda.

- The process starts when the Business Materials Head identifies a need for a new supplier, triggered by customer recommendation, customer-directed source, a high commercial issue, a special commodity requirement, or a future roadmap need, using UNO Minda specified requirements and Minda specific requirements. (SOP-0710 rev18, step 1, p.1)
- Suppliers are then sourced from multiple channels — directory, internet, customer source, and business-partner references — for both direct and indirect items. (SOP-0710 rev18, step 2, p.1; SOP-0710 rev18, step 2, p.1)
- The supplier must submit a Supplier Visit Report/self-assessment before the Gemba visit. (SOP-0710 rev18, step 3, p.1)
- The next gate checks ISO 9001/IATF 16949 certification; if the supplier does not have QMS certification, it must submit a roadmap for certification, and a “No” result rejects the supplier. (SOP-0710 rev18, step 4, p.1; SOP-0710 rev18, p.1)
- The Supplier Visit Report is then verified at Gemba, including capability/capacity, technical credibility, quality performance, financial stability, product conformity, and uninterrupted supply; failure at this stage also leads to rejection. (SOP-0710 rev18, step 5, p.1)
- For applicable components and outsourced processes, the SOP requires CQI-based technical audits, using the relevant assessment sheets for heat treat, plating, coating, welding, soldering, molding, and casting. (SOP-0710 rev18, step 6, p.1)
- After that, the supplier is informed of the system audit date, the Vendor Vs Document Matrix is used, and a supplier system audit for part components is carried out to produce an audit report and action plan. (SOP-0710 rev18, step 7, p.1; SOP-0710 rev18, p.1)
- The SOP also has separate selection paths for calibration service providers and standard/catalogue expense suppliers, both handled through the vendor document matrix. (SOP-0710 rev18, p.1)
- Supplier evaluation uses the audit checklist plus business requirement, criticality, and CPO approval criteria, with a pass threshold of at least 70% for part components and outsourced processes. (SOP-0710 rev18, step 8, p.1)
- Once approved, the costing pattern is finalized in SAP, then a new vendor creation request is made in SAP FIORI with the required compliance documents, under a 2-working-day SLA. (SOP-0710 rev18, step 9, p.2; SOP-0710 rev18, step 10, p.2)
- The CPO approves the vendor if all reports satisfy the requirements, SAP creates the vendor code, and the supplier is added to the approved supplier list. (SOP-0710 rev18, step 11, p.2; SOP-0710 rev18, step 12, p.2)

The supporting controls and records include the Supplier Visit Report, Supplier Registration Form, General Purchase Agreement, Debit Policy, Code of Conduct, CQI assessment forms, Supplier Audit assessment checklist, NDA, New Vendor Creation Approval Form, Supplier Relevant Documents Compliance Status sheet, and UML/EMS/001 Minda Specific Requirement; several of these are retained for the product life cycle plus one year and indexed in FIORI. (SOP-0710 rev18, p.3)

The risk set focuses on supplier awareness and confidentiality, truthful self-assessment, customer-directed source fit, minimum ISO compliance, sound assessment quality, fire/safety compliance, avoiding wrong supplier selection, and legal/statutory document gaps; the listed controls include NDA and Code of Conduct sign-off, on-site verification, certificate verification, audit criteria, fire/safety checks, multi-source identification, and vendor document-matrix verification. (SOP-0710 rev18, p.4) The opportunity side calls out multi-sourcing, CQI-driven process improvement, and digitalization through SAP/FIORI. (SOP-0710 rev18, p.4)

The SOP also includes a 12-month risk-and-opportunity review cycle, 6-month performance indicators tied to MIS SOPCDM, abbreviations/terminology, and revision history. (SOP-0710 rev18, p.3; SOP-0710 rev18, p.4; SOP-0710 rev18, p.5; SOP-0710 rev18, p.6; SOP-0710 rev18, p.7; SOP-0710 rev18, p.8)

If you want, I can also turn SOP-0710 into a step-by-step flow summary or a simple diagram.

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** 7 unsupported claim(s) flagged by the judge: states SOP-0710 is rev18; says the SOP is for onboarding new suppliers at Uno Minda; claims there is a supplier system audit for part components that produces an audit report and action plan as part of the described flow

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q096 — llm_generation

**Question:** What's the SLA and escalation matrix in SOP-711?

**Expected source:** SOP-0711 (p.6)

**Expected answer:** SOP-0711's SLA & Escalation Matrix (final page) lists five activities: (1) Annual capacity planning (projection receipt & analysis) — Business Materials, within 7 working days of budget release, escalating to Business Materials Head at +2 days then Business Head; (2) Sharing projections with suppliers — within 3 working days, same escalation path; (3) Supplier capacity confirmation — within 7 working days, escalating at +3 days; (4) Capacity validation (PPC) — monthly/quarterly, escalating at +5 days; (5) Gap analysis & capacity enhancement discussion — within 7 days of gap identification, escalating at +3 days.

**Generated answer:** SOP-0711 includes an SLA section, and its revision history says the “SLA & Escalation Matrix” was updated in rev05 (SOP-0711 rev05, p.5). The same revision note says the SOP was resequenced to include PFD, References, ROA, Abbreviations, Revision History, and SLA (SOP-0711 rev05, p.5).

I could not find the actual SLA targets, timelines, or escalation steps in the material I have.

**Retrieved context:** SOP-0504 rev03, step 17, p.2, SOP-0711 rev05, p.5, SOP-0504 rev03, step 20, p.2, SOP-0710 rev18, p.5, SOP-0705 rev09, step 21, p.2, SOP-0705 rev09, p.9

**Possible reason:** LLM-judged answer correctness was low (0.30): The generated answer is accurate about the revision history noting that the SLA & Escalation Matrix was updated, but it fails to provide the actual SLA items and escalation details asked for. It therefore only partially addresses the question.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q101 — llm_generation

**Question:** What does SOP 0705 say about the escalation matrix for component shortages?

**Expected source:** SOP-0705 (p.10)

**Expected answer:** Same as Q083 — a 3-level escalation matrix (CD-Head -> Product Development Head -> Business Head -> CEO) with different lead times by shortage type: active e-component (6/4/2 months before target delivery), passive e-component (3/2/1 months), imported non-electronic parts (4/3/2 months), and local parts (15/7 days, with only one escalation level).

**Generated answer:** I could not find a component-shortage-specific escalation matrix in SOP-0705. The SOP does include an “SLA & Escalation Matrix - Component Development,” and it notes that project-related escalation follows the NPC SLA escalation matrix and is routed to BH and CEO. (SOP-0705 rev09, p.10)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer is mostly a non-answer: it says it could not find the matrix, which contradicts the ground truth that SOP 0705 does specify one. It only preserves the general idea that project-related escalation routes to BH and CEO, but misses the actual escalation levels and lead times. | 1 unsupported claim(s) flagged by the judge: states it could not find a component-shortage-specific escalation matrix in SOP-0705

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q104 — llm_generation

**Question:** Which of SOP-0501b, SOP-0504, SOP-0603, SOP-0711 and SOP-0722 list zero entries in their opportunity matrix?

**Expected source:** ['SOP-0501b', 'SOP-0504', 'SOP-0603', 'SOP-0711', 'SOP-0722']

**Expected answer:** SOP-0501b's opportunity matrix is entirely blank (no issues/opportunities/control-reference rows filled in). SOP-0722's opportunity matrix is also entirely blank. By contrast, SOP-0504 lists two risk-side opportunities are absent too (blank opportunity matrix), SOP-0603 lists three populated opportunity rows (e-learning modules, automated skill monitoring, re-assessment/re-training), and SOP-0711 lists five populated opportunity rows (capacity planning system, supplier engagement, digital projection alignment, performance tracking, capacity enhancement planning).

**Generated answer:** I could not find any opportunity-matrix entries for these SOPs: **SOP-0501b**, **SOP-0504**, and **SOP-0722**. In the passages available, those sections show only risk items, not opportunity items. (SOP-0501b rev04, p.3) (SOP-0504 rev03, p.4) (SOP-0722 rev08, p.3)

The others are **not** zero-entry cases because they do list opportunity items:
- **SOP-0603** includes opportunities such as implementing e-learning modules, software modules, and improved re-assessment/re-training. (SOP-0603 rev14, p.6)
- **SOP-0711** includes opportunities such as improving supplier collaboration, long-term capacity agreements, customer-portal integration, data-driven decisions, and structured investment planning. (SOP-0711 rev05, p.3)

**Retrieved context:** SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5

**Possible reason:** LLM-judged answer correctness was low (0.55): The answer correctly identifies SOP-0501b and SOP-0722 as having blank opportunity matrices and correctly says SOP-0603 and SOP-0711 are not zero-entry cases. However, it incorrectly includes SOP-0504 among the zero-entry cases, which is not supported by the ground truth. | 3 unsupported claim(s) flagged by the judge: lists SOP-0504 as having no opportunity-matrix entries; states SOP-0603 includes opportunities such as implementing e-learning modules, software modules, and improved re-assessment/re-training; states SOP-0711 includes opportunities such as improving supplier collaboration, long-term capacity agreements, customer-portal integration, data-driven decisions, and structured investment planning

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q106 — llm_generation

**Question:** Which SOPs among SOP-0501b, SOP-0504, SOP-0603, SOP-0710, SOP-0711, SOP-0719, SOP-0722, SOP-0705, SOP-702R and SOP-703 R are reviewed on a 6-month CSR cycle versus a 12-month risk/opportunity cycle?

**Expected source:** ['SOP-0501b', 'SOP-0504', 'SOP-0603', 'SOP-0710', 'SOP-0711', 'SOP-0719', 'SOP-0722', 'SOP-0705', 'SOP-702R', 'SOP-703 R']

**Expected answer:** Every one of the 10 documents states its Risk and Opportunity Assessment is 'Reviewed once in 12 months'. Customer Specific Requirements sections (where populated — SOP-0504, SOP-0719, SOP-0705, SOP-702R, SOP-703 R all have a CSR table) are each headed 'Reviewed once in 6 months'. SOP-0501b, SOP-0603, SOP-0710, SOP-0711 and SOP-0722 do not carry a populated CSR table in their current revisions (several of their revision histories explicitly note 'Removal of CSR from references/reference sheet').

**Generated answer:** Here’s the split:

**6-month CSR cycle shown**
- SOP-0504 (SOP-0504 rev03, p.3)
- SOP-0705 (SOP-0705 rev09, p.6)
- SOP-0719 (SOP-0719 rev04, p.3)
- SOP-702R (SOP-702R rev03, p.3)
- SOP-703 R (SOP-703 R rev02, p.4)

**12-month risk/opportunity cycle shown**
- SOP-0501b (SOP-0501b rev04, p.3)
- SOP-0504 (SOP-0504 rev03, p.4)
- SOP-0603 (SOP-0603 rev14, p.6)
- SOP-0705 (SOP-0705 rev09, p.7)
- SOP-0710 (SOP-0710 rev18, p.4)
- SOP-0711 (SOP-0711 rev05, p.3)
- SOP-0719 (SOP-0719 rev04, p.4)
- SOP-0722 (SOP-0722 rev08, p.3)
- SOP-702R (SOP-702R rev03, p.4)
- SOP-703 R (SOP-703 R rev02, p.5)

If you want, I can also turn this into a yes/no matrix for all ten SOPs.

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It includes the main cycle information, but it does not clearly state that SOP-0501b, SOP-0603, SOP-0710, SOP-0711, and SOP-0722 lack populated CSR tables, nor does it explain that all ten documents have the 12-month risk/opportunity review. It also omits the nuance that the 6-month cycle applies only where a CSR table is populated. | 2 unsupported claim(s) flagged by the judge: implies SOP-0504, SOP-0705, SOP-0719, SOP-702R, and SOP-703 R are part of both the 6-month CSR cycle and the 12-month risk/opportunity cycle in a split list; includes SOP-0504 in the 12-month list as if that is the requested classification

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q107 — llm_generation

**Question:** Compare the process owners of SOP-0710 and SOP-0722 — are supplier evaluation and supplier upgradation owned by the same role?

**Expected source:** ['SOP-0710', 'SOP-0722'] (p.1)

**Expected answer:** No. SOP-0710 (New Supplier Evaluation, Selection & Approval) is owned by the Chief Purchasing Officer (CPO). SOP-0722 (Supplier Upgradation) is owned by the Business Quality Head. The two supplier-facing processes sit under different functional heads.

**Generated answer:** No. In SOP-0710, the evaluation flow is led mainly by the Business Materials Head, with the Business Quality Head handling the technical audit and the CPO making the final approval decision (SOP-0710 rev18, step 1, p.1; step 6, p.1; step 8, p.1; step 11, p.2). In SOP-0722, the upgradation flow is split across the Business Quality Head, Category Head, and Business Materials Head/CPT, rather than being owned by the same role as SOP-0710 (SOP-0722 rev08, step 1, p.1; step 2, p.1; step 3, p.1; step 4, p.1). So, supplier evaluation and supplier upgradation are not owned by the same single role (SOP-0710 rev18, step 1, p.1; SOP-0722 rev08, step 1, p.1).

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged completeness was low (0.50): It captures the key comparison result, but it does not cleanly state both exact owners from the ground truth: SOP-0710 owned by the CPO and SOP-0722 owned by the Business Quality Head. It also adds extra, unnecessary role details instead of simply giving the two process owners. | 2 unsupported claim(s) flagged by the judge: states SOP-0722 is split across the Business Quality Head, Category Head, and Business Materials Head/CPT; implies SOP-0710 is led mainly by the Business Materials Head rather than being owned by the CPO

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q114 — llm_generation

**Question:** How frequently must the Risk and Opportunity Assessment for the Investment Process be reviewed?

**Expected source:** SOP-0501b (p.3)

**Expected answer:** The Risk and Opportunity Assessment must be reviewed once every 12 months, as stated in the section heading 'RISK AND OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)'.

**Generated answer:** I could not find the review frequency for the Investment Process risk and opportunity assessment in the provided document passages.

**Retrieved context:** SOP-0504 rev03, p.4, SOP-703 R rev02, p.5, SOP-0501b rev04, p.5, SOP-0711 rev05, p.3, SOP-0501b rev04, p.3, SOP-0501b rev04, p.3

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer does not answer the question and instead says the frequency could not be found. The ground truth explicitly states it is reviewed once every 12 months.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q115 — llm_generation

**Question:** What performance indicator reference is listed for the Investment Process, and at what frequency is it tracked?

**Expected source:** SOP-0501b (p.3)

**Expected answer:** The document lists 'PERFORMANCE INDICATORS: Ref. MIS SQPCDM (6M wise)', meaning performance is tracked via the MIS SQPCDM report on a half-yearly (6-month) basis.

**Generated answer:** The Investment Process links its performance indicators to MIS SOPCDM, and they are tracked 6M wise. (SOP-0501b rev04, p.5)

**Retrieved context:** SOP-0711 rev05, p.3, SOP-0722 rev08, p.4, SOP-0501b rev04, p.5, SOP-0711 rev05, p.3, SOP-0501b rev04, p.3, SOP-0501b rev04, p.5

**Possible reason:** LLM-judged answer correctness was low (0.50): The answer gets the tracking frequency right as 6M wise, but it names the reference incorrectly as MIS SOPCDM instead of MIS SQPCDM / S.Q.PCDM. That makes the core factual reference partly wrong. | 2 unsupported claim(s) flagged by the judge: states the reference is MIS SOPCDM, which is not supported; the ground truth says MIS SQPCDM / S.Q.PCDM; implies the reference is exact when the retrieved context supports S.Q.PCDM MIS (6M wise), not SOPCDM

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q118 — llm_generation

**Question:** What indexing method is used for all of the documents/records listed in the Reference Documented Information table?

**Expected source:** SOP-0501b (p.2)

**Expected answer:** All four entries in the Reference Documented Information table (SOP0703/F21, the two MFM Policy 29 annexure references, and SOP-0501b-F11-A to G) use 'Manual' as their Indexing Method.

**Generated answer:** The records use several different indexing methods:

- **Manual:** SOP-0501b- F11 — A to G — DPR-Index (A to G sheet); MFM Policy 29 — Annexure-II-DPR; MFM Policy 29 — Annexure I PPR; and SOP0703/F21 — D1_Technology Roadmap (Projected years). (SOP-0501b rev04, p.2)
- **Manual:** SOP0705/F11 — Request For Quotation (RFQ); SOP0705/F02 — Supplier Recommendation Sheet; SOP0705/F01 — Supplier Contract Review (SQA) SR1 SQA; SOP0705/F13 — Supplier Review Checklist; and SOP0705/F12 — Tooling Supplier Vendor Rating. (SOP-0705 rev09, p.6)
- **Soft:** SOP0504_F01 — Idea Assessment Sheet; SOP0504-F09 — Product Roadmap; SOP0504-F08 — R&D Grid Matrix Guidelines; SOP0504_F05a — TECHNOLOGY - PRODUCT CORRELATION MATRIX; SOP0504_F06a — Assessment report; SOP0504_F06b — TECHNOLOGY - MANUFACTURING PROCESS CORRELATION MATRIX; SOP0504_F07 — Technology forecasting check list; SOP0504_F04 — Services Roadmap; SOP0504_F02 — Innovative Product Canvas; SOP0504-F05 — Technology Roadmap; and SOP0504_F03 — R&D New Product Green Matrix. (SOP-0504 rev03, p.3)
- **Soft/Hard:** SOP0504-F10 — Guidelines for Idea Generation, Evaluation & Implementation. (SOP-0504 rev03, p.3)
- **Soft/Hard:** SOP0719_F01 — LAB TEST REQUISITION; SOP0719_F02 — LAB TEST RECORD REGISTER; SOP0719_F06 — DESIGN VALIDATION PLAN; SOP0719_F03 — TEST REPORT; and SOP0719_F08 — TESTING LABORATORY SCOPE. (SOP-0719 rev04, p.3)
- **As per DMS->EMS Folder:** UML/EMS/001 — Minda Specific Requirement. (SOP-0710 rev18, p.3)
- **No indexing method stated (“-”):** SOP0710_F11 — CQI-27: Casting System Assessment; SOP0710_F06 — CQI-11: Plating System Assessment; SOP0710_F12 — Confidentiality And Non-Disclosure Agreement; SOP0710_F10 — CQI-23: Molding System Assessment; SOP0710_F07 — CQI-12: Coating System Assessment; and SOP0710_F05 — CQI-9: Heat Treat System Assessment. (SOP-0710 rev18, p.3)

If you want, I can also turn this into a simple two-column table of **record name vs. indexing method**.

**Retrieved context:** SOP-0501b rev04, p.2, SOP-0504 rev03, p.3, SOP-0710 rev18, p.3, SOP-0501b rev04, p.2, SOP-0501b rev04, p.2, SOP-0710 rev18, p.3

**Possible reason:** LLM-judged answer correctness was low (0.15): The generated answer includes the correct indexing method for the four records in the referenced table, but it also adds many extra records and categories that are not part of the question's target set. It therefore only partially answers the question and is not tightly aligned to the ground truth. | 4 unsupported claim(s) flagged by the judge: includes SOP0504-F10 under the answer to the asked table, even though it is not one of the four documents/records in the ground truth; adds SOP0504_F01, SOP0504-F09, SOP0504-F08, SOP0504_F05a, SOP0504_F06a, SOP0504_F06b, SOP0504_F07, SOP0504_F04, SOP0504_F02, SOP0504-F05, and SOP0504_F03 as part of the relevant set, which the ground truth does not mention; adds SOP0719_F01, SOP0719_F02, SOP0719_F06, SOP0719_F03, and SOP0719_F08 as part of the relevant set, which the ground truth does not mention

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q124 — llm_generation

**Question:** How does the amendment recorded for Revision 02 (01.05.2024) differ from the amendment recorded for Revision 03 (03.07.2024)?

**Expected source:** SOP-0501b (p.5)

**Expected answer:** Revision 02 (01.05.2024) amendment: 'S.O.P PFD updated (As per latest changes in OBT 2.0/ Adequacy :- Input/ output, Responsibility, Description of activity).' Revision 03 (03.07.2024) amendment is a broader simplification: 'S.O.P Updated :- Simplification of S.O.P: 1. Removal of Turtle diagram from S.O.P. 2. PURPOSE, SCOPE, PROCESS OWNER details mentioned in Turtle to move to PFD. 3. Remove Performance Indicators mentioned in ROA sheet and ref. link with SQPCDM MIS (6M wise). 4. Re Sequencing of Sheets – 1.PFD, 2.References, 3.ROA, 4.Abbreviations, 5.Revision History.' So Rev 02 was a content/field update to the PFD table itself, while Rev 03 restructured and simplified the overall SOP document.

**Generated answer:** I could find the Revision 02 amendment: the SOP PFD was updated to reflect the latest OBT 2.0 changes, with adequacy updates to input/output, responsibility, and description of activity (SOP-0501b rev04, p.5). I could not find a Revision 03 entry dated 03.07.2024 in the documents, so I can’t compare the two amendments from the provided material.

**Retrieved context:** SOP-0710 rev18, p.6, SOP-0710 rev18, p.6, SOP-702R rev03, p.6, SOP-0710 rev18, p.6, SOP-0603 rev14, p.9, SOP-0710 rev18, p.7

**Possible reason:** LLM-judged answer correctness was low (0.45): The generated answer correctly captures the Revision 02 amendment from the provided context, but it fails to answer the comparison because it says it could not find the Revision 03 entry. The ground truth explicitly provides the Revision 03 amendment and its broader simplification/restructuring changes. | 1 unsupported claim(s) flagged by the judge: states it could not find a Revision 03 entry dated 03.07.2024 in the documents

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q128 — llm_generation

**Question:** according to investment process sop 501b, how often does the risk and opportunity assessment need to be reviewed?

**Expected source:** SOP-0501b (p.3)

**Expected answer:** Per SOP-0501b, the Risk and Opportunity Assessment section is headed 'RISK AND OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)', meaning it must be reviewed once every 12 months.

**Generated answer:** I couldn’t find a stated review frequency for the risk and opportunity assessment in the SOP-0501b pages provided. The SOP-0501b passages here show revision-history changes and investment-risk items, but not a review interval for the risk-and-opportunity assessment (SOP-0501b rev04, p.5; SOP-0501b rev04, p.3).

**Retrieved context:** SOP-0501b rev04, p.5, SOP-703 R rev02, p.5, SOP-0504 rev03, p.4, SOP-0501b rev04, p.5, SOP-0710 rev18, p.3, SOP-0504 rev03, p.3

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer contradicts the ground truth by saying it could not find a stated review frequency, while the verified answer explicitly says the assessment is reviewed once every 12 months. It does correctly avoid inventing a different interval. | 1 unsupported claim(s) flagged by the judge: states that no review frequency for the risk and opportunity assessment could be found in the provided SOP-0501b pages

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q132 — llm_generation

**Question:** Does SOP0501B list any specific opportunities in its Opportunity Matrix table?

**Expected source:** SOP-0501b (p.3)

**Expected answer:** No. In SOP-0501b, the 'OPPORTUNITY MATRIX' table (with column headers ISSUES / OPPORTUNITY / CONTROL REFERENCE IN PFD) is shown directly below the completed Risk Matrix, but every row under these headers is left blank — no issues, opportunities, or control references are documented in it, unlike the Risk Matrix above it, which has two completed rows.

**Generated answer:** SOP0501B does include an **“OPPORTUNITY MATRIX”** section, but I could not find any specific opportunity entries from that table in the material provided (SOP-0501b rev04, p.3).

**Retrieved context:** SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5

**Possible reason:** LLM-judged completeness was low (0.55): It answers the main yes/no question, but it omits the ground-truth details that the Opportunity Matrix rows are all blank and that the Risk Matrix above it contains two completed rows. Those are distinct facts in the verified answer.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q137 — llm_generation

**Question:** In the Revision History, what revision entry comes immediately before Revision 02 (dated 01.05.2024), and what entries follow it?

**Expected source:** SOP-0501b (p.5)

**Expected answer:** Immediately before Revision 02 (01.05.2024, 'S.O.P PFD updated...') is Revision 01 (01.08.2022, updated for the new company name & logo 'Uno Minda Limited'). Following Revision 02, the table lists two entries both dated 03.07.2024: Revision 00 for Doc. No. 'SOP-0501b- F11- A to G' ('A1_Assumptions Sheet', converted from WI format), and Revision 03 for 'SOP-0501b' ('INVESTMENT PROCESS', simplification changes). These are in turn followed by the latest entry, Revision 04, dated 24.08.2026.

**Generated answer:** In SOP-0504 rev03, the entry immediately before Revision 02 (01.05.2024) is Revision 01 (01.05.2024), SOP0504-F02 — Innovative Product Canvas: Responsibility change for approval (SOP-0504 rev03, p.6).

The entries that follow Revision 02 are Revision 00 (01.08.2022), SOP0504-F09 — Product Roadmap: Added in the SOP, and Revision 00 (01.04.2021), All SOP-0504 — Complete SOP (Turtle, ROA, Reference, PFD, Abbreviation, Revision History, Formats & WI's): MSM 2.0 Augmentation aligning with OBT activities along with Knowledge Partner (Omnex) (SOP-0504 rev03, p.6).

**Retrieved context:** SOP-702R rev03, p.6, SOP-702R rev03, p.6, SOP-0504 rev03, p.6, SOP-702R rev03, p.6, SOP-0603 rev14, p.9, SOP-0710 rev18, p.7

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer gets the general idea that a Revision 01 entry precedes Revision 02, but it identifies the wrong revision entry and the wrong follow-on entries. It conflicts with the ground truth, which says the sequence is Revision 01 (01.08.2022) before Revision 02, followed by Revision 00 and Revision 03, then Revision 04. | 3 unsupported claim(s) flagged by the judge: states the entry immediately before Revision 02 is Revision 01 (01.05.2024), SOP0504-F02 — Innovative Product Canvas; states the entries that follow Revision 02 are Revision 00 (01.08.2022), SOP0504-F09 — Product Roadmap and Revision 00 (01.04.2021), All SOP-0504 — Complete SOP; implies Revision 02 is followed by those entries in that order, instead of the ground-truth sequence including Revision 03 and Revision 04

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q138 — llm_generation

**Question:** What is recorded in the 'Documented Information' column for Sr. No. 1 (Identify Investment opportunity), and how does that compare to Sr. No. 2 and Sr. No. 3?

**Expected source:** SOP-0501b (p.1)

**Expected answer:** For Sr. No. 1 ('Identify Investment opportunity'), the Documented Information column is left blank — nothing is recorded there (and the Methods/Criteria column is likewise blank). By contrast, both Sr. No. 2 (Preparation & Approval Of PPR) and Sr. No. 3 (Preparation & Approval of DPR) do have an entry recorded in the Documented Information column, referencing company policy annexure documents associated with each of those steps.

**Generated answer:** I could not find the actual entries from the **“Documented Information”** column for Sr. No. 1–3 in the excerpts provided.

What the steps do show is:
- Sr. No. 1, **Identify Investment opportunity**, outputs **“Investment target/Partner/Plant location options”**. (SOP-0501b rev04, step 1, p.1)
- Sr. No. 2, **Preparation & Approval of PPR**, outputs **“Project PPR”** and references **Annexure-II-DPR**. (SOP-0501b rev04, step 2, p.1)
- Sr. No. 3, **Preparation & Approval of DPR**, outputs **“Project DPR”** and also references **Annexure-II-DPR**. (SOP-0501b rev04, step 3, p.1)

So, based on what is visible here, the progression is from **investment options** to **PPR** to **DPR**. (SOP-0501b rev04, step 1, p.1; SOP-0501b rev04, step 2, p.1; SOP-0501b rev04, step 3, p.1)

**Retrieved context:** SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.3, SOP-0501b rev04, step 1, p.1, SOP-0501b rev04, p.5, SOP-0711 rev05, p.3

**Possible reason:** LLM-judged answer correctness was low (0.35): The answer correctly notes that it could not find the specific 'Documented Information' entries and accurately describes the outputs for steps 1–3 from the context. However, it does not answer the actual question about what is recorded in that column, and it incorrectly substitutes output/references for the documented information entries. | 2 unsupported claim(s) flagged by the judge: states Sr. No. 1 outputs 'Investment target/Partner/Plant location options' as if this answers the Documented Information column; states Sr. No. 2 and Sr. No. 3 reference 'Annexure-II-DPR' as the relevant information for the asked column

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q165 — llm_generation

**Question:** How often is the Risk and Opportunity Assessment section of this SOP reviewed?

**Expected source:** SOP-0504 (p.4)

**Expected answer:** The Risk and Opportunity Assessment section header states it is "Reviewed once in 12 months".

**Generated answer:** I couldn’t find the review frequency for the Risk and Opportunity Assessment section in the cited document excerpts. The ROA-related passages I found only mention ROA sheets or performance-indicator revisions, not how often the section is reviewed (SOP-703 R rev02, p.6; SOP-0710 rev18, p.7; SOP-0711 rev05, p.5; SOP-0722 rev08, p.5; SOP-0504 rev03, p.6).

If you want, tell me the SOP code and I can check that specific document.

**Retrieved context:** SOP-0504 rev03, p.3, SOP-0705 rev09, p.9, SOP-0710 rev18, p.3, SOP-0603 rev14, p.5, SOP-703 R rev02, p.7, SOP-0504 rev03, step 17, p.2

**Possible reason:** LLM-judged answer correctness was low (0.12): The generated answer does not provide the actual review frequency stated in the ground truth. It instead says the frequency could not be found, which contradicts the verified answer that the section is reviewed once in 12 months. | 2 unsupported claim(s) flagged by the judge: states the review frequency could not be found in the cited document excerpts; implies the cited ROA passages do not state how often the section is reviewed

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q166 — llm_generation

**Question:** What does SOP-0504 reference as the source of its Performance Indicators?

**Expected source:** SOP-0504 (p.4)

**Expected answer:** The Performance Indicators line states: "PERFORMANCE INDICATORS : Ref. MIS SQPCDM (6M wise)." - i.e. performance indicators are tracked via reference to the MIS SQPCDM system, reviewed on a six-monthly basis.

**Generated answer:** SOP-0504 references **MIS SOPCDM (6M wise)** as the source for its Performance Indicators. (SOP-0504 rev03, p.4)

**Retrieved context:** SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6

**Possible reason:** 1 unsupported claim(s) flagged by the judge: uses MIS SOPCDM instead of the ground truth's MIS SQPCDM

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q170 — llm_generation

**Question:** Describe in full what happens at Step 3 of the Innovation Process PFD, 'Collaboration with Outside Parties (External)', including who is involved and what documented information results.

**Expected source:** SOP-0504 (p.1)

**Expected answer:** At Step 3, Business Marketing and R&D Engineering jointly decide on participation in various tech shows, taking input from the Market Research Report provided by the marketing team, and the Supplier Technology Road map provided by Vendor Development. Respective people are sent to various tech shows, exhibitions, or conferences to come up with ideas, which are presented to the R&D team and compiled in the trigger sheet, as per the corporate GAC (Group Annual Calendar). The responsibility for this step is PMT. The output is the Innovation Portal's consolidated list of Ideas/Challenges on a dashboard (online). The Documented Information generated includes: Technology Show/Exposition Report/MOM, Supplier Technology Shows Report/MOM, Idea Format of I-MEET for Suppliers, Annual Supplier Meet Report, Idea Management Website/Application, Innovation portal, Innovation workshops (Hackathon-External), and Technology Trigger Sheets.

**Generated answer:** At Step 3, PMT leads collaboration with outside parties: Business, Marketing, R&D, and Engineering jointly discuss opportunities from external events and forums. Supplier technology road maps are obtained from Vendor Development, and external ideas and solutions are compared with current needs and recorded for review. The input is a new idea or challenge from a user, driven by factors such as new regulations, new products, cost reductions, market trends, new processes, technology trends, quality issues, customer inputs, and consultant inputs. The documented result is an Innovation Portal entry or consolidated online list of ideas and challenges, using the Product, Process, and Service innovation categories and the guidelines for idea generation, evaluation, and implementation. (SOP-0504 rev03, step 3, p.1)

**Retrieved context:** SOP-0504 rev03, step 3, p.1, SOP-0504 rev03, step 2, p.1, SOP-0504 rev03, step 1, p.1, SOP-0504 rev03, step 11, p.2, SOP-0504 rev03, p.6, SOP-703 R rev02, step 3, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It covers the core collaboration and the online innovation portal output, but it omits key ground-truth facts such as Business Marketing and R&D Engineering jointly deciding on participation in tech shows, people being sent to tech shows/exhibitions/conferences, ideas being presented to R&D and compiled in the trigger sheet, the corporate GAC reference, and the full list of documented information generated. | 3 unsupported claim(s) flagged by the judge: states the input is a new idea or challenge from a user for Step 3; includes Product, Process, and Service innovation categories as part of Step 3; includes guidelines for idea generation, evaluation, and implementation as part of Step 3 documented result

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q171 — llm_generation

**Question:** Explain Step 14, 'Create Business wise Technology, Process & Service Roadmap' - what triggers it, what time horizon is used, and what documents/criteria are associated with it?

**Expected source:** SOP-0504 (p.2)

**Expected answer:** At Step 14, if an idea is found to be viable (following Proof of Concept), it finds space in the respective roadmap, and based on priority it is plotted on a given time period of N+4 years. This step is business-wise and draws on: TRM SOP0504-F05, Technology Forecasting Check list SOP0504-F07, MRM SOP0504-F06, SRM SOP0504-F04, and R&D Grid Matrix SOP0504-F08. The associated methods/criteria listed are the Grid Matrix for Product Innovation (Product Technology Roadmap), the Technology forecasting checklist SOP0504-F07, the Manufacturing Roadmap, and the Service Roadmap. Responsibility is split by roadmap type: R&D Head for Product, Operational Head for Manufacturing, and Respective functional Heads for Services Roadmap.

**Generated answer:** Step 14 is triggered when the idea is found viable, and it uses the list of selected ideas that have a medium-to-high score as its input. The roadmap is then prepared and the idea is placed in a priority list based on a 1- to 4-year time horizon. (SOP-0504 rev03, step 14, p.2)

The documents and criteria tied to this step are:
- **Input:** “List of selected ideas (Medium to High Score) - online.” (SOP-0504 rev03, step 14, p.2)
- **Output:** “Business wise Technology, Process & Service Roadmap.” (SOP-0504 rev03, step 14, p.2)
- **Methods/Criteria:** Grid Matrix for Product Innovation/Product Development, Technology forecasting check list SOP0504-F07, R&D Grid Matrix Guidelines SOP0504-F08, and Service Roadmap SOP0504-F04. (SOP-0504 rev03, step 14, p.2)
- **References:** Technology Roadmap, Technology forecasting check list, R&D Grid Matrix Guidelines, and SOP0504-F04. (SOP-0504 rev03, step 14, p.2)

It also sits in the flow after step 15 “if Feasible” and leads to step 16. (SOP-0504 rev03, step 14, p.2)

**Retrieved context:** SOP-0504 rev03, step 14, p.2, SOP-0504 rev03, step 18, p.2, SOP-0504 rev03, step 16, p.2, SOP-703 R rev02, step 1, p.1, SOP-0504 rev03, step 19, p.2, SOP-0504 rev03, step 17, p.2

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states the input required is the list of selected ideas as the step's key trigger; implies the step sits after step 15 'if Feasible' as part of the documented flow

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q173 — llm_generation

**Question:** What checkpoints does the Idea Evaluation Committee use to evaluate an idea at Step 7, and what form documents this evaluation?

**Expected source:** SOP-0504 (p.1)

**Expected answer:** At Step 7, 'Idea Evaluation', the Respective Functional Head first approves the idea, and it is then evaluated by the Idea Evaluation Committee in an Idea Evaluation Committee meeting against the following checkpoints: Clear & Concise, Usability, Development Time, Potential, and Development/Implementation feasibility. The Documented Information for this step is the Idea Assessment Sheet SOP0504-F01 and the Idea Management Website, and the output expected is the Screening Scorecard and Business-wise selected Ideas. The Methods/Criteria column specifies 'Criteria for assessment as per Idea Assessment Sheet SOP0504-F01'. Responsibility rests with the Idea Evaluation Committee.

**Generated answer:** At Step 7, the Idea Evaluation Committee checks an idea for clarity, usefulness, development time, potential, and implementation feasibility. The evaluation is documented on the Idea Assessment Sheet, SOP0504_F01. (SOP-0504 rev03, step 7, p.1) (SOP-0504 rev03, p.3)

**Retrieved context:** SOP-0504 rev03, step 7, p.1, SOP-0504 rev03, step 8, p.1, SOP-0504 rev03, step 9, p.1, SOP-0504 rev03, step 4, p.1, SOP-0504 rev03, step 10, p.1, SOP-0504 rev03, step 15, p.2

**Possible reason:** LLM-judged completeness was low (0.42): It covers the core checkpoints and the form, but not every fact in the ground truth. Specifically, it leaves out the prior approval step, the website/documented information source, the screening scorecard/business-wise selected ideas output, the exact methods/criteria phrasing, and the responsibility statement.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q175 — llm_generation

**Question:** What is the description of activity, output, and documented information for Step 19, 'Idea Development as per Service Road Map'?

**Expected source:** SOP-0504 (p.2)

**Expected answer:** At Step 19, the Service Road map is prepared as per SOP 0808. The output expected is the Service Road Map. The Documented Information consists of SRM SOP0504-F04, TRM SOP0504-F05, and MRM SOP0504-F06. The Methods/Criteria column for this step states 'MRM review by respective CEO/BH as per defined frequency'. Responsibility is held by the Service Resp. - Respective Functional Heads.

**Generated answer:** Step 19, “Idea Development as per Service Road Map,” is handled by the Service Rep. or the respective functional heads. The service road map is prepared as per the referenced SOP, using the service innovation route as input, and the expected output is a Service Road Map. It is reviewed by the respective CEO/BH at the defined frequency. The documented information referenced for this step is SOP0504-F04 and SOP 008. (SOP-0504 rev03, step 19, p.2)

**Retrieved context:** SOP-0504 rev03, step 19, p.2, SOP-0504 rev03, step 14, p.2, SOP-0504 rev03, step 17, p.2, SOP-0504 rev03, step 18, p.2, SOP-0504 rev03, step 16, p.2, SOP-0504 rev03, p.5

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states the documented information is SOP0504-F04 and SOP 008; ground truth lists SRM SOP0504-F04, TRM SOP0504-F05, and MRM SOP0504-F06

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q176 — llm_generation

**Question:** What documented information and performance metrics are produced at Step 20, 'Technology Road Map Diffusion'?

**Expected source:** SOP-0504 (p.2)

**Expected answer:** At Step 20, technology diffusion is initiated as per SOP 701. The Documented Information produced includes the Patent Monitoring Sheet SOP0703-F29, the DR Monitoring Sheet SOP0703-F30, and the R&D MIS (part of Engg/MIS). The Methods/Criteria column lists four metrics tracked at this step: No. of new technology products developed; No. of patents and DR's filed; No. of new DOE, TKH, Standards; and No. of New technology products commercialized. Responsibility for this step is PMT.

**Generated answer:** At Step 20, the documented output is that technology diffusion is initiated, and the performance indicators are supported by the diffusion activity (SOP-0504 rev03, step 20, p.2). The metrics used are the number of new technologies/products developed, the number of patents and DFTs, the number of new DOE, TRM standards, and the number of new technology products commercialized (SOP-0504 rev03, step 20, p.2).

**Retrieved context:** SOP-0504 rev03, step 20, p.2, SOP-0504 rev03, step 21, p.2, SOP-703 R rev02, p.6, SOP-0504 rev03, p.5, SOP-0504 rev03, step 18, p.2, SOP-0504 rev03, step 14, p.2

**Possible reason:** LLM-judged completeness was low (0.55): It includes the performance metrics, but it does not name the documented information produced: the Patent Monitoring Sheet SOP0703-F29, the DR Monitoring Sheet SOP0703-F30, and the R&D MIS (part of Engg/MIS). It also omits the responsibility assignment to PMT.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q177 — llm_generation

**Question:** hey quick q about sop 504 - how often do they review the customer specific requirements section?

**Expected source:** SOP-0504 (p.3)

**Expected answer:** In SOP-0504 (Innovation Process), the Customer Specific Requirements section header states it is 'Reviewed once in 6 months'. It also notes that any additional CSR raised shall be adopted by the process owner at appropriate stages. The Customer and CSR Details for this SOP are both listed as 'Nil'.

**Generated answer:** I could not find the review frequency for the customer specific requirements section of SOP-0504 in the documents provided.

**Retrieved context:** SOP-0705 rev09, p.6, SOP-0504 rev03, step 17, p.2, SOP-0705 rev09, p.6, SOP-0710 rev18, p.6, SOP-0710 rev18, p.6, SOP-0710 rev18, p.7

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer does not provide the correct review frequency stated in the ground truth. It is a refusal/deflection rather than an accurate answer, though it does not introduce a direct contradiction.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q178 — llm_generation

**Question:** whats the current revision no and date shown on document 504, and does it need a signature?

**Expected source:** SOP-0504 (p.[1, 2, 3, 4, 5, 6])

**Expected answer:** The document header on every page shows 'Revision No/Date: 03 / 01.07.2024' (i.e. Revision 03, dated 01.07.2024). The page footer on every page also states: 'This is On Line approved document, No Signature Required | Controlled Document.' So the current revision is 03 and no physical signature is required since it is an online-approved, controlled document.

**Generated answer:** SOP-0504 is shown at revision 03 dated 01.07.2024 (SOP-0504 rev03, p.6). I could not find a requirement that the SOP itself needs a signature; the only signature-related note I found is for SOP0504-F01, where the approving authority was updated to the signature of the Committee Head / Counsel Authorities and the respective Dept Head (SOP-0504 rev03, p.6).

**Retrieved context:** SOP-0504 rev03, p.6, SOP-0710 rev18, p.6, SOP-0710 rev18, p.6, SOP-702R rev03, p.6, SOP-0710 rev18, p.6, SOP-0710 rev18, p.7

**Possible reason:** LLM-judged completeness was low (0.40): It covers the revision number and date, but omits the explicit ground-truth statement that the footer says 'This is On Line approved document, No Signature Required | Controlled Document.' It also adds irrelevant detail about SOP0504-F01 instead of directly answering whether the document needs a signature. | 2 unsupported claim(s) flagged by the judge: implies the document itself may need a signature by saying it could not find a requirement that the SOP itself needs a signature; introduces a signature-related note for SOP0504-F01 as if it were relevant to the document's signature requirement

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q179 — llm_generation

**Question:** in sop0504 (no hyphen) what is written under the Clause No field?

**Expected source:** SOP-0504 (p.1)

**Expected answer:** The CLAUSE NO field at the top of SOP-0504 (Innovation Process) states: 'IATF 16949 Clause Ref. - Innovation Process'.

**Generated answer:** I could not find what is written under the “Clause No” field in SOP-0504 rev03 from the pages provided.

**Retrieved context:** SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6, SOP-0504 rev03, p.6

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer contradicts the ground truth by saying the clause number field could not be found, while the verified answer specifies the exact text. It also refers to rev03 and pages provided, which are irrelevant to the asked field text. | 2 unsupported claim(s) flagged by the judge: states it could not find the Clause No field text in SOP-0504 from the pages provided; refers to SOP-0504 rev03 as if that is the relevant version for the clause field

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q180 — llm_generation

**Question:** does sop-504 list anything in its opportunity matrix?

**Expected source:** SOP-0504 (p.4)

**Expected answer:** No. In SOP-0504's Risk and Opportunity Assessment, the Opportunity Matrix table has column headers 'ISSUES', 'OPPORTUNITY', and 'CONTROL REFERENCE', but both rows under these headers are blank - no opportunities, issues, or control references have been documented. Only the Risk Matrix (above it) has populated rows (Idea Bank Manual Process, Idea Leak Prevention, and Very limited participation in Idea sharing).

**Generated answer:** I could not find any specific opportunity-matrix entry for SOP-0504 in the document passages I have. The only related item shown is the “Idea Bank Manual Process” note, which lists a risk that idea tracking is difficult and that future ideas beyond 5 years are hard to track if kept on hold, with the control reference as the existing system in SOP-504 (SOP-0504 rev03, p.4).

**Retrieved context:** SOP-702R rev03, p.6, SOP-0504 rev03, step 17, p.2, SOP-0504 rev03, p.3, SOP-0504 rev03, step 20, p.2, SOP-0501b rev04, p.5, SOP-0705 rev09, p.9

**Possible reason:** LLM-judged answer correctness was low (0.35): The generated answer correctly indicates that no specific opportunity-matrix entry was found, but it misattributes the retrieved content as if it were an opportunity-matrix note. The ground truth says the opportunity matrix is blank, while the populated item belongs to the Risk Matrix. | 2 unsupported claim(s) flagged by the judge: implies the "Idea Bank Manual Process" note is part of the opportunity matrix; treats the retrieved risk entry as the only related item shown in the opportunity matrix

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q183 — llm_generation

**Question:** What happens to Medium-to-Low scoring ideas right after idea evaluation, and what happens to Medium-to-High scoring ideas at the step after that?

**Expected source:** SOP-0504 (p.[1, 2])

**Expected answer:** After the Idea Evaluation Committee determines idea scoring acceptability (Step 8) - where low-scoring ideas are rejected/held with feedback to the initiator while medium-to-low and medium-to-high scoring ideas proceed - Medium-to-Low scoring ideas are routed, at Step 9, to the NEST/VA-VE team (shown in the flow diagram as 'Routed to B.E.S.T./VA-VE Team for Implementation'), with implementation initiated by that team as per SOP 0808. Medium-to-High scoring ideas instead proceed to Step 10, a Category decision: if the idea is a New Business Model Innovation it is initiated as per SOP 0501 Annexure-A; if it is a Product, Process, or Service Innovation it continues via connector 'A' into the flow on page 2 (toward Step 11).

**Generated answer:** Medium-to-low scoring ideas are routed to the B.E.S.T / VA-TV team for implementation, and their progress is tracked through the follow-up sheet or idea generation sheet. (SOP-0504 rev03, step 9, p.1)

Medium-to-high scoring ideas are categorized by innovation type—either product/process/service innovation or new business model innovation. (SOP-0504 rev03, step 10, p.1)

**Retrieved context:** SOP-0504 rev03, step 8, p.1, SOP-0504 rev03, step 9, p.1, SOP-0504 rev03, step 7, p.1, SOP-0504 rev03, step 10, p.1, SOP-0504 rev03, step 11, p.2, SOP-0504 rev03, step 12, p.2

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states implementation is tracked through the follow-up sheet or idea generation sheet as the direct Step 9 outcome; omits the ground-truth-specific SOP 0808 implementation reference while presenting the tracking detail as part of the step outcome

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q184 — llm_generation

**Question:** What must happen at Step 11 before the financial feasibility assessment of Step 12 occurs, and what happens if an idea fails that feasibility check?

**Expected source:** SOP-0504 (p.2)

**Expected answer:** At Step 11, 'Product, Process or Service Innovation', any innovation related to modification of product, manufacturing process, or services (such as Infrastructure, IT, Safety, Canteen, etc.) is first routed into this separate flow before financial assessment. Then at Step 12, 'Financial feasibility & Funding (Prioritization) of Ideas', the Business Finance Head conducts a feasibility assessment; based on this, an 'Approved Budget list' is produced for TRM, MRM, and SRM. If an idea is found Not Feasible at Step 12, it is rejected and feedback is given to the initiator. If Feasible, it proceeds to the Proof of Concept step (Step 15).

**Generated answer:** At Step 11, the idea must be assessed as a product, process, or service innovation, and its relevance and feasibility must be checked before the detailed path is chosen. If it passes, it moves on to Step 12. (SOP-0504 rev03, step 11, p.2)

If the idea fails the Step 12 financial feasibility assessment, it is rejected and feedback is provided to the initiator. (SOP-0504 rev03, step 12, p.2)

**Retrieved context:** SOP-0504 rev03, step 12, p.2, SOP-0504 rev03, step 15, p.2, SOP-0504 rev03, step 7, p.1, SOP-0504 rev03, step 8, p.1, SOP-0504 rev03, step 11, p.2, SOP-0504 rev03, step 14, p.2

**Possible reason:** LLM-judged completeness was low (0.50): It covers the rejection/feedback outcome at Step 12 and the general Step 11 role, but it omits the explicit routing-before-financial-assessment detail and the feasible-path continuation to Step 15. So it includes only part of the ground truth. | 1 unsupported claim(s) flagged by the judge: says that if Step 11 passes, the idea moves on to Step 12

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q189 — llm_generation

**Question:** Describe the idea-generation stage of the Innovation Process workflow, covering Steps 1 through 3.

**Expected source:** SOP-0504 (p.1)

**Expected answer:** The idea-generation stage comprises three parallel entry routes, all owned by PMT. Step 1, 'Idea Generation by Collaboration Within A Business (Internal)', uses the Idea Management Website/Application, Innovation Portal, and Innovation Workshops (Hackathon, Brainstorm, Idea workshop); teams are formed periodically and rotated every quarter to bring category-wise innovation, with a one-month turnaround time, and is also triggered by change management inputs from SOP0709 and by employee suggestions. Step 2, 'Idea Generation by Collaboration Across Businesses (Cross pollination)', uses the same Website/Portal plus bi-monthly GF (Group Functional Head) meetings held once every two months for cross-pollination of ideas via joint brainstorming sessions/workshops, recorded as GF Meeting MOM. Step 3, 'Collaboration with Outside Parties (External)', has Business Marketing and R&D Engineering jointly deciding on tech-show participation using Market Research Reports and Supplier Technology Roadmaps, with ideas from tech shows/exhibitions/conferences compiled into a Technology Trigger Sheet as per the corporate GAC. All three steps feed into the Innovation Portal's consolidated list of Ideas/Challenges on a dashboard.

**Generated answer:** The first three steps build the innovation idea pool before the workflow moves into evaluation.

- **Step 1:** PMT captures new ideas and challenges on the Idea Management Website/Application or Innovation Portal, consolidating suggestions from employees into an online dashboard. Inputs can come from user ideas or challenges driven by regulations, new products, cost reductions, market trends, new processes, technology trends, quality issues, customer inputs, or consultant inputs. The output is a consolidated list of ideas and challenges, and the step leads to Step 2. (SOP-0504 rev03, step 1, p.1)

- **Step 2:** PMT continues idea generation through collaboration and cross-functional discussion, again using the Innovation Portal. This step keeps the same input drivers and categories of innovation — product, process, and service — and produces the same kind of consolidated online idea/challenge list. It leads to Step 3. (SOP-0504 rev03, step 2, p.1)

- **Step 3:** PMT expands the search outward by collaborating with business, marketing, R&D, and engineering on opportunities from external events and forums. Supplier technology road maps are obtained from Vendor Development, and external ideas and solutions are compared with current needs and recorded for review. The output remains the consolidated innovation portal list, and the step leads to Step 4. (SOP-0504 rev03, step 3, p.1)

If you want, I can also describe how Step 4 routes these ideas into either challenge handling or direct evaluation.

**Retrieved context:** SOP-0504 rev03, step 1, p.1, SOP-703 R rev02, step 6, p.1, SOP-0504 rev03, step 2, p.1, SOP-0504 rev03, step 3, p.1, SOP-0504 rev03, step 11, p.2, SOP-0504 rev03, step 10, p.1

**Possible reason:** LLM-judged answer correctness was low (0.55): The generated answer correctly identifies the three steps and their general purpose, but it misses several ground-truth specifics and adds some unsupported details. In particular, it omits the Hackathon/Brainstorm/Idea workshop, quarterly team rotation, one-month turnaround, bi-monthly GF meetings, GF Meeting MOM, tech-show participation decision-making, Market Research Reports, Supplier Technology Roadmaps, Technology Trigger Sheet, and the corporate GAC. | 2 unsupported claim(s) flagged by the judge: states Step 2 uses the same input drivers and categories of innovation as Step 1; states Step 3's output remains the consolidated innovation portal list

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q190 — llm_generation

**Question:** Describe the challenge-handling and idea-evaluation stage of the workflow, covering Steps 4 through 8.

**Expected source:** SOP-0504 (p.1)

**Expected answer:** At Step 4, 'Idea/Challenge?', all posted challenges/problems become part of a repository maintained within the idea management software, producing a Quarterly Consolidation of Ideas (responsibility: Idea Evaluation Committee). At Step 5, 'Routing of challenges', challenges are routed to either the corporate BEST Team or the respective Business unit for solving - the corporate BEST team assigns the project to the concerned Business unit's BEST team. At Step 6, 'Generate Idea for solving problem', R&D and the Respective Business units perform brainstorm analysis to generate ideas for tackling the identified challenge. At Step 7, 'Idea Evaluation', the Respective Functional Head approves the idea, and the Idea Evaluation Committee then evaluates it in an Idea Evaluation Committee meeting against the checkpoints: Clear & Concise, Usability, Development Time, Potential, and Development/Implementation feasibility, documented via the Idea Assessment Sheet SOP0504-F01. At Step 8, 'Idea Scoring acceptable?', low-scoring ideas are rejected/held with feedback given to the idea initiator, while medium and high scoring ideas move on to the next steps.

**Generated answer:** At this stage, the workflow separates incoming items into challenges or ideas, routes challenges for analysis, generates solution ideas, and then scores those ideas for acceptance. (SOP-0504 rev03, steps 4-8, p.1)

Step 4: the Idea Evaluation Committee classifies dashboard items as either a challenge-routing case or a direct idea-evaluation case. The step uses the quarterly consolidated list of ideas/challenges, and it leads either to challenge routing or to idea evaluation depending on the classification. (SOP-0504 rev03, step 4, p.1)

Step 5: challenges are routed by the Idea Evaluation Committee to the corporate BEST team or the respective business unit, and the corporate BEST team assigns the project to the concerned function for analysis. (SOP-0504 rev03, step 5, p.1)

Step 6: R&D and the respective business units brainstorm solutions for the challenge, and the generated ideas are captured back on the dashboard. (SOP-0504 rev03, step 6, p.1)

Step 7: the Idea Evaluation Committee evaluates the ideas using the Idea Assessment Sheet, checking clarity, usefulness, development time, potential, and implementation feasibility. The output is a screening scorecard or business-wise selected ideas. (SOP-0504 rev03, step 7, p.1)

Step 8: the committee scores and classifies the ideas. Low-scoring ideas are rejected and feedback is given to the initiator; medium-to-low scoring ideas move to B.E.S.T / VA-TV implementation; and medium-to-high scoring ideas move to the next category step. (SOP-0504 rev03, step 8, p.1)

**Retrieved context:** SOP-0504 rev03, step 4, p.1, SOP-0504 rev03, step 5, p.1, SOP-0504 rev03, step 7, p.1, SOP-0504 rev03, step 8, p.1, SOP-0504 rev03, step 6, p.1, SOP-0504 rev03, step 9, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states that medium-to-low scoring ideas move to B.E.S.T / VA-TV implementation as part of Step 8; states that medium-to-high scoring ideas move to the next category step as part of Step 8

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q191 — llm_generation

**Question:** Describe the roadmap-development sub-stage of the workflow where the Manufacturing, Technology, and Service Road Maps are each developed (Steps 17-19).

**Expected source:** SOP-0504 (p.2)

**Expected answer:** This sub-stage consists of three parallel steps following the routing at Step 16. Step 17, 'Idea Development as per Manufacturing Road Map', prepares the Manufacturing Road Map as per SOP 704 & SOP 0707; it is documented via MRM SOP0504-F06, reviewed by the respective CEO/BH per a defined frequency, and owned by the Manufacturing Resp. - Operational Head. Step 18, 'Idea Development as per Technology Road Map', prepares the Technology Road Map; it is documented via the Handover checklist of R&D Products SOP0703R-F02 and TRM SOP0504-F05, and owned by the Product Resp. - R&D Head. Step 19, 'Idea Development as per Service Road Map', prepares the Service Road Map as per SOP 0808; it is documented via SRM SOP0504-F04, TRM SOP0504-F05, and MRM SOP0504-F06, and owned by the Service Resp. - Respective Functional Heads.

**Generated answer:** This is the point where the innovation process branches into the appropriate roadmap path and then converges again for diffusion and monitoring.

- First, the innovation is routed by type to the function that will prepare the roadmap: process innovation goes to the manufacturing route, product innovation to the technology route, and service innovation to the service route. (SOP-0504 rev03, step 16, p.2)
- For a process innovation, Manufacturing responsible / the Operational Head prepares the Manufacturing Roadmap. The step uses the process-innovation route as input, produces the Manufacturing Road Map, is reviewed by the respective CEO/BH at the defined frequency, and then leads to step 20. (SOP-0504 rev03, step 17, p.2)
- For a product innovation, the Product Responsible / R&D Head prepares the Technology Road Map. The step uses the product-innovation route as input, produces the Technology Road Map, is reviewed by the respective CEO/BH at the defined frequency, and then leads to step 20. (SOP-0504 rev03, step 18, p.2)
- For a service innovation, the Service Representative / respective functional heads prepare the Service Road Map as per the referenced SOP. The step uses the service-innovation route as input, produces the Service Road Map, is reviewed by the respective CEO/BH at the defined frequency, and then leads to step 20. (SOP-0504 rev03, step 19, p.2)
- After these roadmap-development branches, step 20 starts Technology Road Map Diffusion, tracking patents, DFTs, new technology commercialization, and related performance indicators. (SOP-0504 rev03, step 20, p.2)

**Retrieved context:** SOP-0504 rev03, step 17, p.2, SOP-0504 rev03, p.5, SOP-0504 rev03, step 16, p.2, SOP-0504 rev03, step 14, p.2, SOP-0504 rev03, step 18, p.2, SOP-0504 rev03, step 19, p.2

**Possible reason:** 3 unsupported claim(s) flagged by the judge: states step 18 uses only SOP0504-F03 as a reference; states step 19 uses SOP-008 instead of SOP 0808; adds step 20 diffusion details not part of the requested sub-stage

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q217 — llm_generation

**Question:** On what day of the week are new associates preferably asked to join, and why?

**Expected source:** SOP-0603 (p.1)

**Expected answer:** New associates are to join on any one day of the week, preferably Monday, so that their Level 1 training (2-5 days) could be completed in the same week and there is no overlap with the next batch, as stated in Step 3 of the Associate Training process flow.

**Generated answer:** I could not find any passage that states a preferred day of the week for new associates to join. The document only says that joining at the shop floor is controlled so L1 training is completed before deployment (SOP-0603 rev14, step 3, p.1).

**Retrieved context:** SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, p.10, SOP-0603 rev14, step 4, p.1, SOP-0603 rev14, p.8, SOP-0603 rev14, p.8, SOP-0603 rev14, p.5

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer correctly notes that the retrieved passage does not state a preferred day of the week and that joining is controlled so L1 training is completed before deployment. However, it misses the ground-truth fact that Monday is the preferred day and gives an incomplete answer to the question asked.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q218 — llm_generation

**Question:** In the Associate Training trainer-selection process, who gives the final approval for selecting a trainer, and who is involved before that approval?

**Expected source:** SOP-0603 (p.2)

**Expected answer:** Per Step 17 of the Associate Training flow, trainer selection is to be done by the respective HOD, then reviewed by PH/OH (Plant Head/Other Head), and finally approved by BH. The training material for the trainer is separately prepared by the respective trainer, checked by the respective HOD, and approved by PH (Plant Head).

**Generated answer:** I could not find a named final approver for trainer selection in the associate-training flow. The selection step says trainer selection is done as per criteria by the Training Cell (Production/Respective HOD), using a list of nominated qualified trainers and trainer criteria, and another step says HR / Training Cell ensures qualified trainer availability as per FSDC criteria. (SOP-0603 rev14, step 17, p.2; SOP-0603 rev14, step 8, p.3)

The only explicit approval point I found in the training flow is GH approval when the training is more than 3 days, but that is stated for the training schedule, not specifically for trainer selection. (SOP-0603 rev14, step 3, p.3)

```mermaid
flowchart TD
    Empty["No matching steps found"]
```

**Retrieved context:** SOP-0603 rev14, step 17, p.2, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.5, SOP-0603 rev14, p.6, SOP-0603 rev14, step 8, p.3, SOP-0603 rev14, step 3, p.3

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer directly contradicts the ground truth by saying no named final approver could be found, while the ground truth states BH gives the final approval after PH/OH review. It also incorrectly shifts the approval to GH for >3 days training, which is unrelated to trainer selection. | 4 unsupported claim(s) flagged by the judge: states there is no named final approver for trainer selection; says trainer selection is done by the Training Cell (Production/Respective HOD) using a list of nominated qualified trainers and trainer criteria; says the only explicit approval point is GH approval for training longer than 3 days and implies it applies to the trainer-selection question

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q219 — llm_generation

**Question:** What minimum time gap is required between an associate's last special-skill update and a recommendation for their next special skill or CTQ process?

**Expected source:** SOP-0603 (p.1)

**Expected answer:** Per Step 10 of the Associate Training flow, the Group Leader should recommend an associate for Multiskilling/CTQ processes based on the skill matrix sheet, ensuring the recommendation for the next special skill is based on a gap of at least three months since the associate's last special skill updation.

**Generated answer:** The closest explicit rule I found is that refresher training for L3/L4 associates is planned after 6 months or after the last skill update, so the minimum time gap stated in the SOP is 6 months (SOP-0603 rev14, step 13, p.2). I could not find a separate rule that specifically says “special skill” or “CTQ process” must wait a different amount of time.

**Retrieved context:** SOP-0603 rev14, p.9, SOP-0603 rev14, step 11, p.1, SOP-0603 rev14, p.5, SOP-0603 rev14, p.10, SOP-0603 rev14, step 10, p.1, SOP-0603 rev14, step 13, p.2

**Possible reason:** LLM-judged answer correctness was low (0.30): The generated answer identifies a 6-month refresher-training interval, but that does not answer the asked minimum gap for recommending the next special skill or CTQ process. The ground truth specifies at least three months since the last special skill updation for the recommendation. | 2 unsupported claim(s) flagged by the judge: states the minimum time gap is 6 months; implies the SOP contains a rule about refresher training being the relevant standard for special skill or CTQ recommendations

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q221 — llm_generation

**Question:** Explain the full set of criteria an associate must meet to qualify at Level 2 skill assessment, along with the related documented information.

**Expected source:** SOP-0603 (p.1)

**Expected answer:** Per Step 7 of the Associate Training flow, the test paper pass percentage must be >= 80%. The minimum requirements for qualifying are: a) Minimum 80% achievement of Cycle Time (C.T.) (only for product specific core activities); b) Zero defect generation; c) Zero accidents, i.e. pass the Poison Cake test; and d) Pass the poison test for quality (only for product specific core activities). On qualifying, the associate is deputed on the job as part of Level 3 training. The documented information generated/used includes the Skill Card (SOP-0603-F10), Test Papers LV2 (SOP-0603-F12), Poison test plan (SOP-0603-F25), Poison test check Sheet (SOP-0603-F26), Defect Quantity (SOP-0603-F27), and the 10 Cycle Operator Observance - New Operators check sheet (SOP-0603-F43), with reference material in the Poison Test and Defect Gallery learning-folder resources.

**Generated answer:** The Level 2 sequence requires the associate to complete Level 2 training first: the minimum training days are as per SOP-0603-F42, and three days of practical training are mandatory. The step is handled by the Training Cell (Production/Respective HOD). (SOP-0603 rev14, step 6, p.1)

To qualify in the linked skill assessment, the pass mark is above 80%, CTQ performance is checked, and zero defects and zero accidents are expected where applicable. The assessment uses the skill card, test papers, and evaluation data as inputs, and the result is Qualified / Not qualified. (SOP-0603 rev14, step 7, p.1)

The related documented information named for this assessment is the Associate Skill Card, Test Papers LV1/LV2/LV3/LV4, SOP-0603-F42, SOP-0603/F25, and SOP-0603/F26. The Associate Skill Card record is retained for 3 years. (SOP-0603 rev14, step 7, p.1; SOP-0603 rev14, p.5)

**Retrieved context:** SOP-0603 rev14, step 12, p.1, SOP-0603 rev14, step 18, p.2, SOP-0603 rev14, step 9, p.1, SOP-0603 rev14, p.9, SOP-0603 rev14, step 5, p.1, SOP-0603 rev14, step 7, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states the Associate Skill Card record is retained for 3 years; implies SOP-0603-F42 is part of the related documented information for the Level 2 skill assessment

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q225 — llm_generation

**Question:** In Revision 14 (25.07.2026), what specific changes were made to the Staff Training process flow (PFD-2)?

**Expected source:** SOP-0603 (p.10)

**Expected answer:** Revision 14 (dated 25.07.2026) of SOP-0603 made several Staff-training-specific (PFD-2) changes, among the listed items: Step 1 for Staff was modified; Step 2 was modified so that training need identification for new joiners is based on the FSDC filled, to be done within 30 days of filling the FSDC or within 240 days of their joining, whichever is earlier, and the learning principle of 70 (On the job) : 20 (Social/Peer Learning) : 10 (Formal Training Programs) was added with more focus on self-driven learning; Step 4 was updated so the Annual Training Calendar is prepared by the 2nd week of June every year; Steps 10 and 11 had the Training Attendance sheet (SOP-0603-F07) and Feedback form (SOP-0603-F08) added, noting these may be physical or collected online via Microsoft Forms as long as topics comply with the respective form; and Step 16 was updated so skill level review follows the defined FSDC workflow. The revision also removed CSR references from Steps 2, 7, 10 and 20 of the PFDs and from the References sheet, and updated the Revision History entries for SOP0603/F16 and SOP0603/F23.

**Generated answer:** Revision 14 says the Staff Training flow was updated to define associate levels L1–L4, revise the associate onboarding and L1/L2/L3/L4 training steps, update the CTQ/OJT and refresher-training logic, adjust training-need identification and annual calendar rules, and add rescheduled training plus feedback tracking. (SOP-0603 rev14, p.10)

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, p.9, SOP-0603 rev14, p.10, SOP-0603 rev14, p.10, SOP-0719 rev04, p.6, SOP-0603 rev14, p.10

**Possible reason:** LLM-judged completeness was low (0.42): It includes only a subset of the ground-truth facts and stops at a summary level. The ground truth lists multiple distinct step-level edits and removals that are not mentioned in the generated answer. | 3 unsupported claim(s) flagged by the judge: states associate levels L1–L4 were defined; states associate onboarding and L1/L2/L3/L4 training steps were revised; states CTQ/OJT logic was updated

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q227 — llm_generation

**Question:** Describe how functional and behavioural skills are identified for staff employees under the Training Needs Identification process.

**Expected source:** SOP-0603 (p.3)

**Expected answer:** Per Step 1 of the Staff Training flow ('Role wise skill identification through FSDC/PMS'), functional skill identification is done by the GFH for each function, focusing on four critical RD-based skills; in addition, three fixed skills are identified by the Corporate HR team based on management recommendations, and this exercise is completed by the end of June in each financial year. Behavioural skill is identified by the Reporting manager through the Performance Appraisal. The output is the Functional Skill Development Card (FSDC), documented as SOP-0603-F30, available on the FSDC Edge platform accessible through Mindasparsh (template format may vary on the platform), with reference to the FSDC presentation (SOP0603_WI-06). The responsibility lies with the reporting manager and reviewer; the CEO is accountable for their respective domains and the GFH for their functions at the Corporate level.

**Generated answer:** For staff employees, the SOP says the first step is role-wise skill identification through FSDC/PMS, using the Functional Skill Development Card to map each employee’s required skills. Customer requirements, statutory/regulatory requirements, and functional requirements are used as inputs for this identification and for the training-needs review based on role-wise skill gaps. (SOP-0603 rev14, step 1, p.3) (SOP-0603 rev14, step 2, p.3) (SOP-0603 rev14, p.3)

I could not find a separate method for identifying behavioural skills in the provided pages.

**Retrieved context:** SOP-0603 rev14, step 2, p.3, SOP-0603 rev14, step 1, p.3, SOP-0603 rev14, step 8, p.3, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, p.3, SOP-0603 rev14, step 16, p.4

**Possible reason:** LLM-judged answer correctness was low (0.58): The answer correctly captures the role-wise skill identification through FSDC/PMS and the use of role-wise skill gaps/requirements as inputs. However, it misses the ground-truth specifics about who identifies functional and behavioural skills, the four critical RD-based skills, the three fixed skills, the June deadline, and the responsibilities/accountability details.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q228 — llm_generation

**Question:** What are the qualifying criteria for Level 4 ('Train the Trainer') skill assessment, and which documents record the result?

**Expected source:** SOP-0603 (p.2)

**Expected answer:** Per Step 18 of the Associate Training flow, to qualify at Level 4 an associate must achieve a test pass percentage >= 90%, Cycle Time (C.T.) achievement of 100% with 0 defects, and must have worked at least 12 months after achieving L3 level. The result is recorded in the updated Associate Skill Card (SOP-0603-F10) and Test Papers LV4 (SOP-0603-F14).

**Generated answer:** For Level 4 (“Train the Trainer”), the pass criteria are the same as the earlier levels: the assessment requires a score above 80%, CT achievement of 100%, zero defects, and at least 12 months of work after achieving L3. (SOP-0603 rev14, step 18, p.2)

The result is recorded through the associate skill card and the test papers for LV1, LV2, LV3, and LV4, with the assessment output marked as “Qualified / Not qualified.” (SOP-0603 rev14, step 18, p.2)

**Retrieved context:** SOP-0603 rev14, step 12, p.1, SOP-0603 rev14, step 18, p.2, SOP-0603 rev14, step 9, p.1, SOP-0603 rev14, step 5, p.1, SOP-0603 rev14, step 7, p.1, SOP-0603 rev14, step 17, p.2

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states the score threshold is above 80% for Level 4 assessment

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q229 — llm_generation

**Question:** Who is listed as the process owner in SOP0603 for Training?

**Expected source:** SOP-0603 (p.[1, 3])

**Expected answer:** The Process Owner listed for SOP0603 (Training) is 'CEO / GFH / Group Head PR / Plant HR'.

**Generated answer:** I could not find an explicit process owner named for SOP-0603 in the provided pages. The training steps assign responsibility to the Unit HRM Head for training types and recruitment, HR / Training Cell for staff skill identification and training planning, and Training Cell (Production/Respective HOD) for most associate-training and execution steps. (SOP-0603 rev14, step 1, p.1; SOP-0603 rev14, step 3, p.3; SOP-0603 rev14, step 4, p.1; SOP-0603 rev14, steps 10-16, pp.2-4)

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer does not provide the actual process owner from the ground truth and instead says it could not be found. It also adds responsibility details that are not the requested answer. | 2 unsupported claim(s) flagged by the judge: states there is no explicit process owner named in the provided pages; claims the training steps assign responsibility to Unit HRM Head, HR / Training Cell, and Training Cell (Production/Respective HOD) as the relevant owners

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q230 — llm_generation

**Question:** What IATF and ISO clause references does SOP 0603 map to?

**Expected source:** SOP-0603 (p.[1, 3])

**Expected answer:** SOP 0603 (Training) maps to IATF 16949 Clause Ref. 7.1.2, and to ISO 14001 & ISO 45001 Clause 7.3.

**Generated answer:** I could not find specific IATF or ISO clause references for SOP 0603 in the provided pages. The only standards-related references I found are that IATF is defined as “International Automotive Task Force” (SOP-0603 rev14, p.7), and that revision 04 says the SOP was aligned with ISO 14001:2015 and ISO 45001:2018 requirements (SOP-0603 rev14, p.8).

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer does not provide the requested clause references and instead says it could not find them. It also adds unrelated standard-description text; the ground truth specifically names IATF 16949 Clause 7.1.2 and ISO 14001 & ISO 45001 Clause 7.3. | 3 unsupported claim(s) flagged by the judge: says the provided pages do not contain specific IATF or ISO clause references; states IATF is defined as International Automotive Task Force in the cited page context; states revision 04 only says the SOP was aligned with ISO 14001:2015 and ISO 45001:2018 requirements

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q231 — llm_generation

**Question:** How frequently is the risk and opportunity assessment reviewed in SOP-603?

**Expected source:** SOP-0603 (p.6)

**Expected answer:** The Risk and Opportunity Assessment section of the document is headed 'RISK AND OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)', meaning it is reviewed once every 12 months.

**Generated answer:** I couldn’t find the review frequency for the risk and opportunity assessment in the SOP-0603 passages provided.

**Retrieved context:** SOP-0504 rev03, p.3, SOP-0504 rev03, step 17, p.2, SOP-0603 rev14, p.5, SOP-0710 rev18, p.3, SOP-0705 rev09, p.9, SOP-0603 rev14, p.5

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer does not state the correct frequency, which is once every 12 months. It is a non-answer that avoids a wrong claim, but it fails to provide the verified fact.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q232 — llm_generation

**Question:** what classification level is marked on the pages of sop-0603?

**Expected source:** SOP-0603 (p.[5, 6, 7, 9])

**Expected answer:** The document is marked 'Classification: Internal' on its pages (e.g. the References, Risk/Opportunity, Abbreviations, and Revision History pages).

**Generated answer:** I could not find a classification level marked on the SOP-0603 pages in the document passages provided. The material shown for SOP-0603 covers the procedure steps, reference documented information, risk and opportunity assessment, performance indicators, abbreviations, and revision history, but it does not state a classification level. (SOP-0603 rev14, pp.1-10)

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer directly contradicts the ground truth, which says the pages are marked 'Classification: Internal'. It incorrectly claims no classification level could be found. | 2 unsupported claim(s) flagged by the judge: states that no classification level was found on the SOP-0603 pages; says the material shown does not state a classification level

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q233 — llm_generation

**Question:** According to document 603, what ratio of learning principles applies when carrying out trainings identified from the FSDC?

**Expected source:** SOP-0603 (p.3)

**Expected answer:** Document 603 specifies a learning-principles ratio of 70 (On the job) : 20 (Social / Peer Learning) : 10 (Formal Training Programs) to apply when carrying out trainings identified from the FSDC, with more focus on self-driven learning.

**Generated answer:** I could not find the ratio of learning principles for trainings identified from the FSDC in the documents provided.

**Retrieved context:** SOP-0603 rev14, step 2, p.3, SOP-0603 rev14, step 8, p.3, SOP-0603 rev14, p.10, SOP-0603 rev14, p.5, SOP-0603 rev14, p.9, SOP-0603 rev14, step 1, p.3

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer does not answer the question and incorrectly claims the ratio could not be found, while the ground truth explicitly states the 70:20:10 learning-principles ratio. It therefore contradicts the verified answer. | 1 unsupported claim(s) flagged by the judge: claims the ratio of learning principles could not be found in the provided documents

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q234 — llm_generation

**Question:** Per the 0603 training SOP, what performance indicator reference is used to track the training process?

**Expected source:** SOP-0603 (p.6)

**Expected answer:** The 0603 training SOP references 'MIS SQPCDM (6M wise)' as its performance indicator, i.e. the Safety-Quality-Productivity-Cost-Delivery-Morale Management Information System reviewed on a six-monthly basis.

**Generated answer:** I could not find the performance-indicator reference for SOP-0603 in the provided passages. The training step shown here says attendance, feedback, and tracking records are updated, but it does not name the performance-indicator reference itself (SOP-0603 rev14, step 10, p.3).

**Retrieved context:** SOP-0603 rev14, p.5, SOP-0603 rev14, p.9, SOP-0603 rev14, p.10, SOP-0603 rev14, p.5, SOP-0603 rev14, p.5, SOP-0603 rev14, p.9

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer does not provide the requested performance indicator reference and instead says it could not be found. It is therefore incorrect relative to the ground truth, though it does accurately reflect the limited retrieved context.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q235 — llm_generation

**Question:** According to Uno Minda's SOP no. 0603, who is responsible for functional trainings in the Staff Training process?

**Expected source:** SOP-0603 (p.3)

**Expected answer:** Per Step 8 of the Staff Training flow, Functional training SPOC's (Single Point of Contacts) are responsible for functional trainings. Internal or External trainer availability must be ensured before conducting functional trainings, and the Domain & Business HR Head, with the help of a competent external agency, is tasked with transforming subject matter/functional experts into effective internal trainers and facilitators.

**Generated answer:** I couldn’t find an explicit passage in SOP-0603 that names the responsible role for “functional trainings.” The staff-training branch is assigned to the Unit HRM Head, and the specific training steps shown in the process are assigned to the Training Cell (Production/Respective HOD). (SOP-0603 rev14, p.1) (SOP-0603 rev14, step 6, p.1) (SOP-0603 rev14, step 17, p.2)

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, p.5, SOP-0603 rev14, p.8, SOP-0603 rev14, p.10, SOP-0603 rev14, p.8, SOP-0603 rev14, p.1

**Possible reason:** LLM-judged answer correctness was low (0.30): The generated answer correctly notes that the staff-training branch belongs to the Unit HRM Head and that some training steps are assigned to the Training Cell (Production/Respective HOD). However, it fails to answer the specific question about functional trainings, which the ground truth says are handled by Functional training SPOC's and supported by Domain & Business HR Head, so the core answer is incomplete/misaligned. | 1 unsupported claim(s) flagged by the judge: implies the question cannot be answered from SOP-0603, despite the ground truth providing the responsible roles

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q236 — llm_generation

**Question:** In the Associate Training flow, what must happen before Level 2 training begins, and what happens immediately after an associate passes the Level 2 skill assessment?

**Expected source:** SOP-0603 (p.1)

**Expected answer:** Before Level 2 training can begin, the associate must complete the 2-5 day Level 1 training at the Plant Central DOJO (Step 4) and pass the Level 1 skill assessment with pass % >= 80, after which Unit HRM hands over the associate to the respective HOD for Level 2 training (Step 5); if the associate fails, 3 days of retraining and re-testing are planned instead. Level 2 training itself (Step 6) is offline process training in the DOJO room targeting zero accidents, desired cycle time, and rejection rate. After the associate passes the Level 2 skill assessment (Step 7: test paper pass % >= 80%, min. 80% C.T. achievement, zero defects, zero accidents/pass Poison Cake test, pass poison test for quality), the associate is deputed on the job as part of Level 3 training (Step 8).

**Generated answer:** Before Level 2 training begins, the associate must complete Level 1 training at Plant Central DOJO and pass the Level 1 skill assessment with a score above 80%; the skill card is updated, and if the associate is not qualified, L1 training is planned again for 3 days and the test is retaken. (SOP-0603 rev14, step 4, p.1; step 5, p.1)

After the Level 2 skill assessment is passed, the associate moves into Level 3 training and is deputed on the job to work independently as per the On Job Training Matrix. (SOP-0603 rev14, step 7, p.1; step 8, p.1)

**Retrieved context:** SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, step 12, p.1, SOP-0603 rev14, step 4, p.1, SOP-0603 rev14, step 18, p.2, SOP-0603 rev14, step 19, p.2

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states the skill card is updated before Level 2 begins; this is not part of the ground truth for the pre-Level 2 transition

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q237 — llm_generation

**Question:** What must happen before an associate is nominated for CTQ/multiskilling training, and what happens after the associate passes the CTQ skill assessment?

**Expected source:** SOP-0603 (p.[1, 2])

**Expected answer:** Before CTQ/multiskilling nomination, the associate must already be L3-qualified: per Step 9, monitoring of zero-defect quality and 100% cycle-time achievement is done for the minimum number of days defined in SOP-0603-F42, with assessment by the respective trainer, checked by the Line Leader/Group Leader, and approved by the Supervisor, producing an updated Skill Card and L3-qualified associate list. Then, per Step 10, only L3/L4 associates are eligible for deployment to CTQ/multiskilling, and the Group Leader recommends the associate based on the skill matrix (with at least a 3-month gap since the last special-skill update), after which the associate is deputed on the job as part of CTQ process/multiskilling training (Step 11). After the associate passes the CTQ skill assessment (Step 12, using the same assessment criteria as L1->L2->L3), the process flow moves into preparing the list of associates and training plan for refresher training (Step 13), where refresher training is planned only for L3/L4 associates after 6 months of their last skill update.

**Generated answer:** Before CTQ/multiskilling deployment, the Training Cell identifies L3/L4 associates for CTQ and multiskilling and prepares the training plan for those processes; only on-roll/FI associates are considered, and CTQ practical training is mandatory for at least 15 days. (SOP-0603 rev14, step 10, p.1; SOP-0603 rev14, step 11, p.1)

After the CTQ skill assessment, the associate is marked “Qualified” or “Not qualified”; the pass criteria are above 80%, 100% CT achievement, zero defects, and at least 12 months after L3. Once qualified, the associate is deputed to CTQ/on-job deployment, and at Level 4 the associate is also put on the probable Line Leader candidate list and visibly identified on the shop floor as CTQ trained, with appreciation and recognition given. (SOP-0603 rev14, step 18, p.2; SOP-0603 rev14, step 11, p.1; SOP-0603 rev14, step 19, p.2)

**Retrieved context:** SOP-0603 rev14, step 11, p.1, SOP-0603 rev14, step 10, p.1, SOP-0603 rev14, step 19, p.2, SOP-0603 rev14, p.9, SOP-0603 rev14, step 9, p.1, SOP-0603 rev14, step 8, p.1

**Possible reason:** LLM-judged answer correctness was low (0.42): The answer captures some relevant CTQ steps, but it misses the key prerequisite that the associate must already be L3-qualified and approved through the prior skill-assessment/skill-card process before nomination. It also adds unsupported details about post-assessment deployment and Level 4 candidate recognition that are not what the ground truth asks for. | 3 unsupported claim(s) flagged by the judge: states that after passing the CTQ skill assessment the associate is deputed to CTQ/on-job deployment; adds that Level 4 associates are put on the probable Line Leader candidate list and visibly identified on the shop floor as CTQ trained; adds that appreciation and recognition are given after the CTQ skill assessment

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q238 — llm_generation

**Question:** In the Associate Training flow, what prerequisites must be met before an associate undergoes Level 4 'Train the Trainer' skill assessment, and what happens if the associate qualifies?

**Expected source:** SOP-0603 (p.2)

**Expected answer:** Before Level 4 assessment, Step 16 requires that the list of associates for L4 training be prepared (considered in the annual/half-yearly/monthly calendar, clearing prior backlog first), that the associate has worked at least 12 months after L3, and that only On Roll associates are considered for L4 training. Step 17 then requires selecting and developing the trainer per criteria: trainer selection done by the respective HOD, reviewed by PH/OH, and approved by BH, with training material prepared by the trainer, checked by the HOD, and approved by the Plant Head (PH), developing the identified trainers at DOJO Rooms. If the associate qualifies at Level 4 skill assessment (Step 18: pass % >= 90, C.T. achievement 100% and 0 defects, having worked at least 12 months after achieving L3), then per Step 19 the Level 4 associate is put in the list of probable Line Leader candidates, deputed on a visually-identified CTQ process/station, and given appreciation and recognition; this feeds into Step 20, Monthly MIS preparation and review, showing how many associates transferred from one level to the next.

**Generated answer:** Before the Level 4 skill assessment, the associate must be included in the L4 training plan, with backlog and skill status considered, and must complete the L4 “Train the Trainer” training so they can guide others and support problem solving (SOP-0603 rev14, step 16, p.2; SOP-0603 rev14, step 17, p.2). For the assessment itself, the criteria are the same as earlier levels, with a pass mark above 80%, CT achievement of 100%, zero defects, and at least 12 months of work after achieving L3 (SOP-0603 rev14, step 18, p.2).

If the associate qualifies, the next step is to put them in the list of probable Line Leader candidates; they are also deputed to CTQ processes, visibly identified on the shop floor as CTQ trained, and given appreciation and recognition (SOP-0603 rev14, step 19, p.2).

**Retrieved context:** SOP-0603 rev14, step 17, p.2, SOP-0603 rev14, step 19, p.2, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 4, p.1, SOP-0603 rev14, step 12, p.1, SOP-0603 rev14, step 2, p.1

**Possible reason:** LLM-judged completeness was low (0.50): It includes the headline steps, but not every distinct prerequisite in the ground truth: the associate being on-roll only, the annual/half-yearly/monthly calendar with prior backlog cleared first, and the trainer selection/development details involving HOD, PH/OH, BH, and DOJO Rooms. It does cover the qualification outcome in Step 19. | 2 unsupported claim(s) flagged by the judge: states the Level 4 pass mark is above 80%; implies the associate must complete the L4 training before the skill assessment as a prerequisite

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q239 — llm_generation

**Question:** In the Staff Training flow, what must happen before the decision is made on whether training will be sourced internally or externally, and what happens immediately after external training provider agencies are selected?

**Expected source:** SOP-0603 (p.3)

**Expected answer:** Before the internal-vs-external decision (Step 5), Training Needs Identification for all staff must occur via FSDC/PMS by the 1st week of June (Step 2), drawing on appraisal inputs, FSDC, customer-specific requirements, regulatory/legislative requirements, new product/technology/process needs, and market requirements; if the training exceeds 7 days and is Operational, GFH approval must be obtained 10 days in advance (Step 3); and the Annual Training Calendar must be prepared by the 2nd week of June (Step 4). After external training provider agencies are selected for the identified topics per the defined criteria, e.g. CII, ACMA, MACE, External Experts & Universities (Step 6), the training details (topics, schedule, etc.) are communicated to the external agency via email (Step 7).

**Generated answer:** Before the internal/external decision, HR/Training Cell must prepare the Annual Training Calendar, aligned to the identified training needs and internal/external topics, by the end of January. (SOP-0603 rev14, step 4, p.3) The next step is to decide whether the training is internal or external using that calendar. (SOP-0603 rev14, step 5, p.3)

Immediately after the external training provider agencies are selected, HR/Training Cell communicates the training details to those agencies as per the calendar, by email. (SOP-0603 rev14, step 7, p.3)

**Retrieved context:** SOP-0603 rev14, step 6, p.3, SOP-0603 rev14, step 5, p.3, SOP-0603 rev14, step 7, p.3, SOP-0603 rev14, p.6, SOP-0603 rev14, p.9, SOP-0603 rev14, step 8, p.3

**Possible reason:** LLM-judged completeness was low (0.50): It covers only one of the ground-truth preconditions and the immediate post-selection action. It does not include the other distinct facts the ground truth mentions: training needs identification via FSDC/PMS, the approval requirement for >7 day operational training, and the specific selection criteria/examples for external agencies. | 1 unsupported claim(s) flagged by the judge: states the annual training calendar is prepared by the end of January before the internal/external decision

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q240 — llm_generation

**Question:** What must happen before the Training Memo is circulated in the Staff Training flow, and what happens after the training is conducted?

**Expected source:** SOP-0603 (p.3)

**Expected answer:** Before the Training Memo is circulated (Step 9), the availability of Internal or External trainers must be ensured before conducting functional trainings, with Functional training SPOCs responsible for functional trainings and the Domain & Business HR Head, with help from a competent external agency, transforming subject-matter/functional experts into effective internal trainers and facilitators (Step 8). Participants are then selected and communicated to at least 1 week in advance (also to Unit HRM for Path Shala programmes). After the training is conducted as per the plan/calendar (Step 10, with employee training updated in the Training Tracking Sheet and unexecuted trainings reviewed in the Systems Meeting; if rescheduled, a new itinerary is circulated and the plan updated in the same month), the training attendance, feedback, and suggestions received are compiled (Step 11), and - if required - project allocation is decided within 3 days of the employee's return, per the reporting manager's decision (Step 12).

**Generated answer:** Before the Training Memo is circulated, the flow ensures that qualified trainers are available as per FSDC criteria, and the training details are communicated to the external provider agencies according to the calendar. (SOP-0603 rev14, step 8, p.3; SOP-0603 rev14, step 7, p.3)

After the training is conducted, attendance, feedback, and tracking records are updated and employee progress is reviewed in the system. Then the attendance, feedback, and suggestions records are completed and filed; if the training is rescheduled, a new training plan is circulated. (SOP-0603 rev14, step 10, p.3; SOP-0603 rev14, step 11, p.3; SOP-0603 rev14, step 11, p.3)

**Retrieved context:** SOP-0603 rev14, step 9, p.3, SOP-0603 rev14, step 10, p.3, SOP-0603 rev14, step 7, p.3, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, step 14, p.2, SOP-0603 rev14, step 17, p.2

**Possible reason:** LLM-judged answer correctness was low (0.42): The generated answer captures some of the post-training actions correctly, but it does not accurately state the required pre-memo condition from the ground truth. It also adds an unsupported claim about communicating training details to external provider agencies, which is not what happens before the Training Memo is circulated in the Staff Training flow. | 1 unsupported claim(s) flagged by the judge: says training details are communicated to external provider agencies before the Training Memo is circulated | Workflow step sequence check failed: The order is not fully correct because it inserts an unrelated step before the memo circulation and does not include the required participant-selection/advance-notice step. The post-training portion is also incomplete, missing the project-allocation follow-up.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q241 — llm_generation

**Question:** What must occur before the Training Effectiveness evaluation in the Staff Training flow, and what happens if the training is judged not effective?

**Expected source:** SOP-0603 (p.[3, 4])

**Expected answer:** Before Training Effectiveness evaluation (Step 14), the Execution of the Action Plan for Horizontal Deployment must occur (Step 13) - sharing the training/learnings in appropriate forums for learning and motivation, following project allocation. In Step 14, trainees are evaluated after 3 months of completion of the training, with feedback collected from the reporting manager via the Post Training Effectiveness Feedback Form (SOP-0603-F09), and effectiveness (coverage of employees, % of course completed) monitored by the Talent Development Head. If the training is judged not effective (Step 15: 'Is the training effective?' - No), the feedback of the supervisor is deemed unsatisfactory, and the Manager or respective HR may recommend retraining on the next available slot.

**Generated answer:** Before the Training Effectiveness evaluation, the training must be conducted as planned and the attendance, feedback, and tracking records must be updated and completed. The staff-training flow says to conduct the training as per the plan, maintain attendance/feedback/tracking records, and complete the training records before moving on to the effectiveness check (SOP-0603 rev14, step 10, p.3; SOP-0603 rev14, step 11, p.3; SOP-0603 rev14, step 14, p.4). The effectiveness assessment itself is done after 3 months of training completion, using feedback from employees and supervisors to judge coverage, impact, and value delivered (SOP-0603 rev14, step 14, p.4).

If the training is judged not effective, the manager may recommend training again in the next available slot (SOP-0603 rev14, step 15, p.4).

**Retrieved context:** SOP-0603 rev14, step 15, p.4, SOP-0603 rev14, step 14, p.4, SOP-0603 rev14, step 16, p.4, SOP-0603 rev14, p.5, SOP-0603 rev14, step 10, p.3, SOP-0603 rev14, step 2, p.3

**Possible reason:** LLM-judged answer correctness was low (0.55): The answer gets the main idea that the effectiveness check occurs after training completion and that retraining may be recommended if it is not effective. However, it misses the specific required preceding step in the ground truth (Execution of the Action Plan for Horizontal Deployment) and adds extra unsupported prerequisites about records being completed before the check. | 3 unsupported claim(s) flagged by the judge: states that attendance, feedback, and tracking records must be updated and completed before the effectiveness check; states that the training must be conducted as planned before the effectiveness evaluation; states that effectiveness is judged using feedback from employees and supervisors to assess coverage, impact, and value delivered | Workflow step sequence check failed: The answer does not preserve the required workflow sequence because it replaces the specific preceding step (execution of the horizontal deployment action plan) with generalized training-record steps and omits the exact no-case condition before retraining.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q242 — llm_generation

**Question:** What precedes the first skill assessment in the Associate Training flow, and what is the consequence if the associate fails it?

**Expected source:** SOP-0603 (p.1)

**Expected answer:** The first skill assessment (Step 5, for Level 1 qualification) is preceded by 2-5 days of training provided at the Plant Central DOJO for all associates including contractual staff (Step 4), covering induction and offline training in Mindaway, company profile, system, product and process understanding, and training on Safety, Quality, Common Rules & Material flow/Kanban. To qualify, pass % must be >= 80 and the skill card updated, with assessment done by the respective trainer, checked by the Training in-charge, and approved by the Plant HR Head. If the associate fails the Level 1 exam, retraining for 3 days is planned and the test paper is administered again.

**Generated answer:** The first skill assessment comes after the L1 training at Plant Central DOJO, which is a 2–5 day induction covering office training, individual/company profile, system, product and process, and material flow (Kanban). (SOP-0603 rev14, step 4, p.1)

If the associate is not qualified in that assessment, L1 training is planned again for 3 days and the test paper is re-taken. (SOP-0603 rev14, step 5, p.1)

**Retrieved context:** SOP-0603 rev14, step 12, p.1, SOP-0603 rev14, step 18, p.2, SOP-0603 rev14, step 5, p.1, SOP-0603 rev14, step 9, p.1, SOP-0603 rev14, step 7, p.1, SOP-0603 rev14, step 1, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states the first skill assessment comes after the L1 training at Plant Central DOJO; the ground truth specifies the first skill assessment is preceded by Step 4 training for all associates including contractual staff; omits and therefore implicitly narrows the training content to office training, individual/company profile, system, product and process, and material flow (Kanban) without mentioning safety, quality, and common rules

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q243 — llm_generation

**Question:** Describe the CTQ/multiskilling nomination sub-section of the Associate Training flow, from identifying eligible associates through to their deployment and assessment.

**Expected source:** SOP-0603 (p.1)

**Expected answer:** This sub-section covers Steps 10-12 of the Associate Training flow. Step 10 ('Prepare the list of associates including training plan for Multiskilling and CTQ processes'): only L3/L4 associates are eligible for deployment at CTQ & Multiskilling; unit-specific CTQ processes are identified (e.g. Soldering, riveting, final inspection, greasing, resistance welding etc.), with CTQ parameters identified through PFMEA and linked to the Control Plan (ref. SOP 0803 Annx-01); the Group Leader recommends the associate for Multiskilling/CTQ based on the skill matrix sheet, ensuring at least a 3-month gap since the last special-skill update; the respective In-charge/HR collects and includes the training in the annual/half-yearly/monthly calendar, clearing backlog first. Outputs are the List of nominated Employees and the Training calendar for CTQ and Multiskilling (SOP-0603-F05), plus the CTQ Process Trained Associates Matrix (SOP-0603-F16). Step 11 ('Associate deputed on job as part of CTQ process/multiskilling training'): training days are planned per the On Job Training Matrix (SOP-0603-F41); only On Roll/FTE associates are considered; theoretical+practical days follow SOP-0603-F42; a minimum of 15 days' practical training is must for CTQ. Step 12 ('Skill assessment?'): the assessment criteria is the same as for L1->L2->L3, producing an updated Skill Card (SOP-0603-F10); if not qualified, the associate loops back for further training, and if qualified, the process proceeds toward refresher-training planning.

**Generated answer:** In the CTQ/multiskilling branch, the Training Cell identifies L3/L4 associates from the nominated employee list and prepares the CTQ and multiskilling training plan, which becomes the training calendar for deployment (SOP-0603 rev14, step 10, p.1). Only on-roll/FI associates are considered for CTQ process or multiskilling training, and they are deputed on the job under the On Job Training Matrix; for CTQ, a minimum of 15 days’ training is mandatory (SOP-0603 rev14, step 11, p.1). Assessment uses the skill card, test papers, and evaluation data, with a qualified/not qualified outcome; the criteria are pass >80%, CT achievement 100%, zero defects, and at least 12 months after achieving L3 (SOP-0603 rev14, step 9, p.1; SOP-0603 rev14, step 18, p.2).

**Retrieved context:** SOP-0603 rev14, step 11, p.1, SOP-0603 rev14, step 10, p.1, SOP-0603 rev14, step 19, p.2, SOP-0603 rev14, step 8, p.1, SOP-0603 rev14, p.9, SOP-0603 rev14, p.10

**Possible reason:** LLM-judged answer correctness was low (0.55): The answer correctly captures the basic Step 10-11-12 flow at a high level, but it adds assessment criteria that are not supported by the provided ground truth and omits several required details. In particular, it invents the Step 9-style pass criteria and does not match the ground truth's Step 12 description of updating the Skill Card and looping back if not qualified. | 2 unsupported claim(s) flagged by the judge: states the assessment criteria include pass >80%, CT achievement 100%, zero defects, and at least 12 months after achieving L3; implies there is a Step 18 reference for the assessment criteria | Workflow step sequence check failed: The answer gives the steps in the rough order, but it conflates the Step 12 assessment with unrelated criteria and does not include the correct Step 12 outcome/action. It also introduces an unsupported extra reference, so the workflow is not fully correct.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q244 — llm_generation

**Question:** Describe the external-training-provider-selection sub-section of the Staff Training flow.

**Expected source:** SOP-0603 (p.3)

**Expected answer:** This sub-section covers Steps 5-7 of the Staff Training flow. Step 5 is the decision point 'Is the training planned from internal or from External?' - the Training calendar covers all types of trainings, internal and external, and any eLearning modules or online trainings must also be covered under the Training calendar and assigned accordingly. If External, Step 6 ('Select the External training provider agencies for the identified topics') involves selecting external training providers per the defined criteria (Annexure - External training providers Selection Criteria), and arranging training by external agencies such as CII, ACMA, MACE, External Experts & Universities; the output is the Selected External training agencies. Step 7 ('Communicate the Training details... to the External agency') then has UHR/BHR/DHR communicate the training topics and schedule to the external agency via email, per the training calendar.

**Generated answer:** This sub-section covers how Staff Training is routed to an outside provider, confirmed, and then prepared for delivery.

- The flow first decides whether the identified training is internal or external, and the annual training calendar is used to include all topics and assign them accordingly. (SOP-0603 rev14, step 5, p.3)
- If the need is external, HR/Training Cell selects external training provider agencies for the identified topics using the defined selection criteria. The providers may include CIA, CAMA, MACE, external experts, and universities. (SOP-0603 rev14, step 6, p.3)
- After selection, HR/Training Cell communicates the training details to the respective agencies by email, based on the calendar. (SOP-0603 rev14, step 7, p.3)
- Before the training is conducted, HR/Training Cell ensures the availability of qualified trainers as per FSDC criteria; functional training SPOCs handle functional trainings. (SOP-0603 rev14, step 8, p.3)
- The external-training-provider selection criteria are referenced in SOP-0603-Annexure 03, and that annexure was moved to the learning folder for further reference. (SOP-0603 rev14, p.9)

**Retrieved context:** SOP-0603 rev14, step 6, p.3, SOP-0603 rev14, p.9, SOP-0603 rev14, p.6, SOP-0603 rev14, step 17, p.2, SOP-0603 rev14, step 5, p.3, SOP-0603 rev14, step 2, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: includes Step 8: ensuring the availability of qualified trainers as part of this sub-section; states external-training-provider selection is followed by preparation for delivery | Workflow step sequence check failed: The answer presents Step 8 as part of the external-training-provider-selection sub-section, but the ground truth says this sub-section covers only Steps 5-7. The order of Steps 5-7 is correct, but the inclusion of an extra step makes the workflow sequence incorrect.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q246 — llm_generation

**Question:** Describe the Level 4 'Train the Trainer' sub-section of the Associate Training flow, from nominating candidates through to recognition.

**Expected source:** SOP-0603 (p.2)

**Expected answer:** This sub-section covers Steps 16-19 of the Associate Training flow. Step 16 ('Prepare the list of associates including training plan for L4 Training'): the respective In-charge/HR collects and includes L4 training in the annual/half-yearly/monthly calendar (clearing backlog first); the associate must have worked at least 12 months after L3 and only On Roll associates are considered. Step 17 ('L4 Training - Train the Trainer'): the trainer is selected per criteria - selection done by the respective HOD, reviewed by PH/OH, approved by BH - with training material prepared by the trainer, checked by the HOD, and approved by the Plant Head, to develop identified trainers at DOJO Rooms; outputs include the List of Qualified trainer (SOP-0603-F06) and Training attendance sheet (SOP-0603-F07), per the Qualified Trainer Criteria (SOP0603/F31) and the Trainer Associate work instruction. Step 18 ('Skill assessment?'): qualifying requires pass % >= 90, C.T. achievement of 100% with 0 defects, and at least 12 months worked since achieving L3, recorded in the updated Associate Skill Card (SOP-0603-F10) and Test Papers LV4 (SOP-0603-F14). Step 19 ('Level 4 Associate - Put in the list of probable Line Leader candidates'): the qualified associate is deputed on a visually-identified CTQ process/station, and appreciation and recognition are given.

**Generated answer:** The Level 4 path starts by preparing an L4 training plan for the associates, using training records and considering backlog and skill status before finalizing the list (SOP-0603 rev14, step 16, p.2).  
- Those selected then go through L4 “Train the Trainer” training, which is intended to develop associates who can guide others and support problem solving; trainer selection is done against the stated criteria (SOP-0603 rev14, step 17, p.2).  
- After training, they are skill-assessed using the same pass criteria as the earlier levels, with CT achievement required at 100%, defects required to be zero, and the associate having worked at least 12 months after achieving L3 (SOP-0603 rev14, step 18, p.2).  
- Qualified Level 4 associates are then placed in the list of probable Line Leader candidates, deputed to CTQ processes, visibly identified on the shop floor as CTQ trained, and given appreciation and recognition (SOP-0603 rev14, step 19, p.2).

**Retrieved context:** SOP-0603 rev14, step 17, p.2, SOP-0603 rev14, step 19, p.2, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, step 4, p.1, SOP-0603 rev14, p.10

**Possible reason:** LLM-judged completeness was low (0.58): It covers the overall sequence and the headline facts for each step, but not every distinct fact in the ground truth. Missing details include clearing backlog first, On Roll-only eligibility, HOD/PH/OH/BH selection and approval, training material approval and listed outputs, and the specific forms used for skill assessment.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q247 — llm_generation

**Question:** Describe the Level 1 induction sub-section of the Associate Training flow, from recruitment through to the Level 1 skill assessment outcome.

**Expected source:** SOP-0603 (p.1)

**Expected answer:** This sub-section covers Steps 3-5 of the Associate Training flow. Step 3 ('Recruitment'): new associate recruitment is done per the Recruitment policy, and the associate is to join on any one day of the week, preferably Monday, so their Level 1 training (2-5 days) is completed in the same week with no overlap with the next batch; output is Newly Joined Associates (Unit HRM Head responsible). Step 4 ('New Associates Level 1 training at Plant Central DOJO'): 2-5 days of training is provided at the Plant Central DOJO for all associates including contractual staff, covering Level 1 induction and offline training (Mindaway, company profile, system, product and process understanding, Safety, Quality, Common Rules & Material flow/Kanban); documented information includes off-line training literature, video clips/dojo content, the Training attendance Sheet (SOP-0603-F07), Dojo Assessment Check Sheet (SOP-0603-F29), On Job Training Matrix (SOP0603_F41), and the Training Manual/Handbook on DOJO 2.0 (SOP0603-Annexure-9.1). Step 5 ('Skill assessment?'): pass % must be >= 80 and the skill card updated; assessment is done by the respective trainer, checked by the Training in-charge, and approved by the Plant HR Head; on qualifying, Unit HRM hands the associate over to the respective HOD for Level 2 training; if the associate fails, 3 days of retraining are planned and the test is taken again - documented via the Skill Card (SOP-0603-F10) and Test Papers LV1 (SOP-0603-F11).

**Generated answer:** Level 1 is the fresh associate / induction level, and new associates are recruited as per the recruitment policy; shop-floor joining is controlled so L1 training is completed before deployment. (SOP-0603 rev14, step 1, p.1) (SOP-0603 rev14, step 3, p.1)

The L1 induction itself is a 2–5 day training at Plant Central DOJO for all associates. It covers office training, individual/company profile, system, product and process, and material flow (Kanban). The inputs are the training attendance sheet and skill test papers, and the expected output is L1 training completion and skill card update. (SOP-0603 rev14, step 4, p.1)

The Level 1 skill assessment uses a pass score above 80%. The assessment is done by the respective trainer, checked by the training in-charge, and approved by Plant HR and HOD. If the associate does not qualify, L1 training is planned again for 3 days and the test paper is retaken. (SOP-0603 rev14, step 5, p.1)

**Retrieved context:** SOP-0603 rev14, step 4, p.1, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, step 12, p.1, SOP-0603 rev14, step 19, p.2

**Possible reason:** LLM-judged completeness was low (0.58): It covers the core sequence but does not include the same level of detail as the ground truth, such as the training being for all associates including contractual staff, the specific covered topics like Safety/Quality/Common Rules, and the full documented information list. It also leaves out the named output/responsibility detail that recruitment outputs Newly Joined Associates and is owned by the Unit HRM Head. | 2 unsupported claim(s) flagged by the judge: says the skill assessment is approved by Plant HR and HOD; ground truth says Plant HR Head only; states the training covers office training and individual/company profile, but omits the explicit Safety, Quality, and Common Rules topics from the ground truth

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q265 — llm_generation

**Question:** In the SOP-0705 reference documented-information table, is a retention period specified for the 'SOP0705/Fxx Supplier Review Checklist' record?

**Expected source:** SOP-0705 (p.6)

**Expected answer:** No. The row for 'SOP0705 / Fxx - Supplier Review Checklist' lists CD as the responsibility and 'Manual' as the indexing method, but the Retention Period cell is left blank (highlighted yellow but empty), unlike every other record in the table, which states 'Product life cycle plus one year'.

**Generated answer:** Yes. The record **SOP0705/F13 — Supplier Review Checklist** has a specified retention period of **“Product life cycle plus one year”** and its indexing method is **manual** (SOP-0705 rev09, p.6).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer identifies the wrong record and directly contradicts the ground truth, which says the 'SOP0705 / Fxx - Supplier Review Checklist' retention period cell is blank. It also incorrectly claims a retention period is specified. | 2 unsupported claim(s) flagged by the judge: states that SOP0705/F13 — Supplier Review Checklist has a specified retention period of 'Product life cycle plus one year'; identifies the record as SOP0705/F13 instead of the SOP0705/Fxx row with a blank retention period

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q268 — llm_generation

**Question:** Under SOP-0705 step 21 (Finalization of Supplier & commercial terms), what policy governs tool cost, and which role owns this step?

**Expected source:** SOP-0705 (p.2)

**Expected answer:** Tool cost is determined 'as per MFM Policy No: 24'. The step (SL No. 21, Gate 3) is owned by the Business Materials Head, whose output is the finalization and approval of supplier/commercial terms, feeding into SOP-0712 Procurement.

**Generated answer:** I could not find any stated policy governing tool cost in the provided document passages. Step 21 is owned by the Business Materials Head, and it is the step where the supplier and commercial terms are finalized based on the negotiated costing sheet (SOP-0705 rev09, step 21, p.2).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.50): The answer correctly identifies that Step 21 is owned by the Business Materials Head and that it finalizes supplier and commercial terms. However, it misses the ground-truth policy for tool cost, which is stated as MFM Policy No: 24. | 1 unsupported claim(s) flagged by the judge: states it could not find any stated policy governing tool cost in the provided document passages

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q269 — llm_generation

**Question:** Which SQAM annexure number is cited as the reference for the HVPT (High Volume Production Trial) sheet in SOP-0705?

**Expected source:** SOP-0705 (p.4)

**Expected answer:** The HVPT sheet is referenced as 'HVPT sheet - SQAM Annexure Sr. No. 12' (SL No. 54, Gate 4), alongside the Approved Control Plan and Process Capability Reports as supporting documented information.

**Generated answer:** I could not find a SQAM annexure number cited for the HVPT sheet in SOP-0705. The HVPT step only says the outcome is decided using quality samples, process capability, process flow, and APQP/check sheet review, without naming an annexure number (SOP-0705 rev09, step 54, p.4).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer directly contradicts the ground truth, which explicitly cites the HVPT sheet as 'SQAM Annexure Sr. No. 12'. It incorrectly claims no annexure number could be found. | 2 unsupported claim(s) flagged by the judge: states that no SQAM annexure number could be found for the HVPT sheet in SOP-0705; states the HVPT step does not name an annexure number

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q270 — llm_generation

**Question:** Does the Risk and Opportunity Assessment section of SOP-0705 list any actual opportunity entries?

**Expected source:** SOP-0705 (p.7)

**Expected answer:** No. The 'Opportunity Matrix' table only shows the column headers ('Issues', 'Opportunity', 'Control Reference in PFD') with no populated rows, whereas the Risk Matrix immediately above it lists 11 filled rows of issues/risks/control references.

**Generated answer:** I could not find any actual opportunity entries listed for SOP-0705. The document shows the “RISK AND OPPORTUNITY ASSESSMENT” section and an “OPPORTUNITY MATRIX” heading, but the detailed items provided there are risk statements such as “Delay in Project,” “Non Adherence to Requirements,” “Incompetent People,” and “CSR Not captured,” with no specific opportunity rows shown (SOP-0705 rev09, p.7).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: implies the detailed items shown under the section are part of the opportunity matrix; refers to the listed risk statements as if they were opportunity entries

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q271 — llm_generation

**Question:** SOP-0705's step 30 describes a Tool Design and Tool Manufacturing Review. What cross-functional team conducts this review, and what agenda items does it cover?

**Expected source:** SOP-0705 (p.3)

**Expected answer:** The review (SL No. 30, Gate 3, owned by Component Development) is conducted by a CFT comprising NPQE, Supplier, and the Inhouse Tool Room, using a One Point Lesson Sheet so that past learnings are deployed into new developments. The review agenda covers: finalization of Parting Line, Gate Position, Ejector Pin marks, Cavity marks etc.; Type of Tool; Number of impressions; Machine; Tool Ownership; Customer Specific Requirement (if any); New Technology; Environmental Requirement; Concerns raised by manufacturing & customer; Major and Critical Dimensions; Packaging Requirements; Selection of measuring instruments; and Statutory, Legal, Regulatory (e.g. Homologation) requirements. The output is an MOM, referencing TOOL DESIGN CHECK POINTS (PLASTIC MOLD) - SOP0706_F24 and TOOL DESIGN CHECK POINTS (PRESS TOOLS) - SOP0706_F25.

**Generated answer:** Step 30 assigns the review to Component Development. It covers tool design and tool manufacturing review, review of the risk and mitigation plan, and sign-off on MISP and quality targets (SOP-0705 rev09, step 30, p.3).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.38): The generated answer correctly identifies Component Development as the responsibility and mentions the risk/mitigation plan and MISP/quality target sign-off, which are in the retrieved context. However, it does not answer the actual question about the cross-functional team or the detailed agenda items, and it omits the rest of the verified review scope.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q272 — llm_generation

**Question:** SOP-0705 lists eight conditions under which a High Volume Production Trial (HVPT) is considered 'O.K.' Describe them in full.

**Expected source:** SOP-0705 (p.4)

**Expected answer:** Per step 54 (Gate 4, owned by Production Engineering), HVPT is O.K. only when: 1) Production is as per the qualified Cycle time; 2) UNO Minda set PPM targets are met; 3) Process capability is as per the Process Capability matrix; 4) Production is meeting all requirements of PQCS; 5) Trained and qualified operators are deployed; 6) HVPT is done in the presence of the UNO Minda Plant SQA/RQC and Unit Purchase person; 7) HVPT is approved by the UNO Minda Plant SQA/RQC (optional); 8) Packaging is as per Std. The output is the HVPT Sheet (per the SQAM HVPT Check sheet, SQAM Annexure Sr. No. 12), Approved Control Plan, Process Capability Reports, and Problem Follow Up Sheet.

**Generated answer:** I could not find an eight-condition “O.K.” list for the High Volume Production Trial in the available SOP pages. The HVPT step I can see says the decision is based on quality samples, process capability, process flow, and APQP/check sheet review, with the outcome either “OK” or “N_G” (SOP-0705 rev09, step 54, p.4). If you want, I can also summarize the HVPT-related steps around it.

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.12): The generated answer does not provide the requested eight conditions and instead gives a different, higher-level summary of the HVPT decision criteria. It is partially aligned with the retrieved context on step 54, but it omits the specific ground-truth list and therefore answers the question incorrectly. | 1 unsupported claim(s) flagged by the judge: states the HVPT decision is based on quality samples, process capability, process flow, and APQP/check sheet review as the main answer to the eight-condition list

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q273 — llm_generation

**Question:** What documents/records are expected as output of the T0 Trial and Sample submission step (SL No. 33) of SOP-0705?

**Expected source:** SOP-0705 (p.3)

**Expected answer:** Step 33 (Gate 3, Component Development), 'T0 Trial and Sample submission by the supplier', produces as documented outputs: a Sample Inspection Report by Supplier, Draft PQCS, Tool Trial Sheet, and Trial Samples. It also references the Safe Launch Plan in SMD Process Guideline (UML/SMT/017) and the Stencil Incoming Inspection Check sheet (UML/SMT/S002), both noted as located 'Go to- DMS→EMS Folder for these EMS documents' (EMS = Electronics Manufacturing Standards). The description also calls for 'Preparation of Sample Inspection report' ahead of the subsequent Component Evaluation gate.

**Generated answer:** The expected output of SL No. 33, **T0 Trial and Sample submission by the supplier**, is **a Sample Inspection Report and Trial parts** (SOP-0705 rev09, step 33, p.3).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.45): It covers only part of the ground truth. The verified answer also includes Draft PQCS, Tool Trial Sheet, Trial Samples, the Safe Launch Plan reference, the Stencil Incoming Inspection Check sheet reference, and the note about preparing the sample inspection report for the next gate.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q274 — llm_generation

**Question:** Explain the supplier-selection criteria laid out at SL No. 16 (start of Gate 3) in SOP-0705, including how red/yellow category suppliers are handled.

**Expected source:** SOP-0705 (p.1)

**Expected answer:** At SL No. 16 (Gate 3, responsibility Business Materials Head), only UNO Minda approved suppliers are to be considered. A new supplier must be approved per SOP-0710, and supplier past performance data shall be considered. A customer-designated supplier is to be taken as-is. Priority is given to the green and LTS (long-term-supply) supplier base, with approval taken from vendor upgradation. If a red or yellow category supplier must be used instead, this is treated as a deviation requiring deviation approval from the Unit and Corporate. The expected output of this step is the Selected Supplier.

**Generated answer:** I could not find any passage in SOP-0705 that states supplier-selection criteria at “SL No. 16” or explains how red/yellow category suppliers are handled. The only related step says to identify “probable suppliers” from the approved supplier pool, and then route them to SOP-0710 for new supplier evaluation, selection, and approval (SOP-0705 rev09, step 16, p.1; SOP-0705 rev09, step 17, p.1).  

Also, the “Gate 3” I can see in SOP-0705 is later in the flow, where NPC performs Gate 3 approval based on HVPT readiness, not supplier selection (SOP-0705 rev09, step 53, p.4; SOP-0705 rev09, step 54, p.4).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer correctly cites the nearby step 16/17 flow and notes that Gate 3 appears later in the document, but it fails to provide the actual supplier-selection criteria asked for. Its main claim that it could not find the passage is inconsistent with the verified ground truth that specifies the criteria explicitly. | 3 unsupported claim(s) flagged by the judge: states it could not find any passage in SOP-0705 that explains how red/yellow category suppliers are handled; states the only related step is to identify probable suppliers from the approved supplier pool and then route them to SOP-0710; states Gate 3 in SOP-0705 is later in the flow and is based on HVPT readiness, not supplier selection

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q275 — llm_generation

**Question:** Describe in detail what the handover activities at Gate 5 (steps 59-60) of SOP-0705 cover.

**Expected source:** SOP-0705 (p.5)

**Expected answer:** Step 59 ('Handover documents, update lessons Learnt (TGW/TGR)', responsibility Component Development/NPQE) covers: Component Handover from Component Development to PPC and Plant Quality (RQC/SQA); Component Cost Handover from Business Materials Head to Category Head, carried out after HVPT Actualisation; a status change from 'D' to 'R' in SAP after IFC (Initial Flow Control) termination; for XYZ parts, NPQE is responsible; and creating/reporting TGR & TGW (lessons learnt/knowledge sharing). Outputs are the Handover to Final Developed Parts to Regular Team, the Tool Handover Check sheet (SOP-706-f07), the Approved Supplier PPAP Checklist (SOP0705/F35), and the Approved PSW. Step 60 ('Addressing field/customer/productionisation issues at supplier end', responsibility Component Development) requires being a touch point for any bought-out-parts issues to resolve them at the supplier's end; its output is closure of check points per the Handover Sheet. This leads into the Gate 5 Review and then Finish.

**Generated answer:** At Gate 5, the process is in its final closeout stage: it hands over the completed development work, captures lessons learned, and then clears any remaining customer or production issues before finishing.  

- Gate 5 is the final gate approval before closeout, with issue closure/support as the input and Gate 5 approval as the output. (SOP-0705 rev09, p.5)  
- Step 59 requires Component Development to hand over the documents and update lessons learned, specifically TGM/TCR, after the completed development build; the outputs are the handover documents and lessons learned. (SOP-0705 rev09, step 59, p.5)  
- Step 60 then requires Component Development to address field customer and production issues at the supplier end; its input is the field/production issues, and its output is issue closure/support, after which the process leads to Finish. (SOP-0705 rev09, step 60, p.5)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.38): It includes only the headline actions for steps 59 and 60 and does not cover most of the distinct facts in the verified answer, such as the Component Handover to PPC/Plant Quality, cost handover after HVPT actualisation, SAP status change, XYZ/NPQE responsibility, TGW/TGR creation/reporting, and the specific outputs listed. The step 60 description is also much less detailed than the ground truth. | 1 unsupported claim(s) flagged by the judge: uses TGM/TCR instead of the verified TGW/TGR for lessons learned

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q277 — llm_generation

**Question:** Walk through the three sequential 'N.G.' decision gates in SOP-0705 covering Component Evaluation, Tool Trials, and Component Approval (steps 34-36), including what happens on a not-good (N.G.) result.

**Expected source:** SOP-0705 (p.3)

**Expected answer:** Step 34, Component Evaluation (NPQE), checks Fitment, Functional, Appearance and SIR Evaluation; if N.G., the flow routes back for rework, and if OK it proceeds to Tool Trials. Step 35, Tool Trials (Component Development), notes that for customer events, T0 part procurement will be done by CD; its outputs are an Updated Problem Follow Up Sheet and Sample Inspection Report by Supplier/Trial Parts; if N.G. it loops back, and if OK it proceeds to Component Approval. Step 36, Component Approval (NPQE), again checks Fitment, Functional, Appearance and SIR Evaluation, requiring Problem Follow-Up Sheet observations to be closed, and for any deviation, SOP-0806 is to be followed; if N.G., it diverts into a 'Development Build Failures' path; if OK, it proceeds to releasing the PO for development build parts and FTG (step 37).

**Generated answer:** Here’s the N.G. path through those three gates in SOP-0705:

- **Step 34, Component Evaluation:** Component Development evaluates the component using the sample inspection report and trial parts, with **functional, appearance, and SIR evaluation** as the criteria. If the result is **N.G.**, the flow goes back to **step 33, T0 Trial and Sample submission by the supplier**; if it is OK, it proceeds to **step 35**. (SOP-0705 rev09, step 34, p.3)

- **Step 35, Tool Trials:** Component Development reviews the tool trial result. The note says that for customer events / procurement, this will be done by CD. If the result is **N.G.**, the flow returns to **step 33**; if it is OK, it moves to **step 36**. (SOP-0705 rev09, step 35, p.3)

- **Step 36, Component Approval:** NPC approves the component using the evaluation result and tool trial result. The method says that **for any deviation, the follow-up sheet is updated and the case is closed after approval**. If the result is **N.G.**, the flow goes back to **step 33**; if it is OK, it advances to **step 37**. (SOP-0705 rev09, step 36, p.3)

In short, a **not-good result at any of these three gates sends the process back to step 33 for another T0 trial and sample submission**. (SOP-0705 rev09, step 33, p.3; SOP-0705 rev09, step 34, p.3; SOP-0705 rev09, step 35, p.3; SOP-0705 rev09, step 36, p.3)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states step 36 is approved by NPC instead of NPQE; states the N.G. result at steps 34-36 always sends the process back to step 33

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q280 — llm_generation

**Question:** Per the Bought-Out Parts Development Plan SOP, how often is the risk and opportunity assessment reviewed?

**Expected source:** SOP-0705 (p.7)

**Expected answer:** Once every 12 months, per the section heading 'RISK AND OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)'.

**Generated answer:** I could not find the review frequency for the risk and opportunity assessment in the provided SOP-0705 document passages.

**Retrieved context:** SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer does not provide the requested frequency, but it also does not make an incorrect factual claim. The ground truth states the assessment is reviewed once every 12 months.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q281 — llm_generation

**Question:** Does SOP0705 (the BOP development plan document) require a wet signature for approval?

**Expected source:** SOP-0705 (p.1)

**Expected answer:** No. The document footer states: 'This is On Line approved document, No Signature Required | Controlled Document.'

**Generated answer:** I could not find an explicit requirement for a wet signature in SOP0705. The document describes approvals and sign-offs at several gates and stages, such as Gate 1 approval, Gate 2 approval, supplier sign-off on drawing/APQP, Gate 3 approval, Gate 4 approval, and final Gate 5 approval, but it does not say these approvals must be wet signatures (SOP-0705 rev09, step 7, p.1; SOP-0705 rev09, step 15, p.1; SOP-0705 rev09, step 27, p.2; SOP-0705 rev09, step 53, p.4; SOP-0705 rev09, step 58, p.5; SOP-0705 rev09, p.5).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer reaches the same practical conclusion that no wet signature requirement is stated, but it does not give the verified reason from the document footer. It instead relies on unsupported inferences about various gate approvals. | 3 unsupported claim(s) flagged by the judge: states that Gate 3 approval exists in SOP0705; states that Gate 4 approval exists in SOP0705; states that final Gate 5 approval exists in SOP0705

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q282 — llm_generation

**Question:** In the 'Bought Out Parts Development Plan' SOP, what classification level is marked on the document?

**Expected source:** SOP-0705 (p.1)

**Expected answer:** The document is marked 'Classification: Internal' in the footer of every page.

**Generated answer:** I could not find a classification level for SOP-0705 in the document passages provided; the SOP-0705 entries shown are revision-history notes and do not state one. (SOP-0705 rev09, p.9)

**Retrieved context:** SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer does not provide the correct classification level and instead says it could not be found. The ground truth states the document is marked 'Classification: Internal' in the footer of every page. | 2 unsupported claim(s) flagged by the judge: states the classification level could not be found in the provided passages; claims the SOP-0705 entries shown are revision-history notes and do not state a classification level

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q283 — llm_generation

**Question:** In the UNO Minda bought-out-parts SOP, which SAP transaction codes/modules are referenced within the process flow?

**Expected source:** SOP-0705 (p.[1, 2])

**Expected answer:** Two SAP references are tagged within the PFD swimlanes: 'SAP TTM001 New Product Development' (shown at the Gate 1 'Receipt of Master Development Schedule' step) and 'SAP P2P002A/B/C' (shown at the Gate 3 'Supplier Contract Review' step, SL No. 24). Separately, step 26 references SAP T-Code QI01, used for Quality Info record creation for limited quantity.

**Generated answer:** I could not find any specific SAP transaction codes or SAP module names referenced in the bought-out-parts SOP passages available. The only SAP-related item I found was a revision note saying step 26 removes the update of plant-specific material status from D to R in SAP (SOP-0705 rev09, p.9).

**Retrieved context:** SOP-0710 rev18, p.6, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0710 rev18, p.6

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer misses the specific SAP references that the ground truth identifies in the process flow and instead says none were found. It also does not mention the step 26 QI01 reference, so the core answer is incorrect. | 2 unsupported claim(s) flagged by the judge: states that no specific SAP transaction codes or SAP module names were referenced in the SOP passages available; describes the only SAP-related item as a revision note about updating plant-specific material status from D to R in SAP

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q284 — llm_generation

**Question:** Which IATF/ISO clauses does the Bought Out Parts Development Plan document map to?

**Expected source:** SOP-0705 (p.1)

**Expected answer:** It maps to IATF 16949:2016 clauses 4.1, 4.2, 4.3, 4.4, 5.2, 5.3, 8.4, 9.2, 9.3, 10.1, 10.2, 10.3, and ISO 14001 & 45001 clauses 4.2, 6.1.2, 6.1.3.

**Generated answer:** I could not find any explicit IATF or ISO clause numbers mapped in the Bought Out Parts Development Plan. The only related statements are that Revision 02 aligned SOP-0705 with ISO 14001:2015 and ISO 45001:2018 requirements, and that IATF requirements are adhered to with respect to BOP requirements. (SOP-0705 rev09, p.9; SOP-0705 rev09, p.7)

**Retrieved context:** SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.9, SOP-0705 rev09, p.7

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer correctly notes that the retrieved context does not explicitly show clause numbers, but that is incomplete and misses the actual clause mapping in the ground truth. The ground truth lists specific IATF 16949 and ISO 14001/45001 clauses, which the answer fails to provide.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q286 — llm_generation

**Question:** In SOP-0705, what must happen before the Negotiation step (SL No. 20), and what follows immediately after negotiation concludes?

**Expected source:** SOP-0705 (p.2)

**Expected answer:** Before Negotiation, Step 19 (Component Development) covers Receipt of Supplier Quotation, producing the Supplier Quotation and the unit-specific Component Cost Card (SOP 0705/F11). Negotiation itself (Step 20, Head Business Materials) produces the Negotiated costing sheet. Immediately after, Step 21, 'Finalization of Supplier & commercial terms' (Business Materials Head), determines tool cost per MFM Policy No. 24 and finalizes/approves commercial terms, feeding into SOP-0712 Procurement.

**Generated answer:** Before Negotiation, Component Development must receive the supplier quotation in response to the RFQ (SOP-0705 rev09, step 19, p.2). After negotiation concludes, the Business Materials Head finalizes the supplier and commercial terms based on the negotiated costing sheet (SOP-0705 rev09, step 20, p.2; SOP-0705 rev09, step 21, p.2).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states that Step 21 is simply finalizing supplier and commercial terms without mentioning tool cost per MFM Policy No. 24 or the SOP-0712 Procurement linkage

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q287 — llm_generation

**Question:** What must occur in the Supplier Contract Review step before SR1 can be kicked off, and what is produced once SR1 begins?

**Expected source:** SOP-0705 (p.2)

**Expected answer:** Step 24, Supplier Contract Review (Component Development), uses the Supplier Contract Review Check List (Plant QA & Supplier) as input (SOP0705/F01) and produces an MOM, referencing SAP P2P002A/B/C. Only after this review is Step 25, 'Supplier Review-1 (SR1) checklist', performed -- described as 'APQP kick-off with finalised supplier (SR1)' -- which produces the SR1 Checklist reviewed, documented under SOP 0705/F13.

**Generated answer:** Before the next review step can start, Component Development must perform the supplier contract review using the supplier quotation and draft contract, and that step is expected to produce a MOM. (SOP-0705 rev09, step 24, p.2) The following supplier review step takes the supplier contract review as its input and produces the SRT checklist. (SOP-0705 rev09, step 25, p.2)

**Retrieved context:** SOP-0705 rev09, step 28, p.2, SOP-0705 rev09, step 25, p.2, SOP-0705 rev09, step 24, p.2, SOP-0722 rev08, step 1, p.1, SOP-0710 rev18, step 8, p.1, SOP-0710 rev18, step 5, p.1

**Possible reason:** LLM-judged answer correctness was low (0.52): The generated answer correctly states that Supplier Contract Review uses the supplier quotation and draft contract and produces a MOM, and that the next supplier review step takes supplier contract review as input. However, it incorrectly identifies the next step as SRT rather than SR1 and misses the APQP kick-off/finalised supplier context. | 2 unsupported claim(s) flagged by the judge: identifies the following supplier review step as SRT checklist instead of SR1; omits that SR1 is described as APQP kick-off with finalised supplier | Workflow step sequence check failed: The sequence is not fully correct because the answer replaces the required SR1 step with SRT, and it does not preserve the exact workflow output for the next step.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q289 — llm_generation

**Question:** What must be true for Component Approval (step 36) to pass in SOP-0705, and what step is released immediately once it does?

**Expected source:** SOP-0705 (p.3)

**Expected answer:** Step 36, Component Approval (NPQE), requires an OK on Fitment, Functional, Appearance and SIR Evaluation, with Problem Follow Up Sheet observations closed (any deviation must follow SOP-0806); its outputs are the Updated Problem Follow Up Sheet and Approved SIR. If OK (rather than N.G., which routes instead to 'Development Build Failures'), the process moves immediately to Step 37, 'Release PO for development build parts and FTG' (Business Purchase), whose output is the Purchase Order.

**Generated answer:** Component Approval at step 36 uses the evaluation result and the tool trial result as its inputs, and it passes on the “OK” path; if there is any deviation, the follow-up sheet is updated and the matter is closed after approval. (SOP-0705 rev09, step 36, p.3) Once it passes, step 37 is released immediately: “Release PO for development build parts and PTG.” (SOP-0705 rev09, step 36, p.3; SOP-0705 rev09, step 37, p.3)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.46): It includes only the headline pass condition and the next released step. It does not include the specific criteria for approval, the updated Problem Follow Up Sheet and Approved SIR outputs, or the N.G. routing to Development Build Failures.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q291 — llm_generation

**Question:** What two things must be reviewed/confirmed before Gate 3 sign-off in SOP-0705, after the LVPT build?

**Expected source:** SOP-0705 (p.4)

**Expected answer:** After the LVPT build and the RCA-implementation/supplier-rating step (step 50-51: 'BOP parts to be reviewed for HVPT build and supplier rating to be concluded'), Step 52 requires 'Parts received in plant for HVPT build to be done by PE team', producing 'All components in stock for HVPT'. Only then does Step 53, the Gate Review Checklist, occur, producing the Gate 3 sign off.

**Generated answer:** Before Gate 3 approval, the SOP requires:

1. PQA implementation at the supplier for identified non-conformities (SOP-0705 rev09, step 51, p.4)  
2. Confirmation of parts availability in plant for the HVPT build (SOP-0705 rev09, step 52, p.4)

Gate 3 approval comes immediately after those checks. (SOP-0705 rev09, step 53, p.4)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states PQA implementation at the supplier for identified non-conformities is one of the two things required before Gate 3 approval

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q293 — llm_generation

**Question:** What is the sequence of events in SOP-0705 between the ECN execution step and Gate 4 sign-off?

**Expected source:** SOP-0705 (p.4)

**Expected answer:** Step 56, 'ECN execution for BOP Parts (if applicable)' (Plant Quality RQC/SQA), covers checking the DOL as per guidelines, with activity output 'Activity for DOL for Parts', applied 'As per applicability'. This is followed by Step 57, 'APQP review and Direct On Line initiation as per SOP 705' (Component Development), where the CD team reviews availability of new and carry-over parts from respective CFTs, feeding into Parts availability as per required volume for SOP Handover & SOP. Finally, Step 58, the Gate Review Checklist, produces the Gate 4 sign off.

**Generated answer:** I could not find a step explicitly labeled “ECN execution” in the SOP. After the final component drawing is updated and released, the flow goes like this (SOP-0705 rev09, step 23, p.2):

- Supplier contract review, then the Supplier Review Checklist (SRT) (SOP-0705 rev09, steps 24-25, p.2).
- Preparation and approval of the Letter of Intent or Purchase Order (SOP-0705 rev09, step 26, p.2).
- Supplier sign-off on the drawing, APQP, and related documents, followed by the second supplier review checklist (SOP-0705 rev09, steps 27-28, p.2).
- Receipt of the tool development timing chart, tool design and tool manufacturing review with risk-mitigation and quality-target sign-off, approval of tool design, and review of tool readiness for T0 trial (SOP-0705 rev09, steps 29-32, p.3).
- T0 trial and sample submission, component evaluation, tool trials, component approval, release of PO for development build parts and PTG, capacity review and confirmation, and use of NPQE-approved parts for the development build (SOP-0705 rev09, steps 33-39, p.3).
- Actions on regular supplier issues as per DVP RCA if needed, review of product engineering/HVT documents for PPAP approval, APQP review and HVT supplier sign-off, finalization of the HVPT schedule, packaging approval, trial-readiness confirmation, implementation of risk-mitigation actions, and PO release for parts used for C1 and C2 builds (SOP-0705 rev09, steps 40-47, p.3-p.4).
- Supplier PPAP approval, parts availability in plant for LVPT build, LVPT build, PQA implementation for identified non-conformities, parts availability for HVPT build, Gate 3 approval, HVPT, launch of the quality control checklist for SOP supplies, APQP review and Direct On Line release for SOP parts, and parts availability as per planned SOP volume for handover (SOP-0705 rev09, steps 48-57, p.4).
- Gate 4 approval (SOP-0705 rev09, step 58, p.5).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.12): The generated answer identifies the rough area of the SOP flow and correctly ends with Gate 4 approval, but it does not answer the specific sequence between ECN execution and Gate 4 sign-off from the ground truth. It also introduces many unrelated intermediate steps and omits the exact step 56-58 sequence and wording. | 4 unsupported claim(s) flagged by the judge: states there are steps 29-32 covering tool development timing chart, tool design review, and tool readiness for T0 trial; states there are steps 33-39 covering T0 trial, sample submission, component evaluation, and PO release for development build parts and PTG; states there are steps 40-47 covering DVP RCA actions, PPAP approval review, APQP review and HVT supplier sign-off, and PO release for C1 and C2 builds | Workflow step sequence check failed: The answer does not preserve the requested workflow segment and introduces many extra steps that are not part of the ground-truth sequence between ECN execution and Gate 4 sign-off. It also does not state the three required steps in the correct, specific form.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q294 — llm_generation

**Question:** Walk through SOP-0705's tool-development sub-flow within Gate 3, from the supplier's tool kickoff through to the T0 trial (steps 28-33).

**Expected source:** SOP-0705 (p.[2, 3])

**Expected answer:** Step 28, Supplier Review-2 (SR2) checklist (Component Development): SR2 covers supplier tool kickoff, supplier process review, and inputs to PFD, PFMEA, CP, MISP, packaging standards & FTG availability (as applicable) for Development Sample build; the Documented Information output is recorded as 'SR1 Checklist reviewed' under SOP 0705/F13 (note: despite the step being labeled SR2 in the flow, the record field says 'SR1', a labeling inconsistency in the source). Step 29, Receipt of Tool Development Timing Chart from supplier (Component Development): must be within MDS dates, output is the Component Development Schedule (SOP0705/F08). Step 30, Tool Design and Tool Manufacturing Review (Component Development): CFT review of NPQE, Supplier, Inhouse Tool Room covering parting line/gate position/ejector marks, tool type, impressions, machine, ownership, CSR, new technology, environmental and statutory requirements, etc.; output is the MOM, referencing SOP0706_F24/F25 Tool Design Check Points. Step 31, Approval of Tool Design (Component Development): verifies points raised and gives final go-ahead for tool cutting; output is 'Go Head for Tool mfg.' (APQP Format SQAM Annexure Sr. No. 1). Step 32, Review of Tool readiness for T0 Trial (Component Development): produces a Tool Inspection report, checking APQP points such as Cavities, Air Vents, Ejector Pins, RM Confirmation. Step 33, T0 Trial and Sample submission by the supplier (Component Development): produces the Sample Inspection Report, Draft PQCS, Tool Trial Sheet, and Trial Samples, plus references to the Safe Launch Plan (UML/SMT/017) and Stencil Incoming Inspection Check sheet (UML/SMT/S002).

**Generated answer:** Here’s the tool-development sequence from the supplier sign-off stage through the T0 trial.

It begins with the second supplier review checkpoint, then tracks the supplier’s tool timing, reviews the tool design and manufacturing plan, approves the design, checks readiness for the T0 trial, and finally runs the T0 trial with sample submission.  

- **Step 28:** Complete the **Supplier Review-2 (SR2) checklist** after supplier sign-off documents are available. This step is handled by **Component Development**, and its output is the **SR2 checklist**. (SOP-0705 rev09, step 28, p.2)  
- **Step 29:** **Receive the Tool Development Timing Chart from the supplier**. This step is handled by **Component Development**, and the expected output is the **Tool Development Timing Chart**. (SOP-0705 rev09, step 29, p.3)  
- **Step 30:** **Review tool design and tool manufacturing**, along with the **risk and mitigation plan**, and sign off **MISP and quality targets**. The inputs are the **tool design**, **tool manufacturing plan**, and **risk mitigation plan**, and the outputs are the **tool design review output**, **risk mitigation plan**, and **quality target sign-off**. (SOP-0705 rev09, step 30, p.3)  
- **Step 31:** **Approve the tool design** based on the design review. The input is the **tool design review**, and the output is **tool design approved**. (SOP-0705 rev09, step 31, p.3)  
- **Step 32:** **Review tool readiness for the T0 trial**. This is done by **Tool Design**, with **tool design approval** as the input and **tool readiness review** as the output. (SOP-0705 rev09, step 32, p.3)  
- **Step 33:** Carry out the **T0 trial** and **supplier sample submission**. The input is **tool readiness** and **supplier trial parts**, and the outputs are a **Sample Inspection Report** and **trial parts**. (SOP-0705 rev09, step 33, p.3)

If you want, I can also walk through the **next loop after T0 trial**—the evaluation, tool trial decision, and approval/rework path.

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** 3 unsupported claim(s) flagged by the judge: states step 30 includes reviewing the risk and mitigation plan and signing off MISP and quality targets; the ground truth instead describes CFT review of NPQE, Supplier, Inhouse Tool Room and specific tool-design checkpoints; states step 32 is handled by Tool Design; the ground truth says Component Development; states step 33 outputs only a Sample Inspection Report and trial parts; the ground truth also includes Draft PQCS, Tool Trial Sheet, Trial Samples, Safe Launch Plan, and Stencil Incoming Inspection Check sheet

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q295 — llm_generation

**Question:** Describe SOP-0705's LVPT-to-HVPT build sub-flow spanning the end of Gate 3 and start of Gate 4 (steps 49-54).

**Expected source:** SOP-0705 (p.4)

**Expected answer:** Step 49: Parts received in plant for LVPT build to be done by PE team, output 'All components in stock for LVPT'. This flows into the LVPT build. Step 50: RCA implementation at supplier for identified non-conformances -- permanent corrective actions (if any) to be taken by supplier to meet conformance, output 'Supplier commitment on PCA'; it can also trigger an 'APQP review for capacity ramp-up projects (as applicable)'. Step 51: BOP parts to be reviewed for HVPT build and supplier rating to be concluded, producing '100% PSQ signed-off for BOP parts for HVPT build' and a Supplier performance rating. Step 52: Parts received in plant for HVPT build to be done by PE team, output 'All components in stock for HVPT'. Step 53: Gate Review Checklist, output Gate 3 sign off. Step 54 (now Gate 4): High Volume Production Trial (HVPT), owned by Production Engineering, judged 'O.K.' only against an 8-point checklist (qualified cycle time, PPM targets, process capability, PQCS compliance, trained operators, presence of Plant SQA/RQC & Unit Purchase, optional SQA/RQC approval, and packaging per standard), outputting the HVPT Sheet, Approved Control Plan, Process Capability Reports, and Problem Follow Up Sheet.

**Generated answer:** - First, the team checks parts availability in the plant for the LVPT build, then carries out the LVPT build itself. (SOP-0705 rev09, step 49, p.4; SOP-0705 rev09, step 50, p.4)  
- If any non-conformities are found, Component Development implements PQA actions at the supplier, and then parts availability is checked again for the HVPT build. (SOP-0705 rev09, step 51, p.4; SOP-0705 rev09, step 52, p.4)  
- With HVPT readiness in place, NPC gives Gate 3 approval, and Production Engineering performs the High Volume Production Trial. (SOP-0705 rev09, step 53, p.4; SOP-0705 rev09, step 54, p.4)  
- The HVPT decision is based on quality samples, process capability, process flow, and APQP/check sheet review; if the result is OK, the flow moves forward, and if it is N_G, it loops back to the LVPT build step. (SOP-0705 rev09, step 54, p.4)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states that if HVPT is N_G, the flow loops back to the LVPT build step

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q296 — llm_generation

**Question:** What is the complete Gate 4 sub-flow in SOP-0705, from the HVPT through to Gate 4 sign-off?

**Expected source:** SOP-0705 (p.4)

**Expected answer:** Gate 4 (steps 54-58) begins with Step 54, High Volume Production Trial (HVPT) by Production Engineering, judged OK against the 8-point checklist. Step 55, 'Launch Quality Control Establishment for SOP supplies' (Component Development), establishes quality control of all components meant for SOP. Step 56, 'ECN execution for BOP Parts (if applicable)' (Plant Quality RQC/SQA), checks the DOL as per guidelines, as per applicability. Step 57, 'APQP review and Direct On Line initiation as per SOP 705' (Component Development), has the CD team review availability of new and carry-over parts from respective CFTs, producing parts availability as per required volume for SOP Handover & SOP. Step 58 is the Gate Review Checklist, producing the Gate 4 sign off.

**Generated answer:** The Gate 4 sub-flow starts with the High Volume Production Trial (HVPT), where the team decides the HVPT outcome using Gate 3 approval and HVPT readiness as inputs; the decision is based on quality samples, process capability, process flow, and APQP/check sheet review. If the outcome is OK, the flow continues to launch the quality control checklist for SOP supplies, using HVPT approval as input. Next is APQP review and Direct On Line release for SOP parts, followed by confirming parts availability as per the planned SOP volume and handover readiness. The sub-flow then ends at Gate 4 Approval, which is the gate review and sign-off on SOP readiness. If the HVPT outcome is N_G, the flow loops back to the LVPT build step instead. (SOP-0705 rev09, step 54, p.4) (SOP-0705 rev09, step 55, p.4) (SOP-0705 rev09, step 56, p.4) (SOP-0705 rev09, step 57, p.4) (SOP-0705 rev09, step 58, p.5)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states Gate 4 ends with 'Gate 4 Approval' as the sign-off step rather than the Gate Review Checklist; says step 55 uses 'HVPT approval' as input, which is not stated in the verified ground truth

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q297 — llm_generation

**Question:** Walk through Gate 5 of SOP-0705 end-to-end, from handover through to process completion.

**Expected source:** SOP-0705 (p.5)

**Expected answer:** Gate 5 (steps 59-60) opens right after Gate 4 Approval. Step 59, 'Handover documents, update lessons Learnt (TGW/TGR)' (Component Development/NPQE), covers component handover from CD to PPC and Plant Quality (RQC/SQA), component cost handover from Business Materials Head to Category Head after HVPT actualisation, SAP status change from D to R after IFC termination, NPQE responsibility for XYZ, and TGR/TGW creation/reporting; outputs include the Handover to Final Developed Parts to Regular Team, Tool Handover Check sheet (SOP-706-f07), Approved Supplier PPAP Checklist (SOP0705/F35), and Approved PSW. Step 60, 'Addressing field/customer/productionisation issues at supplier end' (Component Development), requires being a touch point for any bought-out-parts issues to resolve at the supplier's end, closing check points per the Handover Sheet. The process then proceeds to the 'Gate 5 Review' and then 'Finish'.

**Generated answer:** Here’s the end-of-process flow from handover to closeout.

- The handover stage starts at step 57, where Production Engineering confirms parts availability against the planned SOP volume; the output is SOP handover readiness, and this leads to step 58. (SOP-0705 rev09, step 57, p.4)
- Step 58 is Gate 4 Approval, performed by NPC as the gate review and approval for SOP readiness. (SOP-0705 rev09, step 58, p.5)
- Step 59 is the handover of documents and the update of lessons learned (TGM/TCR); Component Development does this using the completed development build as input, and the output is handover documents plus lessons learned. (SOP-0705 rev09, step 59, p.5)
- Step 60 then addresses field customer and production issues at the supplier end; Component Development uses field/production issues as input and works toward issue closure/support, after which the flow leads to Finish. (SOP-0705 rev09, step 60, p.5)
- The document also lists Gate 5 Approval as the final gate approval before closeout, with issue closure/support as its input and Gate 5 approval as its output. (SOP-0705 rev09, p.5)

If you want, I can also turn this into a simple step-by-step flow diagram.

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.55): The answer gets the high-level sequence from step 57 through Finish mostly right, including Gate 4, step 59, and step 60. However, it misses and alters key ground-truth details for Gate 5 step 59 and step 60, and it treats Gate 5 Approval as a separate final gate rather than part of the requested Gate 5 end-to-end flow. | 3 unsupported claim(s) flagged by the judge: states step 59 is 'handover of documents and update of lessons learned (TGM/TCR)' rather than the specified handover contents and TGW/TGR details; states step 60 is only about field customer and production issues at the supplier end, omitting the ground-truth requirement to be a touch point for bought-out-parts issues and to close check points per the Handover Sheet; presents Gate 5 Approval as a separate listed step in the end-of-process flow, whereas the ground truth describes Gate 5 as steps 59-60 followed by Gate 5 Review and Finish | Workflow step sequence check failed: The sequence is broadly in order from step 57 to Finish, but it does not preserve the requested Gate 5 end-to-end flow because it introduces Gate 5 Approval as a separate final item and omits the Gate 5 Review step. It also does not include the full set of required step 59 and 60 sub-actions, so the workflow is not fully correct.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q321 — llm_generation

**Question:** Beyond the System Audit Check sheet score, what other audit reports must a new supplier satisfy before Supplier Approval (Step 8), and how does SOP-0710 handle deviations for suppliers that don't fully meet the criteria?

**Expected source:** SOP-0710 (p.1)

**Expected answer:** In addition to the System Audit Check sheet (19-point) score, the supplier must also satisfy: (2) a Fire Safety Audit (Green) Report issued by a UML Authorized external agency, (3) a Human Safety Audit (Green) Report issued by a UML Authorized external agency, and (4) a Financial Assessment & Legal Compliance Report (marked 'Ok') prepared by a 3rd Party (responsibility: CPT). Where a supplier does not fully meet these requirements, a time-bound deviation can be raised based on business requirement and criticality - it goes to the Business Head (BH) and CEO for approval, with final approval by the CPO (Chief Purchasing Officer), using the Deviation format referenced as SOP-0806. This deviation route is only available for Green/Yellow category suppliers - there is explicitly 'No deviation for Red Category Suppliers.'

**Generated answer:** Before Step 8 approval, a new supplier must already have submitted the Supplier Visit Report/self-assessment and had it verified at Gemba, completed the CQI-based technical audit that produces a Technical Assessment Report, and completed the supplier system audit for part components, which produces a Supplier Audit Report and Action Plan. If the supplier has no ISO 9001/IATF 16949 certification, it must instead submit a roadmap for certification. (SOP-0710 rev18, step 3, p.1; SOP-0710 rev18, step 4, p.1; SOP-0710 rev18, step 5, p.1; SOP-0710 rev18, step 6, p.1; SOP-0710 rev18, p.1)

At Step 8, supplier evaluation is based on the Supplier Audit Assessment Checklist, business requirement, criticality, and category-based approval criteria; the SOP says an action plan is required where applicable, approval is tied to CPO approval, and the pass criterion is at least 70% for part components and outsourced processes. (SOP-0710 rev18, step 8, p.1)

For deviations, the SOP explicitly rejects the supplier at Step 4 if there is no QMS certification or roadmap, and at Step 5 if the supplier’s assessment/gap evaluation is not satisfactory. I could not find a more detailed deviation path at Step 8 beyond the action-plan requirement and the stated approval criteria. (SOP-0710 rev18, step 4, p.1; SOP-0710 rev18, step 5, p.1; SOP-0710 rev18, step 8, p.1)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.42): The answer captures some general onboarding steps and the Step 8 approval criteria, but it misses the key audit reports from the ground truth: Fire Safety Audit (Green), Human Safety Audit (Green), and Financial Assessment & Legal Compliance (Ok). It also fails to state the actual deviation process and instead says it could not find one, which contradicts the verified answer. | 3 unsupported claim(s) flagged by the judge: states a new supplier must complete a CQI-based technical audit before Step 8; states the supplier system audit for part components is required before Step 8; states the deviation path at Step 8 could not be found and only an action-plan requirement exists

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q322 — llm_generation

**Question:** Revision 18 of SOP-0710, dated 25.08.2026, is described as a 'Simplification' update. What were some of the key changes made to the Process Flow Diagram (PFD) and supporting sheets in this revision?

**Expected source:** SOP-0710 (p.8)

**Expected answer:** Key changes in Rev 18 (25.08.2026) included: Step 1 updated to use the word 'GNET' instead of 'Deletion'; Steps 2, 3, 4, 10 & 12 updated to remove 'CSR'; Step 4 updated for QMS certification and its availability, with the 'Reject supplier' path removed from the flow for the case of no QMS certification; Step 6 updated to add CPT responsibility in technical audits, with Electronics technical audits performed by 'Electronics CPT' instead of 'CFT 2', and removal of the 'Reject supplier' path for failed audits; Step 7a updated to soften 'shall' to 'should' regarding CFT availability; Step 8 updated to add a 'Green category' remark for scores >=70% and to call out the Fire Safety, Human Safety, and Financial Assessment & Legal Compliance reports; Step 10's responsibility changed from 'Business Material head' to 'Business Materials', with new required documents added (New Vendor Creation Approval form, Supplier Visit Report) and addition of the 'Supplier Relevant Documents Compliance Status: New Supplier Onboarding' check sheet; the Process Owner title was renamed from 'Head Group Materials' to 'Chief Purchasing Officer (CPO)'; the Abbreviations sheet added 'CPO'; and the PFD connectivity was restructured so Step 7a now feeds Step 8 (Supplier evaluation) as input, direct connections between Steps 7a, 7b & 7c were removed, and Steps 7b & 7c now both feed Step 9 as input. The Vendor Vs Documents Matrix annexure was also updated to add several new required documents (New Vendor Creation Approval Form, Financial Assessment Report, Legal Compliance Report, Factory License Certificate, Consent to Operate (CTO) Certificate, Fire NOC, among others).

**Generated answer:** The rev. 18 entry says the PFD was updated so step 1 uses **“Need”** instead of **“Division,”** steps 2, 3, 4, 10, and 12 were updated to remove **CFT** references, step 4 was clarified for **QMS certification/roadmap availability**, step 6’s technical-audit wording was revised, step 8 was changed to **“Green category / >70%,”** and step 9 added checks for **fire safety, human safety, financial assessment, legal compliance, factory licence, and fire NOC** documents. (SOP-0710 rev18, p.7)

The simplification update also changed the document structure and supporting sheets: it **removed the Turtle diagram, moved purpose/scope/process-owner details into the PFD, linked documents with the SOPCDM number, re-sequenced the sheets as PFD, References, ROA, Abbreviations, Revision History, and SLA, and moved Guidelines/Rules to the DMS learning folder**. (SOP-0710 rev18, p.7)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.18): The response captures the general idea that Rev. 18 was a simplification update affecting the PFD and supporting sheets, but many specific details are wrong or unsupported. It includes several inaccurate substitutions (e.g., 'Need' vs 'GNET', 'Division' vs 'Deletion') and invents unrelated changes from an earlier revision, while missing many verified Rev. 18 specifics. | 6 unsupported claim(s) flagged by the judge: states step 1 uses 'Need' instead of 'Division'; states step 9 added checks for fire safety, human safety, financial assessment, legal compliance, factory licence, and fire NOC documents; states the revision removed the Turtle diagram and re-sequenced sheets as PFD, References, ROA, Abbreviations, Revision History, and SLA

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q324 — llm_generation

**Question:** What format changes were made to SOP0710-F-10 (CQI-23: Molding System Assessment) at Revision 02, dated 09.10.2025?

**Expected source:** SOP-0710 (p.7)

**Expected answer:** The Revision 02 (09.10.2025) changes included: Point 1.12 added - self internal assessment as per CQI-23 Molding system assessment, tied into IATF 16949 as part of customer specific requirements; Point 1.13 added - an internal system to authorize rework must be in place and documented; Point 2.7 added - verification that the operator confirms all process steps are completed in specified order and within specified limits; Point 2.8 added - a procedure for material handling, containment action & product segregation in the event of unplanned process interruption; on the Injection Molding sheet, a note was added that 'Long downtime is any time over limit of specific material residence time'; clause A3.4 added - drying equipment shall be sized for the specific application and verified if there is any change in material or throughput; a Compression Molding (SMC) Resin Transfer Molding process section was added; the cover sheet was revised per UNO Minda guidelines; the format was released as per Standard Feb. 2023; and a Counter Measure Report was added to the format.

**Generated answer:** At Revision 02 dated 09.10.2025, SOP0710/F10 was updated by revising Point 1 for the CQI-23 molding system assessment and IATF 16949 customer-specific requirement, adding Point 1.13 on internal authorization of rework, updating Point 2, adding Point 2.8 on material handling/containment/product segregation during an unplanned interruption, updating Point 2.9, adding A.3.4 for drying equipment sizing and verification, adding compression molding (SMC) and resin transfer molding processes, and revising the cover sheet as per Uno Minda guidelines (SOP-0710 rev18, p.7).

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged completeness was low (0.58): It covers many of the revision changes, but not all of the distinct facts in the ground truth. Several added items are missing, so the answer is only partially complete.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q326 — llm_generation

**Question:** For a 'Small Scale (Domestic) Services Supplier' doing job work only (e.g., Hardening, Tool Room Job Work, Maintenance Job Work, Training & Calibration) under the Non-BOM (Services) category in the Vendor vs Documents Matrix, which documents are mandatory, which are marked optional, and which are not required - and what does the remark note about NDA sign-off?

**Expected source:** SOP-0710 (p.10)

**Expected answer:** Per the Vendor vs Documents Matrix row for 'Small Scale (Domestic) Suppliers - Doing Job Work only ... Training & Calibration of Instrument/Fixture/Machine ... Manpower Contractors, Consultant, AMC'S, Transporters, Utilities Service Providers, Canteen & Securities etc.' (Services Supplier, Domestic): Mandatory (check mark): New Vendor Creation Approval Form, Code of Conduct (COC), MSME Certificate, GST Certificate, PAN Card, Financial Assessment Report, Legal Compliance Report, Factory License Certificate, and Consent to Operate (CTO) Certificate. Marked Optional: NDA and Succession Planning. Not required (cross mark): Supplier Visit Report (SVR), Supplier Registration Form (SRF), General Purchase Agreement (GPA), Debit Policy (DP), Supplier Audit Report (SAR), Technical Audit, QMS Certificate, Fire NOC, Fire Safety by UML Authorized External Agency, and Human Safety by UML Authorized External Agency. The remark against this row states: 'NDA Sign off is mandatory for consultant/Trainer/Auditor' - meaning that although NDA is generally optional for this supplier category, it becomes a mandatory requirement specifically when the supplier is acting as a consultant, trainer, or auditor.

**Generated answer:** I could not find the specific Vendor Vs Documents Matrix row for a Small Scale (Domestic) Services Supplier doing job work only, so I can’t reliably list which documents are mandatory, optional, or not required from the provided material.

The only related notes I found are that legal/statutory non-compliance is controlled through Vendor document matrix verification for missing GST, MSME, and NDA documents, and that NDA and Code of Conduct sign-off is required at the time of selection, with GPA Sr. No. 10 as the control reference (SOP-0710 rev18, p.4).

**Retrieved context:** SOP-0710 rev18, p.6, SOP-0710 rev18, p.7, SOP-0710 rev18, p.1, SOP-0710 rev18, p.6, SOP-0710 rev18, p.4, SOP-0710 rev18, p.7

**Possible reason:** LLM-judged answer correctness was low (0.40): The generated answer does not provide the requested matrix details, but its statements about NDA and Code of Conduct sign-off being required at selection are supported by the retrieved context. It is therefore only partially correct and misses the core ground-truth answer. | 1 unsupported claim(s) flagged by the judge: states it could not find the specific Vendor Vs Documents Matrix row in the provided material

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q327 — llm_generation

**Question:** What specific technical requirements were added or modified in UML/EMS/001 (Minda Specific Requirement) at Revision 01, dated 24.08.2024?

**Expected source:** SOP-0710 (p.7)

**Expected answer:** Per the revision history, Revision 01 (24.08.2024) of UML/EMS/001 updated: clause 1.02 - added a clean room requirement; clause 1.10 - modified/added that the number of times a Golden Profile PCBA may be used shall not be more than 30 times or until discoloration of the PCBA (whichever is earlier), and that an N2 oven is mandatory wherever Minda specifies it in the drawing or where e-components demand an N2 oven per the datasheet; clauses 1.14 and 1.15 - Solder Bath purity needs to be verified at a fixed frequency; clause 1.19 - added Rework and Repair details and updated Temperature & Humidity requirements; and clause 1.20 - added traceability via QR code or Label.

**Generated answer:** At Revision 01 dated 24.08.2024, the UML/EMS/001 Minda-specific requirements were updated as follows:

- Clean room requirement added. (SOP-0710 rev18, p.7)
- Golden Profile PCBA use was limited to no more than 10 times, or as required for the PCBA, whichever is earlier. (SOP-0710 rev18, p.7)
- N2 oven was made mandatory wherever specified in the drawing or where e-components demand it. (SOP-0710 rev18, p.7)
- Solder bath purity verification was added at a fixed frequency. (SOP-0710 rev18, p.7)
- Rework and repair details were added. (SOP-0710 rev18, p.7)
- Temperature and humidity requirements were updated. (SOP-0710 rev18, p.7)
- Traceability and QR code/label requirements were added. (SOP-0710 rev18, p.7)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.3, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0705 rev09, p.9, SOP-0710 rev18, p.7

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states the Golden Profile PCBA may be used no more than 10 times; ground truth says not more than 30 times

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q330 — llm_generation

**Question:** Which quality-standard clause numbers does this supplier-approval SOP (covering new supplier evaluation, selection & approval) map to?

**Expected source:** SOP-0710 (p.[1, 2])

**Expected answer:** IATF 16949:2016 - clauses 8.4.1.2, 8.4.1.3, 8.4.2.3; and ISO 14001 & ISO 45001 - clause 8.1.4.

**Generated answer:** I could not find any quality-standard clause numbers mapped in the supplier-approval SOP pages provided. The only standard-related mapping I found is that revision 01 says the SOP was aligned with ISO 14001:2015 and ISO 45001:2018 requirements, and a page-4 note says the supplier must be at least ISO certified, with control reference “Certificate verification-Sr No 4.” (SOP-0710 rev18, p.6; SOP-0710 rev18, p.4)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.6, SOP-0710 rev18, p.7, SOP-0710 rev18, p.6, SOP-0710 rev18, p.6

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer contradicts the ground truth by saying no clause numbers could be found, while the verified answer specifies exact clauses. It only partially matches by mentioning ISO 14001 and ISO 45001 alignment, but it misses the IATF 16949 clause mappings entirely. | 2 unsupported claim(s) flagged by the judge: states no quality-standard clause numbers were mapped in the provided SOP pages; implies the only standard-related mapping is ISO 14001:2015 and ISO 45001:2018 alignment plus a generic ISO certification note

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q331 — llm_generation

**Question:** Per UNO Minda's new vendor onboarding SOP, what happens if the required part/component must be sourced from a customer-directed supplier rather than going through the normal CFT audit?

**Expected source:** SOP-0710 (p.1)

**Expected answer:** If the required Part/Component is to be sourced from a supplier directed by the customer (based on information received from the customer), that supplier is treated as an Approved supplier, and the list of Approved suppliers is updated accordingly. For verification purposes, such a supplier may still be subjected to a Quality Management System Audit and Performance evaluation. Any Quality/Delivery issues arising are to be taken up directly with the customer by the Business.

**Generated answer:** A customer-directed source is treated as a trigger for new supplier identification, and the supplier still has to be identified against UNO Minda specified requirements. The SOP flags this as a risk because a customer-directed source may not meet UNO Minda requirements, and the stated control reference is a supplier visit (Sr. No. 5). (SOP-0710 rev18, step 1, p.1) (SOP-0710 rev18, p.4)

The documented flow does not show a bypass of assessment; it moves into supplier system-audit planning and evaluation, with the audit date aligned with CFT and the supplier evaluated using the audit checklist and business/criticality criteria before approval. (SOP-0710 rev18, step 7, p.1) (SOP-0710 rev18, step 8, p.1)

**Retrieved context:** SOP-0710 rev18, p.4, SOP-0710 rev18, step 1, p.1, SOP-0710 rev18, p.6, SOP-0710 rev18, p.7, SOP-0710 rev18, step 8, p.1, SOP-0705 rev09, step 21, p.2

**Possible reason:** LLM-judged completeness was low (0.45): It covers only part of the ground truth: customer-directed source as a trigger and the possibility of evaluation/audit. It omits that the supplier is treated as approved, the approved suppliers list is updated, and that any quality/delivery issues are taken up directly with the customer by the Business. | 2 unsupported claim(s) flagged by the judge: states the control reference is a supplier visit (Sr. No. 5) as part of the answer to the exception; implies the SOP does not show a bypass of assessment in this context, rather than stating the approved-supplier treatment and customer escalation process

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q332 — llm_generation

**Question:** What BPP (business process procedure) reference governs the 'Vendor Approval on FIORI' step referenced in SOP0710?

**Expected source:** SOP-0710 (p.2)

**Expected answer:** BPP-MM-141 (Vendor Approval on FIORI).

**Generated answer:** I could not find a separate BPP reference named for “Vendor Approval on FIORI” in SOP-0710. The SOP only shows the SAP FIORI vendor-creation request at step 10, the CPO’s new-vendor approval at step 11, and then addition of the vendor to the approved list at step 12 (SOP-0710 rev18, step 10, p.2; SOP-0710 rev18, step 11, p.2; SOP-0710 rev18, step 12, p.2).

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer misses the specific ground-truth BPP reference and instead says it could not find one. It also introduces unsupported claims about SOP-0710 steps 11 and 12, which are not established by the provided ground truth/context for this question. | 2 unsupported claim(s) flagged by the judge: claims there is no separate BPP reference named for “Vendor Approval on FIORI” in SOP-0710; mentions SOP-0710 step 11 and step 12 approval/addition to the approved list, which are not supported by the provided ground truth

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q333 — llm_generation

**Question:** According to the vendor-evaluation procedure, who performs the Technical Audit for Electronics commodities, and how did Revision 18 (25.08.2026) change the description of this responsibility?

**Expected source:** SOP-0710 (p.[1, 8])

**Expected answer:** The Technical Audit of Electronics is performed by CPT, shown in the PFD as 'CFT2'. Revision 18, dated 25.08.2026, updated PFD Step 6 to add CPT's responsibility explicitly in technical audits, describing it as audits performed 'by Electronics CPT, instead of CFT 2' - effectively clarifying/renaming the responsible function from 'CFT2' to 'Electronics CPT'.

**Generated answer:** The technical audit step is performed by Business / Technical / CFT, as applicable, and it is the audit step for component or outsourced-process suppliers (SOP-0710 rev18, step 6, p.1). Revision 18 then updated Step 6 specifically for electronics CFT responsibility and revised the technical-audit wording (SOP-0710 rev18, p.8).

**Retrieved context:** SOP-0710 rev18, p.6, SOP-0710 rev18, p.6, SOP-0710 rev18, p.8, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7

**Possible reason:** LLM-judged completeness was low (0.40): It includes only the general technical-audit ownership and a vague note about revision changes. It leaves out the key facts that Electronics technical audit is performed by CPT (shown as CFT2) and that Revision 18 explicitly changed the description to 'by Electronics CPT, instead of CFT 2'. | 2 unsupported claim(s) flagged by the judge: implies the technical audit step is performed by 'Business / Technical / CFT' as stated generally, but the ground truth specifically says Electronics technical audit is performed by CPT/CFT2; states Revision 18 updated Step 6 for 'electronics CFT responsibility' without support for the exact CPT/CFT2 rename described in the ground truth

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q334 — llm_generation

**Question:** When Revision 07 of the new-supplier SOP (dated 30.09.2023) aligned the system for Electronics Commodity supplier selection, which six specific Electronic Commodity sub-categories did it call out?

**Expected source:** SOP-0710 (p.6)

**Expected answer:** (i) Bare PCB; (ii) PCB A-EMS; (iii) Manufacturer - Electronic Catalogue Parts; (iv) Magnetic; (v) Connector; (vi) Distributor.

**Generated answer:** Revision 07 called out Bare PCB, PCB Assemblies, Fan PCB-EMS, Manufacturer - Electronic Catalogue Parts, Magnetics, Connector, and Distributor. (SOP-0710 rev18, p.6)

**Retrieved context:** SOP-0710 rev18, p.6, SOP-0710 rev18, p.6, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0722 rev08, p.5, SOP-0710 rev18, p.6

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states the revision as rev18, which is not supported by the ground truth or retrieved context

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q337 — llm_generation

**Question:** What must be completed before the on-site CFT system audit (Step 7a) can be scheduled, and what is the sequence of activities between the technical audit (Step 6) and the on-site audit?

**Expected source:** SOP-0710 (p.1)

**Expected answer:** Before the on-site CFT system audit (Step 7a), the Technical Audit (Step 6) must first be carried out - per CQI checklists or the Process Audit Check Sheet depending on commodity, or by CPT for Electronics. Then, at Step 7, the responsible Category Head must plan and inform the supplier for the System Audit, communicating the audit date aligned with CPT for the CFT audit at the supplier's site. Only after this communication and scheduling does the CFT proceed, at Step 7a, to conduct the on-site Assessment audit per the Uno Minda Supplier Audit check sheet (19 points).

**Generated answer:** Before the on-site system audit can be scheduled, the supplier technical audit must be completed, and Step 7 requires the technical visit report and Gemba Visit Report as inputs to plan the audit date with CFT (SOP-0710 rev18, step 6, p.1; SOP-0710 rev18, step 7, p.1).

The sequence is: Step 6, perform the technical audit for the component or outsourced process and produce the Technical Assessment Report; Step 7, plan and inform the supplier for the system audit and align the on-site date with CFT; Step 8, evaluate the supplier using the supplier audit assessment checklist and issue the supplier approval decision (SOP-0710 rev18, step 6, p.1; SOP-0710 rev18, step 7, p.1; SOP-0710 rev18, step 8, p.1).

**Retrieved context:** SOP-0710 rev18, step 7, p.1, SOP-0710 rev18, step 6, p.1, SOP-0719 rev04, step 7, p.1, SOP-0710 rev18, step 8, p.1, SOP-702R rev03, step 7, p.1, SOP-0710 rev18, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: includes Step 8 as part of the sequence between the technical audit and the on-site audit; states the supplier approval decision is part of the sequence before the on-site audit | Workflow step sequence check failed: The order is not fully correct because it adds Step 8 after Step 7, while the ground truth sequence is Step 6, then Step 7, then Step 7a on-site assessment audit. No extra step should be inserted between Step 7 and Step 7a.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q339 — retrieval

**Question:** What output from Step 9 feeds into Step 10, and what is the first action taken at Step 10?

**Expected source:** SOP-0710 (p.[1, 2])

**Expected answer:** Step 9 produces a 'Finalized Costing pattern for approved suppliers' (Approved Costing Pattern as per decided Norms), which is the Input Required for Step 10. At Step 10, Business Materials raises a 'Request for new vendor code creation in app- FIORI', compiling the required documents referenced in the Vendor Vs Document Matrix (SOP 0710_Anx-01) and the Supplier Relevant Documents Compliance Status: New Supplier Onboarding check sheet.

**Generated answer:** Step 9 outputs “Routing through software / email evaluation sheet and idea generation sheet,” which then feeds Step 10 (SOP-0504 rev03, step 9, p.1). The first action at Step 10 is to categorize the ideas by innovation type; the route is then selected as product/process/service innovation or new business model innovation (SOP-0504 rev03, step 10, p.1).

**Retrieved context:** SOP-0705 rev09, step 40, p.3, SOP-0705 rev09, step 10, p.1, SOP-702R rev03, step 9, p.1, SOP-703 R rev02, step 9, p.1, SOP-0705 rev09, step 11, p.1, SOP-0504 rev03, step 9, p.1

**Possible reason:** A corpus-wide semantic search never surfaced the expected document in the retrieved set, even though it's presumably indexed — a ranking/embedding issue (the query embedding didn't score the right chunks highly enough) rather than a missing-content issue. | 1 unsupported claim(s) flagged by the judge: states Step 9 outputs a routing through software/email evaluation sheet and idea generation sheet

**Suggested improvement:** Try a higher CORPUS_SEARCH_TOP_K / overfetch multiplier, or check whether this chunk's embedding is an outlier (e.g. a heading-like chunk crowding it out, as app.chat already guards against for pure heading chunks).

---

### Q341 — llm_generation

**Question:** What has to be confirmed by the CPO immediately before Step 12 occurs, and what is the final output of the whole process once Step 12 completes?

**Expected source:** SOP-0710 (p.2)

**Expected answer:** Before Step 12, the CPO (Step 11) must confirm that all the submitted reports satisfy the requirements, at which point the supplier gets approved and a New Vendor code is created in SAP. Step 12 then follows: after approval, the vendor code is created, the Approved supplier list is updated, and an 'Addition of new supplier in approved supplier list' takes place - marking the Finish of the process.

**Generated answer:** The CPO has to confirm that all reports satisfy the requirement; if they do, the supplier is approved and Step 11 outputs a new vendor code in SAP before moving to Step 12 (SOP-0710 rev18, step 11, p.2). I could not find the contents of Step 12 or the final output after Step 12 in the documents provided.

**Retrieved context:** SOP-0710 rev18, step 11, p.2, SOP-0719 rev04, step 13, p.2, SOP-0705 rev09, step 55, p.4, SOP-702R rev03, step 19, p.2, SOP-0710 rev18, step 8, p.1, SOP-0719 rev04, step 18, p.2

**Possible reason:** LLM-judged completeness was low (0.50): It includes the pre-Step-12 confirmation and immediate Step 11 output, but omits the Step 12 actions and the final process output described in the ground truth.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q342 — llm_generation

**Question:** What triggering conditions must exist before the 'Need for Supplier Identification' step (Step 1) is initiated, and how does the process branch once Step 2 (Supplier Identification for selection) is complete?

**Expected source:** SOP-0710 (p.1)

**Expected answer:** Step 1 is triggered by conditions such as a customer recommendation or customer-directed source, an existing cause of a high commercial issue, a special commodity requirement, capacity not being available with the current supplier base, a business shift, a High Quality Concern, or Supplier Deletion (GNET) - raised by the Department Head/Business Materials Head/Category Head of the respective Business. After Step 2 (finding sources via existing approved suppliers, supplier data sheets, industrial directories/magazines, electronic media, yellow pages/data bank/contact/product finder, or customer-recommended/approved/directed sources), the flow branches by item type: a Direct Item leads to Step 3 (Supplier Visit Report self-assessment before the Gemba visit), while an In-Direct Item leads toward the Step 7b (calibration service provider selection) or Step 7c (standard/catalogue/expense supplier selection) branches.

**Generated answer:** Step 1 is triggered when there is a need to identify a new supplier, and that need can come from customer recommendation, a customer-directed source, an existing high commercial issue, a special commodity requirement, or a future roadmap need; the inputs listed for the step are customer need/requirement, current supplier market, business case, and future technology roadmap, all against UNO Minda specified requirements (SOP-0710 rev18, step 1, p.1).

Once Step 2, Supplier identification for selection, is complete, the process moves directly to Step 3; Step 2 has no alternate branch shown in the procedure (SOP-0710 rev18, step 2, p.1). Step 2’s job is to find available sources in the market and identify suppliers through directory, internet, customer source, and business partner references (SOP-0710 rev18, step 2, p.1).

**Retrieved context:** SOP-0710 rev18, step 1, p.1, SOP-0710 rev18, step 2, p.1, SOP-0710 rev18, step 8, p.1, SOP-0705 rev09, step 16, p.1, SOP-0710 rev18, p.4, SOP-0705 rev09, step 2, p.1

**Possible reason:** LLM-judged answer correctness was low (0.55): The generated answer correctly states several Step 1 trigger conditions and accurately describes the Step 2 sourcing methods. However, it misses multiple verified triggers and gives an incorrect branching description after Step 2, which the ground truth says depends on item type rather than always going directly to Step 3. | 2 unsupported claim(s) flagged by the judge: states Step 2 has no alternate branch shown in the procedure; states the process moves directly to Step 3 after Step 2 | Workflow step sequence check failed: The workflow order is not correct because the answer invents a direct transition from Step 2 to Step 3 and does not include the item-type branch to Step 7b or Step 7c for in-direct items.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q343 — llm_generation

**Question:** Per the latest (Rev 18) process flow, what must happen in Steps 7b and 7c before Step 9 can begin, and how did Rev 18 change the connectivity between Steps 7a, 7b and 7c?

**Expected source:** SOP-0710 (p.[1, 8])

**Expected answer:** Both Step 7b (Selection of calibration service provider) and Step 7c (Selection of Standard and Catalogue/Expense supplier) must each reach a 'Decision on Supplier Approval' as their output. Per Revision 18 (25.08.2026), the PFD was updated so that Step 7b and Step 7c outputs are now both connected as input directly to Step 9 (Costing pattern finalization), while the direct connectivity between Steps 7a, 7b & 7c themselves was removed - making 7a, 7b and 7c independent parallel branches rather than a single connected chain, with Step 7a instead now feeding into Step 8 (Supplier evaluation) as its input.

**Generated answer:** I couldn’t find the exact Step 7a/7b/7c connectivity change in the pages provided. The Rev 18 note only says that steps 2, 3, 4, 6, 8, and 9 were updated, with step 8 revised for “Green category / >70%” wording and step 9 revised to add fire safety, human safety, financial assessment, legal compliance, factory licence, and fire NOC documents. It does not describe what must happen in 7b and 7c before Step 9, or how 7a, 7b, and 7c were reconnected. (SOP-0710 rev18, p.8)

If you want, I can also summarize the visible Rev 18 changes to the supplier-approval flow more generally.

```mermaid
flowchart TD
    N6["6: Supplier Technical Audit for Component/ Outsourced Processes"]
    N7["7: Plan & Inform supplier for System Audit"]
    NSupplier_System_audit_for_Part_components["Supplier System audit for Part components"]
    NSelection_of_Standard_and_Catalogue_Expense_supplier["Selection of Standard and Catalogue Expense supplier"]
    N8["8: Supplier evaluation"]
    N9["9: Finalized Costing pattern for approved suppliers"]
    N10["10: Request for new vendor creation in SAP - FIORI"]
    N11["11: New vendor Approval"]
    N12["12: Addition of new supplier in approved supplier list"]
    Finish(["Finish"])
    N6 --> N7
    N7 --> NSupplier_System_audit_for_Part_components
    NSelection_of_Standard_and_Catalogue_Expense_supplier --> N8
    N8 --> N9
    N9 --> N10
    N10 --> N11
    N11 --> N12
    N12 --> Finish
```

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0705 rev09, step 23, p.2, SOP-703 R rev02, step 9, p.1, SOP-702R rev03, p.6, SOP-0705 rev09, step 7, p.1, SOP-0710 rev18, p.8

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer does not answer the question from the ground truth and instead says the exact Step 7a/7b/7c connectivity change could not be found. It also asserts a Rev 18 change set that conflicts with the ground truth, which specifically says Step 7b and 7c outputs feed directly into Step 9 and Step 7a feeds Step 8. | 4 unsupported claim(s) flagged by the judge: says the Rev 18 note only updated steps 2, 3, 4, 6, 8, and 9; says step 8 was revised for “Green category / >70%” wording; says step 9 was revised to add fire safety, human safety, financial assessment, legal compliance, factory licence, and fire NOC documents | Workflow step sequence check failed: The answer does not provide the required workflow sequence and instead says the sequence change could not be found. It therefore fails to confirm the correct order and connectivity of Steps 7a, 7b, 7c, 8, and 9.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q344 — llm_generation

**Question:** Walk through the complete sub-process for selecting a calibration service provider under Step 7b of SOP-0710, from accreditation requirements through to record-keeping.

**Expected source:** SOP-0710 (p.1)

**Expected answer:** Under Step 7b, suppliers of inspection, test and calibration services must have their laboratory facilities accredited to ISO/IEC 17025 or its national equivalent accreditation certification (National Accreditation Board for Laboratories, i.e. NABL). The scope of calibration is defined by the User Department of the concerned instrument. Business Material then calls for Commercial Offers based on this scope, and ordering terms/conditions are finalized through negotiations. Where more than one service provider is involved, an appropriate price comparison is made to select the most economical service provider. Subsequently, records of calibration completion activity (such as Calibration Certificates) are maintained by the respective user department, which is responsible for operational control with such service providers. Notably, an on-site Audit/Visit is not mandatory for this branch. The step's output is a 'Decision on Supplier Approval', per the Vendor Vs Document Matrix (Annex-01).

**Generated answer:** I could not find a calibration-service-provider-specific accreditation requirement or a separate, fully written Step 7b procedure in the passages provided. The only explicit instruction is that the Business Materials Head selects the calibration service provider “as per the vendor document matrix,” and the output is a “Decision on Supplier Approval” (SOP-0710 rev18, p.1).

The SOP’s general supplier-onboarding path then says that new vendor creation in SAP is requested using the New Vendor Creation Approval Form and related supplier-compliance documents, with a 2 working day SLA; after approval, the vendor code is created and the supplier is added to the approved supplier list (SOP-0710 rev18, step 10, p.2; SOP-0710 rev18, step 11, p.2; SOP-0710 rev18, step 12, p.2).

For record-keeping, the reference table lists the Supplier Visit Report, Supplier Registration Form, General Purchase agreement, Debit Policy - Suppliers, Code of Conduct, New Vendor Creation Approval Form, and Supplier Relevant Documents Compliance Status : New Supplier Onboarding as retained for the product life cycle plus one year and indexed in FIORI (SOP-0710 rev18, p.3).

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.22): The generated answer only correctly captures the high-level output that calibration service provider selection is done per the vendor document matrix and yields a Decision on Supplier Approval. It misses the core Step 7b specifics from the ground truth and adds unrelated onboarding details not supported for this sub-process. | 3 unsupported claim(s) flagged by the judge: states the general supplier-onboarding path requires new vendor creation in SAP using the New Vendor Creation Approval Form and a 2 working day SLA; states vendor code creation and addition to the approved supplier list are part of the calibration-service-provider selection sub-process; states the Supplier Visit Report, Supplier Registration Form, General Purchase agreement, Debit Policy - Suppliers, Code of Conduct, New Vendor Creation Approval Form, and Supplier Relevant Documents Compliance Status are the relevant record-keeping items for Step 7b | Workflow step sequence check failed: The response does not walk through the Step 7b workflow in the correct order; it substitutes unrelated general onboarding steps and omits the actual sub-process steps required by the ground truth.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q345 — llm_generation

**Question:** Walk through the complete sub-process for approving a standard/catalogue (branded) item supplier under Step 7c of SOP-0710.

**Expected source:** SOP-0710 (p.1)

**Expected answer:** Step 7c applies when the required Part/Component is within the standard manufacturing range of the manufacturer, or is a branded item readily available in the market. The procedure is: (1) invite a catalogue/literature of the Part/Component as recommended by Engineering/R&D Department, from the supplier or an authorized dealer; (2) offer the same to the Engineering/R&D Department for verification; (3) samples may also be invited for evaluation if the Engineering/R&D Department requests it; (4) upon approval of the product, include the name of the product in the List of Approved supplier list. As with Step 7b, an Audit/Visit is not mandatory for this branch. The output is a 'Decision on Supplier Approval', per the Vendor Vs Document Matrix (Annex-01).

**Generated answer:** For the standard/catalogue expense supplier route, the Business Materials Head uses the existing Standard and Catalogue Expense list as the input and evaluates it against the Vendor Vs Document Matrix. The output of that activity is a decision on Supplier Approval. (SOP-0710 rev18, p.1)

I could not find any further sub-steps for this route in the SOP text provided; this is the only explicit approval activity shown for standard/catalogue expense suppliers. (SOP-0710 rev18, p.1; SOP-0710 rev18, p.10)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.38): The generated answer captures the final approval outcome and the use of the Vendor Vs Document Matrix, but it does not describe the actual Step 7c procedure from the ground truth. It also misidentifies the route as 'standard/catalogue expense supplier' rather than the branded item/standard manufacturing range process described in Step 7c. | 2 unsupported claim(s) flagged by the judge: describes the route as a 'standard/catalogue expense supplier' route; states that this is the only explicit approval activity shown for standard/catalogue expense suppliers | Workflow step sequence check failed: The response does not present the Step 7c workflow steps in order; it replaces them with a different, incomplete approval statement and omits the required sequence.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q367 — llm_generation

**Question:** Which IATF 16949:2016 clauses does the Supplier Capacity Planning SOP (SOP-0711) map to?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** SOP-0711 maps to IATF 16949:2016 clauses 4.1, 4.2, 6.1, 8.4, and 8.5, as stated in the 'CLAUSE NO' field on page 1.

**Generated answer:** I could not find any IATF 16949:2016 clause mapping for SOP-0711 in the provided document passages. The excerpts shown cover annual and monthly capacity planning, reference documents, risk/opportunity assessment, performance indicators, abbreviations, revision history, and the supplier capacity sheet, but no IATF clauses are listed. (SOP-0711 rev05, p.1) (SOP-0711 rev05, p.2) (SOP-0711 rev05, p.3) (SOP-0711 rev05, p.4) (SOP-0711 rev05, p.5)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer directly contradicts the ground truth by claiming no clause mapping could be found, while the verified answer states specific IATF 16949:2016 clauses 4.1, 4.2, 6.1, 8.4, and 8.5. It therefore fails to answer the question correctly. | 2 unsupported claim(s) flagged by the judge: states that no IATF 16949:2016 clause mapping for SOP-0711 could be found in the provided passages; claims the excerpts do not list any IATF clauses

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q368 — llm_generation

**Question:** How frequently is the Risk and Opportunity Assessment in SOP-0711 reviewed, and which MIS report is cited as the performance-indicator reference?

**Expected source:** SOP-0711 (p.3)

**Expected answer:** The Risk and Opportunity Assessment is reviewed once in 12 months, per the section header 'RISK AND OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)'. The Performance Indicators line on the same page references 'MIS SQPCDM (6M wise)' as the source for performance tracking.

**Generated answer:** The Risk and Opportunity Assessment in SOP-0711 is reviewed once every 12 months, and the performance indicators reference is MIS SOPCDM (6M wise). (SOP-0711 rev05, p.3)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** LLM-judged answer correctness was low (0.20): It correctly states the assessment is reviewed once every 12 months, which matches the ground truth. However, it cites MIS SOPCDM (6M wise) instead of the ground-truth MIS SQPCDM (6M wise), so the second factual claim is wrong. | 1 unsupported claim(s) flagged by the judge: states the performance indicators reference is MIS SOPCDM (6M wise) instead of MIS SQPCDM (6M wise)

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q370 — llm_generation

**Question:** What four changes were made in Revision 03 of SOP-0711, dated 01.07.2024, and what was the overall theme of that revision?

**Expected source:** SOP-0711 (p.5)

**Expected answer:** Revision 03 (01.07.2024, Doc. No. SOP-0711) was themed 'Simplification of S.O.P' and made four changes: 1. Removal of the Turtle diagram from the S.O.P.; 2. The PURPOSE, SCOPE, and PROCESS OWNER details (previously shown in the Turtle diagram) were moved to the PFD; 3. Removal of the Performance Indicators mentioned in the ROA sheet, replaced with a reference link to SQPCDM MIS (6M wise); 4. Re-sequencing of the SOP's sheets into the order: 1. PFD, 2. References, 3. ROA, 4. Abbreviations, 5. Revision History, 6. SLA.

**Generated answer:** Revision 03 (01.07.2024) made four changes: it simplified the SOP, removed the Turtle diagram, moved the Purpose/Scope/Process Owner details into the ROA sheet with a reference link to SOPCDM MIS (6M wise), and resequenced the sheets to 1) PFD, 2) References, 3) ROA, 4) Abbreviations, 5) Revision History, and 6) SLA. (SOP-0711 rev05, p.5)

Overall, the revision’s theme was simplification and restructuring of the SOP. (SOP-0711 rev05, p.5)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** 1 unsupported claim(s) flagged by the judge: says the Purpose/Scope/Process Owner details were moved into the ROA sheet

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q371 — llm_generation

**Question:** What single change was recorded for Revision 04 of SOP-0711 (06.04.2026), and how does it relate to the responsibility shown in the PFD?

**Expected source:** SOP-0711 (p.[5, 1])

**Expected answer:** Revision 04, dated 06.04.2026 (Doc. No. SOP-0711), recorded: 'S.O.P Updated:- In PFD Responsibility change Business Purchase to Business Materials.' This explains why the current PFD (page 1) lists 'Business Material' / 'Business Material Head' as the Responsibility for nearly every step, rather than 'Business Purchase' as an earlier version apparently used.

**Generated answer:** Revision 04 records one change: the PFD responsibility was changed from Business Purchase to Business Materials (SOP-0711 rev05, p.5). That ties directly to the PFD itself, where the process steps show responsibility assigned to Business Material Head and PPC, for example in steps 1, 2, 3, 4, 5, 7, 10, and 12 for Business Material Head and steps 6, 8, 9, and 11 for PPC (SOP-0711 rev05, step 1, p.1; SOP-0711 rev05, step 2, p.1; SOP-0711 rev05, step 3, p.1; SOP-0711 rev05, step 4, p.1; SOP-0711 rev05, step 5, p.1; SOP-0711 rev05, step 6, p.1; SOP-0711 rev05, step 7, p.1; SOP-0711 rev05, step 8, p.1; SOP-0711 rev05, step 9, p.1; SOP-0711 rev05, step 10, p.1; SOP-0711 rev05, step 11, p.1; SOP-0711 rev05, step 12, p.1).

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** 3 unsupported claim(s) flagged by the judge: references SOP-0711 rev05 instead of the Revision 04 dated 06.04.2026; states the PFD shows responsibility assigned to PPC for several steps; lists specific step numbers and responsibility assignments that are not supported by the verified revision note

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q374 — llm_generation

**Question:** In SOP-0711's Reference Documented Information table, what record is referenced, what does it capture, and what are its retention, responsibility, and indexing details combined?

**Expected source:** SOP-0711 (p.2)

**Expected answer:** The only record referenced in the table is 'SOP-711_F01', described in the 'Documents/Record details' column as the 'Supplier capacity sheet'. Combined across the table's remaining columns: its retention period is 'Product Life cycle plus one year', the responsible role is the 'Category Head', and it is indexed using a 'Manual' indexing method. This is the single populated row in the Reference Documented Information table.

**Generated answer:** SOP-711_F01, the Supplier capacity sheet, is the referenced record. In the process flow, it carries the supplier-wise and machine-wise capacity requirements and is used when confirming supplier capacity against those requirements (SOP-0711 rev05, p.2; SOP-0711 rev05, step 2, p.1; SOP-0711 rev05, step 3, p.1). It is retained for the product life cycle plus one year, the Category Head is responsible for it, and it is indexed manually (SOP-0711 rev05, p.2).

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** 2 unsupported claim(s) flagged by the judge: describes the record as carrying supplier-wise and machine-wise capacity requirements; states it is used when confirming supplier capacity against those requirements

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q376 — llm_generation

**Question:** According to SOP-711, what are the five opportunities listed in its opportunity matrix?

**Expected source:** SOP-0711 (p.3)

**Expected answer:** SOP-711's Opportunity Matrix (page 3) lists five opportunities, one per issue: (1) 'Improve supplier collaboration' for the issue 'Capacity planning system'; (2) 'Long-term capacity agreements' for 'Supplier engagement'; (3) 'Integration with customer portal' for 'Digital projection alignment'; (4) 'Data-driven decisions' for 'Performance tracking'; (5) 'Structured investment planning' for 'Capacity enhancement planning'.

**Generated answer:** I could not find the five opportunities listed in SOP-0711’s opportunity matrix in the documents provided. The only opportunity item I could locate for SOP-0711 is “Data-driven decisions” tied to the issue “Performance tracking” (SOP-0711 rev05, p.3).

**Retrieved context:** SOP-702R rev03, p.6, SOP-0711 rev05, p.3, SOP-0504 rev03, p.3, SOP-0504 rev03, step 20, p.2, SOP-0504 rev03, step 17, p.2, SOP-702R rev03, p.3

**Possible reason:** LLM-judged completeness was low (0.20): The ground truth lists five issue-opportunity pairs, but the generated answer includes only one of them and does not name the other four. It is therefore substantially incomplete. | 1 unsupported claim(s) flagged by the judge: states it could not find the five opportunities listed in SOP-0711 in the documents provided

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q377 — llm_generation

**Question:** Looking at doc 0711 (Supplier Capacity Planning), how many times has it been revised, and what is the latest revision number and date?

**Expected source:** SOP-0711 (p.5)

**Expected answer:** Doc 0711 has a documented revision history of 6 entries (Revision 00 through Revision 05). The latest/current live revision is Revision 05, dated 25.08.2026.

**Generated answer:** It has been revised 5 times, and the latest revision shown is revision 05 dated 25.08.2026. (SOP-0711 rev05, p.5)

**Retrieved context:** SOP-0711 rev05, p.5, SOP-0711 rev05, p.2, SOP-0710 rev18, p.6, SOP-0710 rev18, p.7, SOP-0710 rev18, p.6, SOP-0710 rev18, p.7

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states the document has been revised 5 times; ground truth says there are 6 revision entries (Revision 00 through Revision 05)

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q378 — llm_generation

**Question:** In the UNO MINDA SOP0711 document, which IATF 16949:2016 clauses is the process mapped against?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** SOP0711 (Supplier Capacity Planning) is mapped against IATF 16949:2016 clauses 4.1, 4.2, 6.1, 8.4 and 8.5, as shown in the 'CLAUSE NO' field on page 1.

**Generated answer:** I could not find the IATF 16949:2016 clause mapping in the SOP-0711 passages I was given. The excerpt shows the reference-documentation section, risk/opportunity assessment, performance indicators, abbreviations, revision history, and the process steps, but it does not include any IATF clause list or clause cross-reference. (SOP-0711 rev05, p.2; SOP-0711 rev05, p.3; SOP-0711 rev05, p.4; SOP-0711 rev05, p.5)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer incorrectly says the clause mapping could not be found, while the ground truth explicitly lists clauses 4.1, 4.2, 6.1, 8.4, and 8.5. This directly contradicts the verified answer. | 1 unsupported claim(s) flagged by the judge: states the SOP passages do not include any IATF clause list or clause cross-reference

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q379 — llm_generation

**Question:** Per SOP no. 0711, what does Revision 05 (the current version) change relative to earlier versions?

**Expected source:** SOP-0711 (p.5)

**Expected answer:** Revision 05 of SOP no. 0711, dated 25.08.2026, made four changes: 1. PFD Step updated for CSR removal; 2. PFD Step 5 updated for LTS word removal & addition of GNET Strategy; 3. ROA Updated; 4. SLA & Escalation Matrix Updated.

**Generated answer:** I could not find an explicit description of Revision 05’s changes in the SOP-0711 pages provided. The latest change actually listed is Revision 04, which changed the PFD responsibility from Business Purchase to Business Materials (SOP-0711 rev05, p.5). Earlier listed changes were Revision 03, which simplified the SOP, removed the Turtle diagram, moved purpose/scope/process owner details to the PFD, linked performance indicators to SOPCDM MIS (6M wise), and re-sequenced the sheets (SOP-0711 rev05, p.5), and Revision 02, which updated the PFD as per the latest OBT 2.0 changes in input/output, responsibility, and description of activity (SOP-0711 rev05, p.5).

**Retrieved context:** SOP-702R rev03, p.6, SOP-0710 rev18, p.6, SOP-0710 rev18, p.6, SOP-0711 rev05, p.5, SOP-0603 rev14, p.9, SOP-0722 rev08, p.5

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer does not answer the question about Revision 05 changes and instead discusses earlier revisions. It correctly reports some older revision-history entries, but misses the ground-truth changes for Revision 05 and therefore conflicts with the verified answer. | 4 unsupported claim(s) flagged by the judge: states the latest change listed is Revision 04, not Revision 05; attributes Revision 04 to changing PFD responsibility from Business Purchase to Business Materials; attributes Revision 03 to simplifying the SOP, removing the Turtle diagram, moving purpose/scope/process owner details to the PFD, linking performance indicators to SOPCDM MIS, and re-sequencing the sheets

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q380 — llm_generation

**Question:** In the annual capacity planning flow of SOP-0711, what must be completed before the 'Existing supplier capacity Vs requirement' check (step 3), and what happens immediately afterward if the result is OK?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** Before step 3's 'Existing supplier capacity Vs requirement' check can occur, step 2 — 'Compilation of Supplier wise and Machine wise capacity requirement' (Business Material) — must be completed, producing the 'Supplier wise and M/C wise requirements' and 'Supplier wise & Machine wise Capacity Sheet' outputs, based on accuracy of annual projections, updated c/t, cavity and new M/C information, and sharing of the annual projection with suppliers. At step 3 (Business Material), if the result is OK, the activity is to obtain formal confirmation from the supplier on capacity and requirements, verified during a regular supplier visit or audit, as per agreed capacity norms, with the output recorded in SOP-711_F01.

**Generated answer:** Before the “Existing supplier capacity vs requirement” check, annual capacity planning must be completed and then the supplier-wise and machine-wise capacity requirement must be compiled; step 2 produces the “Supplier wise and M/C wise requirements” that are used as the input to step 3. (SOP-0711 rev05, step 1, p.1; SOP-0711 rev05, step 2, p.1; SOP-0711 rev05, step 3, p.1)

If the step 3 result is OK, it leads immediately to step 7, “Capacity Enhancement as per requirement,” and then to Finish. (SOP-0711 rev05, step 3, p.1; SOP-0711 rev05, step 7, p.1)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** LLM-judged completeness was low (0.58): It captures the main prerequisite and the existence of the OK branch, but it omits several ground-truth details: the outputs from step 2, the specific inputs to step 2, and the full step 3 description about formal confirmation, regular supplier visit or audit, and agreed capacity norm. It also adds an imprecise transition to Finish that is not part of the stated ground truth for step 3. | 2 unsupported claim(s) flagged by the judge: states that after step 3 OK it goes immediately to Finish; implies step 3 directly produces no formal confirmation/audit-based verification details

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q382 — llm_generation

**Question:** What precedes the final 'Capacity Enhancement as per requirement' step in SOP-0711's annual flow (step 7), and what happens right after it?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** Step 7 ('Capacity Enhancement as per requirement', Business Material) is preceded by step 6, 'Implementation & Monitoring of Capacity enhancement plan' (PPC) — a decision where the PPC team discusses implementation strategy and related issues with the Business Material team (covering the Tool Capacity Enhancement Plan and Machine Capacity Enhancement Plan, both owned by Business Materials Head), producing a 'Status of Plan vs Actual, Capacity sheet' output; an OK result at step 6 is needed to move to step 7. After step 7 is completed, producing the 'Revised supplier wise capacity sheet' output, the annual capacity planning flow reaches Finish.

**Generated answer:** In the annual flow, the final **“Capacity Enhancement as per requirement”** step is reached from **step 3 if the supplier capacity check is OK**, or from **step 6 if the implementation/monitoring is OK**. After step 7, the process goes to **Finish**. (SOP-0711 rev05, step 7, p.1)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** LLM-judged answer correctness was low (0.40): The answer correctly states that after step 7 the process goes to Finish, and it correctly mentions one valid predecessor path from step 6. However, it misses the key requested immediate predecessor in the annual flow context as described in the ground truth, namely that step 6 precedes step 7 and what step 6 produces.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q383 — llm_generation

**Question:** In the monthly capacity planning flow of SOP-0711, what must be done before the 'Present supplier capacity Vs requirement' check (step 9), and what is produced if that check is OK?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** Before step 9's 'Present supplier capacity Vs requirement' check, step 8 — 'Supplier wise and machine wise capacity planning as per N+3 months indent' (PPC), fed by input from SOP-0707 (Sales Planning) — must be completed, generating the 'Supplier wise and M/C wise requirements' output (covering supplier-wise capacity requirements, number of machines required, accuracy of projections, and updated c/t/cavity/new-machine information). If step 9's check (PPC) is OK, the activity is formal confirmation from the supplier on capacity and requirements — covering number of machines required, present supplier capacity, supplier-wise performance data, and supplier-wise capacity requirements — with the output recorded as the Capacity Sheet in SOP-711_F01.

**Generated answer:** Before step 9, PPC must complete step 8, “Supplier wise and machine wise capacity projections,” using SOP-0707 sales planning to produce the supplier-wise and machine-wise requirements (SOP-0711 rev05, step 8, p.1). If step 9 is OK, the flow moves to step 12, “Capacity Enhancement as per requirement,” and the process then finishes; step 9 itself produces the Capacity Sheet (SOP-0711 rev05, step 9, p.1; SOP-0711 rev05, step 12, p.1).

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** LLM-judged completeness was low (0.55): It covers the prerequisite step and the Capacity Sheet output, but it leaves out the ground-truth details about the supplier confirmation on capacity and requirements, the exact contents of step 8 output, and the fact that step 8 is fed by SOP-0707 input. It also does not include the distinct list of items covered by the step 9 confirmation. | 2 unsupported claim(s) flagged by the judge: states that if step 9 is OK, the flow moves to step 12 and the process then finishes; describes step 8 as producing "supplier-wise and machine-wise requirements" without the added ground-truth details about number of machines required, accuracy of projections, and updated c/t/cavity/new-machine information | Workflow step sequence check failed: The sequence is partly right because it places step 8 before step 9, but it invents an incorrect OK branch by jumping directly to step 12 and finish. The correct OK outcome should be formal confirmation from the supplier, with the Capacity Sheet as the recorded output.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q384 — llm_generation

**Question:** What sequence of activities in SOP-0711's monthly flow leads up to and follows the 'Implementation & Monitoring of Capacity enhancement plan' decision at step 11?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** Leading up to step 11 ('Implementation & Monitoring of Capacity enhancement plan', PPC), step 10 — 'Discussion with supplier regarding Temporary and permanent c/ms' (Business Material Head) — must occur: in case of capacity constraint, the supplier is discussed with regarding action to be taken, producing a 'Gap analysis, MOM' output that feeds step 11. At step 11, the PPC team discusses implementation strategy with the Business Material team (Tool and Machine Capacity Enhancement Plans owned by Business Materials Head), producing a 'Status of Plan vs Actual, Capacity sheet' output. If the result is OK, the flow proceeds to step 12, 'Capacity Enhancement as per requirement' (Business Material Head), which produces the 'New supplier wise capacity sheet' output (documented in SOP-711_F01) before the monthly flow reaches Finish.

**Generated answer:** In SOP-0711’s monthly flow, the sequence starts with PPC preparing supplier-wise and machine-wise capacity projections from SOP-0707 sales planning, which produces the supplier-wise and machine-wise requirements (SOP-0711 rev05, step 8, p.1). Next, PPC compares present capacity against supplier requirements and confirms the capacity position with the supplier (SOP-0711 rev05, step 9, p.1). If the answer is not OK, the process moves to discussion with the supplier regarding temporary/permanent closure and gap analysis (SOP-0711 rev05, step 10, p.1). That leads into step 11, “Implementation & Monitoring of capacity enhancement plan,” where PPC discusses implementation strategy and related issues with the Business Material team (SOP-0711 rev05, step 11, p.1). From step 11, an NG result sends the flow back to step 10, while an OK result proceeds to step 12, “Capacity Enhancement as per requirement,” and then to Finish (SOP-0711 rev05, step 11, p.1; SOP-0711 rev05, step 12, p.1).

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** 2 unsupported claim(s) flagged by the judge: describes step 10 as 'temporary/permanent closure' rather than the verified 'temporary and permanent c/ms' wording; states the flow goes from step 11 to Finish after step 12, which is implied but not explicitly stated in the ground truth

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q386 — llm_generation

**Question:** Comparably, in SOP-0711's monthly capacity planning flow, how does taking the OK branch immediately at step 9 differ from the process needing an NG loop-back at step 11 before finishing?

**Expected source:** SOP-0711 (p.1)

**Expected answer:** If step 9's 'Present supplier capacity Vs requirement' check is OK immediately, the supplier's present capacity already satisfies the monthly N+3-month indent requirement, and after formal confirmation from the supplier is recorded (Capacity Sheet, SOP-711_F01), the monthly flow can proceed directly to conclude without the enhancement-discussion steps. If the check is not OK, steps 10-12 must run: discussion with the supplier on temporary and permanent countermeasures (c/ms), followed by PPC's 'Implementation & Monitoring of Capacity enhancement plan' decision at step 11. If that decision comes back NG instead of OK, the enhancement plan is cycled back for further discussion between PPC and the Business Material team before it can be resubmitted for an OK; only once OK is reached does the flow move to step 12 ('Capacity Enhancement as per requirement') and Finish with a 'New supplier wise capacity sheet'. So the NG loop-back path takes longer and revisits the temporary/permanent-countermeasure discussion and monitoring steps, unlike the immediate-OK path at step 9 which bypasses them.

**Generated answer:** In the monthly capacity planning flow, an OK at step 9 sends the process straight to step 12, “Capacity Enhancement as per requirement,” and then to Finish, so no further gap discussion or monitoring loop is needed. (SOP-0711 rev05, step 9, p.1; SOP-0711 rev05, step 12, p.1)

By contrast, if step 11 gets an NG, the process loops back to step 10, where the Business Material Head discusses with the supplier what action to take regarding temporary/permanent closure and produces gap analysis and MOM, then returns to step 11 for implementation and monitoring again before it can proceed to step 12 and finish. (SOP-0711 rev05, step 11, p.1; SOP-0711 rev05, step 10, p.1; SOP-0711 rev05, step 12, p.1)

**Retrieved context:** SOP-0711 rev05, p.1, SOP-0711 rev05, p.2, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3, SOP-0711 rev05, p.3

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states the NG path loops back to step 10 after step 11, whereas the documented loop-back is step 11 NG to step 10 and then resubmission to step 11; states the discussion is about temporary/permanent closure, which is not the wording of the ground truth for step 11's monthly flow

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q417 — llm_generation

**Question:** Which IATF clause numbers does the Laboratory Management and DVP process (SOP-0719) map to?

**Expected source:** SOP-0719 (p.[1, 2])

**Expected answer:** The process maps to IATF clauses 7.1, 8.3.4.2, 8.3.5, 8.3.5.1, 7.1.5.3.1 and 7.1.5.3.2, as stated in the CLAUSE NO. field of the process header.

**Generated answer:** I could not find any IATF clause numbers stated for SOP-0719 in the material provided. The SOP passages shown cover the process steps, customer-specific requirements, reference documented information, risk/opportunity assessment, performance indicators, abbreviations, and revision history, but no IATF clause mapping is listed there (SOP-0719 rev04, p.3; SOP-0719 rev04, p.4; SOP-0719 rev04, p.5; SOP-0719 rev04, p.6).

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer directly contradicts the ground truth by saying no IATF clause numbers could be found, while the ground truth explicitly lists the mapped clauses. It therefore does not answer the question correctly. | 2 unsupported claim(s) flagged by the judge: states that no IATF clause mapping is listed in the provided SOP passages; implies the document passages shown do not contain IATF clause numbers

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q421 — llm_generation

**Question:** Describe in full what happens during Step 2, 'Capacity planning as per the budget requirement', in the SOP-0719 process flow.

**Expected source:** SOP-0719 (p.1)

**Expected answer:** Step 2 is performed by the Laboratory, taking the Annual testing schedule as input. The description of activity states: the scope of the internal laboratory shall be defined and include its capability to perform the required specification; external laboratories must be accredited to ISO/IEC 17025 or a national equivalent; a feasibility analysis for in-house testing is done for B to C products; budgeting is done for new test facilities if required; infrastructure for sample retention is arranged; an inventory of resources is prepared (surveying, mapping and measurement of characteristics and properties of resources); planning is done for exploitation of resources; and planning considers future technology. The output expected is a list of products for in-house testing, a list of products which need to be sent outside, and 'project complete with existing facility.' The documented information produced/referenced is the Testing Laboratory Scope, a Capacity Planning Sheet, and the Testing Laboratory Scope form (SOP0719/F08).

**Generated answer:** In Step 2, the **Laboratory** carries out capacity planning against the budget requirement. It defines the scope of the internal laboratory and checks whether it can perform the required specifications, and it evaluates any external laboratory against **ISO/IEC 17025 or a national equivalent**. It also performs a feasibility analysis for in-house testing and budgets for new test facilities if they are needed. The step further covers integration of testing capability and resources by surveying, mapping, and identifying internal and external resources, plus planning how those resources will be utilized while considering future technology. (SOP-0719 rev04, step 2, p.1)

The input to this step is the **annual testing schedule**, and the expected outputs are a **list of products for in-house testing**, a **list of products needing outsourcing**, the **test equipment with existing resources**, and the **testing laboratory scope**. This step then leads to Step 3. (SOP-0719 rev04, step 2, p.1)

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states the output is 'test equipment with existing resources' instead of the ground-truth output 'project complete with existing facility'; implies only the testing laboratory scope is referenced, without the documented information items Capacity Planning Sheet and SOP0719/F08

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q422 — llm_generation

**Question:** Explain what happens at Step 16 of the SOP-0719 process flow when a 'DVP/Test Results?' decision is NOT OK.

**Expected source:** SOP-0719 (p.2)

**Expected answer:** Step 16 is a decision point performed by the Laboratory, taking Testing results as input. If the DVP/Test Results check is 'NOT OK', a Quality Problem Report (QPR) is generated and handed over to Design/Assembly (as per the product status) through SAP for regular parts; post-countermeasure samples are again submitted for validation; and the QPR is reported to the department that submitted the samples and LTR in the lab. The output expected is captured as 'Part not meeting customer expectation', with the Quality Problem Report referencing SOP 0802. If the result is 'OK', the flow proceeds to Step 17 (Report preparation).

**Generated answer:** If the DVP/Test Results decision is **NOT OK**, the flow goes into the suspected-material handling path: the suspected material is kept separately until finalization, and the customer is informed if any suspected product has been shipped (SOP-0719 rev04, step 18, p.2; SOP-0719 rev04, step 19, p.2). The process then moves to **Step 20: SOP 0809 PDQA & Product Layout**, where layout inspection is carried out as per MISP and a layout inspection report is produced (SOP-0719 rev04, step 20, p.2).

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.32): The generated answer captures that NOT OK does not proceed to Step 17 and instead heads toward later follow-up steps, but it misidentifies the actual Step 16 outcome and omits the QPR-related actions. It also substitutes unrelated suspected-material/customer-notification text from other steps for the ground-truth Step 16 handling. | 3 unsupported claim(s) flagged by the judge: the suspected material is kept separately until finalization; the customer is informed if any suspected product has been shipped; the process then moves to Step 20: SOP 0809 PDQA & Product Layout, where layout inspection is carried out as per MISP and a layout inspection report is produced

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q426 — llm_generation

**Question:** Summarize the full description of activity for Step 6, 'Review of DVP / Test Plan', in SOP-0719.

**Expected source:** SOP-0719 (p.1)

**Expected answer:** Step 6 is performed by the Laboratory, with 'Input/Feedback of internal and external customer' as input. The description states: review by CFT (Lab, Design, MT, CQA, Customer); the review agenda covers planning for testing with respect to Environmental, Vehicle Usage DVP & Customer Test Standard; and incorporation of customer inputs. The output expected is the Final design verification test plan, documented via Review Minutes of Meeting, referenced as MOM - LR-2.

**Generated answer:** Step 6 is the laboratory review of the DVP/Test Plan. The lab reviews the plan with CFT, Lab, Design, M1, CQA, and the customer, checks feasibility against the Vehicle Usage DVP and the Customer Test Standard, and incorporates customer inputs. The step takes internal and external customer feedback as input and produces the final design verification test, leading to Step 7. (SOP-0719 rev04, step 6, p.1)

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: lists 'M1' as a review participant instead of MT; states the output is 'Final design verification test' rather than the full 'Final design verification test plan'

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q432 — llm_generation

**Question:** In the laboratory management SOP, what changes were made under Revision 03, dated 01.07.2024?

**Expected source:** SOP-0719 (p.6)

**Expected answer:** Revision 03 (01.07.2024, SOP 0719, LABORATORY MANAGEMENT AND DVP) is described as an 'S.O.P Updated: Simplification of S.O.P' with four points: 1. Removal of Turtle diagram from the S.O.P.; 2. PURPOSE, SCOPE, and PROCESS OWNER details mentioned in the Turtle diagram moved to the PFD; 3. Removal of Performance Indicators mentioned in the ROA sheet, with a reference link to SQPCDM MIS (6M wise) instead; 4. Re-sequencing of sheets to: 1. PFD, 2. References, 3. ROA, 4. Abbreviations, 5. Revision History.

**Generated answer:** Revision 03 simplified the SOP and reordered its sections.

- The Turtle diagram was removed from the SOP. (SOP-0719 rev04, p.6)
- The Purpose, Scope, and Process Owner details were moved from the Turtle to the PFD. (SOP-0719 rev04, p.6)
- Performance indicators were removed from the ROA sheet and re-linked with SOPCDM MIs, market wise. (SOP-0719 rev04, p.6)
- The sheets were re-sequenced to: 1) PFD, 2) References, 3) ROA, 4) Abbreviations, 5) Revision History. (SOP-0719 rev04, p.6)

**Retrieved context:** SOP-0719 rev04, p.6, SOP-0719 rev04, p.6, SOP-0719 rev04, p.6, SOP-0719 rev04, p.6, SOP-0719 rev04, p.6, SOP-0719 rev04, p.6

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states the performance indicators were re-linked with SOPCDM MIs, market wise

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q434 — llm_generation

**Question:** In the SOP-0719 process flow, what must be completed before Step 4 ('Receiving and review of Product drawing & specifications') can begin, and what happens immediately after it?

**Expected source:** SOP-0719 (p.1)

**Expected answer:** Before Step 4, Step 3 ('Receipt of Master Development Schedule') must occur: the Master Development Schedule is released in the New Developments/Projects Review meeting, the Microplan is released to NPC, the master development schedule timing is released from NPD, and the list of the Annual testing calendar (CQA to Lab, A-Product) is produced -- outputting 'Planning for upcoming Projects' and the 'Lab Microplan', performed by NPC to Laboratory. Step 4 itself, performed by the Laboratory using Product drawing, Test specifications, and Customer Test Standard as inputs, involves a design-input review where the lab provides and gets updates on test facilities and test requirements with CFT (Design and QA/Lab), producing 'Understanding of products and specification' documented via Review MOM (MOM - LR-1). Immediately after Step 4 comes Step 5, 'Preparation of Design Validation Plan (DVP) / Test Plan.'

**Generated answer:** Before Step 4 can begin, Step 3 must be completed: the Master Development Schedule is received, and the Microplan is released to NPC; this step produces planning for the upcoming project and lab manpower. (SOP-0719 rev04, step 3, p.1)

Immediately after Step 4, the process moves to Step 5, the preparation of the Design Validation Plan (DVP) / Test Plan. (SOP-0719 rev04, step 4, p.1; SOP-0719 rev04, step 5, p.1)

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It covers the main sequence, but it does not include all the facts from the ground truth: release in the New Developments/Projects Review meeting, release of the master development schedule timing from NPD, production of the annual testing calendar, the Lab Microplan output, or the design-input review details and output of Step 4. | 2 unsupported claim(s) flagged by the judge: states Step 3 is completed by simply receiving the Master Development Schedule; implies Step 3 outputs only planning for the upcoming project and lab manpower

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q435 — llm_generation

**Question:** What precedes and what follows Step 6, 'Review of DVP / Test Plan', in the SOP-0719 flow?

**Expected source:** SOP-0719 (p.1)

**Expected answer:** Step 6 is preceded by Step 5, 'Preparation of Design Validation Plan (DVP) / Test Plan', where the Laboratory prepares a Draft Test Plan per product spec, Minda standard and customer requirement, additional testing per past failures, statutory/regulatory requirements, and test timelines, outputting a Design Validation Plan (Unit specific) and Test Plan in line with MDS. In Step 6 itself, the Laboratory reviews the DVP/Test Plan with CFT (Lab, Design, MT, CQA, Customer), covering testing plans for Environmental, Vehicle Usage DVP & Customer Test Standard and incorporating customer inputs, to produce the Final design verification test plan (documented via MOM - LR-2). Step 6 is followed by Step 7, 'Facility Planning.'

**Generated answer:** Step 6, **“Review of DVP / Test Plan,”** is preceded by **Step 5, “Preparation of Design Validation Plan (DVP) / Test Plan,”** which leads to Step 6 (SOP-0719 rev04, step 5, p.1). It is followed by **Step 7, “Facility Planning,”** which is preceded by Step 6 and leads onward to Step 8 (SOP-0719 rev04, step 7, p.1).

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.50): It covers the headline relationship correctly, but it omits the detailed description of Step 5, Step 6's review participants and scope, and the final output/documentation noted in the ground truth.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q438 — llm_generation

**Question:** What leads into Step 16's quality decision in SOP-0719, and what are the two possible outcomes after it?

**Expected source:** SOP-0719 (p.2)

**Expected answer:** Step 16 is preceded by Step 15, 'Performance monitoring/measurement' (Laboratory; input: Test samples and Testing facility availability), where performance is checked regularly per customer specification with records maintained, and test specimens are evaluated/recorded at regular frequency per the respective Work Instruction -- producing Data recording via the Machine Operation Card (SOP0719_F07) and Check sheet. Step 16 is the 'DVP/Test Results?' decision: if NOT OK, a Quality Problem Report (QPR) is generated and handed to Design/Assembly through SAP for regular parts, post-countermeasure samples are resubmitted for validation, and the QPR is reported to the department that submitted the samples and LTR (output: 'Part not meeting customer expectation', referencing SOP 0802); if OK, the flow proceeds to Step 17, 'Report preparation.'

**Generated answer:** Step 15, “Performance monitoring/measurement,” leads into Step 16’s “DVP/Test Results?” decision (SOP-0719 rev04, step 15, p.2; SOP-0719 rev04, step 16, p.2).  
If the results are OK, the process goes to Step 17, “Report preparation” (SOP-0719 rev04, step 16, p.2; SOP-0719 rev04, step 17, p.2). If the results are NOT OK, it goes to Step 20, “SOP 0809 PDQA & Product Layout” for layout inspection (SOP-0719 rev04, step 16, p.2; SOP-0719 rev04, step 20, p.2).

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It covers the main flow and both branch destinations, but it leaves out several distinct facts from the ground truth: the data recording context from Step 15, the QPR generation/handling via SAP, resubmission of post-countermeasure samples, reporting to the submitting department and LTR, and the specific 'Part not meeting customer expectation' note. | 2 unsupported claim(s) flagged by the judge: states that the NOT OK path goes directly to Step 20, skipping the QPR process described in the ground truth; describes Step 20 as the NOT OK outcome for Step 16 without the intervening QPR and resubmission actions

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q442 — llm_generation

**Question:** What is the sub-sequence of activities in SOP-0719 covering sample validation through the quality-problem decision (Steps 14-16)?

**Expected source:** SOP-0719 (p.2)

**Expected answer:** Step 14, 'Sample validation' (Laboratory; input: Test samples and Testing facility availability): validation is done as per the DVP and test plan -- output: Data recording, documented via the Machine Operation Card (SOP0719_F07). Step 15, 'Performance monitoring/measurement' (Laboratory): performance is checked regularly per customer specification with records maintained, and test specimens are evaluated/recorded at regular frequency per the respective Work Instruction -- output: Data recording, documented via the Machine Operation Card (SOP0719_F07) and Check sheet. Step 16, the 'DVP/Test Results?' decision (Laboratory; input: Testing results): if NOT OK, a QPR is generated and handed to Design/Assembly through SAP for regular parts, post-countermeasure samples are resubmitted, and the QPR is reported to the submitting department (output: Part not meeting customer expectation, per SOP 0802); if OK, the flow proceeds to Step 17.

**Generated answer:** The sequence is: sample validation is performed as per the DVP and test plan (SOP-0719 rev04, step 14, p.2), then performance is monitored/measured regularly as per customer specification and the records are maintained (SOP-0719 rev04, step 15, p.2), and then the process reaches the DVP/Test Results decision point (SOP-0719 rev04, step 16, p.2). If the results are OK, the flow goes to report preparation; if they are NOT OK, it goes to step 20 (SOP-0719 rev04, step 16, p.2).

**Retrieved context:** SOP-0719 rev04, step 1, p.1, SOP-0719 rev04, step 2, p.1, SOP-0719 rev04, step 3, p.1, SOP-0719 rev04, step 4, p.1, SOP-0719 rev04, step 5, p.1, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.58): It includes the main headline actions for steps 14-16, but omits the output/documentation details for steps 14 and 15 and leaves out most of the NOT OK branch details in step 16. It also does not mention that OK proceeds to step 17 in the same level of detail as the ground truth. | 2 unsupported claim(s) flagged by the judge: states that if the results are NOT OK, the flow goes to step 20; states that if the results are OK, the flow goes to report preparation | Workflow step sequence check failed: The order of the three main activities is correct, but the step 16 branch is not correct because it invents the NOT OK destination and omits the required QPR handling steps.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q467 — llm_generation

**Question:** In the Explanation of 9 Box Matrix, what is Box 9 specifically, and which GNET category does it fall under?

**Expected source:** SOP-0722 (p.6)

**Expected answer:** Box 9 is defined as "Competent Supplier + New Business Development" and is classified under the GROW category. It sits in the Green row (System Capability) and the High column (Supplier Performance Overall Rating ≥ 90%).

**Generated answer:** I could not find a passage that specifies what Box 9 is or which GNET category it belongs to. The document only shows that the 9-box matrix groups suppliers into GROW, NBH, and EXIT categories, and the GNET glossary expands GNET as “GROW, NBH (New Business Hold), EXIT & TBD (To be Decided)” (SOP-0722 rev08, step 2, p.1) (SOP-0722 rev08, p.4).

**Retrieved context:** SOP-0722 rev08, step 2, p.1, SOP-0722 rev08, p.4, SOP-702R rev03, p.6, SOP-0504 rev03, p.3, SOP-0603 rev14, p.10, SOP-0711 rev05, step 5, p.1

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer does not answer the question and directly claims the needed Box 9 detail could not be found, which contradicts the ground truth. It also omits the specific Box 9 definition and its GROW classification. | 1 unsupported claim(s) flagged by the judge: claims it could not find a passage that specifies what Box 9 is or which GNET category it belongs to

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q468 — llm_generation

**Question:** How frequently is the Risk and Opportunity Assessment for Supplier Upgradation reviewed?

**Expected source:** SOP-0722 (p.3)

**Expected answer:** The Risk and Opportunity Assessment is reviewed once in 12 months, as stated in the header "RISK AND OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)" on page 3.

**Generated answer:** I could not find the review frequency for the Risk and Opportunity Assessment for Supplier Upgradation in the documents provided.

**Retrieved context:** SOP-0722 rev08, p.5, SOP-0722 rev08, p.3, SOP-0722 rev08, p.3, SOP-0722 rev08, p.5, SOP-0722 rev08, p.5, SOP-0722 rev08, p.5

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer does not answer the question, even though the ground truth explicitly states the assessment is reviewed once in 12 months. It incorrectly says the frequency could not be found. | 1 unsupported claim(s) flagged by the judge: could not find the review frequency in the documents provided

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q469 — llm_generation

**Question:** In the Explanation of 9 Box Matrix on page 6, what is Box 5 specifically, and where does it sit in the grid?

**Expected source:** SOP-0722 (p.6)

**Expected answer:** Box 5 is defined as "Existing Business Continuation + New Business Hold" and is classified under the NBH (New Business Hold) category. It sits in the Yellow row (System Capability) and the Medium column (Supplier Performance Overall Rating 50% to <90%).

**Generated answer:** I could not find in the document passages what Box 5 specifically is, or where it sits in the 9-box grid. The only matrix detail I found says the 9-box tool groups suppliers into GROW, NBH, and EXIT categories based on capability and performance rating, but it does not map Box 5 to a specific cell position (SOP-0722 rev08, step 2, p.1).

**Retrieved context:** SOP-0722 rev08, step 2, p.1, SOP-0504 rev03, p.3, SOP-702R rev03, p.6, SOP-0603 rev14, p.10, SOP-0710 rev18, p.7, SOP-0710 rev18, p.6

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer does not state the ground-truth identification of Box 5, and it incorrectly claims the document passages do not provide its position. It only mentions the broader GROW/NBH/EXIT grouping, which is related but not the asked answer. | 1 unsupported claim(s) flagged by the judge: claims the document passages do not map Box 5 to a specific cell position

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q470 — llm_generation

**Question:** Describe the full Green row of the 9-Box Matrix explanation (boxes 7, 8 and 9), including each box's category wording and its GNET classification.

**Expected source:** SOP-0722 (p.6)

**Expected answer:** The Green row of the 9-Box Matrix explanation (System Capability = Green, i.e. good system/audit standing) contains three boxes read left to right across the Supplier Performance columns (Low <50%, Medium 50%-<90%, High ≥90%): Box 7 = "Up-grade / Deletion + New Business Hold", classified NBH (sits under the Low performance column); Box 8 = "Up-grade + New Business Development", classified GROW (Medium performance column); Box 9 = "Competent Supplier + New Business Development", classified GROW (High performance column). So even with Green system capability, a supplier with Low performance is still treated as NBH (box 7), while Medium or High performers are classified GROW (boxes 8 and 9).

**Generated answer:** The Green row of the 9-box matrix lists three supplier categories in this order: **Competent Category = GROW**, **Existing Business Continuation + New Business Hold = NBH**, and **Compulsory Deletion Category = EXIT**. (SOP-0722 rev08, step 2, p.1)

In the SOP’s GNET definition, those classifications are expanded as **GROW, NBH (New Business Hold), EXIT, and TBD (To be Decided)**. (SOP-0722 rev08, p.4)

**Retrieved context:** SOP-0722 rev08, step 2, p.1, SOP-0504 rev03, p.3, SOP-0504 rev03, p.3, SOP-0722 rev08, p.4, SOP-702R rev03, p.6, SOP-0603 rev14, p.10

**Possible reason:** LLM-judged answer correctness was low (0.35): The generated answer correctly identifies the GNET classifications from the retrieved context, but it does not answer the asked Green-row box-by-box mapping. It also replaces the required Box 7/8/9 category wording with unrelated 9-box category labels, which conflicts with the ground truth. | 2 unsupported claim(s) flagged by the judge: claims the Green row lists Competent Category, Existing Business Continuation + New Business Hold, and Compulsory Deletion Category as the box categories; implies those labels correspond to boxes 7, 8, and 9 in the Green row

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q471 — llm_generation

**Question:** Describe the full Red row of the 9-Box Matrix explanation (boxes 1, 2 and 3), including each box's category wording and its GNET classification.

**Expected source:** SOP-0722 (p.6)

**Expected answer:** The Red row of the 9-Box Matrix explanation (System Capability = Red, i.e. poor system/audit standing) contains three boxes across the Supplier Performance columns (Low <50%, Medium 50%-<90%, High ≥90%): Box 1 = "Compulsory Deletion + Business Shift", classified EXIT (Low performance column); Box 2 = "Compulsory Deletion + Business Shift", classified EXIT (Medium performance column); Box 3 = "Existing Business Continuation + New Business Hold", classified NBH (High performance column). So a Red-system supplier is placed in EXIT at Low or Medium performance, and only escapes EXIT (moving to NBH) if its performance is High.

**Generated answer:** I could not find the full Red row box-by-box explanation for boxes 1, 2, and 3 in the document pages available to me.

What I can confirm is that the 9-box matrix explanation names these category wordings:
- “Competent Category” maps to GROW (SOP-0722 rev08, step 2, p.1)
- “Existing Business Continuation + New Business Hold” maps to NBH (SOP-0722 rev08, step 2, p.1)
- “Compulsory Deletion Category” maps to EXIT (SOP-0722 rev08, step 2, p.1)

And the GNET legend is given as:
- GROW, NBH (New Business Hold), EXIT, and TBD (To be Decided) (SOP-0722 rev08, p.4)

But I could not find a passage that explicitly ties those three wording labels to the Red row boxes 1, 2, and 3 by number.

**Retrieved context:** SOP-0722 rev08, step 2, p.1, SOP-0504 rev03, p.3, SOP-0603 rev14, p.10, SOP-702R rev03, p.6, SOP-0722 rev08, p.4, SOP-0504 rev03, p.3

**Possible reason:** LLM-judged answer correctness was low (0.22): The response correctly identifies some category wording and the GNET legend, but it does not answer the asked Red-row box-by-box mapping and misses the box 1/2/3 classifications entirely. It also adds an unverified statement about not finding the passage, which is not part of the ground-truth answer. | 2 unsupported claim(s) flagged by the judge: states it could not find the full Red row box-by-box explanation in the document pages available; implies the document pages available did not explicitly tie the wording labels to Red row boxes 1, 2, and 3 by number

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q472 — llm_generation

**Question:** What was the full set of changes introduced in Revision 05 (01.07.2024) of SOP-0722?

**Expected source:** SOP-0722 (p.5)

**Expected answer:** Revision 05, dated 01.07.2024, is described as a "Simplification of S.O.P" and lists four specific changes: 1. Removal of the Turtle diagram from the SOP. 2. The PURPOSE, SCOPE, and PROCESS OWNER details that had been mentioned in the Turtle diagram were moved into the Process Flow Diagram (PFD). 3. Performance Indicators mentioned in the ROA (Risk and Opportunity Assessment) sheet were removed, with a reference link instead made to the SQPCDM MIS (6-monthly). 4. The sheets were re-sequenced into the order: 1. PFD, 2. References, 3. ROA, 4. Abbreviations, 5. Revision History.

**Generated answer:** Revision 05 (01.07.2024) made these changes to SOP-0722:

1. Simplification of the SOP. (SOP-0722 rev08, p.5)  
2. Removal of the Turtle diagram from the SOP. (SOP-0722 rev08, p.5)  
3. Moved the Purpose, Scope, and Process Owner details from the Turtle into the PFD. (SOP-0722 rev08, p.5)  
4. Removed the Performance Indicators mentioned in the ROA sheet and linked them to SQPCDM MIS (6M wise). (SOP-0722 rev08, p.5)  
5. Resequenced the five steps to: 1) PED, 2) References, 3) ROA, 4) Abbreviations, and 5) Revision History. (SOP-0722 rev08, p.5)

**Retrieved context:** SOP-0722 rev08, step 1, p.1, SOP-0722 rev08, step 2, p.1, SOP-0722 rev08, step 3, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1

**Possible reason:** 1 unsupported claim(s) flagged by the judge: resequenced the five steps to include 'PED' as step 1 instead of PFD

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q476 — llm_generation

**Question:** Is the Opportunity Matrix in the Supplier Upgradation SOP actually filled in with any opportunities?

**Expected source:** SOP-0722 (p.3)

**Expected answer:** No. The Opportunity Matrix on page 3 of SOP-0722 only shows the column headers "ISSUES", "OPPORTUNITY", and "CONTROL REFERENCE IN PFD" under the heading "OPPORTUNITY MATRIX:" — no actual issues, opportunities, or control references are listed in any row. This is unlike the Risk Matrix directly above it on the same page, which does contain two completed rows (Supplier Improvement/Upgradation risks tied to NDA and GPA controls).

**Generated answer:** I could not find any filled-in opportunity entries for the Opportunity Matrix in the Supplier Upgradation SOP. The passages I can see show the process steps and a risk note, but no actual opportunity items are listed there (SOP-0722 rev08, step 2, p.1; SOP-0722 rev08, step 3, p.1; SOP-0722 rev08, p.3).

**Retrieved context:** SOP-0722 rev08, p.5, SOP-0722 rev08, p.5, SOP-0722 rev08, p.5, SOP-0722 rev08, p.5, SOP-0722 rev08, p.5, SOP-0722 rev08, step 2, p.1

**Possible reason:** LLM-judged completeness was low (0.50): It covers the main conclusion, but it omits the ground-truth details that the matrix only shows the headers "ISSUES", "OPPORTUNITY", and "CONTROL REFERENCE IN PFD," and that the Risk Matrix above it has two completed rows tied to NDA and GPA controls.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q477 — llm_generation

**Question:** According to doc SOP0722, which ISO standards (other than IATF 16949:2016) are cited in the Clause No. field?

**Expected source:** SOP-0722 (p.1)

**Expected answer:** The Clause No. field of SOP-0722 reads: "IATF 16949:2016-4.1,4.2,6.1,8.4,9.3,10.3; ISO 14001:2015, ISO 45001:2018- 10.3". So besides IATF 16949:2016, the two other standards cited are ISO 14001:2015 and ISO 45001:2018 (clause 10.3).

**Generated answer:** I could not find the Clause No. field itself in the text provided. The other ISO standards cited for SOP-0722 are ISO 14001:2015 and ISO 45001:2018 (SOP-0722 rev08, p.5).

**Retrieved context:** SOP-0722 rev08, step 1, p.1, SOP-0722 rev08, step 2, p.1, SOP-0722 rev08, step 3, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1

**Possible reason:** 1 unsupported claim(s) flagged by the judge: states it could not find the Clause No. field itself in the text provided

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q479 — llm_generation

**Question:** Does the Supplier Upgradation document's Reference Documented Information page (page 2) actually list any documents or records?

**Expected source:** SOP-0722 (p.2)

**Expected answer:** No. Page 2, titled "REFERENCE DOCUMENTED INFORMATION:", provides column headers — "Documents/Record Reference", "Documents/Record details", "Retention Period", "Responsibility", and "Indexing Method" — but every row beneath these headers is entirely blank. No actual reference documents or records are listed anywhere on this page.

**Generated answer:** I could not find any page-2 reference list for SOP-0722 in the documents provided, so I can’t confirm whether that page actually lists documents or records.

**Retrieved context:** SOP-0722 rev08, p.5, SOP-0722 rev08, p.5, SOP-0722 rev08, p.5, SOP-0722 rev08, p.5, SOP-0722 rev08, p.5, SOP-0722 rev08, p.5

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer is cautious, but it does not answer the question directly. The ground truth says page 2 contains only blank rows and no listed documents or records, whereas the answer says it could not confirm that from the provided documents.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q480 — llm_generation

**Question:** What classification marking and signature note appear in the footer of the Supplier Upgradation SOP (0722)?

**Expected source:** SOP-0722 (p.[1, 2, 3, 4, 5, 6])

**Expected answer:** Every page of SOP-0722 carries the marking "Classification: Internal" and a footer line reading: "Doc No:SOP0722-| Rev: 08| Reviosn Date:25/08/2026| This is On Line approved document, No Signature Required | Controlled Document". (Note: "Reviosn" is a typo in the source document for "Revision".)

**Generated answer:** I could not find the footer’s classification marking or signature note for SOP-0722 in the documents provided.

**Retrieved context:** SOP-0722 rev08, step 1, p.1, SOP-0722 rev08, step 2, p.1, SOP-0722 rev08, step 3, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1

**Possible reason:** LLM-judged answer correctness was low (0.00): The generated answer does not provide the requested footer information and instead says it could not be found, which contradicts the verified ground truth. The ground truth explicitly states the classification marking and the footer signature note.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q482 — llm_generation

**Question:** What must be true of a supplier during Step 3 before it can proceed into the Step 3a roadmap, and what two deliverables does Step 3a itself produce?

**Expected source:** SOP-0722 (p.1)

**Expected answer:** In Step 3, suppliers falling under categories b) and c) of the 9-Box tool must be considered first for immediate upgradation, and any supplier with Non-Performance in the Safety Audit must also be upgraded; Competent Category suppliers are to be sustained (needing Quality Rating > 90% and System Rating > 60% for Competent Category, and Green in Safety Audit), while any supplier falling under NBH & EXIT needing a deviation requires sign-off from BH/GMH. Only after suppliers under the GROW Category have been "Up-Graded" does Step 3a ("Identification of Potential Suppliers") begin. Step 3a builds a Roadmap of Supplier Base Upgradation on the basis of 3G (Green in Safety, System and Performance) and implements DOJO for Quality mind-set development of Operators, producing two outputs: a 3G Supplier Base and a Competent Supplier Base.

**Generated answer:** Step 3 requires the supplier to submit a filled Supplier Visit Report / self-assessment before the Gemba visit (SOP-0710 rev18, step 3, p.1). The next certification check requires the supplier to be ISO 9001/IATF 16949 certified; if it is not, the supplier must submit a roadmap for certification (SOP-0710 rev18, step 4, p.1). That step’s outputs are either QMS Certification or Roadmap (SOP-0710 rev18, step 4, p.1).

**Retrieved context:** SOP-0710 rev18, step 4, p.1, SOP-0705 rev09, step 2, p.1, SOP-0710 rev18, step 4, p.1, SOP-0705 rev09, step 6, p.1, SOP-0722 rev08, step 3, p.1, SOP-0710 rev18, step 3, p.1

**Possible reason:** LLM-judged answer correctness was low (0.18): The generated answer only captures the generic Step 3 supplier visit report requirement and then incorrectly substitutes Step 4 certification logic for the asked Step 3/3a transition. It misses the actual conditions for entering Step 3a and the two deliverables produced by Step 3a. | 3 unsupported claim(s) flagged by the judge: states that Step 3 requires a filled Supplier Visit Report / self-assessment before the Gemba visit; states that the next certification check is ISO 9001/IATF 16949 certification and that a roadmap is needed if not certified; states that Step 3's output is QMS Certification or Roadmap

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q483 — llm_generation

**Question:** What must happen before the "New Cluster Formation and Commitment" activity of Step 3b, and what follows immediately once formal commitment is obtained?

**Expected source:** SOP-0722 (p.1)

**Expected answer:** Before cluster formation can begin, the supplier must have passed the "3G Suppliers?" decision gate in Step 3a with a "Yes" (meaning the supplier can participate in the Excellence Program); a "No" instead routes the supplier to "Further Up gradate or rationalize as per Business Need" rather than into cluster formation. Once the Yes path is taken, Step 3b's Formation stage proceeds under the Category Head: designing the New Cluster Program with MACE, CII, ACMA etc. with an activity sheet and detailed program, selecting suppliers based on performance and business requirement, and securing formal commitment from the supplier to join the Excellence Program (minimum 8 suppliers must participate per cluster), producing the "List of Selected Potential Supplier". Immediately once that formal commitment is secured, the process moves to "New Cluster Kick off with Suppliers" — a formal kick-off meeting with the cluster partner, Uno Minda, and the Knowledge partner, along with milestone and target setting for each individual supplier based on the Pre-Assessment report.

**Generated answer:** Before the cluster-formation step, the SOP says to hold a formal kick-off meeting with the cluster partner, Uno Minda, and Knowledge, and to set milestones and targets for each supplier based on the pre-assessment report; this produces a Supplier Commitment Program (SOP-0722 rev08, p.1).  

Once formal commitment is in place, the process moves into the scheduled Cluster Progress Review Meeting, where QRM/MRM reviews, plan and action-status updates, and GEMBA visits are used to monitor the cluster program and produce a dashboard (SOP-0722 rev08, p.1).

**Retrieved context:** SOP-0722 rev08, p.1, SOP-0722 rev08, p.1, SOP-0705 rev09, step 3, p.1, SOP-702R rev03, step 19, p.2, SOP-0705 rev09, step 15, p.1, SOP-0711 rev05, step 7, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer gets the post-commitment activity wrong: it says the next step is Cluster Progress Review Meeting, but the ground truth says it is New Cluster Kick off with Suppliers. It also omits the required prerequisite of passing the '3G Suppliers?' decision gate with 'Yes' and the detailed formation-stage requirements. | 3 unsupported claim(s) flagged by the judge: states that after formal commitment the process moves to Cluster Progress Review Meeting; states that QRM/MRM reviews, plan and action-status updates, and GEMBA visits immediately follow formal commitment; states that the immediate output is a dashboard | Workflow step sequence check failed: The sequence is incorrect because it skips the prerequisite decision gate and places Cluster Progress Review Meeting immediately after commitment instead of New Cluster Kick off with Suppliers.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q484 — llm_generation

**Question:** What activity precedes the Cluster Progress Review Meeting in Step 3b, and what outputs does that review meeting generate?

**Expected source:** SOP-0722 (p.1)

**Expected answer:** Before the Cluster Progress Review Meeting, the "New Cluster Kick off with Suppliers" activity must occur — a formal kick-off meeting with the cluster partner, Uno Minda and Knowledge partner, with milestone and target setting per supplier based on the Pre-Assessment report — which produces "Supplier Commitment towards Excellence Program" and the "Clusters Module & Timing Chart" (Plan vs Actual readiness), documented via MOM - Module Completion Status and a Customer Satisfaction Report. The subsequent "Cluster Progress Review Meeting as per schedule" is run by the Category Head, who monitors and reviews cluster program status through QRM/MRM meetings (Plan vs actual status) and conducts a GEMBA visit together with the Cluster Program Counsellors; it generates the Safety Audit Report, System Audit Report, a Quality Rating > 90%, and the Cluster Designed Plan, tracked on a Dashboard.

**Generated answer:** The nearby cluster-flow activity before the Cluster Progress Review Meeting is **New Cluster Kick off with Suppliers**, a formal kick-off meeting with the cluster partner, Uno Minda, and Knowledge to set milestones and targets for each supplier. (SOP-0722 rev08, p.1)

That review meeting **monitors and reviews cluster-program status through QRM/MRM meetings, updates plans and action status, includes Gemba visits, and outputs a Dashboard**. (SOP-0722 rev08, p.1)

**Retrieved context:** SOP-0722 rev08, p.1, SOP-702R rev03, step 8, p.1, SOP-702R rev03, step 9, p.1, SOP-0705 rev09, step 38, p.3, SOP-0722 rev08, p.1, SOP-0722 rev08, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It covers the main preceding step and the dashboard output, but it does not include the supplier commitment output, clusters module & timing chart, MOM - Module Completion Status, Customer Satisfaction Report, Safety Audit Report, System Audit Report, quality rating > 90%, or Cluster Designed Plan. So it only covers some of the facts in the ground truth.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q485 — llm_generation

**Question:** What must be achieved in Step 3b before Step 4 (Sustainability / Business Growth) can begin, and what is the final output of the overall process?

**Expected source:** SOP-0722 (p.1)

**Expected answer:** Step 4 only follows once Step 3b's Cluster Progress Review Meetings have been conducted as per schedule, with the Category Head having monitored and reviewed cluster status via QRM/MRM meetings and GEMBA visits, producing the Safety Audit Report, System Audit Report, Quality Rating > 90%, and the Cluster Designed Plan dashboard. Step 4 ("Sustainability"), owned by the Business Materials Head / CPT, then delivers "Business Growth to Supplier as per GNET Strategy", with the final output being "YOY Growth" (Year-on-Year Growth), after which the process reaches "Finish".

**Generated answer:** Before Step 4 can begin, the process must upgrade the potential suppliers to 3G status, resulting in a 3G Supplier Base / 3G Suppliers. (SOP-0722 rev08, step 3, p.1) Step 4 then drives business growth to the supplier as per GNET Strategy, and its expected output is YOY Growth. (SOP-0722 rev08, step 4, p.1)

**Retrieved context:** SOP-0722 rev08, step 4, p.1, SOP-0711 rev05, step 7, p.1, SOP-0711 rev05, step 12, p.1, SOP-0711 rev05, step 5, p.1, SOP-703 R rev02, step 9, p.1, SOP-702R rev03, step 19, p.2

**Possible reason:** LLM-judged answer correctness was low (0.55): The generated answer correctly identifies Step 4's purpose and the final output as YOY Growth. However, it misses the specific Step 3b requirement from the ground truth: Cluster Progress Review Meetings conducted as per schedule, with monitoring/review via QRM/MRM meetings and GEMBA visits producing the listed reports and dashboard. | 2 unsupported claim(s) flagged by the judge: states that the process must upgrade potential suppliers to 3G status before Step 4 can begin; states that Step 3 results in a 3G Supplier Base / 3G Suppliers as the prerequisite for Step 4

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q517 — llm_generation

**Question:** What does revision 00 of SOP-702R (dated 01.04.2021) record in the Revision History table?

**Expected source:** SOP-702R (p.6)

**Expected answer:** Revision History row 1: Date 01.04.2021, Revision No. 00, Doc. No. SOP-702R, Doc. Title 'New Production Control Process', with the amendment detail 'Released as final draft.'

**Generated answer:** Revision 00 of SOP-702R, dated 01.04.2021, is recorded as: “New Product Control Process: Released as final draft.” (SOP-702R rev03, p.6)

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged answer correctness was low (0.40): The generated answer gets the revision date and the release note right, but it misses the exact document title from the ground truth. The ground truth specifies "New Production Control Process," while the answer says "New Product Control Process." | 1 unsupported claim(s) flagged by the judge: states the doc title is 'New Product Control Process' rather than 'New Production Control Process'

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q520 — llm_generation

**Question:** In the 'Methods/Criteria' column for the Pre-Handover & Handover step (step 14) of SOP-702R, what two notes appear regarding the Gate Review Checklist?

**Expected source:** SOP-702R (p.2)

**Expected answer:** The Methods/Criteria column notes: 'Gate Review Checklist to be used (Checklist to be developed)' and 'Committee Decision Pending' — indicating that, as of this revision, the gate review checklist for the handover step had not yet been finalized and a committee decision on it was still outstanding.

**Generated answer:** I could not find the two notes about the Gate Review Checklist in the provided SOP passages. The step 14 entry only shows the Methods/Criteria as “Gate Review” and references the APQP Tracking Check Sheet, Pre Handover Check Sheet, and Handover Sheet (SOP-702R rev03, step 14, p.2).

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer correctly identifies that step 14's Methods/Criteria section contains only a generic 'Gate Review' in the provided passage, but it fails to answer the actual question about the two notes regarding the Gate Review Checklist. It also incorrectly says the notes could not be found, despite the ground truth specifying them. | 1 unsupported claim(s) flagged by the judge: states it could not find the two notes about the Gate Review Checklist in the provided SOP passages

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q523 — llm_generation

**Question:** In the step of SOP-702R where the R&D Vertical & Horizontal Team is assigned resources and deliverables against the MDS (the process box feeding the tracking tool), what complete set of design and engineering deliverables is described, and what is the resulting output and documented information?

**Expected source:** SOP-702R (p.1)

**Expected answer:** The description of activity lists: Mechanical Design & Engineering; Materials Review and selection; Hardware Architecture and Schematic (as per project requirement); ECAD Layout (as per project requirement); CAE Analysis — Thermal, Vibration, Optics, Moldflow, Circuit, CFD (as per project requirement); Software Architecture, Module Design & Software Codes development (as per project requirement); Software Validation Plan and testing (as per project requirement); Design Validation Plan; and Electronics and Mechanical Testing as per the requirement. The output expected is 'As per the individual Horizontal and Vertical deliverables', and the documented information produced includes DFMEA, Architecture Documents, CAE Reports, EBOM, MBOM, Software Codes, and Test results. This step is carried out by the R&D Vertical & Horizontal Team, using inputs of the Updated APQP Tracking sheet, Department Micro Schedules, and the System Requirement Document.

**Generated answer:** That is Step 4, “Preparation of R&D Master Development Schedule (MDS) & APQP Tracking Sheet” (SOP-702R rev03, step 4, p.1). It uses capacity/resources and a consolidated project schedule from the EMD vertical team, plus PMT inputs, and it takes into account product feasibility studies, product feasibility and APQP master-level activities, and customer-specific deliverables to prepare the customer-specific development schedule for project completion (SOP-702R rev03, step 4, p.1). The output is the MDS and APQP tracking sheet, and the documented information referenced is the Master Development Schedule and the APQP Tracking Check Sheet (SOP-702R rev03, step 4, p.1).

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged answer correctness was low (0.22): The generated answer identifies the wrong step and only describes the MDS preparation activity, not the R&D Vertical & Horizontal Team deliverables listed in the ground truth. It also misses the detailed set of design/engineering deliverables and the documented information produced by that specific step. | 4 unsupported claim(s) flagged by the judge: identifies this as Step 4 rather than the R&D Vertical & Horizontal Team assignment step; states the step uses capacity/resources and a consolidated project schedule from the EMD vertical team; states the output is the MDS and APQP tracking sheet

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q524 — llm_generation

**Question:** Describe in full what the 'Updation of C & B item list (Start of SOP)' step of SOP-702R requires, including the item-list process and the visual line identification requirement.

**Expected source:** SOP-702R (p.2)

**Expected answer:** This step (responsibility: PMT NPC head) covers two activities: a) the 'A' & 'B' items list is updated by NPC and released every month; for commercial monitoring, the B item list is forwarded to the SAP Centre to convert it into an A product, effective from 1st April onward; b) visual identification of the assembly line after handover must be updated — e.g., in MCM, the line quality station boards must be changed from Yellow to Blue after 1 year from the date of SOP. The output includes the updated A and B item list (B to A item) and the Product Feasibility Sheet, documented via the 'A and B item list' reference (SOP0702_F14A & B).

**Generated answer:** The SOP’s start-of-SOP item-list step is step 18, titled “Update of C & A item list (Start of SOP),” and it is handled by the PMT NPD head. It requires updating the item list as part of SOP start / commercial release control and keeping the A and B item list aligned with product feasibility information. The step takes “initial supply control and product/process termination conditions” as input, and its outputs are the “A and B item list” and the “Product Feasibility Sheet.” It then leads to step 19. (SOP-702R rev03, step 18, p.2)

For the related stage terminology, the glossary says C product means RFQ received but LOI not received and PFS not signed; B product means LOI received and PFS signed; and A product means regular production started. (SOP-702R rev03, p.5)

I could not find any explicit visual line identification requirement in the passages provided.

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged answer correctness was low (0.56): The generated answer correctly identifies the step, responsibility, inputs, outputs, and general purpose from the retrieved context. However, it misses the detailed item-list process from the ground truth and explicitly says it could not find the visual line identification requirement, which is actually present in the verified answer. | 1 unsupported claim(s) flagged by the judge: states there is no explicit visual line identification requirement in the provided passages

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q527 — llm_generation

**Question:** Explain in full the 'Co-Ordinate Sample generation & Submission to customer' step (step 13) of SOP-702R — including its gate requirement, its policy on prototype sourcing, and its outputs.

**Expected source:** SOP-702R (p.2)

**Expected answer:** Responsibility: PMT PM. Before starting this activity, Gate 3 Sign-off Approval by the Business Head (BH) must be ensured. The step covers coordination and planning for sample generation; in the event of a prototype requirement by the customer, the same supplier, tooling, and manufacturing process planned for regular production should be used whenever possible. Corrective actions are ensured based on feedback, with revalidation if any actions are taken. Required inputs for sample submission come from six functions: a) ME — Inhouse Parts arrangement & assembly; b) NPQE — Confirmation of Quality on component & Assembly; c) PPC — Schedule Arrangement, Inventory management, Job Card Opening for assembly, common child parts and consumables arrangements; d) Component Development — Y, Z Parts & consumables arrangements; e) Production — Child part production and assembly; f) Design — First assembled sample sign-off. Outputs are the Part Shortage Report (Event) and the New Product Production Planning (Monthly).

**Generated answer:** Step 13 is the PMT–PM activity to coordinate and plan the customer activity, and to coordinate supplies to the customer according to the customer-specified date in the MDS. Its inputs are the APQP tracker, the MDS, and the customer requirement, and its outputs are a Part Shortage Report (Event) and New Product Production Planning. It then leads to step 14. (SOP-702R rev03, step 13, p.2)

The related gate requirement is that Gate 3 sign-off approval by BH must be obtained before starting sample generation. (SOP-702R rev03, step 14, p.2)

On prototype sourcing/support, the SOP says that if prototype support is required by the customer, production tooling and the manufacturing process should be used wherever possible. (SOP-702R rev03, step 14, p.2)

If you want, I can also lay out step 13 together with step 14 as one short flow.

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It covers the headline step purpose, gate requirement, prototype policy, and outputs, but not every fact in the ground truth. Missing are the responsibility phrasing, the corrective-action/revalidation clause, and the detailed input breakdown from ME, NPQE, PPC, Component Development, Production, and Design.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q529 — llm_generation

**Question:** In SOP 702, which reference documents/records are the exceptions to the standard '1 Year after Product's life' retention period, and what retention periods do they carry instead?

**Expected source:** SOP-702R (p.3)

**Expected answer:** Two records are exceptions: SOP0702R/F01a 'Gate Inputs & Outputs' has no retention period specified (shown as a dash '-' in the table), and SOP0702/F07 'Initial Part Identification Tag' has a retention period of 'Unit Specific'. All other listed records — SOP0702R/F01, F02, F02a, F03, F04, F05, and F06 — carry a retention period of '1 Year after Product's life'.

**Generated answer:** I could not find any exceptions in SOP-702R rev03. The listed reference documents/records all carry the same retention period of 1 Year after Product’s life: Master Development Schedule (SOP0702R/F01), APQP & SAP Integration (SOP0702R/F02a), Handover Sheet (SOP0702R/F04), Pending Point Matrix (SOP0702R/F05), and Development Open/Pending Issues (SOP0702R/F06). (SOP-702R rev03, p.3; SOP-702R rev03, p.3; SOP-702R rev03, p.3; SOP-702R rev03, p.3; SOP-702R rev03, p.3)

**Retrieved context:** SOP-0705 rev09, p.6, SOP-0705 rev09, p.6, SOP-702R rev03, p.3, SOP-0504 rev03, p.3, SOP-0711 rev05, p.2, SOP-0504 rev03, p.3

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer correctly identifies several SOP0702R records and their common retention period, but it directly contradicts the ground truth by claiming there are no exceptions. The ground truth states that SOP0702R/F01a and SOP0702/F07 are exceptions with different retention periods. | 3 unsupported claim(s) flagged by the judge: states there are no exceptions in SOP-702R rev03; implies all listed reference documents/records carry the same retention period of 1 Year after Product’s life; includes Development Open/Pending Issues (SOP0702R/F06) as part of the non-exception list, which is not the full set of records asked about

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q534 — llm_generation

**Question:** Counting every row in SOP0702R-'s Revision History table (covering the parent SOP and its associated forms), how many revision entries are logged in total, and which single document/form reaches the highest individual revision number?

**Expected source:** SOP-702R (p.6)

**Expected answer:** There are 9 rows logged in total in the Revision History table. Among them, SOP0702R/F03 'Pre Handover Check Sheet' reaches the highest individual revision number, Revision No. 05 (dated 01.08.2022) — notably higher than the parent document SOP-702R itself, which is only at Revision No. 03 (01.07.2024).

**Generated answer:** There are 6 revision entries logged in SOP-702R’s revision history entries shown here: Revision 01 for SOP-702R documents, Revision 02 for SOP0702R/F06, Revision 02 for SOP-702R, Revision 01 for SOP0702R/F02, Revision 02 for SOP0702R/F05, and Revision 03 for SOP-702R. (SOP-702R rev03, p.6; SOP-702R rev03, p.6; SOP-702R rev03, p.6; SOP-702R rev03, p.6; SOP-702R rev03, p.6; SOP-702R rev03, p.6)

The single document/form with the highest individual revision number is the parent SOP-702R itself, which reaches Revision 03. (SOP-702R rev03, p.6)

**Retrieved context:** SOP-702R rev03, p.6, SOP-0710 rev18, p.7, SOP-703 R rev02, p.7, SOP-0711 rev05, p.5, SOP-0711 rev05, p.5, SOP-702R rev03, p.6

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer correctly identifies SOP-702R as reaching Revision 03, but it gets the total count wrong and incorrectly names the highest-revision document. The ground truth says there are 9 total revision rows and SOP0702R/F03 reaches Revision 05. | 2 unsupported claim(s) flagged by the judge: states there are 6 revision entries logged in total; states the highest individual revision number belongs to the parent SOP-702R at Revision 03

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q535 — llm_generation

**Question:** What must be completed before PMT-NPC can prepare the R&D Master Development Schedule (MDS) and APQP Tracking Sheet in SOP-702R, and what happens immediately once that MDS is released?

**Expected source:** SOP-702R (p.1)

**Expected answer:** Before MDS preparation (the step whose inputs come 'From R&D Vertical Team' and 'From PMT'): the R&D Vertical Team must confirm there are no pending issues in terms of capacity/resource constraints and that the project schedule is finalized, and PMT must provide its inputs — this follows PFS stage-1 approval, Gate-1 approval by CTO & CMO, and receipt of the Approved PFS Document and D-C List from the prior step. The MDS is then prepared taking into account at least: a) Pre-product Feasibility dates, b) Product Feasibility date, and d) APQP Macro level activities (the document's own lettering skips 'c'), while also checking the customer's own product development system for project-completion timing. Immediately after, in the 'Releasing of R&D Master Development schedule and RASI' step, the MDS is released to the CFT (R&D Vertical, R&D Horizontal, INITIA where applicable, PMT, Lab, etc.) and the master and detailed schedule is prepared and shared with the customer if required.

**Generated answer:** Before PMT-NPC prepares the R&D Master Development Schedule and APQP Tracking Sheet, the PFS approval stages must be completed: Step 1 obtains R&D Center Head approval for the PFS, and Step 2 gets Gate 1 approval by the CTO and CMO, resulting in the approved PFS document. (SOP-702R rev03, step 1, p.1; SOP-702R rev03, step 2, p.1)  

Once the MDS is released, PMT-NPC releases it to CFT and the applicable stakeholders and shares the required customer-development schedule and related information. That release then leads to receiving micro planning from stakeholders in the next step. (SOP-702R rev03, step 5, p.1; SOP-702R rev03, step 6, p.1)

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.50): It covers the headline approval steps and the release outcome, but not the full set of ground-truth facts: the R&D Vertical Team's no-pending-issues/capacity-resource and finalized schedule confirmation, PMT inputs, the specific timing context from prior steps, the MDS content criteria, or the customer sharing if required. | 2 unsupported claim(s) flagged by the judge: states Step 1 obtains R&D Center Head approval for the PFS as the prerequisite for MDS preparation; states the next step after release is receiving micro planning from stakeholders

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q536 — llm_generation

**Question:** What precedes the 'Receive the micro planning from Stakeholders' step of SOP-702R, and what three things must happen once stakeholder (CFT) sign-off is completed?

**Expected source:** SOP-702R (p.1)

**Expected answer:** This step is preceded by release of the R&D Master Development Schedule and RASI to the CFT. Once sign-off of stakeholders (CFT) is completed, three things must happen: a) the deadlines taken in the Customer Demo or Tech Show schedule must not exceed the Master Development Schedule; b) the APQP Tracking sheet must be updated; and c) a Project Kick-off meeting must be held with the CFT (PMT, Materials, Horizontal Team, Domain Project Lead, Tech Sales, R&D NPC Head). The output is the Updated APQP Tracking sheet and Department Micro Schedules.

**Generated answer:** It is preceded by step 5, “Releasing of R&D Master Development Schedule and RASI,” where PMT-NPC releases the MDS to CFT and applicable stakeholders and shares the required customer-development schedule and related information; the output is the MDS and APQP tracking sheet (SOP-702R rev03, step 5, p.1).  

Once stakeholder (CFT) sign-off is completed, PMT-NPC must update the APQP tracker, review it as per the MDS, and update the APQP tracking sheet and the department micro schedule (SOP-702R rev03, step 6, p.1).

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.50): It covers the precursor step and one of the post-sign-off actions, but it leaves out two of the three required things and the full output description from the ground truth. So it is only partially complete.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q537 — llm_generation

**Question:** In SOP-702R, what inputs must be in place before the R&D Vertical & Horizontal Team can be assigned resources and deliverables against the MDS, and what review activities follow once resources are assigned?

**Expected source:** SOP-702R (p.1)

**Expected answer:** Before resource assignment, the inputs required are the Updated APQP Tracking sheet, Department Micro Schedules, and the System Requirement Document (products of the prior micro-planning step). Once the R&D Vertical & Horizontal Team is assigned its deliverables (mechanical design, materials, hardware/ECAD, CAE analysis, software, validation, testing, etc.), the following step requires PMT-NPC to update the APQP tracker and review it against the MDS via 'Obeya Management' and update the EVM for the project: this involves updating status in the APQP tracking sheet, requires CFT plus R&D Head presence in review meetings (Weekly Review with R&D Head; Monthly Review with CTO, CMO, MD), and management approval must be taken at each Gate with a hard copy displayed in the Obeya Room.

**Generated answer:** Before the MDS-based planning can be done, the process requires strategic planning inputs such as MRBP, annual budget, and MPP deployment, along with TRM and technology inputs, project details from the R&D team, and a review of resources, prototypes, benchmarking, testing, travel, and training needs; the R&D Center Head must also approve this resource planning. (SOP-702R rev03, step 1, p.1)

For the MDS itself, PMT/NPC prepares it by taking product feasibility studies into account, including product feasibility and APQP master-level activities and customer-specific deliverables, and by using capacity/resources and the consolidated project schedule from the EMD vertical team plus PMT inputs. (SOP-702R rev03, step 4, p.1)

Once the resources and MDS are in place, the schedule is released to CFT and stakeholders, the APQP tracker and department micro schedule are updated, and review meetings are used to check for delays caused by abnormalities or customer-requirement changes. If delays are identified, the customer schedule is revised, related activities are rescheduled, the delay is escalated per escalation rules, and a catch-up plan is released to all stakeholders. (SOP-702R rev03, step 5, p.1; SOP-702R rev03, step 6, p.1; SOP-702R rev03, step 7, p.1)

After that, the process records review minutes for constraints affecting MDS and micro-plan dates, follows up the APQP review outputs by updating the APQP tracking sheet, and escalates chronic APQP, cost-change, and EVM gaps to top management with commitment ratings and action plans. (SOP-702R rev03, step 8, p.1; SOP-702R rev03, step 9, p.1; SOP-702R rev03, step 10, p.1)

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged answer correctness was low (0.18): The answer includes several relevant post-assignment review activities, but it does not answer the specific prerequisite inputs correctly and instead substitutes unrelated upstream planning inputs. It also misses key ground-truth details about the assigned deliverables, review cadence, required attendees, EVM update, and gate approval/display requirements. | 5 unsupported claim(s) flagged by the judge: states the prerequisite inputs are strategic planning/MRBP/annual budget/MPP deployment and TRM/technology inputs, with R&D Center Head approval; the ground truth asks for Updated APQP Tracking sheet, Department Micro Schedules, and System Requirement Document; states that once resources and MDS are in place the schedule is released to CFT and stakeholders; ground truth instead says PMT-NPC updates the APQP tracker and reviews it against the MDS via Obeya Management; states that delays are checked through review meetings after release; the ground truth specifically requires CFT plus R&D Head presence in Weekly Review and Monthly Review with CTO, CMO, and MD

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q539 — llm_generation

**Question:** What must be released before PMT-NPC can begin LVPT & HVPT trials participation and QAV audit coordination in SOP-702R, and what does that trials/audit-coordination step itself cover?

**Expected source:** SOP-702R (p.[1, 2])

**Expected answer:** Before this step, PMT-NPC must release the BOM and CAD deliverables for tool development (SAP-TTM001 - New product development), producing 'APQP integration' as output; this relies on inputs confirming no delays in Product Realization-Design & Development (SOP-0703R), Design Finalization for Tool Go, Design Release (BOM/3D/2D for child parts, PCB & STD parts), and Long Lead Item ordering for Z parts/SPM and RM & B.O.P. The following step, 'Line trials and Customer audit co-ordination with Business ME team,' then covers: LVPT & HVPT Trials Participation; co-ordination and planning for the QAV audit; and co-ordination for supplies to the customer per the date specified in the MDS. Its output is the Schedules for Audit, documented via the APQP Tracking Check Sheet (SOP0702R_F02) and the Master Development Schedule Sheet (SOP702R_F01).

**Generated answer:** Before that step, PMT releases the BOM and CAD deliverables for tool development. (SOP-702R rev03, step 11, p.1) The trials/audit-coordination step is “Line trials and Customer audit co-ordination with Business ME team,” and it covers supporting LVPT and HVPT trials participation, using inputs from R&D and line-trial/customer-audit requirements, and producing an APQP Tracking Check. (SOP-702R rev03, step 12, p.1)

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It covers the main prerequisite and one major function of the step, but it leaves out the APQP integration output, the coordination/planning for the QAV audit, and the coordination for customer supplies per the MDS date. It also does not mention the listed supporting inputs that the ground truth includes. | 2 unsupported claim(s) flagged by the judge: says the step produces an APQP Tracking Check rather than schedules for audit; implies the step only uses inputs from R&D and line-trial/customer-audit requirements

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q540 — llm_generation

**Question:** What must PMT-NPC head complete in updating the 'C' and 'B' item list before SOP-702R's final process step, and what two approvals/conditions does that final step require before the next process can begin?

**Expected source:** SOP-702R (p.2)

**Expected answer:** Before the final step, PMT-NPC head must update the 'A' & 'B' items list (released by NPC every month), forwarding the B item list to the SAP Centre for commercial monitoring and conversion into an A product from 1st April onward, and update the visual identification of the assembly line (e.g., in MCM, changing line quality station boards from Yellow to Blue one year after the SOP date). The final step then requires: ensuring PFS Stage 3 Approval after the Start of SOP (Mass Production), and ensuring Gate 5 Sign-off Approval by the Business Head (BH), both before starting the next process (Sales Planning, Manufacturing & Logistics).

**Generated answer:** Before the final process step, the PMT NPD head must update the item list as part of SOP start/commercial release control and keep the A and B item list aligned with the product feasibility information (SOP-702R rev03, step 18, p.2).

That final step requires two things before the next process can begin: PFS Stage 3 approval after SOP/mass production, and Gate 5 sign-off approval by BH before Sales Planning, Manufacturing & Logistics start (SOP-702R rev03, step 19, p.2).

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.42): It includes both final-step approvals and a partial description of the pre-step update, but omits several distinct facts in the ground truth: the monthly release of the list, forwarding B items to SAP Centre for commercial monitoring and conversion into A product from 1st April onward, and the visual identification change on the assembly line. It therefore covers only some of the required details. | 2 unsupported claim(s) flagged by the judge: states the item list is kept aligned with product feasibility information; ground truth instead says to update the 'C' and 'B' item list and other specified actions; uses 'PMT NPD head' instead of the ground truth's PMT-NPC head

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q542 — llm_generation

**Question:** Summarize SOP-702R's sub-sequence from line trials/customer audit coordination through to the pre-handover and handover of the new product to regular production — what is done at each stage?

**Expected source:** SOP-702R (p.2)

**Expected answer:** 12) 'Line trials and Customer audit co-ordination with Business ME team' (PMT-NPC) — LVPT & HVPT Trials Participation, co-ordination and planning for the QAV audit, and co-ordination of supplies to the customer per the MDS date, producing the Schedules for Audit. 13) 'Co-Ordinate Sample generation & Submission to customer' (PMT PM) — after ensuring Gate 3 Sign-off Approval by the Business Head, sample generation is coordinated and planned (using the same supplier/tooling/process as regular production for prototypes where possible), with corrective actions taken and revalidated based on feedback; outputs are the Part Shortage Report (Event) and New Product Production Planning (Monthly). 14) 'Pre Handover & Handover of New Product to Regular Production' (PMT PM) — the Pre-Handover meeting and then the Handover meeting are planned based on completion of APQP Tracker activities; open issues get target dates and handover proceeds with the project remaining under NPC review until resolved; statutory/regulatory compliance is ensured; actualised cost versus PFS is handed to Costing (Finance); and Gate 4 Sign-off Approval by the Business Head is ensured. Outputs include the Customer docket, Costing Variance, APQP Tracking sheet, and MIS metrics (PPM at handover, number of B-to-A product conversions, and number of projects delayed against the unit's schedule).

**Generated answer:** The sequence takes the project from trial support, to customer sample submission, and then into pre-handover/handover controls before regular production.

- **Step 12: Line trials and customer audit coordination** — PMT/NPD head supports **LVPT and HVPT trial participation** as part of line-trial and customer-audit coordination, using inputs from R&D and the line-trial/customer-audit requirements. The output is the **APQP Tracking Check**. (SOP-702R rev03, step 12, p.1)

- **Step 13: Sample generation and submission to the customer** — PMT/PM coordinates the customer activity and plans supply so that samples are sent **as per the customer-specified date in the MDS**. This step uses the **APQP tracker, MDS, and customer requirement** as inputs and produces a **Part shortage Report (Event)** and **New Product Production Planning**. (SOP-702R rev03, step 13, p.2)

- **Step 14: Pre-handover and handover of the new product to regular production** — PMT/PM ensures **Gate 3 sign-off by BH before starting sample generation**. If the customer needs prototype support, the process should use **production tooling and the manufacturing process wherever possible**. Feedback-driven corrective actions must be **validated and revalidated if actions are taken**, and **Gate 4 sign-off by BH** is required before moving to the next process, namely **Sales Planning, Manufacturing, and Logistics**. The outputs are the **Customer docket** and **APQP Tracking Sheet**. (SOP-702R rev03, step 14, p.2)

- **Step 15: Complete APQP tracker activities** — After handover, PMT/PM completes the activities listed in the **APQP tracker**, using micro-schedule data from CFT, and the output is the updated **APQP Tracking sheet**. (SOP-702R rev03, step 15, p.2)

If you want, I can also turn this into a simple step-by-step flow diagram.

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It covers the main actions in steps 12-14, but it does not include several ground-truth facts: the explicit QAV audit planning/co-ordination and customer supply co-ordination for step 12, the corrective-actions/revalidation and the outputs of step 13 in full, and the detailed pre-handover/handover outputs including Costing Variance, APQP Tracking sheet, and MIS metrics. It also includes an extra step 15 that was not asked for. | 4 unsupported claim(s) flagged by the judge: includes step 15 as part of the requested sequence from line trials through handover; states step 14 requires Gate 3 sign-off before starting sample generation; says the step 14 outputs are the Customer docket and APQP Tracking Sheet only

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q543 — llm_generation

**Question:** Describe the sub-sequence of SOP-702R running from ensuring the APQP tracker activities are completed, through Learning & Sharing, to the SAP activity-complete verification step.

**Expected source:** SOP-702R (p.2)

**Expected answer:** 15) 'Ensure the APQP tracker activities are completed' (PMT PM) — using Micro Schedules data from the CFT, the APQP Tracking sheet is finalized/confirmed complete, documented via the APQP Tracking Check Sheet (SOP0702R_F02). 16) 'Learning & Sharing' (PMT PM) — using the APQP Tracking Check Sheet and Customer Feedback (plus costing-team learnings on regular products and Marketing's NFR & TFC outputs), the team creates and reports TGR (Things Gone Right) & TGW (Things Gone Wrong), sharing learnings/knowledge as TGR/TGW/TKH (Technical Know-How), recorded in the TGR, TGW & TKH Record Sheet. 17) 'SAP Activity complete verification - New product development' (PMT PM) — triggered by inputs from Engineering/Costing confirming SAP activity is complete (SAP Code/BOM/Routing/Sales view updation/HSN Code/special process addition/BOM extension), this step performs SAP Master data verification and runs costing in SAP (releasing the Costing BOM with exploded view); NPC is responsible for controlling the overall cost of the New Products and ensuring no slippage against the Budgeted Project cost, documented via the APQP and SAP Integration sheet (SOP0702R_F02a).

**Generated answer:** The sequence is:

- **Step 15**: PMT completes the activities listed in the APQP tracker, using micro schedules data from CFT, and outputs an **APQP Tracking sheet**; this step then leads to step 16. (SOP-702R rev03, step 15, p.2)
- **Step 16 – Learning & Sharing**: PMT creates and reports **TGR** and **TGW**, and shares learning/knowledge in the form of **TGR, TGW and TKH**; the input is the **APQP Tracking Check Sheet** and customer feedback, and the output is the **TGR, TGW & TKH Record Sheet**. (SOP-702R rev03, step 16, p.2)
- **Step 17 – SAP Activity complete verification - New product development**: the PMT NPD head verifies **SAP master data** and updates costing in SAP as part of the release; the input is **SAP activity complete / new product development release data**, and the output is **Data and Costing update in SAP**. (SOP-702R rev03, step 17, p.2)

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It covers the three steps in order and includes the main inputs/outputs for steps 15 and 16, but it does not include all distinct facts from the ground truth for step 17. In particular, it leaves out the detailed SAP activity completion criteria and NPC’s responsibility for controlling overall cost and avoiding slippage against budget.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q565 — retrieval

**Question:** What does 'FTA' stand for according to the glossary in this SOP?

**Expected source:** SOP-703 R (p.6)

**Expected answer:** FTA stands for 'Failure Tree Analysis' (item 6 in the Abbreviations and Terminologies table).

**Generated answer:** I could not find a glossary definition for **FTA** in the documents provided. If you tell me which SOP code you mean, I can check that document specifically.

**Retrieved context:** SOP-0711 rev05, p.5, SOP-0603 rev14, p.10, SOP-0501b rev04, p.5, SOP-0504 rev03, p.6, SOP-0603 rev14, p.10, SOP-0603 rev14, p.10

**Possible reason:** A corpus-wide semantic search never surfaced the expected document in the retrieved set, even though it's presumably indexed — a ranking/embedding issue (the query embedding didn't score the right chunks highly enough) rather than a missing-content issue. | 1 unsupported claim(s) flagged by the judge: states that no glossary definition for FTA could be found in the provided documents

**Suggested improvement:** Try a higher CORPUS_SEARCH_TOP_K / overfetch multiplier, or check whether this chunk's embedding is an outlier (e.g. a heading-like chunk crowding it out, as app.chat already guards against for pure heading chunks).

---

### Q567 — llm_generation

**Question:** Which IATF 16949 clauses are mapped to the Research and Development process in this SOP?

**Expected source:** SOP-703 R (p.1)

**Expected answer:** The CLAUSE NO field at the top of the process flow diagram lists: IATF 16949 - 4.1, 4.2, 4.3, 4.4, 5.2, 5.3, 7.1, 7.5, 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 9.2, 9.3, 10.1, 10.2, 10.3.

**Generated answer:** I could not find any IATF 16949 clause mapping for the Research and Development process in SOP-703 R. The passages available here show R&D steps such as the technology road map and provisional DR/patent filing, but they do not list any clause numbers. (SOP-703 R rev02, step 1, p.1; SOP-703 R rev02, step 7, p.1)

If you want, I can also summarize the R&D steps that are visible in this SOP.

**Retrieved context:** SOP-703 R rev02, p.7, SOP-0705 rev09, p.9, SOP-703 R rev02, p.7, SOP-0710 rev18, p.7, SOP-0705 rev09, p.9, SOP-0719 rev04, p.6

**Possible reason:** LLM-judged answer correctness was low (0.10): The generated answer is incorrect because it denies the presence of clause mappings, while the ground truth explicitly lists a full set of IATF 16949 clauses. It does correctly mention that the visible passages show R&D steps, but misses the actual clause list. | 1 unsupported claim(s) flagged by the judge: states that no IATF 16949 clause mapping could be found for SOP-703 R

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q571 — llm_generation

**Question:** Explain the full 'Idea Bank Manual Process' row in the Risk and Opportunity Assessment, including the issue, the associated risks, and the control reference.

**Expected source:** SOP-703 R (p.5)

**Expected answer:** In the Risk Matrix, the issue 'Idea Bank Manual Process' lists two risks: 'Idea tracking is difficult' and 'Difficult to track future ideas beyond 5 years to review if kept in hold.' The control reference given for this row is 'Existing system in SOP-504.'

**Generated answer:** The “Idea Bank Manual Process” row appears in both SOP-0504 rev03 and SOP-703 R rev02, and it says the issue is **Idea Bank Manual Process**. The associated risk is that **idea tracking is difficult**, including difficulty tracking future ideas beyond 5 years if they are kept on hold. The control reference given is **Existing system in SOP-504**. (SOP-0504 rev03, p.4; SOP-703 R rev02, p.5)

**Retrieved context:** SOP-0504 rev03, p.4, SOP-703 R rev02, p.5, SOP-703 R rev02, p.5, SOP-0504 rev03, step 7, p.1, SOP-0705 rev09, p.7, SOP-0504 rev03, p.4

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states the row appears in both SOP-0504 rev03 and SOP-703 R rev02; includes page/revision citations that are not supported by the ground truth for this question

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q574 — llm_generation

**Question:** What does the Information Collection step (SL.No. 3) of the R&D process require, in full?

**Expected source:** SOP-703 R (p.1)

**Expected answer:** Step 3, Information Collection (Responsibility: R&D/Marketing), requires: Customer Input & Specifications (only applied for Customer Driven project), Internal Input (through CFT Approach), Product Technology Study, Infringement Analysis (if required), Standards & Regulations (if any), Marketing Brief/Market Research, End User Input (if any), and Service provider/Consultant (if required). The outputs/documented information include the IPR SOP Infringement analysis report, NDA with Service provider/Consultant (if applicable), Minute of Meeting with Marketing/Market research report, and SOP0703_F31_Technology Evaluation sheet.

**Generated answer:** The Information Collection step is handled by R&D / Marketing and is driven project work through the CFT approach. It covers product technology study, information analysis if required, standards and regulations if required, market search / market research, and internal inputs, service provider, or consultant input if required. It requires the Project Micro Plan as input and is expected to produce Minutes of Meeting and a market research report. It follows step 2 and leads to step 4. (SOP-703 R rev02, step 3, p.1)

**Retrieved context:** SOP-703 R rev02, step 3, p.1, SOP-703 R rev02, step 7, p.1, SOP-703 R rev02, step 20, p.2, SOP-0504 rev03, p.5, SOP-703 R rev02, p.6, SOP-703 R rev02, step 8, p.1

**Possible reason:** LLM-judged completeness was low (0.58): It covers product technology study, internal input, standards/regulations, market research, service provider/consultant input, and the main outputs, but it leaves out customer input/specifications, infringement analysis, end user input, NDA, and the technology evaluation sheet. So it only includes some of the distinct facts in the ground truth.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q575 — llm_generation

**Question:** Describe the full activity list and output for Step 10, 'Application Engg for Alpha prototypes.'

**Expected source:** SOP-703 R (p.2)

**Expected answer:** Step 10 (Responsibility: R&D) covers: CAD modelling, Material Selection, Virtual simulation (if required), Electronic System/PCB (if required), Initial BOM/Packaging, and Mating part CAD from Customer (if required). The documented information output is the Material Selection Sheet (for electronics development).

**Generated answer:** Step 10, **“Application Engg for Alpha prototypes,”** is handled by **R&D** and includes **CAD modelling**, **material selection**, **virtual simulation if required**, **electronic system / PCB if required**, and **mould / part / development if required**; the expected output is a **Material Selection Sheet** (SOP-703 R rev02, step 10, p.2).

**Retrieved context:** SOP-703 R rev02, step 10, p.2, SOP-703 R rev02, step 12, p.2, SOP-703 R rev02, step 18, p.2, SOP-0705 rev09, step 11, p.1, SOP-703 R rev02, step 16, p.2, SOP-703 R rev02, step 19, p.2

**Possible reason:** LLM-judged completeness was low (0.40): It covers the main step heading, responsibility, several activities, and the output, but it does not include every distinct fact in the ground truth. Specifically, it misses Initial BOM/Packaging and Mating part CAD from Customer (if required), and does not note that the output is for electronics development. | 1 unsupported claim(s) flagged by the judge: includes mould / part / development if required

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q577 — llm_generation

**Question:** What outputs and documented information are produced at Step 23, 'Final Specification of Concept'?

**Expected source:** SOP-703 R (p.3)

**Expected answer:** Step 23 (Responsibility: R&D) produces a Final Assembly Drawing and Technical Specification (Business Specific) as output expected, with 'Drawing and technical specification' recorded as documented information, and 'Final Concept Specification' noted as the overall output of this stage.

**Generated answer:** At Step 23, the expected output is “Drawing and specification,” and the description names the final assembly drawing, technical specification, and business specification as the items produced. (SOP-703 R rev02, step 23, p.3)

**Retrieved context:** SOP-703 R rev02, step 23, p.3, SOP-703 R rev02, step 18, p.2, SOP-0705 rev09, step 23, p.2, SOP-703 R rev02, step 17, p.2, SOP-703 R rev02, step 19, p.2, SOP-703 R rev02, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.50): It covers the expected output and the specific drawing/specification items, but omits that 'Drawing and technical specification' is recorded as documented information and that 'Final Concept Specification' is the overall output of this stage.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q578 — llm_generation

**Question:** In sop703r, who is the process owner and which SOP governs the sign-off of the Technology Road Map in step 1?

**Expected source:** SOP-703 R (p.1)

**Expected answer:** In SOP-703 R (Research and Development), the Process Owner is 'R & D Head'. Step 1, Technology Road Map, must be signed by the CEO/Business head of the respective Domains as per SOP 0504.

**Generated answer:** I couldn’t find a separate line explicitly naming a process owner, but step 1 assigns the Technology Road Map to R&D, and it says the road map must be signed by the system head of the respective divisions as per SOP 504. (SOP-703 R rev02, step 1, p.1)

**Retrieved context:** SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.6, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7, SOP-703 R rev02, p.7

**Possible reason:** LLM-judged answer correctness was low (0.55): The answer correctly identifies the Step 1 sign-off SOP as SOP 504 and matches the retrieved context on the signer being the system head of the respective divisions. However, it fails to identify the process owner from the ground truth as R & D Head and instead states it could not be found.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q579 — llm_generation

**Question:** For document 703R, how frequently is the Customer Specific Requirements (CSR) table reviewed?

**Expected source:** SOP-703 R (p.4)

**Expected answer:** The CSR table in SOP-703 R is reviewed once in 6 months, per the heading 'CUSTOMER SPECIFIC REQUIREMENTS (Reviewed once in 6 months)'. Additional CSR as raised is to be adopted by the process owner at appropriate stages.

**Generated answer:** I could not find the CSR table review frequency for SOP-703 R in the document passages provided, so I can’t confirm it.

**Retrieved context:** SOP-0705 rev09, p.6, SOP-0603 rev14, p.6, SOP-0705 rev09, p.6, SOP-0705 rev09, p.7, SOP-0722 rev08, p.5, SOP-0711 rev05, p.5

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer does not state the verified frequency and therefore fails to answer the question directly. It is not factually contradictory, but it misses the ground-truth answer that the CSR table is reviewed once in 6 months.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q580 — llm_generation

**Question:** For the R&D SOP, how often is the Risk and Opportunity Assessment reviewed?

**Expected source:** SOP-703 R (p.5)

**Expected answer:** The Risk and Opportunity Assessment section of SOP-703 R is reviewed once in 12 months, per the section heading 'RISK AND OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)'.

**Generated answer:** I couldn’t find the review frequency for the Risk and Opportunity Assessment in the document passages I have. If you want, send the specific SOP code and I can check that document again.

**Retrieved context:** SOP-703 R rev02, p.7, SOP-0710 rev18, p.3, SOP-703 R rev02, p.4, SOP-0504 rev03, p.3, SOP-703 R rev02, p.4, SOP-702R rev03, p.4

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer does not provide the correct review frequency, which is explicitly stated in the ground truth as once in 12 months. It instead says it could not find the information, which is incorrect given the source material. | 2 unsupported claim(s) flagged by the judge: couldn’t find the review frequency in the document passages; needs the specific SOP code to check that document again

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q584 — llm_generation

**Question:** What must happen before the Zero Design Review at step 14, and what happens afterward if the project involves co-development with a customer?

**Expected source:** SOP-703 R (p.2)

**Expected answer:** Before step 14 (Zero Design Review - Concept Stage), step 13 'Fitment & Trial' must occur: the product is fitted on the mating part and a fitment check is performed, documented via the F8_Prototyping Fitment Observation Sheet (SOP0703R_F08). Step 14 itself produces the 'MOM of Zero Design Review'. Afterward, if there is co-development with the customer, step 15 'C) Send Parts to Customers (If Required)' (Marketing) occurs, followed by step 16 'Customer Feedback on Alpha Proto Samples for concept verification' (Marketing), which outputs MOM/Email from customer or feedback from customer.

**Generated answer:** Before the Zero Design Review at step 14, step 13 must be completed first; I could not find step 13’s description in the provided pages. (SOP-703 R rev02, step 14, p.2)

If the project involves co-development with a customer, the flow continues with sending parts to customers if required at step 15, then getting customer feedback on alpha prototype samples for concept verification at step 16, and then iterating the design based on customer inputs and the Zero Design Review at step 17. (SOP-703 R rev02, step 15, p.2) (SOP-703 R rev02, step 16, p.2) (SOP-703 R rev02, step 17, p.2)

**Retrieved context:** SOP-703 R rev02, step 14, p.2, SOP-703 R rev02, step 17, p.2, SOP-0705 rev09, step 22, p.2, SOP-703 R rev02, step 9, p.1, SOP-703 R rev02, step 16, p.2, SOP-0719 rev04, step 6, p.1

**Possible reason:** LLM-judged completeness was low (0.50): It covers the main sequencing but misses the specific content of step 13 (product fitted on the mating part, fitment check, and documentation via the F8 sheet) and the exact output of step 14. It also does not stop cleanly at the requested afterward point, instead extending into step 17. | 2 unsupported claim(s) flagged by the judge: says the flow continues to step 17 after customer feedback as part of the asked-afterward sequence; states it could not find step 13’s description in the provided pages | Workflow step sequence check failed: The order is partly correct (13 before 14, then 15 and 16), but it introduces an extra downstream step 17 that was not part of the asked sequence and does not fully capture the requested step details.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q585 — llm_generation

**Question:** What precedes Step 17 ('Iteration based on customer inputs and Zero Design review' / MODIFICATION), and what does it lead to before Step 18?

**Expected source:** SOP-703 R (p.2)

**Expected answer:** Step 17 follows the loopback marker 'B' coming from the Zero Design Review stage (step 14, after any customer feedback loop through steps 15-16). Step 17 (R&D) covers: CAD modelling, Material Selection, Virtual simulation (if required), Electronic System/PCB Design (if required), and considering error-proofing during design review, with documented information in the Material Selection Sheet and SOP0703E (for electronics development). It then leads to Step 18, 'Design preparation for Beta Prototype', where R&D produces the Final Concept with a Re-Look BOM and Re-Look R&D PFS, output as 'Final concept design'.

**Generated answer:** Step 17 is preceded normally by Step 16, “Customer Feedback on Alpha Proto Samples for concept verification,” and it can also be reached from Step 22 or Step 24 if those are “NOT OK.” (SOP-703 R rev02, step 17, p.2; SOP-703 R rev02, step 16, p.2; SOP-703 R rev02, step 22, p.3; SOP-703 R rev02, step 24, p.3)

Step 17 then leads to Step 18, and its expected output is a Material Selection Sheet. (SOP-703 R rev02, step 17, p.2)

**Retrieved context:** SOP-703 R rev02, step 17, p.2, SOP-703 R rev02, step 14, p.2, SOP-703 R rev02, step 9, p.1, SOP-703 R rev02, step 18, p.2, SOP-703 R rev02, step 16, p.2, SOP-0705 rev09, step 22, p.2

**Possible reason:** LLM-judged completeness was low (0.50): It covers only part of the ground truth: the predecessor/lead-to relationship and the Material Selection Sheet output. It leaves out the loopback from Zero Design Review, the detailed design activities in Step 17, and the full Step 18 description including Final Concept, Re-look BOM, and Re-look R&D PFS. | 2 unsupported claim(s) flagged by the judge: states Step 17 is preceded normally by Step 16, though the ground truth says it follows loopback marker 'B' from Zero Design Review and after customer feedback through steps 15-16; states Step 17's expected output is a Material Selection Sheet as the main answer detail, but the ground truth emphasizes Step 18 produces the Final concept design

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q586 — llm_generation

**Question:** What must be completed before Lab Validation at Step 20, and what are the parallel validation paths at that step?

**Expected source:** SOP-703 R (p.2)

**Expected answer:** Before Step 20, Step 19 'Final Functional Prototype (for Lab Validation)' must be completed: this uses the mating part from the customer (if required) and outputs 'Part validation for customer intent' (Responsibility: R&D). Step 20 then branches into three parallel paths as applicable: 'Fitment Trial (If Required)', 'Lab Validation', and 'Field Trial (If Required)', with 'Lab Request' recorded as both the input/documented information and the output expected.

**Generated answer:** Before Lab Validation at Step 20, the Final Functional Prototype must be completed; that step uses a mating part from the customer if required and produces part validation for customer intent (SOP-703 R rev02, step 19, p.2).

I could not find a separate description of parallel validation paths for SOP-703 Step 20 itself, beyond it being preceded by Step 19 (SOP-703 R rev02, step 20, p.2). If you meant the lab test decision point in the laboratory SOP, the documented split is: OK goes to report preparation, while NOT OK goes to Step 20 (SOP-0719 rev04, step 16, p.2); Step 19 updates the test schedule for lab inspection and informs the customer if a suspected product is shipped, using a failure countermeasure and corrected sample to create a re-validation plan (SOP-0719 rev04, step 19, p.2).

**Retrieved context:** SOP-703 R rev02, step 20, p.2, SOP-0719 rev04, step 14, p.2, SOP-0719 rev04, step 10, p.2, SOP-0719 rev04, step 19, p.2, SOP-0719 rev04, step 16, p.2, SOP-703 R rev02, step 19, p.2

**Possible reason:** LLM-judged answer correctness was low (0.34): The first sentence correctly captures the prerequisite Step 19 and its purpose, but the rest shifts to unrelated SOP content and does not answer the asked parallel paths at Step 20. It also fails to state the three parallel paths described in the ground truth. | 3 unsupported claim(s) flagged by the judge: suggests there is no separate description of parallel validation paths for Step 20 itself; introduces an unrelated lab test decision point where OK goes to report preparation and NOT OK goes to Step 20; states Step 19 updates the test schedule for lab inspection and informs the customer if a suspected product is shipped as if this answers Step 20

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q587 — llm_generation

**Question:** What happens during Performance Result Comparison at Step 21, and what is the outcome path if trial results do not meet the product requirement at Step 22?

**Expected source:** SOP-703 R (p.3)

**Expected answer:** Step 21, 'Performance Result Comparison' (Responsibility: NPQE), compares Fitment test reports, Lab Test reports, and Field Test reports (whichever is applicable). Step 22 is the decision point 'Are Trial Results against product requirement' (NPQE); if the result is NOT OK, a QPR Sheet is raised using the QPR Closure format SOP0802_F01 and the flow loops back for rework; if OK, the process proceeds to Step 23, 'Final Specification of Concept'.

**Generated answer:** At Step 21, NPQE performs the “Performance Result Comparison,” and that step leads to Step 22. (SOP-703 R rev02, step 21, p.3)

At Step 22, the trial results are checked against the product requirement using a QPR Sheet; if the results are OK, the process goes to Step 23, and if they are not OK, it returns to Step 17. (SOP-703 R rev02, step 22, p.3)

**Retrieved context:** SOP-703 R rev02, step 22, p.3, SOP-703 R rev02, step 21, p.3, SOP-0705 rev09, step 35, p.3, SOP-0719 rev04, step 13, p.2, SOP-703 R rev02, step 4, p.1, SOP-0705 rev09, step 36, p.3

**Possible reason:** LLM-judged completeness was low (0.58): It covers the main flow and both outcome branches, but it does not include that Step 21 compares Fitment test reports, Lab Test reports, and Field Test reports (whichever is applicable), nor that the NOT OK path raises a QPR Sheet using the QPR Closure format SOP0802_F01 before looping back for rework.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q588 — llm_generation

**Question:** What must be finalized before the Presentation to Management/Presentation to Customer step (24), and what happens if the outcome is NOT OK?

**Expected source:** SOP-703 R (p.3)

**Expected answer:** Before Step 24, Step 23 'Final Specification of Concept' (R&D) must produce the Final Assembly Drawing and Technical Specification (Business Specific), documented as 'Drawing and technical specification' / 'Final Concept Specification'. Step 24 then splits into two parallel decision points, 'Presentation to Management' and 'Presentation to Customer' (R&D/Marketing), each involving a 'Plan for Demo for customer' and producing a 'Copy of Presentation' as Demo to customer; if NOT OK at either decision, the flow loops back for rework; if OK at both, the process proceeds to Step 25, the handover meetings.

**Generated answer:** Before step 24, the **Final Specification of Concept** must be completed; its output is the **drawing and specification** (SOP-703 R rev02, step 23, p.3). If step 24 is **NOT OK**, the flow goes to **Presentation to Customer**, described as planning the demo to the customer (SOP-703 R rev02, step 24, p.3; SOP-703 R rev02, p.3).

**Retrieved context:** SOP-703 R rev02, step 24, p.3, SOP-703 R rev02, step 8, p.1, SOP-703 R rev02, p.3, SOP-703 R rev02, step 9, p.1, SOP-703 R rev02, step 25, p.3, SOP-0705 rev09, step 23, p.2

**Possible reason:** LLM-judged completeness was low (0.45): It covers only part of the ground truth: the prerequisite step and one NOT OK destination. It misses the detailed deliverables before Step 24, the fact that Step 24 has two parallel decision points (Management and Customer), the shared demo/presentation outputs, and the progression to Step 25 if OK. | 2 unsupported claim(s) flagged by the judge: states the output is "drawing and specification" without the more specific Final Assembly Drawing and Technical Specification / Final Concept Specification; implies Step 24 itself is a single path, omitting the parallel Presentation to Management and Presentation to Customer decision points | Workflow step sequence check failed: The sequence is incomplete and not fully correct: it mentions the prerequisite and a NOT OK branch, but it omits the required parallel presentation steps and the OK path to Step 25, so the workflow is not properly represented.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q589 — llm_generation

**Question:** What precedes creation of the Project Micro Plan at Step 2, and what customer-specific requirement applies to HMSI at that step?

**Expected source:** SOP-703 R (p.1)

**Expected answer:** Step 2, 'Project Micro Plan' (Responsibility: R&D), follows Step 1 'Technology Road Map', which must be signed by the CEO/Business head of the respective Domain per SOP 0504 (with a TVSM CSR requiring the Design and Development process align with the TVSM SQAM manual Rev-02, Chapter-09, New Product Development Process Requirements). Step 2 itself applies only for Customer Driven projects via a 'Customer Event', and carries the HMSI customer-specific requirement that 'The supplier shall formulate a manufacturing management plan that includes control items designated in "Control Items and Objectives" at a minimum, and implement activities to achieve objectives set forth for each stage for respective control items' (Refer HMSI SQM manual chapter 3.1, Stage management). Outputs include the R&D Project Plan, Email/MOM with Customer, and Internal Input MOM as per agenda (CFT), documented via SOP0703R_F01 and SOP0703R_F01a.

**Generated answer:** Step 1, the Technology Road Map, precedes the Project Micro Plan at Step 2, and that step takes the Technology Road Map as its input. (SOP-703 R rev02, step 1, p.1; SOP-703 R rev02, step 2, p.1)

For HMSI, the requirement at that step is to formulate a manufacturing management plan that includes, at minimum, the control items details in “Control Items and Objectives,” and to implement activities to achieve the objectives set for each stage of those control items, with reference to HMSI SQM manual chapter 3.1 on stage management. (SOP-703 R rev02, step 2, p.1; SOP-703 R rev02, p.4)

**Retrieved context:** SOP-703 R rev02, step 2, p.1, SOP-703 R rev02, p.4, SOP-0705 rev09, p.6, SOP-0705 rev09, p.6, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 1, p.1

**Possible reason:** LLM-judged completeness was low (0.40): It covers the main preceding step and the HMSI-specific requirement, but it leaves out several distinct facts from the ground truth: the CEO/Business head signature requirement for Step 1, the TVSM CSR/TVSM SQAM alignment note, the fact that Step 2 is only for Customer Driven projects via a Customer Event, and the listed outputs/documentation. It therefore includes only part of the full answer. | 2 unsupported claim(s) flagged by the judge: implies Step 1 Technology Road Map is the only prerequisite without mentioning the CEO/Business head signature requirement from SOP 0504; states the cited SOP references like SOP-703 R rev02, which are not supported by the ground truth or retrieved context

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q590 — llm_generation

**Question:** Walk through the information-collection-through-concept-generation sub-sequence of the R&D process flow (Steps 3 through 6).

**Expected source:** SOP-703 R (p.1)

**Expected answer:** Step 3, 'Information Collection' (R&D/Marketing): gathers Customer Input & Specifications (if customer driven), Internal Input via CFT, Product Technology Study, Infringement Analysis, Standards & Regulations, Marketing Brief/Market Research, End User Input, and Service provider/Consultant input, producing the IPR SOP Infringement analysis report, NDA (if applicable), MOM with Marketing, and SOP0703_F31_Technology Evaluation sheet. Step 4, 'Product Benchmarking' (R&D): a Design Comparison Matrix against competitors/parallel products, Child part Comparison, and Stringent Lab Testing (as required), producing F3_Design Benchmarking Matrix and F4_Part Comparison Matrix. Step 5, 'Establishing Product Requirement/Brief' (R&D/Marketing): requirements frozen with Marketing covering Appearance, Fitment, Function, Features, Performance, Ergonomics, and serviceability, plus Product Target Cost (from the customer if customer-driven, or via market research report if self-driven), producing the F5_Product Brief Format. Step 6, 'Concept Generation' (R&D): New Styles/Sketches/Block Diagrams, Computer Graphics/schematics, or Preliminary Digital Mockups (any of these), plus R&D PFS (Initial Stage), producing output per the Innovation SOP/Product Canvas.

**Generated answer:** Here’s the R&D flow from information collection through concept generation.

- **Step 3: Information Collection** — R&D and Marketing gather project information through a CFT-driven approach, including product/technology study, information analysis, standards and regulations if needed, market search or market research, and any internal inputs, service providers, or consultants if required. The inputs are the **Project Micro Plan**, and the outputs are **Minutes of Meeting** and a **Market research report**. (SOP-703 R rev02, step 3, p.1)

- **Step 4: Product Benchmarking** — R&D performs a design comparison matrix against a competitor or a parallel product, with child-part comparison and stringent lab testing if required. The output is the **Design Benchmarking Matrix**. (SOP-703 R rev02, step 4, p.1)

- **Step 5: Establishing Product Requirement/Brief** — R&D and Marketing freeze the product requirement/brief, covering requirement, element, function, features, performance, ergonomics, safety, reliability, and product target cost; for customer-driven projects, the target cost comes from the customer, and for innovative concepts it comes from the market research report. The output is the **Project Brief**. (SOP-703 R rev02, step 5, p.1)

- **Step 6: Concept Generation** — R&D develops early concept material such as new styles, sketches, block diagrams, photos, dimensional mockups, or preliminary digital mockups at the initial stage. The output is **Innovation SOP / Product Canvas**. (SOP-703 R rev02, step 6, p.1)

In sequence, Step 3 feeds Step 4, Step 4 feeds Step 5, and Step 5 feeds Step 6. (SOP-703 R rev02, step 3, p.1; SOP-703 R rev02, step 4, p.1; SOP-703 R rev02, step 5, p.1; SOP-703 R rev02, step 6, p.1)

**Retrieved context:** SOP-703 R rev02, step 6, p.1, SOP-703 R rev02, step 3, p.1, SOP-0504 rev03, step 6, p.1, SOP-703 R rev02, step 17, p.2, SOP-703 R rev02, step 14, p.2, SOP-703 R rev02, step 18, p.2

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states Step 5 covers safety and reliability, which are not in the ground truth for this step; states Step 3 output includes a Market research report as a workflow output, whereas the ground truth lists IPR SOP Infringement analysis report, NDA (if applicable), MOM with Marketing, and SOP0703_F31_Technology Evaluation sheet

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q591 — llm_generation

**Question:** Walk through the final-specification-through-handover sub-sequence of the R&D process flow (Steps 23 through 25).

**Expected source:** SOP-703 R (p.3)

**Expected answer:** Step 23, 'Final Specification of Concept' (R&D): produces the Final Assembly Drawing and Technical Specification (Business Specific), documented as Drawing and technical specification / Final Concept Specification. Step 24 splits into two parallel decision points, 'Presentation to Management' and 'Presentation to Customer' (R&D/Marketing): each involves a Plan for Demo for customer, producing a Copy of Presentation as Demo to customer; if NOT OK at either, the flow loops back, and if OK at both, it proceeds. Step 25 concludes with two parallel handover meetings: 'Handover Meeting with Marketing for Diffusion' (R&D/Marketing) and 'Handover Meeting with Engg. for Development' (R&D/Engg.), where the project is handed over from R&D to Engineering, documented via the F2_R&D Project Handover Checklist, after which each branch ends ('End').

**Generated answer:** Here’s the Step 23–25 flow:

1. **Step 23: Final Specification of Concept** — R&D creates the final assembly drawing, technical specification, and business specification. The expected output is the drawing and specification, and this step leads to Step 24. (SOP-703 R rev02, step 23, p.3)

2. **Step 24: Presentation to Management** — R&D/Marketing prepares a demo to the customer. The output is “Demo to customer.” If the result is OK, it moves to Step 25; if NOT OK, it goes back to “Presentation to Customer.” (SOP-703 R rev02, step 24, p.3)

3. **Step 25: Handover Meeting with Marketing for Diffusion** — R&D/Marketing carries out the handover, with the project handed over by R&D to Engg. using the Project Handover Checklist. This step leads to Finish. (SOP-703 R rev02, step 25, p.3)

**Retrieved context:** SOP-703 R rev02, step 23, p.3, SOP-703 R rev02, step 25, p.3, SOP-703 R rev02, p.3, SOP-703 R rev02, step 18, p.2, SOP-703 R rev02, step 19, p.2, SOP-0705 rev09, step 25, p.2

**Possible reason:** LLM-judged completeness was low (0.46): It includes step 23 and part of step 24 and one of the step 25 handover meetings, but it does not cover the parallel presentation to customer decision point, the two parallel handover meetings, the branch-ending structure, or the loop-back behavior when not OK. The ground truth contains more distinct facts than the generated answer. | 2 unsupported claim(s) flagged by the judge: treats step 24 as only "Presentation to Management" while attaching the customer demo description without acknowledging the parallel customer presentation branch; states step 25 "leads to Finish" rather than describing the parallel handover meetings ending after handover | Workflow step sequence check failed: The answer does not preserve the full workflow sequence because it omits the parallel Step 24 customer path and the parallel Step 25 Engineering handover path. It also simplifies the branching/looping structure instead of presenting all steps in order with the correct parallelism.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q592 — llm_generation

**Question:** Walk through the alpha-prototype sub-sequence of the R&D process flow (Steps 10 through 13).

**Expected source:** SOP-703 R (p.2)

**Expected answer:** Step 10, 'Application Engg for Alpha prototypes' (R&D): CAD modelling, Material Selection, Virtual simulation (if required), Electronic System/PCB (if required), Initial BOM/Packaging, and Mating part CAD from Customer (if required), with output documented in the Material Selection Sheet (for electronics development). Step 11, 'Check the boundary conditions of the product and make B-diagram' (R&D): produces the B-Diagram. Step 12, 'Alpha Proto Sample Development (For concept verification)' (R&D): RPTs, Mockups/Clay modelling, Casting/Machined Parts/Wire Cut/Fabrications, PCBs (if required), Wiring Harness Development, Bought Out Parts Development, and Proto Development, producing the F7_Prototype Development Request Sheet (SOP0703R_F07). Step 13, 'Fitment & Trial' (R&D): the product is fitted on the mating part and a fitment check performed, producing the F8_Prototyping Fitment Observation Sheet (SOP0703R_F08).

**Generated answer:** Here is the alpha-prototype sequence in order, from application engineering through fitment and trial.

- **Step 10: Application Engg for Alpha prototypes** — R&D performs CAD modelling, material selection, virtual simulation if required, and electronic system/PCB or mould/part development if required. The output is a **Material Selection Sheet**, and this step leads to Step 11. (SOP-703 R rev02, step 10, p.2)

- **Step 11: Check the boundary conditions of the product and make B-diagram** — R&D prepares the **B Diagram** as the output, and this step leads to Step 12. (SOP-703 R rev02, step 11, p.2)

- **Step 12: Alpha Proto Sample Development (for concept verification)** — R&D develops the prototype sample using RPTs, mould/clay modelling, casting/machined parts/wire cut/fabrications, wiring/harness, PCB, housings, bought-out parts, and proto development. The expected output is the **Prototype development request sheet**, and this step leads to Step 13. (SOP-703 R rev02, step 12, p.2)

- **Step 13: Fitment & Trial** — R&D fits the product on the mating part and performs the fitment check. The output is the **Prototyping Fitment Observation Sheet**, and this step leads to Step 14. (SOP-703 R rev02, step 13, p.2)

If you want, I can also walk through **Step 14 onward** in the same format.

**Retrieved context:** SOP-703 R rev02, step 12, p.2, SOP-703 R rev02, step 10, p.2, SOP-703 R rev02, step 18, p.2, SOP-703 R rev02, step 6, p.1, SOP-703 R rev02, step 16, p.2, SOP-703 R rev02, step 19, p.2

**Possible reason:** 2 unsupported claim(s) flagged by the judge: states Step 10 includes mould/part development if required; omits and replaces Step 10's Initial BOM/Packaging and Mating part CAD from Customer (if required)

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q701 — llm_generation

**Question:** Which SOP has accumulated by far the most revisions over its lifetime: SOP-0603 (Training), SOP-0710 (New Supplier Evaluation), or SOP-0711 (Supplier Capacity Planning)?

**Expected source:** ['SOP-0603', 'SOP-0710', 'SOP-0711']

**Expected answer:** SOP-0603 (Training) has by far the largest revision history of the three, with well over 100 recorded revision rows spanning individual form-level and SOP-level amendments. SOP-0710 (New Supplier Evaluation, Selection & Approval) is next with 43 revision rows, currently at rev18. SOP-0711 (Supplier Capacity Planning) has the fewest, with only 6 revision rows, currently at rev05.

**Generated answer:** SOP-0710 — New supplier evaluation, selection & approval — has the most revisions among the three, because its revision history reaches Revision 18, compared with SOP-0603 at Revision 14 and SOP-0711 at Revision 05. (SOP-0710 rev18, p.8; SOP-0603 rev14, p.10; SOP-0711 rev05, p.5)

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.10): The answer gets the relative order wrong: the ground truth says SOP-0603 has by far the most revisions, not SOP-0710. It also incorrectly treats the revision number as the total revision count, which is not what the ground truth states. | 3 unsupported claim(s) flagged by the judge: states SOP-0710 has the most revisions among the three; states SOP-0603 has only Revision 14; implies revision number equals total revision history length for each SOP

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q702 — llm_generation

**Question:** Compare the final escalation authority in the SLA & Escalation tables of SOP-0710 and SOP-0711 — does one terminate at a higher authority than the other?

**Expected source:** ['SOP-0710', 'SOP-0711']

**Expected answer:** SOP-0710's SLA table escalates every activity (Supplier Identification, Supplier Approval, Vendor Code Approval) up to the CEO as the final authority after Business Head/Head Group Materials. SOP-0711's SLA & Escalation Matrix, by contrast, escalates its activities (annual/monthly capacity planning, projection sharing, capacity confirmation, gap analysis) only as far as the Business Materials Head and then the Business Head — it does not name the CEO as a final escalation point for any of its five listed activities. So SOP-0710's escalation chain reaches a higher final authority (CEO) than SOP-0711's (Business Head).

**Generated answer:** I could not find the final escalation authority for either SOP in the cited passages. For SOP-0710, the only SLA-related detail shown in the steps is the “2 Working Days - SLA” on the new-vendor-creation step, but no final escalation authority is stated there (SOP-0710 rev18, step 10, p.2). For SOP-0711, the passages show that the “SLA & Escalation Matrix” was updated, but they do not state the final authority or endpoint of that escalation path (SOP-0711 rev05, p.5). So I can’t confirm that one terminates at a higher authority than the other from the provided document passages.

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.20): The generated answer is largely nonresponsive to the ground truth comparison and incorrectly says the final escalation authority cannot be found from the passages, while the verified answer clearly states the escalation endpoints. It does not capture the key comparison that SOP-0710 reaches the CEO and SOP-0711 stops at Business Head. | 2 unsupported claim(s) flagged by the judge: says the provided passages do not state the final escalation authority or endpoint for SOP-0711; implies the final escalation authority for SOP-0710 cannot be found in the cited passages

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q703 — llm_generation

**Question:** Compare the length and structural complexity of the process flows in SOP-0705 (Bought Out Parts Development Plan), SOP-0501b (Investment Process), and SOP-0722 (Supplier Upgradation).

**Expected source:** ['SOP-0705', 'SOP-0501b', 'SOP-0722']

**Expected answer:** SOP-0705 is by far the longest and most complex, with roughly 60 numbered process steps organized across 5 formal Gates. SOP-0501b is the shortest, with just a 3-step flow (identify investment opportunity -> prepare/approve PPR -> prepare/approve DPR). SOP-0722 is also short, with a 4-step main flow (review supplier list -> 9-box matrix mapping -> 3G/cluster program screening (with 3a/3b sub-branches) -> sustainability/kick-off). So in order of complexity: SOP-0705 >> SOP-0722 > SOP-0501b.

**Generated answer:** In short, SOP-0705 is the longest and most layered flow, SOP-0722 is much shorter but still has branching paths, and SOP-0501b is the briefest and most linear.

- **SOP-0501b (Investment Process)** is the shortest: its main flow has just **three steps**—identify the investment opportunity, prepare/approve the PPR, then prepare/approve the DPR and stop. (SOP-0501b rev04, step 1, p.1; SOP-0501b rev04, step 2, p.1; SOP-0501b rev04, step 3, p.1)

- **SOP-0722 (Supplier Upgradation)** is slightly longer in the numbered flow, with **four steps** from reviewing the supplier list through sustainability, but it also adds extra paths for **3G suppliers**, **no further up-grade**, **supplier excellence/cluster formation**, **new cluster kickoff**, and **cluster progress review meetings**. That makes it more structurally involved than SOP-0501b, even though it is still short overall. (SOP-0722 rev08, step 1, p.1; SOP-0722 rev08, step 2, p.1; SOP-0722 rev08, step 3, p.1; SOP-0722 rev08, step 4, p.1; SOP-0722 rev08, p.1, Step None: 3G Suppliers; SOP-0722 rev08, p.1, Step None: No Further Up-Grade as per Evaluation as per Business Need; SOP-0722 rev08, p.1, Step None: Supplier Excellence Program thru Cluster Formation; SOP-0722 rev08, p.1, Step None: New Cluster Formation and Commitment from Supplier for Excellence Program; SOP-0722 rev08, p.1, Step None: New Cluster Kick off with Suppliers; SOP-0722 rev08, p.1, Step None: Cluster Progress Review Meeting as per schedule)

- **SOP-0705 (Bought Out Parts Development Plan)** is by far the most extensive: its main process runs from **step 1 through step 60**, and it includes multiple gate approvals plus rework loops. Gate approvals appear at steps **1, 2, 3, 4, and 5**, and several trial stages can send the process backward if the result is NG, such as steps **34–36** looping back to step 33 and step **54** looping back to step 50. (SOP-0705 rev09, step 1, p.1; SOP-0705 rev09, step 60, p.5; SOP-0705 rev09, step 7, p.1; SOP-0705 rev09, step 15, p.1; SOP-0705 rev09, step 53, p.4; SOP-0705 rev09, step 58, p.5; SOP-0705 rev09, p.5, Step None: Gate 5 Approval; SOP-0705 rev09, step 34, p.3; SOP-0705 rev09, step 35, p.3; SOP-0705 rev09, step 36, p.3; SOP-0705 rev09, step 54, p.4)

So the overall order is **SOP-0705 most complex and longest**, **SOP-0722 middle**, and **SOP-0501b simplest and shortest**. (SOP-0705 rev09, step 1, p.1; SOP-0705 rev09, step 60, p.5; SOP-0722 rev08, step 1, p.1; SOP-0722 rev08, step 4, p.1; SOP-0501b rev04, step 1, p.1; SOP-0501b rev04, step 3, p.1)

**Retrieved context:** SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5, SOP-0501b rev04, p.5

**Possible reason:** 2 unsupported claim(s) flagged by the judge: adds extra SOP-0722 branches for no further up-grade, supplier excellence/cluster formation, new cluster kickoff, and cluster progress review meetings; states SOP-0705 has gate approvals at steps 1, 2, 3, 4, and 5 and specific loopbacks at steps 34–36 and 54

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q704 — llm_generation

**Question:** Which SOP documents cross-reference another numbered SOP by name within their own risk matrix as a control/mitigation reference?

**Expected source:** ['SOP-703 R', 'SOP-702R']

**Expected answer:** SOP-703 R (Research and Development) references two sibling documents in its risk matrix: it cites SOP-0603 (Training) as the control for a skill/training-gap risk, and SOP-504 (Innovation Process) in connection with its idea-tracking risk row. SOP-702R (New Production Control - R&D) references SOP-709 (Change Management) as the control for its 'frequent change of product design' risk row. These are the clearest examples of one SOP's risk matrix naming another SOP by number as its mitigation/control reference.

**Generated answer:** I could find one SOP that does this: **SOP-0705 rev09**. In its risk section, the issue “Knowledge of related process” has the risk “Incompetent People,” and the control reference points to **Training SOP-0603** and **Skill upgradation SOP-0813**. (SOP-0705 rev09, p.7)

I did not find another document in the provided material that clearly cross-references a different numbered SOP in its own risk matrix as a control/mitigation reference.

**Retrieved context:** SOP-702R rev03, p.6, SOP-0711 rev05, p.5, SOP-0504 rev03, step 17, p.2, SOP-0710 rev18, p.7, SOP-703 R rev02, p.7, SOP-0504 rev03, p.6

**Possible reason:** LLM-judged answer correctness was low (0.30): The generated answer identifies one related control reference, but it names SOP-0705 rev09 instead of the ground-truth SOP-703 R and omits the ground-truth cross-references to SOP-504 and SOP-709. It also introduces an unsupported document reference compared with the verified answer. | 3 unsupported claim(s) flagged by the judge: states that SOP-0705 rev09 is the SOP that does this; states the control reference includes Skill upgradation SOP-0813; states no other document in the provided material clearly cross-references another numbered SOP

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q705 — retrieval

**Question:** Across all 10 SOP documents, which ones are owned by a single named C-suite-level executive role (e.g. CEO, CSO, CPO) rather than a functional department head?

**Expected source:** ['SOP-0501b', 'SOP-0504', 'SOP-0603', 'SOP-0705', 'SOP-0710', 'SOP-0711', 'SOP-0719', 'SOP-0722', 'SOP-702R', 'SOP-703 R'] (p.1)

**Expected answer:** SOP-0501b (Investment Process) is owned by the CSO (Chief Strategy Officer). SOP-0710 (New Supplier Evaluation, Selection & Approval) is owned by the CPO (Chief Purchasing Officer). SOP-0603 (Training) lists a multi-role ownership that includes the CEO alongside GFH, Group Head PR, and Plant HR. The remaining documents are owned by functional heads rather than C-suite titles: SOP-0504 by 'Head PMT and Tech Sales', SOP-0705 by 'Product Development Head', SOP-0711 by 'Business Material Head', SOP-0719 by 'Laboratory', SOP-0722 by 'Business Quality Head', SOP-702R by 'PMT - NPC Head', and SOP-703 R by 'R & D Head'.

**Generated answer:** I could only verify one SOP as being owned by a named C-suite executive role: SOP-0501b, which is owned by the CSO, Chief Strategy Officer. (SOP-0501b rev04, p.4)

I could not find explicit ownership by a C-suite executive role for the other SOPs in the documents provided. Some C-suite titles are mentioned, such as CPO, CEO, and CTO, but those passages do not state that those SOPs are owned by those roles. (SOP-0710 rev18, p.5; SOP-0501b rev04, p.4; SOP-0603 rev14, p.7; SOP-0504 rev03, p.5)

**Retrieved context:** SOP-0501b rev04, p.4, SOP-702R rev03, p.6, SOP-0710 rev18, p.5, SOP-0504 rev03, step 17, p.2, SOP-0504 rev03, p.6, SOP-0504 rev03, step 20, p.2

**Possible reason:** A corpus-wide semantic search never surfaced the expected document in the retrieved set, even though it's presumably indexed — a ranking/embedding issue (the query embedding didn't score the right chunks highly enough) rather than a missing-content issue. | 3 unsupported claim(s) flagged by the judge: says it could only verify one SOP owned by a named C-suite executive role; states there is no explicit C-suite ownership for the other SOPs in the provided documents; implies CPO and CEO passages do not state ownership when the ground truth says SOP-0710 is owned by the CPO and SOP-0603 includes the CEO

**Suggested improvement:** Try a higher CORPUS_SEARCH_TOP_K / overfetch multiplier, or check whether this chunk's embedding is an outlier (e.g. a heading-like chunk crowding it out, as app.chat already guards against for pure heading chunks).

---

### Q706 — llm_generation

**Question:** Compare the numeric pass/fail thresholds used in SOP-0603's associate training skill levels versus SOP-0710's new-supplier audit criteria.

**Expected source:** ['SOP-0603', 'SOP-0710']

**Expected answer:** SOP-0603 sets associate skill-level pass thresholds at a minimum of 80% for L1 and L2, and a minimum of 90% for L4 train-the-trainer qualification. SOP-0710 sets new-supplier approval thresholds differently: an overall System/Technical Audit score of at least 70% (Green), critical clauses must score at least 40%, management/financial criteria must score at least 70%, and safety/legal criteria must score 100% (no partial credit allowed). So while both documents gate approval on percentage scores, SOP-0603's thresholds are a single sliding bar per skill level, whereas SOP-0710 applies several different minimum-percentage bars to different criteria categories within the same audit.

**Generated answer:** SOP-0603 uses the same pass mark for its associate skill assessments across levels: above 80% at L1, L2, L3, and L4 (SOP-0603 rev14, step 5, p.1; SOP-0603 rev14, step 7, p.1; SOP-0603 rev14, step 9, p.1; SOP-0603 rev14, step 18, p.2). SOP-0710 uses a lower numeric pass criterion for new-supplier evaluation: at least 70% for part components and outsourced processes (SOP-0710 rev18, step 8, p.1), and the risk matrix repeats that as the “New Supplier Approval Passing Criteria” of ≥70% (SOP-0710 rev18, p.4).  

So, the supplier-audit pass threshold is 10 percentage points lower than the associate-training pass threshold (SOP-0603 rev14, step 5, p.1; SOP-0710 rev18, step 8, p.1).

**Retrieved context:** SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.7, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5, SOP-0710 rev18, p.5

**Possible reason:** LLM-judged answer correctness was low (0.35): The answer correctly identifies SOP-0710's 70% new-supplier pass criterion, but it misstates SOP-0603 by claiming L3 and L4 use the same 80% threshold, and it invents a direct 10-point comparison that is not supported by the ground truth. The ground truth says L1/L2 are 80% and L4 train-the-trainer is 90%, with SOP-0710 having several category-specific thresholds, not a single 70% bar. | 3 unsupported claim(s) flagged by the judge: states SOP-0603 uses above 80% at L1, L2, L3, and L4; implies SOP-0710 only has a single at least 70% pass criterion for new-supplier evaluation; states the supplier-audit pass threshold is 10 percentage points lower than the associate-training pass threshold

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q707 — llm_generation

**Question:** Which of the 10 SOP documents cites ISO 14001:2015 and ISO 45001:2018 in its revision history, rather than (or alongside) IATF 16949?

**Expected source:** SOP-0722 (p.5)

**Expected answer:** SOP-0722 (Supplier Upgradation) is the one that explicitly records a revision (rev01, dated 15.11.2021) aligning the document with ISO 14001:2015 and ISO 45001:2018 requirements. Most of the other SOPs in the corpus reference IATF 16949 clauses instead (e.g. SOP-0501b cites IATF 16949 clauses 4.1-6.2); SOP-0722 is the clearest example of a document whose revision history calls out the environmental/occupational-health ISO standards rather than the automotive IATF standard.

**Generated answer:** The documents that cite ISO 14001:2015 and ISO 45001:2018 in their revision history are:

- SOP-0603 — Training: Revision 04 says it was aligned with ISO 14001:2015 and ISO 45001:2018 requirements. (SOP-0603 rev14, p.8)
- SOP-0722 — Supplier Upgradation: Revision 01 says it is aligning with ISO 14001:2015 and ISO 45001:2018 requirements. (SOP-0722 rev08, p.5)
- SOP-0705 — Bought Out Parts Development Plan: Revision 02 says it is aligning with ISO 14001:2015 and ISO 45001:2018 requirements. (SOP-0705 rev09, p.9)
- SOP-0710 — New supplier evaluation, selection & approval: Revision 01 says it is aligning with ISO 14001:2015 and ISO 45001:2018 requirements, and a later revision-history item also mentions CQI-23 and an IATF 16949 customer-specific requirement. (SOP-0710 rev18, p.6; SOP-0710 rev18, p.7)

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0722 rev08, p.5, SOP-0705 rev09, p.9, SOP-0710 rev18, p.6, SOP-702R rev03, p.6, SOP-0710 rev18, p.6

**Possible reason:** LLM-judged answer correctness was low (0.45): The answer identifies SOP-0722 correctly, but it incorrectly expands the set to include SOP-0603, SOP-0705, and SOP-0710 as if the question asked for all such documents. The ground truth asks which of the 10 SOPs cites these standards rather than or alongside IATF 16949, and it emphasizes SOP-0722 as the clearest example. | 4 unsupported claim(s) flagged by the judge: includes SOP-0603 as one of the documents answering the question; includes SOP-0705 as one of the documents answering the question; includes SOP-0710 as one of the documents answering the question

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q708 — llm_generation

**Question:** Compare how SAP is used as a system touchpoint across SOP-0710, SOP-0705, and SOP-0722.

**Expected source:** ['SOP-0710', 'SOP-0705', 'SOP-0722']

**Expected answer:** In SOP-0710 (New Supplier Evaluation), SAP is the terminal step of the process: once a supplier passes evaluation, a vendor code is created for them in SAP, formally adding them to the approved supplier list. In SOP-0705 (Bought Out Parts Development Plan), SAP appears mid-process, used for cost/data alignment and verification steps (with specific SAP transaction-code annotations such as TTM001 and the P2P002 series noted in the flow diagram). In SOP-0722 (Supplier Upgradation), SAP is the starting point rather than the end: the process begins by pulling the existing supplier list and approved-supplier data directly from SAP, before any 9-box mapping takes place.

**Generated answer:** Here’s how SAP is used differently across the three SOPs:

- In **SOP-0710**, SAP is part of the supplier onboarding workflow in several places: the process begins by extracting the Business Supplier List from SAP, then uses SAP to finalize the approved costing pattern, and later uses SAP FIORI for new vendor creation and vendor-code creation before the supplier is added to the approved list. (SOP-0710 rev18, step 1, p.1; step 9, p.2; step 10, p.2; step 11, p.2; step 12, p.2)

- In **SOP-0705**, SAP appears more as a supporting reference point than as the main system driving the flow: step 4 refers to “SAP TIMING / New Product Development Schedule,” and the revision history notes that a plant-specific material status update from D to R in SAP was removed because it was already covered elsewhere in the process. (SOP-0705 rev09, step 4, p.1; SOP-0705 rev09, p.9)

- In **SOP-0722**, SAP is used at the start to pull the Business Supplier List from SAP, including vendor code, name, location, buying value, and commodity; after that, the flow moves into 9-box mapping, 3G screening, cluster formation, and sustainability. (SOP-0722 rev08, step 1, p.1; step 2, p.1; step 3, p.1; step 4, p.1)

Overall, **SOP-0710 uses SAP most extensively as an operational approval/onboarding system touchpoint**, **SOP-0722 uses it mainly as an input source for supplier-list preparation**, and **SOP-0705 mentions it only as a schedule/status reference within the development flow**. (SOP-0710 rev18, step 1, p.1; step 9, p.2; step 10, p.2; step 11, p.2; step 12, p.2; SOP-0722 rev08, step 1, p.1; SOP-0705 rev09, step 4, p.1; SOP-0705 rev09, p.9)

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.22): The answer gets the broad idea that SAP is used differently across the SOPs, but it misstates SOP-0705 and overstates several SAP details not supported by the verified ground truth. The ground truth says SOP-0705 uses SAP for cost/data alignment and verification with transaction-code annotations, while the generated answer instead describes SAP timing/schedule and a revision-history note. | 5 unsupported claim(s) flagged by the judge: states SOP-0710 uses SAP FIORI for new vendor creation; states SOP-0705 refers to 'SAP TIMING / New Product Development Schedule' as the SAP touchpoint; states SOP-0705 revision history notes a plant-specific material status update from D to R in SAP was removed

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q709 — llm_generation

**Question:** Compare the escalation lead-time structure for component shortages in SOP-0705 with the escalation structure for capacity gaps in SOP-0711.

**Expected source:** ['SOP-0705', 'SOP-0711']

**Expected answer:** SOP-0705's SLA & Escalation Matrix is split by component-shortage type, each with its own lead time and a 3-level escalation chain (CD-Head -> Product Development Head -> Business Head -> CEO): active electronic components, passive electronic components, imported non-electronic components, and local parts each carry different day/month thresholds before escalating further up the chain. SOP-0711's escalation structure, in contrast, is organized by planning activity rather than by part/component type (e.g. annual capacity planning, projection sharing, supplier capacity confirmation, capacity validation, gap analysis), each with its own day-count SLA, escalating only up to the Business Materials Head and then the Business Head (not the CEO). So SOP-0705 segments escalation by what is short (the component category), while SOP-0711 segments it by which planning activity is late, and SOP-0705's chain reaches one level higher (CEO).

**Generated answer:** I could not find explicit day-count lead times for component shortages in SOP-0705. What the SOP does show is a gate/readiness structure: capacity review and confirmation, trial readiness, parts-availability checks for LVPT, HVPT, and SOP handover, plus implementation of risk-mitigation actions before moving on, and the only explicit escalation note says project-related escalation follows the NPC SLA matrix and is routed to BH and CEO (SOP-0705 rev09, step 38, p.3; step 45, p.4; step 46, p.4; step 49, p.4; step 52, p.4; step 57, p.4; p.10).

SOP-0711 uses a clearer capacity-gap loop. In the annual and monthly planning flows, supplier capacity is checked against requirements; if it is not OK, the process moves to supplier discussion, capacity-enhancement finalization, implementation and monitoring, and then to the next check or completion when capacity is adequate. The monthly flow also includes a branch for temporary/permanent closure discussion when capacity is constrained (SOP-0711 rev05, step 1, p.1; step 3, p.1; step 4, p.1; step 5, p.1; step 6, p.1; step 7, p.1; step 8, p.1; step 9, p.1; step 10, p.1; step 11, p.1; step 12, p.1).

So, SOP-0705 escalates shortages through readiness checks and a general SLA route, while SOP-0711 escalates capacity gaps through an explicit feedback loop from capacity check to enhancement and revalidation (SOP-0705 rev09, p.10; SOP-0711 rev05, step 3, p.1; step 9, p.1; step 12, p.1).

**Retrieved context:** SOP-0705 rev09, step 1, p.1, SOP-0705 rev09, step 2, p.1, SOP-0705 rev09, step 3, p.1, SOP-0705 rev09, step 4, p.1, SOP-0705 rev09, step 5, p.1, SOP-0705 rev09, step 6, p.1

**Possible reason:** LLM-judged answer correctness was low (0.25): The generated answer does not match the ground truth’s key comparison: it fails to identify SOP-0705’s component-type-specific SLA matrix with 3-level escalation up to CEO, and it incorrectly frames SOP-0711 as a feedback-loop process rather than a day-count SLA escalation by planning activity. It only loosely captures that the two SOPs differ in structure. | 5 unsupported claim(s) flagged by the judge: states SOP-0705 has no explicit day-count lead times for component shortages; claims SOP-0705 shows a gate/readiness structure instead of an escalation matrix; says the only explicit escalation note routes project-related escalation to BH and CEO in SOP-0705

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q710 — llm_generation

**Question:** Which SOP documents explicitly name a 'manual' or 'Excel-based' process as a risk-matrix entry?

**Expected source:** ['SOP-0504', 'SOP-703 R']

**Expected answer:** SOP-0504 (Innovation Process) flags its idea-bank process as manual in its risk matrix ('idea bank manual process' with weak controls). SOP-703 R (Research and Development) flags its R&D-PFS-approval-delay risk as being controlled only by 'Manual, Excel based paper approvals' rather than a systematic approval workflow. Both documents call out a manual/spreadsheet-based way of working as a named weakness in their own risk assessment, rather than this being inferred from outside the text.

**Generated answer:** I found explicit risk-matrix entries naming a manual process in two SOPs: SOP-0504 rev03, where the risk entry is “Idea Bank Manual Process” with the note that idea tracking is difficult (SOP-0504 rev03, p.4), and SOP-703 R rev02, which repeats the same risk entry and note (SOP-703 R rev02, p.5). I could not find an explicit Excel-based process risk-matrix entry in the provided documents.

**Retrieved context:** SOP-0710 rev18, p.6, SOP-0710 rev18, p.6, SOP-0710 rev18, p.7, SOP-702R rev03, p.6, SOP-0504 rev03, p.3, SOP-0705 rev09, p.7

**Possible reason:** LLM-judged answer correctness was low (0.35): The answer correctly identifies SOP-0504 as containing a manual-process risk entry, but it does not capture the ground-truth second document (SOP-703 R) or its specific Excel/paper-approvals language. It also misstates the SOP-703 R entry as the same 'Idea Bank Manual Process' risk, which is not what the ground truth says. | 2 unsupported claim(s) flagged by the judge: SOP-703 R rev02 repeats the same risk entry and note as SOP-0504; there is no explicit Excel-based process risk-matrix entry in the provided documents

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q712 — llm_generation

**Question:** Compare the training-skill-level system used in SOP-0603 (L1 through L4) with the supplier classification system used in SOP-0722 (9-box GROW/NBH/EXIT matrix) — are these two classification systems related, or are they independent frameworks for different subjects?

**Expected source:** ['SOP-0603', 'SOP-0722']

**Expected answer:** These are independent frameworks addressing entirely different subjects. SOP-0603's L1-L4 levels classify the skill progression of individual associates (with pass-percentage thresholds and training requirements at each level, culminating in L4 train-the-trainer status). SOP-0722's 9-box matrix classifies suppliers (external companies) by capability/performance into GROW, NBH ('Need-Based Help'), and EXIT bands, feeding into a 3G cluster-upgrade program. There is no shared terminology, numbering convention, or cross-reference between the two systems in either document — one is a people-training ladder, the other is a supplier-portfolio segmentation tool.

**Generated answer:** They are independent frameworks for different subjects: SOP-0603 is an employee training and skill-progression system, while SOP-0722 is a supplier classification and upgradation system.

- SOP-0603 defines four associate skill levels: L1, L2, L3, and L4. L1 is fresh/induction level, L2 works under supervision, L3 works independently, and L4 can solve problems and train others. (SOP-0603 rev14, step 1, p.1)
- SOP-0603’s flow is built around recruiting, training, assessing, and recording employee development, including associate and staff training branches. (SOP-0603 rev14, step 3, p.1; SOP-0603 rev14, step 4, p.1; SOP-0603 rev14, step 14, p.2)
- SOP-0722 takes the business supplier list from SAP and maps suppliers by capability and performance in a 9-box matrix. The matrix classifies suppliers into GROW, NBH, and EXIT bands. (SOP-0722 rev08, step 1, p.1; SOP-0722 rev08, step 2, p.1; SOP-0722 rev08, p.6)
- SOP-0722 uses that supplier classification to identify potential suppliers for upgradation and 3G status, and then into the supplier excellence program. (SOP-0722 rev08, step 3, p.1; SOP-0722 rev08, p.1)

So the L1–L4 system and the GROW/NBH/EXIT matrix serve different purposes and should be treated as separate classification frameworks.

**Retrieved context:** SOP-0603 rev14, p.8, SOP-0603 rev14, step 1, p.1, SOP-0603 rev14, step 2, p.1, SOP-0603 rev14, p.1, SOP-0603 rev14, step 3, p.1, SOP-0603 rev14, step 4, p.1

**Possible reason:** 2 unsupported claim(s) flagged by the judge: says SOP-0603 includes a separate staff training branch and a step 14 reference; the provided context does not support step 14; says SOP-0722 takes the business supplier list from SAP; this is not stated in the ground truth

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q713 — llm_generation

**Question:** Is SOP-702R the only one of the 10 SOP documents that explicitly points to a Document Management System (DMS) folder as a reference location?

**Expected source:** SOP-702R (p.3)

**Expected answer:** Yes, among the 10 documents, SOP-702R (New Production Control - R&D) is the only one that carries an explicit note directing readers to a DMS folder: 'For Rules/Guidelines/Learning please refer the DMS -> 07 Learnings Manual/Rule/Guidelines Folder'. None of the other 9 SOPs in this corpus contain an equivalent explicit DMS-folder pointer in their Reference Documented Information section.

**Generated answer:** I could only find one explicit DMS-folder reference: SOP-702R says, “For Rules/Guidelines/Learning please refer the DMS ->07 Learnings Manual/Rule/Guidelines Folder” (SOP-702R rev03, p.3). I could not confirm from the provided text that SOP-702R is the only one of the 10 SOPs with such a reference.

**Retrieved context:** SOP-702R rev03, step 5, p.1, SOP-702R rev03, step 6, p.1, SOP-702R rev03, step 7, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1, SOP-702R rev03, p.1

**Possible reason:** LLM-judged completeness was low (0.55): It includes the specific DMS-folder note, but it omits the verified conclusion that none of the other 9 SOPs contain an equivalent explicit DMS-folder pointer. It also adds uncertainty instead of fully answering the yes/no question.

**Suggested improvement:** Review the system prompt's instructions for this question type; consider a few-shot example for this failure pattern.

---

### Q714 — retrieval

**Question:** Which of the 10 SOP documents has a completely blank Reference Documented Information table, despite having a populated Risk Matrix?

**Expected source:** SOP-0722 (p.[2, 4])

**Expected answer:** SOP-0722 (Supplier Upgradation) has this pattern: its page-2 Reference Documented Information table is entirely blank (no reference records listed), while its Risk Matrix and 9-box matrix sections on later pages are fully populated with content. This is distinct from SOP-0719 and SOP-0501b, whose Opportunity Matrix (not Reference table) is the blank section while their Reference tables are populated.

**Generated answer:** I could not find which SOP has a completely blank Reference Documented Information table in the cited passages, so I can’t identify it reliably from the documents alone.

**Retrieved context:** SOP-702R rev03, p.6, SOP-0710 rev18, p.6, SOP-0710 rev18, p.7, SOP-703 R rev02, p.7, SOP-0504 rev03, p.6, SOP-0710 rev18, p.6

**Possible reason:** A corpus-wide semantic search never surfaced the expected document in the retrieved set, even though it's presumably indexed — a ranking/embedding issue (the query embedding didn't score the right chunks highly enough) rather than a missing-content issue. | 1 unsupported claim(s) flagged by the judge: claims it could not find which SOP has the blank Reference Documented Information table from the cited passages

**Suggested improvement:** Try a higher CORPUS_SEARCH_TOP_K / overfetch multiplier, or check whether this chunk's embedding is an outlier (e.g. a heading-like chunk crowding it out, as app.chat already guards against for pure heading chunks).

---

### Q715 — retrieval

**Question:** Among the 10 SOP documents, which ones give a hard numeric day-count or week-count SLA for process steps, versus which only describe a review frequency (such as 'reviewed once in 12 months') without a per-step day-count SLA?

**Expected source:** ['SOP-0705', 'SOP-0710', 'SOP-0711', 'SOP-0501b', 'SOP-0504', 'SOP-0603', 'SOP-0719', 'SOP-0722', 'SOP-702R', 'SOP-703 R']

**Expected answer:** SOP-0705, SOP-0710, and SOP-0711 all include explicit SLA & Escalation Matrix tables with hard day/week counts for specific process activities (e.g. SOP-0710's 'Supplier Identification: 10 days', SOP-0711's 'Sharing projections: 3 days'). The other SOPs in the corpus (SOP-0501b, SOP-0504, SOP-0603, SOP-0719, SOP-0722, SOP-702R, SOP-703 R) do not contain a dedicated SLA/escalation-matrix table; their only time-based commitments are review-frequency statements for their Risk/Opportunity and CSR sections (e.g. 'Reviewed once in 12 months', 'Reviewed once in 6 months'), which describe how often the assessment itself is revisited rather than a turnaround SLA for an operational step.

**Generated answer:** I could not find any of the 10 SOPs in the passages provided that set a hard numeric day-count or week-count SLA for a process step. The only explicit time-based process wording I found is review cadence language: SOP-0719 step 10 calls for “Daily/Weekly review of Dashboard,” which is a monitoring cadence rather than a numeric deadline (SOP-0719 rev04, step 10, p.2), and SOP-702R step 8 says to record delays in review minutes for target dates, but does not state a day/week SLA (SOP-702R rev03, step 8, p.1). SOP-0705, SOP-0710, and SOP-0711 mention SLA or escalation matrices/updates, but the passages shown do not include any numeric day/week values (SOP-0705 rev09, p.9; SOP-0710 rev18, p.7; SOP-0711 rev05, p.5).

So, based on what I could verify here, there is no document in this set that clearly gives a hard numeric day-count/week-count SLA.

**Retrieved context:** SOP-702R rev03, p.6, SOP-0705 rev09, p.6, SOP-0705 rev09, p.9, SOP-0504 rev03, step 17, p.2, SOP-0711 rev05, p.5, SOP-0705 rev09, p.6

**Possible reason:** A corpus-wide semantic search never surfaced the expected document in the retrieved set, even though it's presumably indexed — a ranking/embedding issue (the query embedding didn't score the right chunks highly enough) rather than a missing-content issue. | 2 unsupported claim(s) flagged by the judge: there is no document in this set that clearly gives a hard numeric day-count/week-count SLA; the passages shown do not include any numeric day/week values for SOP-0705, SOP-0710, and SOP-0711

**Suggested improvement:** Try a higher CORPUS_SEARCH_TOP_K / overfetch multiplier, or check whether this chunk's embedding is an outlier (e.g. a heading-like chunk crowding it out, as app.chat already guards against for pure heading chunks).

---
