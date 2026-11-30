# Presentation II: paired optimization experiment

November 30, 2026. The original index tie rule and the free-first rule were built in the same C++17 Release build. The tests check both variants against independent exhaustive enumeration on 2,946 core and 3,962 optional problems; the 28,134 and 7,966 checks include other invariants. Both CTest targets pass.

- `square.csv`: 126 matrices × 2 solvers × 3 repetitions. Five original families plus column ramp, dimensions 16 to 1024, five seeds per random family and one matrix per deterministic family. Counts and certificates computed outside timing; adaptive batch sizes target 2 ms. Method order alternates by seed. The first-delivery data and pilot are not pooled.
- `kitti.csv`: 7,987 pairs × 2 baseline metrics × 2 solvers. Both receive the same integer matrix and return equal certified costs. Projected links and objectives are checked before measurement. Time includes augmented matrix construction and the solver through the public API; three batches of 32 solves, order alternating by frame parity. `same_real_links` is 1 for every paired problem. Timing summary excludes empty–empty pairs. This final extension does not repeat the October sensitivity grid. This is not a full tracker evaluation.
- `square_summary.csv`, `square_instance_medians.csv`, `square_comparison.csv`, `scaling_fits.csv`, `kitti_summary.csv`: derived from raw records by `tools/analyze_optimization.py`.
- `optimization_runtime.pdf`, `optimization_operations.pdf`: reproducible plots.
- `environment.txt`, `build.log`, `ctest.log`, `assignment.log`, `tracking.log`, `square.log`, `kitti.log`, `source_sha256.txt`: build, test, environment and execution provenance. Source hashes include documentation-independent implementation and analysis files.

The same hardware name does not imply identical execution conditions. Timings are descriptive, not confidence intervals. Sanitizer evidence in the parent October directory is historical, not a rerun on this November version.
