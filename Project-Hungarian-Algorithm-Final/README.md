# Hungarian Algorithm: Theoretical and Empirical Analysis

**Manuel Elías Salguero Fernández**  
Analysis of Algorithms — Yachay Tech University

This project studies the **Hungarian Algorithm** for the linear assignment problem. The implementation is written in **C++17** and is analyzed in terms of correctness, complexity, runtime, memory, and solution quality.

The project also compares Hungarian with a global edge-sorting Greedy method and exhaustive search on small instances. A KITTI vehicle-association case study is included as an application of the assignment problem.

## Main findings

For dense square matrices, both Hungarian variants have best-case time $\Theta(n^2)$, worst-case time $\Theta(n^3)$, and auxiliary space $\Theta(n)$. Average time depends on the distribution of inputs. The free-column-priority rule preserves optimality and reduces inspections to $n^2$ on all-equal matrices, while the column-ramp family demonstrates that the cubic worst case remains.

Measured November results at n = 1024 (milliseconds, median of instance medians):

| Family | Original | Free-first | Speedup (original / free-first) |
|---|---:|---:|---:|
| Uniform | 46.247 | 65.463 | 0.71 |
| Planted diagonal | 2.385 | 2.657 | 0.90 |
| Near ties | 823.127 | 5.055 | 162.84 |
| All equal | 753.590 | 3.272 | 230.30 |
| Adversarial blocks | 2.861 | 3.597 | 0.80 |
| Column ramp | 767.254 | 1010.530 | 0.76 |

