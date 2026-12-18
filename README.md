# Night City 2020 - player wiki

Player-facing wiki for our Cyberpunk 2020 campaign, built with Quartz.

- Notes live in `content/`. Open that folder as an Obsidian vault to edit.
- Every push to `main` rebuilds the site.
- The map is `content/Night City Map.md`. Central pins live in `content/assets/night-city.markers.json` (directory pins come from the Cyberpunk Wiki, CC BY-SA); whole-city pins in `content/assets/night-city-area.markers.json`. Set a pin's `layer` to `visited` once the crew has been there.
- The Gear Catalog (`content/Gear Catalog/`) is generated from `tools/gear-catalog/data/*.tsv`; see `tools/gear-catalog/README.md`. Table styling for it is in `quartz/styles/custom.scss`.
- The look matches the player handouts: colors and fonts are in `quartz.config.yaml` (`theme`), the shapes (title block, red section heads, yellow date strap, halftone dots, fine-print footer) in `quartz/styles/custom.scss`.
