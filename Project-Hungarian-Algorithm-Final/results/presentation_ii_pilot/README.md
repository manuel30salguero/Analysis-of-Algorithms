# Presentation II — preliminary experiment

This directory contains a new paired pilot experiment, separate from the archived Presentation I results. Original `lap::hungarian` behavior is retained; `lap::hungarian_free_first` prefers unmatched columns only among equal minimum-slack candidates. Both variants use deterministic increasing-index ordering within a tie class.

Run from the repository root:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j4
ctest --test-dir build --output-on-failure
./build/lap_optimization_pilot results/presentation_ii_pilot/pilot.csv
```

Four sizes (32, 128, 512, 1024), five original matrix families, three seeds for random families except at 1024 (one seed), one for deterministic families, three timed batches per method per matrix. All 38 matrix pairs were checked for exact objective equality and valid primal-dual certificates. Times are preliminary, not pinned to a CPU or directly comparable to October's timings; both variants were measured in the same current environment. The original tracking implementation still uses the original solver; optimized KITTI results have not been measured. The original result manifest and files refer to Presentation I and do not certify the changed sources. This is a pilot, not the final submission.
