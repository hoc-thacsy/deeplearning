# Grading C++ with language models and tests
> Trương Long  /  Large Language Model course  /  18 December 2026

The system is currently second of seven on the public leaderboard on 18 December 2026. Both leading entries have a mean rank of 2.33. Task 2 V9 leads with 0.3631 Macro-F1, 0.0001 above the next score. The private set will determine official ranks.

## Research question
A program prints a single zero. Did it forget to print the number of elements, or did it discard every zero in its input? This project studies how controlled tests help distinguish competing explanations for the same output. The system combines local language model predictions with observations from isolated execution of C++11 programs.

| Task | Version on leaderboard | Public result | Rank |
|---|---|---|---:|
| Grading six dimensions | V4 | QWK 0.8991 | 2 |
| Classifying ten error types | V9 | Macro-F1 0.3631 | 1 |
| Feedback in Vietnamese | V6 | Score 0.4802 | 4 |

## Main findings
Resubmitting Task 3 V6 at 17:08 recovered 0.0191 points over V7. Both scores fell below 0.4878, leaving the mean rank at (2 + 1 + 4) / 3 = 2.33. The leader achieved (1 + 5 + 1) / 3 = 2.33. The assignment gives no tie-break rule. With other scores unchanged, exceeding 0.4878 in Task 3 would bring the mean rank to 2.00.

On 32 labeled examples, retrieval raised Mistral's Macro-F1 from 0.07872 to 0.16410. LoRA fine-tuning of Qwen 0.5B reached 0.32516. Combining rules, Qwen 1.5B and execution evidence achieved 0.76340. Refining rules on these same examples favors the hybrid system. Four of six public problem types have no real labeled examples.

---
# The sample covers only two problem types
> Four types absent from the sample account for 239 of the 328 public submissions.

Each submission ID links three JSON records to one C++ file. The audit checks that IDs are unique, problem identifiers and paths agree across tasks, and labels and rubric values are valid. All 32 reference totals equal the sum of the six dimensions. The mean grade is 5.34 and the median is 7. Twelve of 32 grades fall in the 0–2 range, 18 in the 7–10 range and only two in the 3–6 range.

| Problem type | Labeled | Public | Key behavior |
|---|---:|---:|---|
| Armstrong numbers | 17 | 58 | Digits and powers |
| List of generals | 15 | 31 | CSV parsing and pointers |
| Name combination | 0 | 73 | Prefixes and lexical order |
| Deduplication | 0 | 73 | Counting and order |
| Search tree | 0 | 43 | Ordering and deletion |
| List of battles | 0 | 50 | Nested data and filtering |

## Input quality
Median program length is 56 lines in the sample and 44 in the public set. Two public files are empty, two contain only comments, and one nonempty program has an extra copy. After normalizing text input, we found no exact nonempty match across the splits. Identical code alone cannot establish misconduct.

## Missing comparisons in two public problems
We searched math expressions for two numeric bounds separated from a variable by whitespace alone. Three ranges lack comparison operators across two of six public problems, covering 58 Armstrong and 73 deduplication submissions (131/328, or 39.9%). The sample Armstrong statement specifies 1 ≤ n ≤ 10⁹. The public version retains only the three operands. These counts measure exposure to ambiguous text. The effect on scores is unknown. Store bounds and inclusivity in structured fields and compare exported formulas against the original statement.

## Implications for evaluation
None of the 360 Task 2 records includes usable compiler logs or test reports. We collected evidence through isolated execution. A random split of 32 submissions cannot measure transfer to the four types that make up 72.9% of public data. Future evaluations should hold out entire problems and report coverage by type.

---
# Preventing label leakage across tasks
> The sample contains the Task 2 answer in the input to Task 3 on all 32 submissions.

## A difference in the input schema
We joined records by ID and compared label sets independently of order. The taxonomy_error field in the Task 3 sample input matches the complete Task 2 target. The field is absent from the public inputs. A shared model receiving the entire Task 3 record would have privileged information during sample evaluation.

| Audit | Sample | Public |
|---|---:|---:|
| Task 3 input includes error labels | 32/32 | 0/328 |
| Label set equals the Task 2 target | 32/32 | No reference labels |
| Requested levels match by public ID | N/A | 328/328 |

