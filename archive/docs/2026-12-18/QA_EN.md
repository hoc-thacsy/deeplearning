# Discussion guide • 10 minutes

The 12 slides allocate 900 seconds to the talk. Use roughly two minutes for each discussion topic.

## What does Qwen contribute?

On the development sample, disabling Qwen reduced Macro-F1 from 0.76340 to 0.73795 while compiler and execution evidence stayed fixed. Fifteen public predictions changed. Without public reference labels the direction of that change is unknown.

## Why keep LoRA as a comparison?

We trained 4,408,074 parameters, saved the adapters and classification head, then verified reloaded probabilities. LoRA trained on synthetic data achieved 0.32516 Macro-F1 on real examples. Combining labels with V7 by union produced 41 false positives. Intersection missed 18 labels. V7 alone performed better on the sample.

## What do the two audit findings establish?

The Task 3 input contains the exact Task 2 target for all 32 sample programs and none of the 328 public inputs. Matching the schemas would prevent leakage. The 0.90 ceiling follows from the local ten-label average on this sample. We recommend publishing the zero-denominator convention alongside support counts.

## How did V9 reach first place, and how strong is the evidence?

V9 removed two I/O labels on 328 public programs relative to V7 and gained 0.0019 Macro-F1. The 0.0119 gain against V8 also includes removing four hard-coding labels. A score of 0.3631 narrowly exceeded 0.3630 and yielded a mean rank of 2.00 at that time. Task 3 subsequently ranked fourth, bringing the mean to 2.33, tied with the leader. Resubmitting Task 3 V6 raised its score from 0.4611 to 0.4802, still below 0.4878. We remain second overall. All three improved synthetic programs share a base solution. Independent private evaluation remains essential.

**If asked about Armstrong numbers.** EX02 and Class03-Midterm-1 ask whether the sum of the digits raised to the number of digits equals the input. For 153 the exponent is three. For 1634 the exponent must change to four. V9 changes only deduplication diagnoses. See pages 12 and 13.

## Is the system ready to assign official grades?

Four of seven programs blocked by the P1 driver received more than one reference point. One interface mismatch may invalidate several scores. Instructors need evidence and an appeals process. Private performance remains unknown.
