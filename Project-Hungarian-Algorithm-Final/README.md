
# Hungarian Algorithm Project

**Manuel Elías Salguero Fernández**  
Analysis of Algorithms — Yachay Tech University

This project presents a theoretical and empirical analysis of the **Hungarian Algorithm** for the linear assignment problem. The implementation is written in **C++17** and is analyzed in terms of correctness, complexity, runtime, memory, and solution quality.

The project compares Hungarian with a global edge-sorting Greedy method and exhaustive search on small instances. It also evaluates a free-column-priority strategy to improve computational efficiency while preserving optimality.

A KITTI vehicle-association case study is included as an application of the assignment problem.

## What is included

- Original and optimized Hungarian Algorithm implementations
- Greedy assignment baseline
- Exhaustive search for small instances
- Square and rectangular assignment
- Correctness and optimality checks
- Runtime, operation-count, and memory experiments
- Six synthetic matrix families
- KITTI vehicle-association experiments
- Experimental figures, CSV results, and validation logs

## Build

Using CMake:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
ctest --test-dir build --output-on-failure
```

## Small example

Consider the following cost matrix:

```text
4 1 3
2 0 5
3 2 2
```

The Hungarian Algorithm returns a minimum total cost of **5**, while the Greedy method returns **6**.

Run the example with:

```bash
./build/lap_main data/example_matrix.txt
```

## Experiments

The experimental analysis considers six matrix families:

- Uniform random
- Planted diagonal
- Near ties
- All equal
- Adversarial blocks
- Column ramp

The experiments evaluate computational efficiency, memory usage, and solution quality.

Python is used for experiment automation, data analysis, and visualization. The assignment algorithms are implemented in C++.

## Free-column-priority optimization

The modified implementation prioritizes free columns among candidates with equal minimum slack.

This strategy preserves optimality and reduces computational work on all-equal matrices from $\Theta(n^3)$ to $\Theta(n^2)$.

For matrices of dimension 1024, the measured speedups reach approximately:

- **230 times** for equal costs.
- **163 times** for nearly equal costs.

However, the general worst-case complexity remains $\Theta(n^3)$, and the modified implementation is not faster for every cost family.

## KITTI case study

The vehicle-association experiments use the [KITTI Object Tracking dataset](https://www.cvlibs.net/datasets/kitti/eval_tracking.php).

Two cost functions are considered:

- Center distance
- Intersection over Union (IoU)

Both Hungarian variants produce identical real associations across the 15,974 evaluated assignment problems, while free-column priority reduces reduced-cost inspections by approximately 58%.

The experiment focuses on consecutive-frame vehicle association rather than a complete tracking system.

## Project structure

| Path | Description |
|---|---|
| `include/` | C++ header files |
| `src/` | Algorithm implementations |
| `tests/` | Correctness tests |
| `tools/` | Experiment automation and analysis |
| `results/` | Experimental results |
| `data/` | Example matrices and KITTI annotations |
| `docs/` | Technical documentation |
| `figures/` | Experimental figures |

## Main conclusion

The Hungarian Algorithm guarantees a minimum-cost assignment for a given cost matrix.

The experimental results demonstrate that computational efficiency depends on both matrix dimension and cost structure. Free-column priority improves performance on tied costs without sacrificing optimality, although its benefits depend on the input.

The KITTI case study also illustrates that an optimal numerical assignment does not necessarily guarantee correct vehicle identities.