Copying this field on the sample would yield 100% exact set accuracy and a Micro-F1 of 1.00 without reading any code. This counterfactual is a leakage check. Our predictor excludes that field.

## Mitigation and verification
We separate feature extraction from evaluation. Tasks 1 and 2 receive code, the problem statement, tool observations and model outputs. Task 3 receives the requested level after the first two predictions. Reference feedback is reserved for evaluation. We recommend distributing a sample with the same input schema as the public set, storing instructional labels separately and automatically testing an allowlist of input fields.

The level file has 700 IDs. Of these, 328 match the public set and 372 fall outside the current evaluation. We do not generate predictions for the extra IDs or assume they belong to the private set. All 328 matched levels agree with the Task 3 JSON.

---
# How one rare error changes the conclusion
> With the local scoring convention, exact reproduction of all sample labels earns a Macro-F1 of 0.90.

## Sensitivity to label frequency
Of 32 submissions, four have no labels, 16 have one, 11 have two and one has three. There are 41 positive assignments. Edge case has no positive examples. The local scorer averages over ten labels and assigns zero when the F1 denominator is zero.

| Label | Positives | Label | Positives |
|---|---:|---|---:|
| Logic | 12 | Function | 5 |
| Compilation | 6 | Algorithm | 4 |
| Loop | 6 | Hard-coding | 3 |
| Input/output | 2 | Style | 2 |
| Array/string | 1 | Edge case | 0 |

For each label, F1 equals 2TP / (2TP + FP + FN). Starting from perfect predictions, we remove one true assignment at a time. Missing the only array/string example reduces Macro-F1 from 0.90000 to 0.80000. Missing one logic example reduces it to 0.89565. Micro-F1 is 0.98765 in both cases. The two Macro-F1 penalties differ by a factor of 23.

## Complementary reporting
Keep the required Macro-F1 and report support, Micro-F1, false positives and false negatives. Also average over labels with positive support, fixing the set from references before inspecting predictions. Report false positives for unsupported labels separately. The perfect control scores 1.00 over the nine supported labels. The server scorer is unavailable, so its zero-denominator convention remains unverified.

---
# From source code to grading evidence
> A failed execution establishes a symptom. Assigning a cause takes additional evidence.

## Automation and isolation
We retain original code for GCC compilation under C++11 and remove comments from the model input. Single-question programs are linked and run through standard input and output. Multi-question submissions undergo syntax checks and run with function-specific test drivers. Bubblewrap isolates processes with networking disabled. Resource limits bound CPU time, memory and output size. If isolation fails, the system stops.

| Source | Evidence | Limitation |
|---|---|---|
| GCC and warnings | Syntax, signatures, types | Warnings can be harmless |
| Controlled executions | Values, order, counts | Limited test coverage |
| UBSan | Indexing, overflow, missing returns | May affect behavior |
| Local Qwen | Rubric estimates, suggested causes | May misread intent |

## Prerequisite scoring
For multi-question problems, P1 reads a file. The system checks record count, names, order and individual fields. If P1 fails, dependent questions receive no credit and the maximum total is one. For diagnosis, separate drivers may still call P2–P4 on synthetic data. Those results do not restore dependent credit. Once P1 passes, P1–P4 carry weights of 1, 4, 2 and 3. Missing functions earn zero. V2 grants 65% partial credit for incorrect implementations, capped at 15% for crashes or timeouts. The rounded total maps to six dimensions through a table in evidence.py. These partial-credit rules are our estimates. If a driver cannot invoke the interface, the uncertainty must be recorded separately.

## Reproduction
Intermediate artifacts are keyed by content or version. The reproduction command recomputes all three outputs from stored observations and verifies IDs, totals and SHA-256 digests. Previously scored prediction files are excluded from the inputs to this reconstruction.

---
# Approach 1 • Prompting local models
> Two retrieved examples helped Mistral find more errors and increased false positives.

