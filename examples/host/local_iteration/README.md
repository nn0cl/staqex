# Local one-qubit sweep and feedback

From the Staqex source distribution root, use Python 3.12 to run the three
reference groups. The JSON files contain raw bits, counts, expectation
estimates, interval widths, the last executed angle and the stopping reason.

```sh
python3.12 -m examples.host.local_iteration.run --seed 17 > seed-17.json
python3.12 -m examples.host.local_iteration.run --seed 41 > seed-41.json
python3.12 -m examples.host.local_iteration.run --seed 103 > seed-103.json
```

Use a new checkpoint path for each experiment. To reproduce interrupted
execution, stop after three trials and reopen the same checkpoint with the
same seed. Only one process should write a given checkpoint.

```sh
python3.12 -m examples.host.local_iteration.run --checkpoint r1.json --stop-after-trials 3
python3.12 -m examples.host.local_iteration.run --checkpoint r1.json --resume > resumed.json
```

Angles are in radians. Compare the measured estimate with cos(θ) and compare
the final estimate with 0.5. The reported half-width uses Hoeffding's bound
for a two-sided 95% simultaneous interval over at most 39 comparisons, under
independent sampling. A budget stop is distinct from convergence. The
checkpoint records the experiment identity and completed logical trials.
