# Середовище та вихідні коди

Цільову версію визначено за [маніфестом DreamAssemblerXXL 2.9.0-RC-1](https://github.com/GTNewHorizons/DreamAssemblerXXL/blob/master/releases/manifests/2.9.0-RC-1.json) і [тегом модпака](https://github.com/GTNewHorizons/GT-New-Horizons-Modpack/tree/2.9.0-RC-1). Повний перелік версій наведено у [rc1-versions.json](rc1-versions.json). Це метадані залежностей, бібліотеки модпака до JAR не включено.

| Залежність | Цільова версія |
|---|---|
| Minecraft / Forge | 1.7.10 / 10.13.4.1614 |
| GregTech | 5.09.54.183 |
| GTNHLib | 0.11.51 |
| StructureLib | 1.4.45 |
| ModularUI / ModularUI2 | 1.3.4 / 2.3.91-1.7.10 |
| BetterQuesting | 3.8.87-GTNH |
| Applied Energistics 2 | rv3-beta-1073-GTNH |
| NotEnoughItems / CodeChickenCore | 2.8.145-GTNH / 1.4.22 |
| Waila | 1.19.34 |
| IndustrialCraft² | 2.2.828-experimental |
| GTNH Settings Convention / Gradle | 2.0.33 / 9.7.1 |

[GT5 sources](https://nexus.gtnewhorizons.com/repository/public/com/github/GTNewHorizons/GT5-Unofficial/5.09.54.183/GT5-Unofficial-5.09.54.183-sources.jar) містять GoodGenerator, GT++, TecTech і GTNH Intergalactic. Для життєвого циклу досліджено CommonMetaTileEntity та MTEMultiBlockBase, структури MTEIndustrialMixer, MTEYottaFluidTank і MTEPlanetaryGasSiphon, енергетику MTEExtendedPowerMultiBlockBase, реєстрацію RecipeMapBuilder, операції UndergroundOil, логіку GUI MTEMultiBlockBaseGui і MTEBECMultiblockBaseGui. Додатково досліджено код [StructureLib](https://github.com/GTNewHorizons/StructureLib/tree/1.4.45), [ModularUI2](https://github.com/GTNewHorizons/ModularUI2/tree/2.3.91-1.7.10) та [BetterQuesting](https://github.com/GTNewHorizons/BetterQuesting/tree/3.8.87-GTNH). Конфігурація складання походить з [ExampleMod1.7.10](https://github.com/GTNewHorizons/ExampleMod1.7.10).

Локальна модифікована збірка мала GTNHLib 0.11.60 та NEI 2.8.178-GTNH. Сторонній мод GT Not Leisure має modid sciencenotleisure. Для перевірки ID досліджено enum його локального dev-290 JAR. Повної ревізії його вихідного коду не проводили. В аддоні немає його ресурсів або обов’язкової залежності від нього.