## Two prompt designs
Qwen2.5-Coder 1.5B receives the problem statement and cleaned code. Structured JSON contains six rubric scores and a primary cause. For ambiguous cases a second pass also receives observations and selects a cause from a problem-specific list. The selected system combines these predictions with execution evidence.

A separate Mistral 7B experiment makes ten binary decisions. Its prompt includes up to 1,800 characters of the statement, 3,500 characters of code, an evidence summary and label definitions. A JSON schema constrains the response. Temperature is zero and the seed is 42.

| On 32 examples | Macro-F1 | Micro-F1 | FP | FN |
|---|---:|---:|---:|---:|
| Mistral zero-shot | 0.07872 | 0.10345 | 14 | 38 |
| Mistral with retrieval | 0.16410 | 0.34667 | 21 | 28 |

## Retrieval boundaries
Four folds account for code groups and problem types. Each submission retrieves examples only from the other three folds. We choose the two closest examples by the sum of absolute differences over evidence features. Their summaries and labels enter the prompt. The comparison checks all 64 prompt hashes before using cached responses.

Retrieval prevented ten missed assignments and added seven false positives. Both methods predicted the entire label set correctly on only four of 32 programs. Decisions about deployment should consider both per-program accuracy and label-level performance.

---
# Approach 2 • Fine-tuning Qwen with LoRA
> Training adapted 4,408,074 parameters in the adapters and classification head on a 6 GiB GPU.

## Training data
We wrote 15 base programs for six types of problems and applied single and paired mutations. Verification retained 439 of 461 programs, including 15 originals, 127 single mutations and 297 pairs. Labels encode the intended effect of a mutation. In 55 of 297 paired cases, observations matched a single mutation of the same base program. The second label therefore lacks independent behavioral evidence in some examples.

## Architecture and optimization
Qwen2.5-Coder 0.5B receives a test summary and code, truncated to 768 tokens. We average hidden states over real tokens, apply a linear projection to ten logits and use a sigmoid for each label. LoRA adapts the q, k, v, o, gate, up and down projections in 24 layers. Base weights remain frozen.

| Parameter | Value |
|---|---|
| Rank, alpha, dropout | 8 / 16 / 0.05 |
| Weighted binary cross-entropy | Positive weight capped at 8 |
| AdamW learning rate | 0.0002 with 20 warm-up steps |
| Batch / microbatch | 8 / 2 with gradient accumulation |
| Epochs, seed, decision threshold | 3 / 42 / 0.5 |

V9 updates weights on the 439 synthetic programs alone. Real examples indirectly influenced the generator and label definitions during development. We save the adapters and classification head, initialize another model and compare probabilities on all 32 real examples before and after loading with a tolerance of 0.00001.

---
# Comparison and ablation
> The same 32 programs were evaluated throughout. Access to reference labels varied during development.

| Configuration | Macro-F1 | Micro-F1 | Exact sets |
|---|---:|---:|---:|
| Mistral zero-shot | 0.07872 | 0.10345 | 4 |
| Mistral out-of-fold retrieval | 0.16410 | 0.34667 | 4 |
| LoRA V9, synthetic training only | 0.32516 | 0.44660 | 3 |
| V7 rules without Qwen | 0.73795 | 0.81395 | 21 |
| V7 rules with Qwen | 0.76340 | 0.84091 | 21 |

## Contribution of the language model
We disabled Qwen outputs and second-pass decisions while holding compiler and execution evidence fixed. Misses increased from four to six. False positives remained at ten. Both systems matched all labels for 21 programs. Predictions changed on 15 of 328 public examples. Without the reference labels the direction of the score change is unknown.

## When models and rules disagree
LoRA V9 made 39 false positive and 18 false negative assignments. The union of V7 and LoRA achieved 0.56255 Macro-F1 with 41 false positives and four misses. The intersection achieved 0.42773 with eight false positives and 18 misses. Both scored below V7. LoRA V9 is a separate, reloadable research baseline. The submitted Task 2 V9 extends V7 with a testing rule and excludes LoRA predictions.

## Scope of the comparison
The rules were refined on these 32 examples, which favors them in this comparison. Mistral retrieval has access to real training examples. LoRA learns from synthetic labels. An independent validation set is needed to compare generalization to new problems.

