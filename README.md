# ⚙️ GregTech: Industrial Renaissance

**More industry. More possibilities. A new industrial age.**

![Status](https://img.shields.io/badge/status-pre--alpha-orange) ![Minecraft](https://img.shields.io/badge/Minecraft-1.7.10-green) ![GTNH](https://img.shields.io/badge/GTNH-2.9.0--RC--1-blue) ![License](https://img.shields.io/badge/license-MIT-yellow)

**English** · [Русский](README.ru.md) · [Full machine catalogue / Каталог](docs/CONTENT_CATALOG.md)

Industrial Renaissance (GTIR) is an independent, experimental industrial expansion for GregTech: New Horizons, developed by FallSinn. It aims to make the early and middle technological ages feel like an actual interconnected factory, not just a collection of isolated machines. Build processing complexes, connect oil and gas production to advanced chemistry, recover by-products, and expand your workshop all the way from LV to UIV.

> **Pre-alpha 0.1.1 — experimental, not a stable release.** Some machines are incomplete or unbalanced, and multiplayer, world reload and full factory stress testing have not yet been completed. Use a separate test world and make backups. This is not an official GTNH release or a fork of GT Not Leisure.

![Preview of the original controller art](docs/images/controller-preview.png)

*Controller artwork from an earlier 100-controller development milestone; the current catalogue contains 109 multiblocks.*

## What is inside?

| Content | Current source catalogue |
| :--- | ---: |
| Multiblock controller designs (LV–EV) | **109** |
| Single-block workshop families (LV–UIV) | **15 × 11 tiers** |
| Processing and fabrication formulas | **1,645** |
| Quest chapters | **22** |
| Add-on quests + GTNH progression bridges | **464 + 15** |
| New fluid definitions | **50** |
| Materials/intermediates + fabrication part definitions | **73 + 287** |

Counts are taken from the current checked-in data, not promises that every recipe or structure has been tested in survival. Optional integrations and runtime-generated recipes may change the number shown in NEI.

## Industrial systems

| System | Examples and intended role |
| :--- | :--- |
| **Water, steam & utilities** | Fluid reservoirs, gas holders, steam accumulators, distribution stations, boilers, atmospheric water collection, water purification and cooling-water recovery. |
| **Ores, rocks & biomass** | Quarries, crushing, washing, screening, flotation, gravity and magnetic separation; wood treatment, charcoal retorts and biomass fermentation. |
| **Petroleum & fuels** | Mechanical and advanced drilling, oil sands and shale, crude separation, desalting, atmospheric and vacuum refining, cracking, hydrocracking, hydrotreatment, coking and integrated refinery complexes. |
| **Atmospheric processing & industrial chemistry** | Humidity-dependent atmospheric installations, gas separation and liquefaction, oxygen/nitrogen/argon/carbon-dioxide collection, hydrogen/chlorine generators, ammonia, acids, solvents, catalysts, plastics and synthetic fuels (in-game mechanics). |
| **Metallurgy & manufacturing** | Casting, rolling, wire drawing, pipe production, heat treatment, powder metallurgy, alloy homogenization, precision extrusion and recovery of metal or slag. |
| **High-tech materials** | Platinum-group and rare-earth processing, titanium and tungsten refining, high-purity silicon, crystal growth, semiconductors, ceramics, composites and circuit/component assembly. |
| **Recycling & logistics** | Wastewater treatment, metal recovery, material buffers, thermal energy storage, fluid hubs and specialized pipes, valves, pumps, manifolds and regulators. |

## Workshop progression

The single-block workshop families reuse a common interface across eleven voltage tiers, LV through UIV: ore classification, wet and dry separation, leaching, solvent extraction, crystallization, precipitation, gas purification, water treatment, slurry processing, alloy homogenization, thermal treatment, material recovery, evaporation and condensation.

## Quests and visuals

The Better Questing payload contains 22 thematic chapters and 15 links into GTNH progression. It introduces steam infrastructure, ore processing, metallurgy, petroleum, chemistry, atmospheric industry, waste recovery, megaprojects and the industrial technology tiers. English and Ukrainian in-game language resources are present. Some entries still use English fallback.

The project includes dedicated 32×32 controller, casing, item and pipe textures, plus active and inactive overlays. The artwork is designed to sit naturally beside an industrial GTNH resource pack, but is not an official Faithful distribution.

## Download and install

Get the latest [pre-alpha release](https://github.com/FallSinn/Industrial-Renaissance/releases/tag/v0.1.1-pre-alpha). Place only the **mod JAR** in `mods` of a disposable GTNH 2.9.0-RC-1 instance. The optional `gtir-quest-installer.jar` is a standalone Java utility to prepare the quest book; never put it in `mods`. **No Python is required for playing, quest installation, or compiling the source.** See [quest installation](quests/installer/README.md).

### What changed in 0.1.1 pre-alpha?

- Workshop overclocks are capped at two normal overclocks and never run below one tick. This prevents low-tier recipes wasting extreme amounts of power at higher tiers.
- Standalone Java quest installer for 479 quests (464 new + 15 GTNH progression links), 22 chapters, English and Ukrainian. It creates a separate named book, does not touch world saves and refuses to overwrite an existing book.
- Regression tests: Java workshop cap tested for 1,024 base durations; existing logistics/NBT checks pass; quest installer output matches the Python reference for both languages on an isolated fixture. Full in-game/multiplayer acceptance remains pending.

### Build from source

- Target: **Minecraft 1.7.10 / Forge 10.13.4.1614 / GTNH 2.9.0-RC-1**; use the repository's Java toolchain and Gradle wrapper.
- `./gradlew build -x spotlessCheck -x checkstyleMain --no-configuration-cache`
- `./gradlew questInstallerJar` builds the standalone Java utility from checked-in data.
- Asset and recipe authoring scripts remain available separately in the [developer-tools branch](https://github.com/FallSinn/Industrial-Renaissance/tree/developer-tools). They are not needed for this build or runtime.
- See [dependencies](docs/DEPENDENCIES.md), [testing](TESTING.md), and [known issues](KNOWN_ISSUES.md).

## Contribute

Found a broken multiblock, an absurd recipe, missing texture, or a progression problem? Open an issue with the machine name, GTNH version, reproduction steps and screenshots where helpful. Balance suggestions and pull requests are welcome. Please keep changes focused, test them in-game and respect upstream licenses.

**License:** [MIT](LICENSE) for this project's licensed source; third-party dependencies retain their own licenses.
