# How a label reaches a decision

1. `corpus.py` validates an entire local snapshot and constructs frozen products and ingredients. The caller chooses a snapshot per market. No global catalogue, query cache or background task exists.
2. `normalization.py` folds a limited Latin character set and parses up to 256 characters. It recognises a closed set of sentence frames and forms. Strengths use rational numbers, with independent mass, activity, percentage and denominator fields.
3. `search.py` indexes exact brand, ingredient and alias names. A multi-ingredient request must bind one-to-one and cover the entire composition regardless of order. An exact name prevents spelling fallback even when the requested strength conflicts.
4. If no exact name exists, a single word of at least six letters can produce suggestions for single-ingredient products. A banded optimal string alignment distance counts adjacent swaps as one edit. Both words must have at least eight characters for a second edit. The length index and disjoint substring filter reduce comparisons. Alias-only spellings and combinations are excluded from the spelling vocabulary.
5. Explicit conflicts remove candidates before scoring. The identity contributes 60 points for a canonical name, 55 for a synonym and 40 minus 5 per edit for spelling. Matching form adds 10 and complete matching strengths add 20. Direct IDs score 100. Ties sort by stable ID. No threshold resolves an ambiguity.
6. `Result` reports eligible candidates, rejected IDs, reasons and pre-limit counts. A unique fully specified exact name or declared synonym can identify a row. Spelling suggestions, recognised sentences and incomplete evidence stay in review. Downstream software must enforce human oversight independently.

## Cost and limits

Construction scales with the number of labels and aliases. Exact lookup inspects the postings for the name. A common ingredient can have many postings. Approximate lookup scans length buckets and can be much slower on dense vocabularies. `limit` bounds output only. Measure representative workloads and use `fuzzy=False` for a predictable first pass.

The index assumes trusted, curated input. It cannot detect inaccurate labels, missing market variants or malicious aliases. This version has no clinical knowledge model, no drug interaction checking, no prescription interpretation, no verification of legal status and no stock interface. Queries are processed in memory. Standard input, shell history, diagnostics and returned IDs may still disclose information in a host application.

Use [the data guide](catalogues.md) to decide which records can be represented. The separate BDPM staging reader does not enter the query path.
