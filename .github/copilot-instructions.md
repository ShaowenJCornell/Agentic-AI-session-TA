# Copilot Instructions

## Repository purpose

This is a template repository for BME 6120 Project 4, not an application or library.
The repository currently contains course documentation, the shared Codespace configuration,
and the pinned Python environment; student repositories are expected to add an analysis,
download scripts, and a Jupyter notebook that produces the report figures.

- `README.md` defines the repository and Codespace setup.
- `docs/homework-before-session-2.md` defines the assignment, deliverables, candidate
  papers, and the independent-unit counts that must be used for statistical analysis.
- `bme6120-candidate-papers.md` is the detailed source for candidate selection, public
  data sources, download/test procedures, and recorded download results.
- `.devcontainer/devcontainer.json` is the canonical shared environment.
- `requirements.txt` pins the Python packages available in the shared environment.

## Setup and validation

Open this repository as a template copy and create a Codespace from that copy. The
dev container uses Python 3.12 and installs Node.js and the Claude, Copilot, Codex,
and Antigravity CLIs.

Install or reinstall the pinned Python environment with:

```bash
pip install --no-cache-dir -r requirements.txt
```

The repository has no build step, lint configuration, or automated test suite. Validate
the current environment with this package-import smoke test:

```bash
python -c "import numpy, pandas, scipy, matplotlib, seaborn, statsmodels, sklearn, ipykernel; print('Python environment OK')"
```

The dev container installs R 4.6.0 from Posit's Debian 12 build and includes native
libraries for common package builds. Install paper-specific R packages separately.
The Posit build is used because the repository notes that the Debian CRAN signing key
is expired.

## Architecture and data workflow

The intended student submission separates reproducible acquisition and analysis:

1. Add a script that downloads only the data required for the chosen paper.
2. Add scripts or notebooks that reproduce selected findings or figures.
3. Add a Jupyter notebook that combines the analysis and renders the report figures.
4. Keep source reports, code, and configuration in git; keep downloaded data out of git.

Before downloading, inspect the source listing and record exact file names, sizes, and
checksums when available. Download only required files, never raw FASTQ/SRA data or
very large image bundles, and put downloaded data in scratch or temporary storage rather
than the repository. Verify that each selected file opens, and retain the source/version
used when formats or labels are re-curated.

Use the sample counts in `docs/homework-before-session-2.md`, not the number of beads,
spots, cells, or plasma observations, as the independent sample size:

- Mantri: 10 ovaries
- Greenwald: 13 GBM sections
- Moore: 153 training patients and 95 validation patients
- Massoni-Badosa: 17 donors
- Wu: 26 tumors

## Repository-specific conventions

- Treat `bme6120-candidate-papers.md` as the source of truth for candidate data and
  download-test results. Changes to candidate test procedures should record a verdict
  (`Ready`, `Ready with a subset`, or `Not usable`) and the exact limitation.
- When testing a candidate, change no more than that candidate's "Check results" table
  and preserve the instruction to stop rather than circumvent login, agreement, or
  missing-data requirements.
- For Greenwald, account for the two distinct Zenodo and Google Drive layouts:
  Zenodo's Visium files need renaming for standard Seurat/`read_visium` use, while
  `Inputs.zip` contains the standard layout. Download `Inputs.zip` once per team.
- For Moore, back up `Figures/` before running `main_script.R`, which overwrites it;
  account for the documented wrong tissue-atlas path and missing patient sex field.
- For Massoni-Badosa, load one compartment at a time and never use `cellType = "All"`.
  Record the HCATonsilData annotation version; the default is 2.0.
- For Wu, record whether GEO or CELLxGENE supplied the matrix because their cell labels
  can differ. Use resumable downloads for GEO and avoid loading the full GEO matrix
  on a student Codespace unless memory is sufficient.
- `requirements.txt` is intentionally pinned. Update the dev container only through
  `.devcontainer/devcontainer.json` and add packages only with a documented need, since
  the pinned set is the class-wide baseline.
