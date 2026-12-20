# report

Copy this entire directory to start a project. It needs no files outside this directory.

```sh
tectonic -X build --keep-logs -p
```

Output: `build/report/report.pdf`. Edit `src/content/main.tex`.
Select one local profile input in `src/preamble.tex`: `technical`, `reference`, `plain`, or `oreilly`.
The standalone root includes its own preamble and document. Source fonts come from the pinned Tectonic bundle.
Modules own colors, fonts, layout, headers, components, and diagram styles.
Apply shared design changes to each project's local copies explicitly.
