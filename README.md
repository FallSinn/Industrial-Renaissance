# ⚙️ GregTech: Industrial Renaissance

**More industry. More possibilities. A new industrial age.**

![Status](https://img.shields.io/badge/status-pre--alpha-orange) ![Minecraft](https://img.shields.io/badge/Minecraft-1.7.10-green) ![GTNH](https://img.shields.io/badge/GTNH-2.9.0--RC--1-blue) ![License](https://img.shields.io/badge/license-MIT-yellow)

**English** · [Русский](README.ru.md) · [Full machine catalogue / Каталог](docs/CONTENT_CATALOG.md)

Industrial Renaissance (GTIR) is an independent, experimental industrial expansion for GregTech: New Horizons, developed by FallSinn. It aims to make the early and middle technological ages feel like an actual interconnected factory, not just a collection of isolated machines. Build processing complexes, connect oil and gas production to advanced chemistry, recover by-products, and expand your workshop all the way from LV to UIV.

> **Pre-alpha 0.1.0 — experimental, not a stable release.** Some machines are incomplete or unbalanced, and multiplayer, world reload and full factory stress testing have not yet been completed. Use a separate test world and make backups. This is not an official GTNH release or a fork of GT Not Leisure.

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

## Try it / build it

- Target: **Minecraft 1.7.10 / Forge 10.13.4.1614 / GTNH 2.9.0-RC-1**. Later GTNH versions and other addons are not guaranteed compatible.
- Requires JDK 21 and the Gradle wrapper; data generation uses Python 3.11+ and Pillow.
- Build from the repository root with the included wrapper:
  ```powershell
  .\gradlew.bat build -x spotlessCheck -x checkstyleMain --no-configuration-cache -PversionOverride=0.1.0
  ```
- Test the resulting JAR in a disposable copy of your GTNH instance. See [quest installation](quests/README.md), [dependencies](docs/DEPENDENCIES.md), [assembly](docs/ASSEMBLY.md), [testing](TESTING.md), and [known issues](KNOWN_ISSUES.md).

This public repository is a source snapshot: generated release archives, local caches and logs are omitted. Build instructions and data-generation scripts are included.

## Contribute

Found a broken multiblock, an absurd recipe, missing texture, or a progression problem? Open an issue with the machine name, GTNH version, reproduction steps and screenshots where helpful. Balance suggestions and pull requests are welcome. Please keep changes focused, test them in-game and respect upstream licenses.

**License:** [MIT](LICENSE) for this project's licensed source; third-party dependencies retain their own licenses.
