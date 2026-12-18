# Report files

This directory contains the full, ready benchmark report and the source used to build or update it.

## PDF artifacts

- `FULL_BENCHMARK_REPORT.pdf`: the complete ready PDF for review. This is the report a reader should use for the full benchmark analysis.
- `../Submitted_report.pdf`: the paper-version PDF handed out for the submission. It does not execute the complete benchmark suite and contains only the subset of benchmark work that was incorporated into that submission. It is retained for comparison with the handed-out paper, not as the full reproducible project report.

## Editable source

- `report.tex`: LaTeX source for the full report.
- `Graphs/`: figures included by the report.
- `Summary_CSVs/`: processed tables used by the report and its graphs.

The report source describes the algorithms, theoretical complexity, experimental setup, results, figures, limitations, and team contributions. Benchmark values and graphs should be regenerated from the raw files in `../results/` before changing or recompiling the report if the source data have been rerun.

## Recompilation

On a system with a LaTeX distribution and `pdflatex`, run from this directory:

```powershell
cd report
pdflatex report.tex
pdflatex report.tex
```

A common output name is `report.pdf`. To distinguish it from the prepared full benchmark PDF, rename or copy the compiled PDF as `FULL_BENCHMARK_REPORT.pdf` after the build has been reviewed.

## Data provenance

- Raw observations: `../results/raw_<algorithm>.csv`
- Skipped runs: `../results/skipped.csv`
- Selected workload records: `../results/selected_instances_n*.txt`
- Processed report tables: `Summary_CSVs/`

The report should be read together with the repository README and data documentation, so the benchmark coverage and timeout/partial-run limitations are not confused with the submitted paper-only PDF.
