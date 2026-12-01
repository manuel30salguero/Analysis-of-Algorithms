
# Hungarian Algorithm Project

**Manuel Elías Salguero Fernández**  
Analysis of Algorithms — Yachay Tech University

This project presents a theoretical and empirical analysis of the **Hungarian Algorithm** for the linear assignment problem. The implementation is written in **C++17** and is analyzed in terms of correctness, complexity, runtime, memory, and solution quality.

The project compares Hungarian with a global edge-sorting Greedy method and exhaustive search on small instances. It also evaluates a free-column-priority strategy to improve computational efficiency while preserving optimality.

A KITTI vehicle-association case study is included as a real-world application of the assignment problem.

## What is included

- Original and optimized Hungarian Algorithm implementations
- Greedy assignment baseline
- Exhaustive search for small instances
- Square and rectangular assignment
- Correctness and optimality certificate checks
- Runtime, operation-count, and memory experiments
- Six synthetic matrix families
- KITTI vehicle-association experiments
- Visualization of vehicle associations using original KITTI annotations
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

The experimental analysis considers six synthetic matrix families:

- Uniform random
- Planted diagonal
- Near ties
- All equal
- Adversarial blocks
- Column ramp

The experiments evaluate computational efficiency, memory usage, and solution quality.

Python is used for experiment automation, data analysis, and visualization. The assignment algorithms are implemented in C++.

The experimental figures and numerical results are available in the [figures](figures/) and [results](results/) directories, respectively.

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

The Hungarian Algorithm achieves better aggregate association quality than the Greedy baseline under the evaluated configurations.

Both Hungarian variants produce identical real associations across the 15,974 evaluated assignment problems, while free-column priority reduces reduced-cost inspections by approximately 58%.

The experiment focuses on consecutive-frame vehicle association rather than a complete tracking system.

### Vehicle association visualization

An illustrative example from KITTI sequence 0001 (frames 374–375) compares Hungarian and Greedy using original bounding-box coordinates and associations computed by the C++ implementation.

In this particular instance, Hungarian obtains a lower assignment cost, while Greedy identifies more vehicles correctly. This illustrates the distinction between mathematical optimality and correct vehicle identification.

The visualizations are based on original KITTI annotations rather than RGB camera images.

- [Vehicle association visualization](figures/kitti_visual_report.pdf)
- [Detailed visualization](figures/kitti_visual_example.pdf)
- [Experimental data](results/kitti_visual_example.csv)
- [Reproduction instructions](docs/KITTI_VISUALIZATION.md)

## Project structure

| Path | Description |
|---|---|
| `include/` | C++ header files |
| `src/` | Algorithm implementations |
| `tests/` | Correctness and optimality tests |
| `tools/` | Experiment automation and visualization scripts |
| `results/` | Experimental results and validation logs |
| `data/` | Example matrices and KITTI annotations |
| `docs/` | Technical documentation |
| `figures/` | Experimental figures and vehicle association visualizations |

## Main conclusion

The Hungarian Algorithm guarantees a minimum-cost assignment for a given cost matrix.

The theoretical and empirical results demonstrate that computational efficiency depends on both matrix dimension and cost structure.

Free-column priority improves performance on tied costs without sacrificing optimality, although its benefits depend on the input.

The KITTI case study also demonstrates that an optimal numerical assignment does not necessarily guarantee correct vehicle identities, highlighting the importance of cost modeling in real-world applications.

