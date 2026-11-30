# Report figure mapping

The supplied PDFs are copied from the final Overleaf package. Historical analysis scripts and plots are preserved separately.

| Report figure | PDF | Source records |
|---|---|---|
| 2 | runtime.pdf | full.csv |
| 3 | operations.pdf | full.csv |
| 4 | exhaustive.pdf | small.csv |
| 5 | gaps.pdf | full.csv |
| 6 | memory.pdf | memory.csv |
| 7 | kitti_association.pdf | kitti_aggregate.csv, kitti_subgroups.csv |
| 8 | optimization_runtime.pdf | presentation_ii/square_summary.csv |
| 9 | optimization_operations.pdf | presentation_ii/square_summary.csv |
| Supplement | kitti_sequences.pdf | kitti_per_sequence.csv |

Figure 1 is algorithm pseudocode in LaTeX, not a separate PDF. The report-style plots can be regenerated with `python tools/plot_report_figures.py --out figures_regenerated`. Figure 5 uses a base-10 log axis and the IQR band; Figure 7 retains all four occlusion codes (3 means unknown, not greater occlusion).
