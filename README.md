# Food-101 classification with CNN (course project, Team 08)

Deep Learning course project: image classification of dishes on Food-101 (101 classes).

- `ai-guide/`: notes, rules and plans (Markdown, for Claude and Codex)
- `docs/`: assignment and lessons (Word, PDF, for the student)
- `Food101_CNN/`: code (`data_check/` validates the data and creates the split)
- `data/splits/`: fixed lists `train.csv`, `val.csv`, `test.csv`, `classes.txt`, `exclusions.csv` (the same on every machine)
- `results/runs/`: output of each run (reports, tables, figures)
- `tools/`: environment files (`requirements-cpu.txt`)
- `data/raw/` is NOT in the repository. Food-101 is downloaded with torchvision on each machine into `data/raw/food-101`.
- Rule: `test.csv` is used only once at the end, never for training or choosing anything.
