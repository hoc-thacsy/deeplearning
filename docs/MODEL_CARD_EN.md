# Model card • Grading C++ and writing feedback in Vietnamese

**18 December 2026.** Research system for instructors. The unit of evaluation is one submission for one problem. The private test set remains unavailable. Grades and disciplinary decisions require independent review.

| Component | Function | Best public result |
|---|---|---:|
| Task 1 V2 | Six rubric dimensions, total 0–10, P1 prerequisite | QWK 0.8973 |
| Task 2 V7 | Ten error labels including the possibility of an empty set | Macro-F1 0.3612 |
| Task 3 V6 | Separate label model, levels 1–3, solution disclosure checks | 0.4802 |
| Task 2 V9 | Experimental test for dropped zeros and missing counts | Unsubmitted |

## System and comparisons

Ollama runs Qwen2.5-Coder 1.5B locally with structured output and a second classification pass when needed. GCC, isolated tests and UBSan supply evidence. Task 3 also uses 86 features, logistic regression and templates. Tasks 1 and 2 exclude feedback, Task 3 input labels and requested levels.

Comparisons include zero-shot Mistral 7B, retrieval of two training examples and Qwen2.5-Coder 0.5B with rank 8 LoRA on 24 layers, alpha 16, dropout 0.05, ten outputs, weighted BCE and threshold 0.5. We retain LoRA for comparison. Its predictions are excluded from the selected submission.

## Data and evaluation

The labeled sample covers two problem types in 32 programs. Public data covers six types in 328 programs. We kept 439 synthetic programs from 15 base solutions. Labels reflect intended mutations. LoRA V9 trains on synthetic data alone. The Task 3 label model also trains on the 32 real programs. Seed 42 is fixed. Training uses no public reference labels.

Mistral Macro-F1 was 0.07872 zero-shot and 0.16410 with retrieval. V7 achieved 0.76340 on the very examples used to develop the rules. Four missing problem types and one label without positive examples limit transfer. LoRA V9 achieved 0.32516 Macro-F1 and 0.44660 Micro-F1 on the sample. There were 157 optimizer updates and eight skipped steps due to gradient scaling. Reloaded probabilities matched within 0.00001. The adapter and classification head are stored locally at `runs/v9/controlled/adapter_head.safetensors` with SHA-256 `a14b95c215a2d64ced85448a4b3cfe81c9ca03525ed3664461dc2afabcd984fc`.

## Limits and safeguards

Two of six public problems lack comparison signs in three ranges. These problems cover 131 of 328 submissions. The system uses problem-specific definitions in joint_llm.py. Verify bounds and endpoint inclusion against the original statements before running a new batch.

- Reject unknown problem identifiers or feedback levels outside 1–3.
- Keep course data, student code, predictions and weights local. Run submissions only in Bubblewrap with resource limits.
- Missing functions, path assumptions, nondeterminism and prerequisite errors can distort grades. Instructors should review infrastructure failures, large discrepancies and possible solution disclosure. Competition inference runs automatically without per-submission edits.
- Demographic fairness remains unevaluated. Avoid reidentification. Monitor errors by problem type, compilation rate, empty label sets and feedback level.

## Environment

Two Xeon E5-2680 v4 CPUs, about 64 GiB RAM, RTX 2060 6 GiB, Windows and WSL Ubuntu 22.04. PyTorch 2.14.1+cu126, Transformers 4.52.4 and PEFT 0.21.3. [Reproduction commands and pinned versions](REPRODUCE.md). Training and inference API charges were USD 0. This excludes electricity, hardware and development tools.
