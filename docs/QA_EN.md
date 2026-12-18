# Discussion guide • 10 minutes

The 12 slides allocate 900 seconds to the talk. Use roughly two minutes for each discussion topic.

## What does Qwen contribute?

On the development sample, disabling Qwen reduced Macro-F1 from 0.76340 to 0.73795 while compiler and execution evidence stayed fixed. Fifteen public predictions changed. Without public reference labels the direction of that change is unknown.

## Why keep LoRA as a comparison?

We trained 4,408,074 parameters, saved the adapters and classification head, then verified reloaded probabilities. LoRA trained on synthetic data achieved 0.32516 Macro-F1 on real examples. Combining labels with V7 by union produced 41 false positives. Intersection missed 18 labels. V7 alone performed better on the sample.

## What do the two audit findings establish?

The Task 3 input contains the exact Task 2 target for all 32 sample programs and none of the 328 public inputs. Matching the schemas would prevent leakage. The 0.90 ceiling follows from the local ten-label average on this sample. We recommend publishing the zero-denominator convention alongside support counts.

## Why hold back V9?

The three improved synthetic programs share one base solution. After excluding the group, scores tie on 398 examples. No labeled real program covers deduplication. We need independent examples of this type.

## Is the system ready to assign official grades?

Four of seven programs blocked by the P1 driver received more than one reference point. One interface mismatch may invalidate several scores. Instructors need evidence and an appeals process. Private performance remains unknown.