On 15,974 KITTI association problems across two baseline cost functions, both Hungarian variants return the same real links. The total inspection counts decrease by 58.34% (center distance) and 58.63% (IoU). These are case-study results, not a universal guarantee of identical assignments. The free-first tie preference also has a precedent in [SciPy's shortest augmenting path solver](https://github.com/scipy/scipy/blob/v1.14.1/scipy/optimize/rectangular_lsap/rectangular_lsap.cpp); the contribution here is its analysis, implementation and empirical evaluation in this solver.

## What is included

- Hungarian Algorithm implementation in C++17
- Greedy assignment baseline
- Exhaustive search for small instances
- Square and rectangular assignment
- Correctness and certificate checks
- Runtime, operation-count, and memory experiments
- Synthetic matrix families
- KITTI tracking training labels used in the case study
- CSV results and validation logs

## Build

Using Make:

```bash
make -j2
make test
```

Using CMake:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
ctest --test-dir build --output-on-failure
```

The recorded experiments used C++17 with:

```text
-O3 -DNDEBUG -std=c++17 -Wall -Wextra -Wpedantic
```

## Small example

The matrix in `data/example_matrix.txt` is

```text
3 3
4 1 3
2 0 5
3 2 2
```

The Hungarian Algorithm returns total cost **5**, while the Greedy baseline returns **6**.

Run it with:

```bash
./build/lap_main data/example_matrix.txt
```

## Baseline experiments (October 2026)

The synthetic experiments use five matrix families:

- uniform random
- planted diagonal
- near ties
- all equal
- adversarial blocks

The project measures runtime, reduced-cost inspections, solution gaps, rectangular behavior, and memory usage.

Python is used only to automate repeated runs, read the CSV outputs, summarize results, and generate figures. The assignment algorithms, matrix generation, validation, and timed solver code are implemented in C++.

To reproduce the experiments:

```bash
python3 tools/run_experiments.py \
  --kitti-labels data/kitti/training/label_02 \
  --out results/reproduction \
  --compiler g++ \
  --build-flags='-O3 -DNDEBUG -std=c++17 -Wall -Wextra -Wpedantic'

python3 tools/analyze_results.py --results results/reproduction
python3 tools/analyze_kitti.py --results results/reproduction
```

Python analysis dependencies are listed in `requirements-analysis.txt`.

## KITTI case study

The repository includes the KITTI Object Tracking **training labels** used in the project:

```text
data/kitti/training/label_02/0000.txt
...
data/kitti/training/label_02/0020.txt
```

The original downloaded archive is also included at:

```text
data/kitti/data_tracking_label_2.zip
```

Only objects of class `Car` are used. Bounding-box geometry constructs the assignment costs; track IDs are inspected only after Hungarian and Greedy produce their assignments so that identity correctness can be evaluated.

The experiment is a consecutive-frame association study using annotated boxes. It is **not** a complete tracking system and is not an official KITTI leaderboard submission.

The main KITTI result is that Hungarian gives better aggregate association accuracy for the declared costs, while some individual frame pairs show that a lower geometric assignment cost does not necessarily imply a better semantic identity match.

See `data/README.md` and `docs/KITTI_PROTOCOL.json` for the dataset and experiment details.

## Project structure

| Path | Purpose |
|---|---|
| `include/` | C++ headers |
| `src/` | Hungarian, Greedy, exhaustive search, benchmarks, and KITTI experiment |
| `tests/` | Correctness and edge-case tests |
| `tools/` | Experiment automation and result analysis |
| `results/` | Raw/derived CSVs, environment metadata, and validation logs |
| `data/` | Example matrix and KITTI labels used in the case study |
| `docs/` | KITTI protocol, results schema, and figure mapping |
| `figures/` | Exact vector PDFs used in the final report, including supplementary sequence plot |

## Main conclusion

The Hungarian Algorithm guarantees a minimum-cost assignment for the supplied cost matrix. The experiments also show that this guarantee concerns the **numerical objective**: if the cost model does not fully represent semantic identity, minimum assignment cost alone does not guarantee the best real-world association.

## Free-column-priority extension (November 30, 2026)

`lap::hungarian()` preserves the original index-based rule. `lap::hungarian_free_first()` chooses a free column among equal minimum-slack candidates, breaking remaining ties by index. The same primal-dual certificate applies. `tracking::associate(..., "free_first")` exposes the new solver to the association case study. No additional workspace arrays are required.

The November paired experiments are isolated from the October data. In `results/presentation_ii/`, 126 square matrices (six families, seven sizes, five seeds for each random family) yield 756 timing rows; `kitti.csv` contains 31,948 rows for the two variants and two baseline metrics across 7,987 consecutive pairs. All paired objectives agree and certificates pass. The optimized rule has quadratic inspections on all-equal inputs but cubic inspections on `column_ramp` ($c_{ij}=j-1$). It is not uniformly faster. Read the CSV summaries for exact results.

To reproduce the November run without overwriting the delivered data:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
ctest --test-dir build --output-on-failure
mkdir -p results/reproduction_ii
# On Linux, optionally prefix the following two commands with taskset -c <allowed CPU>.
./build/lap_optimization_final results/reproduction_ii/square.csv
./build/lap_optimization_kitti data/kitti/training/label_02 results/reproduction_ii/kitti.csv
python3 tools/analyze_optimization.py --results results/reproduction_ii
```

Both benchmark executables check certificates before timing. The Python script validates paired fingerprints and objective equality and produces summaries and vector PDFs. Timings vary by machine; operation counts are deterministic. The original October files and hashes in `results/` describe the historical October sources; they are not hashes or measurements of this updated source tree. The November source manifest, environment, and test logs live in `results/presentation_ii/`. The pilot is retained as historical evidence, not pooled with the final run.

## Report figures

The nine PDFs under `figures/` are the exact figures in the final Overleaf source package (eight plots in the paper plus the supplementary KITTI sequence plot). The original experimental plots remain in their historical folders. To regenerate the report-style figures from the archived CSVs without overwriting the supplied PDFs:

```bash
python -m pip install -r requirements-analysis.txt
python tools/plot_report_figures.py --out figures_regenerated
```

See [docs/REPORT_FIGURES.md](docs/REPORT_FIGURES.md). Plot rendering may differ slightly by software version; the original PDF assets are preserved. The new plotting script is a presentation-stage addition and does not alter the historical benchmark source manifest or any raw CSV.