---
# Task 1 • Grading errors by problem type
> Five of the six V2 errors of at least three points occurred on linked-list submissions.

Task 1 uses quadratic weighted kappa on totals from zero to ten. The disagreement penalty grows with squared distance. Mean absolute error measures the gap in grade points. Compilation, input/output, logic, edge cases, complexity and code quality have maxima of 1, 1, 4, 2, 1 and 1 respectively.

| Sample configuration | Count | QWK | MAE | Gap ≥ 3 |
|---|---:|---:|---:|---:|
| Direct Qwen, all types | 32 | 0.0309 | 3.3438 | 16 |
| V2, all types | 32 | 0.7678 | 1.1562 | 6 |
| V2, Armstrong | 17 | 0.8421 | 0.6471 | 1 |
| V2, list of generals | 15 | 0.6555 | 1.7333 | 5 |

## Risk in prerequisite checks
Our driver blocked seven sample submissions at P1. Four received reference totals above one. Possible explanations include a disagreement about the calling convention, CSV formatting or partial credit. The observations do not establish annotation errors. We retain the specified prerequisite and recommend distributing an official driver with several scored examples.

## A change that reduced the public score
V3 measured the growth of basic block execution counts as input size doubled. For sizes of 256, 512, 1024 and 2048, ratios consistently at or above 3.5 suggest quadratic growth. Ratios consistently at or below 2.5 suggest linear growth. Ambiguous cases retain V2. Penalizing complexity on 21 deduplication programs reduced exact agreement on that dimension from 0.8720 to 0.8079. QWK fell from 0.8973 to 0.8935. Accurate growth estimates can still produce incorrect grades if the rubric accepts quadratic solutions within the given input bounds.

---
# Task 2 • Testing competing explanations
> V8 added four labels. V9 returns to V7 and tests a separate hypothesis about numeric output.

| Version | Main change | Public Macro-F1 |
|---|---|---:|
| V1 → V3 | Warnings and runtime checks | 0.3125 → 0.3484 |
| V5 | Rules plus logistic regression | 0.3304 |
| V6 → V7 | Separate empty functions from execution failures | 0.3523 → 0.3612 |
| V8 | Detect more fixed CSV file names | 0.3512 |
| V9 | Check for dropped zeros during deduplication | 0.3631 |

## A mismatch in the V8 evaluation
The local improvement came from five synthetic programs that read at most 20 rows. All four public changes came from the CSV filename rule, which changed no predictions on either the 32 real examples or the 439 synthetic programs. Public Micro-F1 fell from 0.4852 to 0.4822. An aggregate score had concealed the lack of validation for a syntax-based decision.

## V9 tests two explanations
On an all-zero input a single output of zero might look like a list missing its count. A program that drops zero may also be reporting a count of zero correctly. We create 18 positive sequences and replace their minimum value with zero, keeping the number of distinct values fixed. We remove the input/output label only when the count structure is valid across all 36 cases and separate evidence shows the program drops zero.

The initial filter requires a deduplication submission with an input/output label, a strict majority of correct detailed checks and evidence of both missing and incorrect counts. Only correct, missing count, incorrect count and bounds outcomes are allowed at that stage. Execution failures or other mismatches in the new tests preserve the original prediction.

The two affected programs produced 32 exact and four dropped-zero outputs, and 18 exact and 18 dropped-zero outputs respectively. V9 kept every other label. Page 13 examines the observed score change and its limitations.

---
# Task 3 • Controlling the amount of help
> Feedback should identify observed behavior and avoid revealing a solution at lower assistance levels.

The system predicts its own labels using rules and one-vs-rest logistic regression on 86 features. Training uses 32 real submissions and 439 synthetic programs with triple weight for real examples. Features are standardized on the training set. We average probabilities and rule decisions, apply a threshold of 0.4 and exclude the edge case label in this configuration. Templates receive the diagnosis and requested level.

| Level | Sample | Public | Intended help |
|---|---:|---:|---|
| 1 | 4 | 115 | Gentle hint without a solution |
| 2 | 18 | 163 | Identify the symptom and location |
| 3 | 10 | 50 | Add a focused repair suggestion |

