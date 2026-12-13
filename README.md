# Faithful Fabricators web pages

Pages and media for [faithfulfabricators.org](https://www.faithfulfabricators.org), served with GitHub Pages.

- `annual-report-2026/`: the 2026 annual report page, its photos (`img/`) and clips (`vid/`).

The Wix site loads these through a custom element. Photos with children in them are published only as merged images with the children covered, and clips are stripped of location data.

## Updating the annual report

1. Edit `annual-report-2026/index.html`.
2. Run `python3 annual-report-2026/build-element.py`. It rebuilds `ff-annual-report.js`, the custom element Wix loads, and keeps the standalone copy hidden from search engines.
3. Commit and push. GitHub Pages updates within a few minutes.
