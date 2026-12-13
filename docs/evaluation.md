# What the benchmarks measure

Run both suites from the repository root after installing the package.

```sh
python -m unittest discover -s tests -v
python -m benchmarks.run --size 1000 --runs 30
```

The second command reports JSON and exits nonzero on a scenario mismatch. It requires no network, random seed, external catalogue or credentials. See [the case generator](../benchmarks/cases.py) and [the evaluator](../benchmarks/run.py).

## Fixed decision suite

The 36 scenarios adapt an earlier MedInStock acceptance design to new, invented labels. Five look up an identifier, eight expect a fully specified label, ten require an ambiguous result, three require review and ten must abstain with no candidates. The test checks the status, the selected ID or its absence, and the expected unique candidate where specified. Ambiguity cases require at least two eligible rows. The fixture has eight rows and is designed to reveal incorrect conversions, incomplete combinations, spelling and form conflicts. No private benchmark rows are distributed.

## Structured search matrix

Each of 32 invented stems has **its own four-row index** containing two strengths, a different form and a near-name distractor. The same twelve patterns run on each index. They exercise an exact label, another strength, another form, an ingredient family, one edit, two edits, incompatible strength, incompatible form, a local French request, an English request, another French request and an unknown word sequence.

The matrix checks the entire candidate ID set and the selected ID, including explicit abstention for suggestions and sentences. A correct abstention counts as a passed contract. These 384 queries share templates and are correlated. A pass cannot establish a population-level success rate. The original application and this API use different decisions.

## Performance protocol

The timing index is separate. It contains generated eight-letter names with a shared prefix and a common ingredient. Construction excludes generation of the input dictionaries. Each query path has one warm-up followed by repeated wall-clock measurements of a fixed input. The output reports median and nearest-rank p95 in milliseconds. `near` intentionally stresses a dense bucket. The peak tracks Python allocations in a separate construction after the input is built. It excludes the input, native allocations and interpreter overhead.

For one development run on Windows x86-64 with CPython 3.14.5, 1,000 rows and 30 samples per path, the medians were 0.17 ms (exact), 30.68 ms (near) and 2.78 ms (unknown). Machine load affects these observations. Measure your own latency, memory and hold rate on authorized data. No clinical, field or national coverage study has been performed.