## Version comparison
V4 scored 0.4771. V5 modified 202 comments and removed 103 label assignments. Its score fell to 0.2835. Changing both factors together prevents attribution to either one alone. V6 kept the V4 labels, preserved all 278 comments at levels 1 and 2, and edited 32 level 3 comments. Its score reached 0.4802.

## An illustrative example written for this report
When a program loses zeros, a level 1 hint might read “Try adding a case with a special value.” Level 2 explains “The distinct count is too low when the sequence contains zero.” Level 3 adds “Trace the marker state when zero appears for the first time.” These English translations illustrate the change in specificity. The system delivers feedback in Vietnamese.

A filter checks structure and possible code disclosure. Two independent reviewers should assess correctness, educational usefulness and agreement on a sample stratified by level.

---
# Where does the Armstrong problem appear?
> EX02 in the sample and Class03-Midterm-1 in the public release both ask students to recognize Armstrong numbers.

## Assignment context
The course project is to build an automated grading system. Each dataset includes an exams.json file containing the programming problems students solved. Armstrong accounts for 17 sample and 58 public submissions. Both versions ask for an integer input and True or False output. Both prohibit calling pow.

## Definition and examples
Let n be a positive integer with d decimal digits. Raise each digit to the power d and add the results. If the sum equals n, then n is an Armstrong number. The exponent depends on the number of digits.

| Input | Calculation | Output |
|---|---|---|
| 153 | 1³ + 5³ + 3³ = 1 + 125 + 27 = 153 | True |
| 123 | 1³ + 2³ + 3³ = 1 + 8 + 27 = 36 | False |
| 1634 | 1⁴ + 6⁴ + 3⁴ + 4⁴ = 1634 | True |

## Turning a definition into a diagnosis
The base suite in probe_cpp.py generates 28 tests and independently computes the expected answers using integer arithmetic. A program that always cubes each digit can still classify 153 and 123 correctly. For 1634 it computes 1 + 216 + 27 + 64 = 308. A four-digit test exposes this discrepancy. The system checks presentation, numerical behavior and signs of pow usage separately. This example was constructed to illustrate the test design.

## Errors on real programs
On the 17 sample Armstrong submissions, Task 1 V2 had a mean absolute error of 0.6471 points. Task 2 matched all labels on 8/17 programs, adding eight spurious labels and missing four, including two loop errors. On linked lists, 13/15 label sets matched. An incorrect Boolean output alone cannot distinguish a digit-counting mistake from a loop condition or power calculation error. Diagnosing the cause calls for separate tests of these hypotheses.

---
# From two label changes to first place
> V9 exceeded V7 by 0.0019 Macro-F1 and V8 by 0.0119 on the public leaderboard.

## Matching three submissions by ID
Each file has 328 submissions. The same 85 submissions have empty label sets across versions. Each program may receive multiple labels. The counts below come from local files and the public scores come from the submitter's leaderboard screenshots.

| Version | Assignments | I/O | Hard-coding | Macro-F1 | Micro-F1 |
|---|---:|---:|---:|---:|---:|
| V7 | 374 | 24 | 11 | 0.3612 | 0.4852 |
| V8 | 378 | 24 | 15 | 0.3512 | 0.4822 |
| V9 | 372 | 22 | 11 | 0.3631 | 0.4867 |

## Choosing the right comparison
V9 differs from V8 on six programs. It removes four hard-coding labels and two input/output labels. Against V7 only the two input/output assignments change. The 0.0019 difference isolates the observed effect of that decision. Micro-F1 rose by 0.0015 over V7 and 0.0045 over V8. Program-level references remain unavailable.

## A worked example of the V9 decision
For [31, 32, 31], the expected output is “2 31 32”. Replacing every 31 with zero changes the expected output to “2 0 32”. If the program prints “1 32”, the count agrees with the number of values printed, but zero is missing. When the paired tests confirm this pattern, V9 removes the input/output label and preserves the other diagnoses.

## Robustness of the improvement
On 439 synthetic programs, Macro-F1 rose from 0.64856 to 0.65039. All three improved variants share a base program. Removing its entire group leaves 398 programs and identical scores of 0.65058. Both systems score 0.76340 on the 32 real examples, which exclude deduplication. The public result adds evidence on the development set. A small margin and repeated submissions warrant independent evaluation on the private set.

---
# Public results of the two follow-up tests
> Task 1 V4 reached a new personal best of 0.8991. Task 3 V7 scored 0.4611, down 0.0191 from V6.

## Task 3 V7 • Level 2 compiler diagnoses
V6 sometimes repeated the line number when quoting GCC and explaining the cause. V7 keeps the filtered diagnostic, mentions the line once and adds the relevant P1–P4 location when the function body can be identified. All 328 label sets, 115 level 1 comments and 50 level 3 comments remain unchanged. Of 163 level 2 comments, 57 changed and 25 now include the problem part.

| Level 2 measurement | V6 | V7 |
|---|---:|---:|
| Public comments repeating a line number | 60 | 3 |
| Mean words on public data | 40.23 | 36.89 |
| Word-set F1 on 18 sample submissions | 0.26005 | 0.26268 |

For each held-out type, the label model trained on the other type and synthetic programs. Only three sample comments changed. Word-set F1 rose by 0.00263 while the public score fell by 0.0191. Word overlap alone is insufficient for selection. We can localize the edits to 57 comments. The separate effects of shortening text and adding locations remain unknown. Future tests should vary one factor at a time. We retain V6.

## Task 1 V4 • Isolated function tests after P1
The original harness left eight of 45 public functions unmeasured. Adapting member references in the test driver to close spellings suggested by GCC allowed seven more functions to run. Student source files stayed unchanged. Two functions passed all five cases, increasing predicted totals from 3 to 6 and from 3 to 5. All P1 blocks remain in force. V4 and V2 both achieved 0.7678 QWK on the 32 labeled examples.

V4 gained 0.0018 over V2 at 0.8973. The gain of 0.0056 over V3 at 0.8935 also includes reversing its complexity adjustment. V4 remains second, trailing 0.9286 by 0.0295. MAE fell from 0.9939 for V2 to 0.9848. The largest exact-match gaps to first place concern complexity (0.0732) and edge cases (0.0488). Individual scores remain unavailable.

---
# Cost, reproducibility and limits of use
> At 17:08 the public leaderboard showed our best observed versions for all three tasks, V4, V9 and V6.

## Environment and cost
The machine has two Xeon E5-2680 v4 CPUs, about 64 GiB RAM and an RTX 2060 with 6 GiB. It runs Windows and WSL Ubuntu 22.04 with PyTorch 2.14.1+cu126, Transformers 4.52.4 and PEFT 0.21.3. Ollama serves local prompts. The 64 cached Mistral calls took 916.9 seconds in total. Commercial API charges for training and inference were USD 0. Electricity, equipment depreciation and development tools are excluded.

The first run achieved 0.29899 Macro-F1 and raised a scheduler warning. After correcting the schedule and enabling deterministic algorithms, the controlled run achieved 0.32516. Training took 393.7 seconds and peaked at 2,372 MiB allocated memory. There were 157 optimizer updates and eight steps skipped by gradient scaling. We verified probability agreement after reloading. One pass over 360 programs after loading took 19.33 seconds, excluding compilation and initial evidence collection.

## Reproduction and deployment
Run .\src\scripts\run_project.ps1 -BestPublic from the project root. With the available data and checked caches, all three outputs match the best artifacts byte for byte. The private test set is unavailable. See docs/REPRODUCE.md for model versions, hashes and installation commands. Course data, checkpoints and predictions remain local.

Use this system to assist instructors. A single P1 failure can distort several grades. Four problem types lack labeled examples and rare labels make metrics unstable. A deployment needs an appeals process, explanations and access controls. Competition inference runs without manual changes to individual submissions.

## Sources and assistance
We used the assignment, course data, submitted leaderboard screenshots, project code and outputs from eda_v9.py, compare_v9.py, finetune_v9.py and task2_v9.py. OpenAI Codex assisted with code review, testing, experiments, analysis and documentation. Project logs record Claude's assistance with earlier experiments and critique.
