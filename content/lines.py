"""Exact quantities per operation, in items and mB. EU/t and game ticks precede each formula."""


def low(p):
    # 1/2/5/11/25 have server-side inventory or world behavior.
    p(3, 12, 240, 'i:wick', 'f:dew=8000')
    p(3, 22, 180, 'i:dryer', 'f:dew=12000 i:scale')
    p(3, 26, 360, 'minecraft:paper=8 dust:Charcoal', 'Water=6000')
    p(4, 14, 180, 'i:clarifier f:dew=8000', 'f:soft=7800 i:cake')
    p(4, 22, 240, 'i:clarifier Water=8000', 'f:soft=7400 f:wash=400 i:cake')
    p(4, 12, 140, 'f:soft=4000 i:wick', 'Water=3950')
    p(4, 26, 560, 'f:blowdown=2000 i:descaler', 'Water=1650 i:scale')
    p(4, 16, 260, 'f:wash=4000 i:clarifier', 'Water=3400 i:cake')
    p(4, 28, 1000, 'f:soft=2000 i:dryer', 'raw:ic2distilledwater=1800')
    p(6, 8, 60, 'f:wetsteam=12000', 'Steam=11200 f:blowdown=4')
    p(6, 18, 90, 'f:blowdown=250 i:wick', 'Water=200')
    p(6, 8, 160, 'Steam=16000', 'raw:ic2distilledwater=98')
    p(7, 8, 280, 'dust:Coal Water=80', 'f:wetsteam=12000 f:blowdown=5 dustTiny:Ash')
    p(7, 8, 240, 'dust:Charcoal f:soft=150', 'f:wetsteam=24000 dustTiny:Ash')
    p(7, 8, 260, 'dust:Lignite=2 f:soft=110', 'f:wetsteam=16000 f:blowdown=10 dustTiny:AshDark')
    p(7, 16, 340, 'f:pitch=1000 f:soft=160', 'f:wetsteam=24000 f:blowdown=10')
    p(7, 10, 200, 'i:fiber=16 f:soft=50', 'f:wetsteam=8000')
    p(8, 14, 360, 'i:grist=4 i:malt Water=1000', 'f:wort=1000')
    p(8, 16, 480, 'i:grist=2 minecraft:carrot=8 Water=1000', 'f:wort=1000')
    p(8, 22, 420, 'minecraft:reeds=12 i:malt Water=1000', 'f:wort=1000')
    p(8, 18, 700, 'f:wort=1000', 'FermentedBiomass=750 f:lees=200')
    p(8, 14, 850, 'Biomass=2000', 'FermentedBiomass=1900')
    p(8, 18, 720, 'f:lees=1000', 'i:meal=2 Water=400')
    p(9, 24, 1200, 'minecraft:log=16', 'gem:Charcoal=14 f:pitch=500 WoodVinegar=200')
    p(9, 24, 1180, 'minecraft:log2=16', 'gem:Charcoal=14 f:pitch=500 WoodVinegar=200')
    p(9, 22, 800, 'dust:Wood=32', 'dust:Charcoal=4 f:pitch=200')
    p(9, 26, 620, 'i:fiber=24 Steam=1600', 'dust:Charcoal=2 WoodTar=120 WoodVinegar=100')
    p(9, 24, 420, 'f:pitch=1000', 'WoodTar=450 Creosote=300')
    p(10, 12, 240, 'minecraft:log=8 Water=200', 'minecraft:planks=40 i:fiber=4 dust:Wood=4')
    p(10, 14, 200, 'minecraft:log2=8 Water=200', 'minecraft:planks=40 i:fiber=5 dust:Wood=3')
    p(10, 16, 130, 'minecraft:planks=8', 'minecraft:stick=24 dust:Wood=2')
    p(10, 14, 120, 'dust:Wood=8', 'i:fiber=6')
    p(10, 20, 340, 'i:fiber=8 Water=500', 'minecraft:paper=6 f:wash=350')
    p(10, 20, 140, 'minecraft:wheat=4', 'i:grist=4 i:fiber')
    p(10, 16, 180, 'minecraft:potato=8', 'i:grist=4')
    p(12, 20, 160, 'minecraft:cobblestone=8', 'i:grit=8')
    p(12, 18, 140, 'minecraft:stone=8', 'i:grit=8 dust:Stone=2')
    p(12, 26, 210, 'minecraft:gravel=8', 'minecraft:sand=6 i:fines')
    p(12, 24, 280, 'minecraft:sandstone=4', 'minecraft:sand=12 dust:Stone')
    p(12, 22, 180, 'i:gangue=4', 'dust:Stone=3')
    p(12, 24, 240, 'minecraft:brick_block=4', 'dust:Brick=12')
    p(13, 14, 210, 'i:grit=8 Water=500', 'minecraft:gravel=6 i:fines f:wash=400')
    p(13, 18, 160, 'i:fines=8 Water=500', 'minecraft:sand=4 f:clay=250')
    p(13, 18, 210, 'i:gangue=8 Water=500', 'i:grit=3 i:fines=2 f:wash=400')
    p(13, 22, 280, 'minecraft:gravel=16 f:soft=500', 'minecraft:flint=4 minecraft:sand=10 f:wash=350')
    # Direct processing preserves the ore identity. Impurity losses pay for small by-products.
    heavy = 'Gold Cassiterite Magnetite Galena Barite Pyrite Iron Tetrahedrite Tin BandedIron'.split()
    for j, ore in enumerate(heavy):
        p(14, 22, 340 + j * 12, f'crushed:{ore}=8 Water=600',
          f'crushedPurified:{ore}=7 i:gangue=2 f:wash=500')
    washable = heavy + 'Copper Chalcopyrite Garnierite Nickel Silver Lead Coal Malachite Pentlandite Lignite Bauxite Quartzite Sphalerite Cobaltite Redstone Salt RockSalt CassiteriteSand BrownLimonite YellowLimonite'.split()
    for j, ore in enumerate(washable):
        p(15, 26, 900 + (j % 4) * 60, f'crushed:{ore}=8 f:soft=3000',
          f'crushedPurified:{ore}=8 f:wash=2400 i:gangue')
    for ore in 'Coal Lignite Quartzite Salt RockSalt Redstone Calcite Graphite Apatite Phosphate'.split():
        p(16, 19, 230, f'crushedPurified:{ore}=4', f'dust:{ore}=4 i:fines')
    p(16, 18, 140, 'i:grit=16', 'minecraft:gravel=8 minecraft:sand=4 dust:Stone=2')
    p(16, 18, 230, 'i:scale=8', 'dust:Calcite=2 dust:Stone')
    p(16, 16, 260, 'i:cake=8', 'dust:Ash=2 i:fines')
    for ore in 'Chalcopyrite Sphalerite Galena Cobaltite Pentlandite Tetrahedrite Pyrite'.split():
        p(17, 30, 610, f'crushed:{ore}=8 i:collector i:frother Water=1500',
          f'crushedPurified:{ore}=8 dustTiny:{ore}=3 f:froth=1000')
    p(17, 23, 330, 'f:froth=4000', 'i:gangue=2 f:wash=2400')
    p(18, 22, 820, 'SaltWater=4000', 'f:brine=1800 Water=1500')
    p(18, 28, 900, 'f:brine=1800', 'dust:Salt=7 f:blowdown=250')
    p(18, 20, 680, 'crushed:Salt=8 f:soft=500', 'dust:Salt=8 f:wash=300')
    p(18, 22, 730, 'crushed:RockSalt=8 f:soft=500', 'dust:RockSalt=8 f:wash=300')
    p(19, 18, 210, 'minecraft:clay_ball=8 Water=1000', 'f:clay=1000')
    p(19, 18, 360, 'f:clay=1000 i:fines=2', 'i:brick_mix=8 f:wash=500')
    p(19, 22, 260, 'f:clay=1000 i:dryer', 'dust:Clay=6 f:wash=500')
    p(19, 21, 220, 'dust:Brick=4 dust:Clay=4', 'dust:Fireclay=8')
    p(20, 25, 500, 'i:brick_mix=8', 'minecraft:brick=8')
    p(20, 27, 680, 'minecraft:clay=8', 'minecraft:hardened_clay=8')
    p(20, 24, 540, 'minecraft:clay_ball=12', 'minecraft:brick=10')
    p(20, 29, 680, 'dust:Calcite=5', 'dust:Quicklime=2 CarbonDioxide=1000')
    p(21, 26, 800, 'i:glass_batch=8', 'minecraft:glass=8')
    p(21, 20, 420, 'dust:Glass=8', 'minecraft:glass=8')
    p(21, 25, 520, 'minecraft:glass=6', 'minecraft:glass_bottle=8')
    p(22, 14, 240, 'gt:IC2_Resin=4 Water=500', 'i:latex=4 f:serum=400')
    p(22, 23, 310, 'i:latex=4 Steam=1200', 'dust:RubberRaw=12')
    p(22, 22, 180, 'f:serum=1000', 'Glue=250 f:wash=600')
    p(23, 30, 3500, 'Water=2000', 'Hydrogen=4000 Oxygen=2000')
    p(23, 30, 2800, 'raw:ic2distilledwater=2000', 'Hydrogen=4000 Oxygen=2000')
    p(23, 30, 3150, 'f:soft=2000', 'Hydrogen=3900 Oxygen=1950')
    p(24, 10, 90, 'i:fiber=4 minecraft:string', 'i:wick=4')
    p(24, 16, 130, 'minecraft:sand=4 dust:Charcoal minecraft:paper=2', 'i:clarifier=4')
    p(24, 14, 180, 'i:fiber=4 WoodVinegar=200', 'i:frother=8')
    p(24, 14, 180, 'dust:Coal WoodTar=120', 'i:collector=8')
    p(24, 12, 180, 'dust:Quicklime=2 i:grit=2', 'i:dryer=6')
    p(24, 12, 150, 'minecraft:wheat_seeds=4 f:soft=250', 'i:malt=4')
    p(24, 12, 140, 'minecraft:paper=2 WoodVinegar=500', 'i:descaler=4')
    p(24, 23, 260, 'minecraft:sand=8 dust:Calcite dust:Ash', 'i:glass_batch=8')
    p(24, 18, 90, 'dust:Salt=8 Water=4000', 'SaltWater=4000')
    p(24, 26, 140, 'dust:Iron=3 dust:Stone=2', 'i:dross=4')
    p(24, 22, 150, 'i:meal=4 Water=500', 'Biomass=500')


def medium(p):
    # 26 draws from the controller's real underground field.
    p(27, 74, 480, 'ore:Oilsands=4 f:soft=1200', 'f:bitumen_wash=2400 i:sand_tail=2')
    p(27, 72, 440, 'dust:Oilsands=8 Steam=4000', 'f:bitumen_wash=1800 i:sand_tail=3')
    p(27, 85, 340, 'crushed:Oilsands=4 dust:Lignite=4', 'i:shale=4')
    p(27, 64, 310, 'f:bitumen_wash=1200 i:breaker', 'OilHeavy=650 f:oily_brine=420')
    p(28, 110, 790, 'i:shale=4', 'f:shale_oil=1150 f:flash=400 i:gangue=2')
    p(28, 90, 520, 'crushed:Lignite=16 Steam=3000', 'f:shale_oil=400 f:flash=120 dust:AshDark=2')
    p(28, 102, 440, 'i:sand_tail=8 f:pitch=500', 'f:shale_oil=210 i:grit=4')
    p(29, 58, 130, 'Oil=2000', 'f:emulsion=1750 f:flash=400')
    p(29, 76, 180, 'OilHeavy=2000', 'f:heavy_blend=1840 f:flash=200')
    p(29, 58, 150, 'OilLight=2000', 'f:emulsion=820 f:flash=1500')
    p(29, 62, 150, 'OilMedium=2000', 'f:emulsion=1500 f:flash=620')
    p(29, 80, 220, 'OilExtraHeavy=2000', 'f:heavy_blend=1720 f:bottoms=250')
    p(29, 78, 310, 'f:shale_oil=1000', 'f:heavy_blend=750 f:flash=350')
    p(30, 72, 160, 'f:emulsion=1000 i:breaker f:soft=250', 'f:sweet_feed=950 f:oily_brine=280')
    p(30, 94, 240, 'f:heavy_blend=1000 i:breaker f:soft=500', 'f:bottom_feed=920 f:oily_brine=550')
    p(30, 68, 260, 'f:oily_brine=2000 i:clarifier', 'f:wash=1250 i:sand_tail')
    p(31, 110, 620, 'f:sweet_feed=1000 Steam=2000',
      'SulfuricLightFuel=790 SulfuricNaphtha=310 SulfuricGas=700 f:bottoms=225')
    p(31, 118, 760, 'f:bottom_feed=1000 Steam=3200',
      'SulfuricHeavyFuel=520 SulfuricLightFuel=280 SulfuricNaphtha=90 f:bottoms=385')
    p(31, 88, 480, 'f:bottoms=1000 i:clarifier', 'SulfuricHeavyFuel=650 i:sand_tail')
    p(32, 74, 320, 'f:flash=2000 f:cool=500', 'Methane=1050 Ethane=200 f:tail_gas=400 f:warm=500')
    p(32, 96, 560, 'Air=20000 f:cool=500', 'Nitrogen=8000 Oxygen=2000 f:warm=500')
    p(32, 89, 460, 'FermentedBiomass=4000 f:cool=500', 'Methane=2000 CarbonDioxide=1300 Ethanol=550 f:warm=500')
    p(32, 100, 460, 'Gas=4000 f:cool=500', 'Methane=1500 Ethane=450 Propane=170 f:warm=500')
    p(33, 74, 280, 'NaturalGas=8000 i:sour_guard Hydrogen=1000', 'Gas=7400 f:tail_gas=650')
    p(33, 80, 280, 'SulfuricGas=8000 i:sour_guard Hydrogen=1000', 'Gas=7650 f:tail_gas=500')
    p(33, 106, 330, 'f:flash=4000 i:sour_guard Hydrogen=500', 'Gas=2450 f:tail_gas=450')
    p(34, 64, 230, 'f:tail_gas=2000 i:floc', 'i:sulfur_mud=2 f:wash=200')
    p(34, 98, 340, 'i:sulfur_mud=4 Oxygen=1500', 'dust:Sulfur=2')
    p(34, 84, 180, 'HydricSulfide=4000 Oxygen=4000', 'dust:Sulfur=4 Water=3850')
    p(34, 84, 220, 'HydricSulfide=2000 SulfurDioxide=1000', 'dust:Sulfur=3 Water=1900')
    p(35, 118, 700, 'Methane=4000 Steam=16000 i:reformer', 'f:reformate=5000 i:spent_reformer')
    p(35, 110, 760, 'Ethanol=2000 Steam=16000 i:reformer', 'f:reformate=4200 i:spent_reformer')
    p(35, 100, 360, 'f:reformate=1000 f:soft=800', 'Hydrogen=3000 CarbonDioxide=700')
    p(35, 106, 460, 'CarbonMonoxide=2000 f:soft=2000', 'Hydrogen=3600 CarbonDioxide=2000')
    p(36, 120, 1110, 'f:brine=1800 Water=3000 i:anode', 'Chlorine=3000 Hydrogen=3000 dust:SodiumHydroxide=9')
    p(36, 120, 1200, 'SaltWater=4000 i:anode', 'Chlorine=3500 Hydrogen=3500 dust:SodiumHydroxide=10')
    p(36, 118, 960, 'HydrochloricAcid=3000 i:anode', 'Chlorine=2800 Hydrogen=2800')
    # Keep free ammonia at HV. This MV product is a dilute, fertiliser-grade liquor.
    p(37, 120, 1040, 'Nitrogen=2000 Hydrogen=6000 f:soft=3000 i:promoter', 'f:ammoniacal=4000')
    p(37, 96, 440, 'FermentedBiomass=4000 Water=1000 i:promoter', 'f:ammoniacal=800 f:lees=1000')
    p(38, 75, 280, 'i:meal=4 dust:Ash=2 f:ammoniacal=500', 'i:compost=8')
    p(38, 84, 220, 'i:compost=8 dust:Apatite=2', 'gt:FR_Fertilizer=8')
    p(38, 87, 220, 'i:compost=8 dust:Phosphate=4', 'gt:FR_Fertilizer=10')
    p(38, 95, 180, 'dust:Apatite=4 f:ammoniacal=1500', 'gt:FR_Fertilizer=6')
    p(39, 108, 420, 'Ethylene=1440 Oxygen=1440 i:initiator', 'i:polybead=10')
    p(39, 98, 530, 'Ethylene=1440 Air=7200 i:initiator', 'i:polybead=8')
    p(39, 96, 440, 'Styrene=1440 Oxygen=1440 i:initiator', 'molten:Polystyrene=1440')
    p(39, 116, 480, 'VinylChloride=1440 Oxygen=1440 i:initiator', 'molten:PolyvinylChloride=1440')
    p(40, 60, 260, 'dust:RubberRaw=18 dust:Sulfur=2', 'i:gum=18')
    p(40, 86, 300, 'i:gum=9 i:accelerator', 'molten:Rubber=1296')
    p(40, 98, 280, 'dust:RawStyreneButadieneRubber=9 dust:Sulfur i:accelerator', 'molten:StyreneButadieneRubber=1296')
    p(41, 76, 120, 'i:polybead=8 f:cool=250', 'plate:Polyethylene=8 f:warm=250')
    p(41, 74, 110, 'i:polybead=8 i:flux', 'molten:Polyethylene=1152')
    for plastic in ['Polyethylene','PolyvinylChloride','Rubber','Polystyrene','StyreneButadieneRubber']:
        p(41, 66, 130, f'molten:{plastic}=1152 f:cool=250', f'plate:{plastic}=8 f:warm=250')
    # Casting consumes moulding sand and produces silicate slag. It never converts dust into ingots.
    common = 'Copper Tin Bronze Iron Gold Lead Silver Zinc Brass Steel Invar Cupronickel Electrum Aluminium'.split()
    for j, metal in enumerate(common):
        p(42, 55 + 3*j, 130 + 5*j, f'molten:{metal}=1152 i:foundry_sand f:cool=500',
          f'ingot:{metal}=8 i:slag f:warm=500')
        p(43, 68 + 2*j, 120 + 3*j, f'ingot:{metal}=8 f:cutting=80',
          f'plate:{metal}=8 f:spent_cutting=80')
        p(43, 64 + 2*j, 140 + 3*j, f'plate:{metal}=8 f:cutting=120',
          f'foil:{metal}=32 f:spent_cutting=120')
    for j, metal in enumerate('Copper Tin Lead Gold Silver Steel Aluminium Electrum Cupronickel AnnealedCopper'.split()):
        p(44, 68 + 3*j, 110 + j*5, f'ingot:{metal}=8 f:cutting=80',
          f'wireGt01:{metal}=16 f:spent_cutting=80')
        p(44, 72 + 3*j, 130 + j*5, f'wireGt01:{metal}=8 f:cutting=120',
          f'wireFine:{metal}=32 f:spent_cutting=120')
    for j, metal in enumerate('Copper Bronze Steel Polyethylene'.split()):
        p(45, 66 + 5*j, 130, f'plate:{metal}=12 f:cutting=150', f'pipeSmall:{metal}=12 f:spent_cutting=150')
        p(45, 80 + 5*j, 160, f'ingot:{metal}=12 f:cutting=180', f'pipeMedium:{metal}=4 f:spent_cutting=180')
        p(45, 94 + 5*j, 190, f'pipeMedium:{metal}=4 f:cutting=200', f'pipeLarge:{metal}=2 f:spent_cutting=200')
    p(43, 91, 210, 'plate:Steel=8 Lubricant=180', 'stick:Steel=12 i:swarf=3 f:spent_cutting=100')
    p(46, 89, 430, 'i:dross=8 f:soft=1000', 'dust:Iron=4 i:slag=2 f:wash=800')
    p(46, 98, 330, 'i:swarf=8 i:descaler f:soft=1000', 'dust:Steel=3 f:spent_cutting=300')
    p(46, 100, 260, 'i:copper_mud=4 f:soft=500', 'dust:Copper=3 f:wash=400')
    p(46, 93, 210, 'dust:Chalcopyrite=8 SulfuricAcid=2000', 'f:leach=2000 i:gangue=2')
    p(46, 91, 240, 'dust:Malachite=10 SulfuricAcid=2000', 'f:leach=2000 i:gangue')
    p(47, 56, 190, 'i:slag=4 Water=400', 'i:grit=2 i:fines f:wash=300')
    p(47, 73, 260, 'i:sand_tail=6 Water=600', 'minecraft:sand=3 f:oily_brine=500')
    p(47, 96, 210, 'i:slag=3 dust:Clay=2 f:soft=250', 'i:brick_mix=3')
    for ore in 'Magnetite Iron BrownLimonite YellowLimonite BandedIron'.split():
        p(48, 84, 290, f'crushedPurified:{ore}=8', f'dust:{ore}=7 i:dross')
    p(48, 97, 290, 'dust:Magnetite=14', 'dust:Iron=5 i:dross')
    p(48, 84, 260, 'dust:Iron=4 i:gangue=2', 'i:dross=5')
    p(49, 104, 360, 'f:leach=2000 dust:Iron=2 i:floc', 'i:copper_mud=2 f:wash=1200')
    p(49, 90, 290, 'f:leach=4000 dust:Quicklime=4', 'i:copper_mud=4 i:scale=2 f:wash=2200')
    p(49, 86, 260, 'f:oily_brine=2000 i:floc', 'i:scale f:wash=1200')
    p(50, 70, 220, 'f:soft=4000 i:descaler', 'f:cool=3800')
    p(50, 80, 240, 'f:warm=4000', 'f:cool=3750 f:blowdown=200')
    p(50, 96, 220, 'raw:ic2distilledwater=4000', 'f:cool=4000')
    p(50, 88, 160, 'Lubricant=250 f:cool=750', 'f:cutting=1000')
    p(50, 94, 230, 'f:spent_cutting=1000 i:clarifier', 'f:cutting=740 f:wash=120')
    # Consumables use the same tier's process machines, with no catalyst needed to start.
    p(30, 72, 140, 'dust:Salt=2 Ethanol=200', 'i:breaker=8')
    p(33, 80, 190, 'dust:Zinc=2 dust:Charcoal=2', 'i:sour_guard=8')
    p(36, 80, 140, 'dust:Graphite=2 plate:Iron', 'i:anode=8')
    p(37, 82, 200, 'dust:Iron=2 dust:RockSalt', 'i:promoter=6')
    p(39, 79, 210, 'dust:Coal=2 Oxygen=2000', 'i:initiator=6')
    p(40, 71, 130, 'dust:Zinc dust:Sulfur=2', 'i:accelerator=12')
    p(42, 67, 160, 'dust:Borax=2 dust:Calcite=2', 'i:flux=8')
    p(42, 62, 135, 'minecraft:sand=8 dust:Clay=2 Water=500', 'i:foundry_sand=8')
    p(49, 76, 130, 'dust:Quicklime=2 dust:Clay=2', 'i:floc=8')
    p(35, 96, 230, 'dust:Nickel=2 dust:Clay=4', 'i:reformer=8')


def high(p):
    # 51 and 52 are field extraction. All cracking routes consume real fractions.
    p(53, 320, 300, 'f:bottoms=4000 f:cool=1000', 'f:vacuum_cut=2350 f:resid=1450 f:warm=1000')
    p(53, 360, 320, 'f:bottom_feed=4000 f:cool=1000',
      'SulfuricLightFuel=1300 f:vacuum_cut=1960 f:resid=1000 f:warm=1000')
    p(53, 290, 390, 'f:resid=2000 Steam=4000', 'SulfuricHeavyFuel=920 i:sand_tail=2')
    p(54, 384, 390, 'f:vacuum_cut=4000 i:crack Steam=6000',
      'f:cracked=1900 f:offgas=1800 f:resid=550 i:spent_crack')
    p(54, 360, 300, 'HeavyFuel=4000 i:crack Steam=5000', 'f:cracked=2200 f:offgas=1500 i:spent_crack')
    p(54, 311, 250, 'Naphtha=4000 i:crack Steam=7000', 'Ethylene=880 Propene=460 f:offgas=1100 i:spent_crack')
    p(54, 330, 220, 'f:offgas=4000 f:cool=1000', 'Ethylene=620 Propene=320 Methane=1250 f:warm=1000')
    p(55, 430, 290, 'f:vacuum_cut=4000 Hydrogen=6000 i:hydro',
      'LightFuel=1860 Naphtha=1400 f:purge=1000 HydricSulfide=350 i:spent_hydro')
    p(55, 410, 265, 'HeavyFuel=4000 Hydrogen=5000 i:hydro', 'LightFuel=2150 Naphtha=1150 f:purge=1200 i:spent_hydro')
    p(55, 440, 370, 'f:wax=4000 Hydrogen=3000 i:hydro', 'LightFuel=2000 Lubricant=720 f:purge=650 i:spent_hydro')
    for j, (sour, clean, amount) in enumerate([
        ('SulfuricGas','Gas',16000), ('SulfuricNaphtha','Naphtha',12000),
        ('SulfuricLightFuel','LightFuel',12000), ('SulfuricHeavyFuel','HeavyFuel',8000)]):
        p(56, 250+j*40, 120+j*20, f'{sour}={amount} Hydrogen=2000 i:hydro',
          f'{clean}={amount} HydricSulfide=1000 i:spent_hydro')
    p(56, 365, 210, 'f:cracked=4000 Hydrogen=1600 i:hydro',
      'Naphtha=2020 LightFuel=1020 f:aromatics=700 HydricSulfide=360 i:spent_hydro')
    p(57, 340, 290, 'Naphtha=4000 i:sieve', 'f:aromatics=1300 f:offgas=800 i:spent_sieve')
    p(57, 280, 210, 'WoodTar=4000 i:sieve', 'f:aromatics=1250 Creosote=1000 i:spent_sieve')
    p(57, 275, 165, 'f:aromatics=2000 f:cool=500', 'Benzene=780 Toluene=470 f:dirty_solvent=400 f:warm=500')
    p(58, 440, 540, 'f:syngas=8000 i:wax_cat', 'f:wax=1100 Water=1600 f:purge=400 i:spent_wax')
    p(58, 420, 425, 'f:wax=2000 i:crack Steam=4000', 'LightFuel=810 Naphtha=720 f:offgas=320 i:spent_crack')
    p(58, 392, 390, 'f:reformate=8000 i:wax_cat Hydrogen=8000', 'f:wax=750 f:purge=1000 i:spent_wax')
    p(59, 360, 430, 'dust:Carbon=4 f:soft=4000 Hydrogen=8000', 'f:syngas=7700')
    p(59, 390, 380, 'Methane=4000 f:soft=4000', 'f:syngas=7600 f:purge=3000')
    p(59, 330, 330, 'CarbonMonoxide=4000 Hydrogen=16000', 'f:syngas=7900')
    p(59, 360, 610, 'FermentedBiomass=8000 Steam=6000', 'f:syngas=2000 CarbonDioxide=2000 i:meal=2')
    p(60, 375, 265, 'f:syngas=8000 i:meth_cat', 'Methanol=3440 f:meth_water=850 i:spent_meth')
    p(60, 350, 235, 'CarbonMonoxide=4000 Hydrogen=16000 i:meth_cat', 'Methanol=3580 f:meth_water=620 i:spent_meth')
    p(60, 384, 280, 'CarbonDioxide=4000 Hydrogen=24000 i:meth_cat',
      'Methanol=3640 Water=3250 f:meth_water=600 i:spent_meth')
    p(61, 340, 175, 'Ethylene=2000 Benzene=2000 Oxygen=2000', 'Styrene=1850 Water=1850')
    p(61, 305, 144, 'Methanol=2000 CarbonMonoxide=2000', 'AceticAcid=1950')
    p(61, 290, 155, 'Ethanol=2000 i:dryer', 'Ethylene=1820 Water=1750')
    p(61, 344, 150, 'Methane=2000 Chlorine=12000', 'Chloroform=1950 HydrochloricAcid=5800')
    p(61, 310, 160, 'f:ammoniacal=4000 i:dryer', 'Ammonia=1700 f:waste=1800')
    p(62, 324, 170, 'dust:Sulfur=4 Oxygen=12000 Water=4000', 'SulfuricAcid=4000')
    p(62, 275, 110, 'Hydrogen=4000 Chlorine=4000', 'HydrochloricAcid=4000')
    p(62, 365, 205, 'HydricSulfide=4000 Oxygen=16000', 'SulfuricAcid=4000')
    p(62, 377, 255, 'Ammonia=4000 Oxygen=16000', 'NitricAcid=3800 Water=3800')
    p(62, 306, 190, 'SulfurTrioxide=4000 Water=4000', 'SulfuricAcid=4000')
    p(63, 298, 170, 'f:meth_water=2000', 'Methanol=570 f:waste=1270')
    p(63, 314, 210, 'f:dirty_solvent=2000', 'f:aromatics=1260 f:waste=620')
    p(63, 296, 200, 'f:spent_cutting=2000 f:aromatics=250', 'Lubricant=380 f:dirty_solvent=220 f:waste=1470')
    p(63, 385, 260, 'f:spent_etch=4000 i:floc', 'f:leach=1400 f:waste=2000')
    # Spent catalysts must be collected in buses. Re-activation never creates extra pellets.
    beds = [
        ('reformer', 'spent_reformer', 'dust:Nickel', 'Oxygen=1000'),
        ('crack', 'spent_crack', 'dust:Zeolite', 'Oxygen=2000'),
        ('hydro', 'spent_hydro', 'dust:Nickel dust:Molybdenum', 'Hydrogen=1000'),
        ('wax_cat', 'spent_wax', 'dust:Cobalt', 'f:aromatics=250'),
        ('meth_cat', 'spent_meth', 'dust:Copper dust:Zinc', 'f:soft=500'),
        ('sieve', 'spent_sieve', 'dust:Aluminiumoxide dust:Clay', 'Steam=2000'),
    ]
    for j, (fresh, spent, active, rinse) in enumerate(beds):
        p(64, 282 + 24*j, 220 + 10*j, f'i:{spent}=8 {rinse}', f'i:{fresh}=7')
        if fresh != 'reformer':
            p(64, 291 + 16*j, 180 + 8*j, f'i:carrier=8 {active}', f'i:{fresh}=8')
    p(64, 285, 180, 'dust:Clay=4 dust:Aluminiumoxide=2 dust:Charcoal=2', 'i:carrier=16')
    p(65, 420, 650, 'Air=40000 f:cool=2000', 'f:cooled_air=20000 f:warm=2000')
    p(65, 360, 410, 'f:cooled_air=20000', 'Nitrogen=15400 Oxygen=4000')
    p(65, 460, 820, 'LiquidAir=16000 i:sieve', 'LiquidNitrogen=11200 LiquidOxygen=2900 i:spent_sieve')
    p(66, 410, 2600, 'Nitrogen=4000 f:cool=2000', 'LiquidNitrogen=3900 f:warm=2000')
    p(66, 415, 2600, 'Oxygen=4000 f:cool=2000', 'LiquidOxygen=3900 f:warm=2000')
    p(66, 420, 3350, 'Air=20000 f:cool=3000', 'LiquidAir=8200 f:warm=3000')
    p(67, 358, 220, 'f:purge=4000 i:sieve', 'Hydrogen=2400 i:spent_sieve')
    p(67, 322, 200, 'f:offgas=4000 i:sieve', 'Methane=1100 Ethane=450 i:spent_sieve')
    p(67, 372, 220, 'f:reformate=4000 i:sieve', 'Hydrogen=10000 CarbonDioxide=2600 i:spent_sieve')
    p(67, 345, 200, 'f:flash=4000 i:sieve', 'Methane=1950 f:tail_gas=860 i:spent_sieve')
    p(68, 285, 295, 'ingot:Copper=8 Nitrogen=500', 'ingot:AnnealedCopper=8')
    p(68, 294, 255, 'i:steel_blank=8 Nitrogen=500', 'plate:Steel=8')
    p(68, 286, 225, 'i:cu_blank=8 Nitrogen=500', 'plate:Copper=8')
    p(68, 385, 260, 'dust:Aluminiumoxide=6 dust:Clay=2 Glue=240', 'i:ceramic_pre=8')
    for j, metal in enumerate('Copper Steel Bronze Aluminium StainlessSteel Electrum Invar Gold Silver Brass'.split()):
        p(69, 280 + 10*j, 175 + j*4, f'molten:{metal}=1152 i:getter f:cool=500',
          f'plate:{metal}=8 f:warm=500')
    p(69, 315, 160, 'dust:Magnesium dust:Charcoal=2', 'i:getter=16')
    # Homogenisation needs molten constituents, never raw ore, so furnace gates remain upstream.
    for j, (a, x, b, y, target) in enumerate([
            ('Copper', 3, 'Tin', 1, 'Bronze'), ('Copper', 3, 'Zinc', 1, 'Brass'),
            ('Iron', 2, 'Nickel', 1, 'Invar'), ('Gold', 1, 'Silver', 1, 'Electrum'),
            ('Copper', 1, 'Nickel', 1, 'Cupronickel'), ('Iron', 1, 'Tin', 1, 'TinAlloy')]):
        p(70, 282+j*13, 200+j*12, f'molten:{a}={576*x} molten:{b}={576*y} i:flux',
          f'molten:{target}={576*(x+y)}')
    p(71, 318, 195, 'dust:Steel=8 Glue=100', 'i:steel_blank=8')
    p(71, 286, 145, 'dust:Copper=8 Glue=100', 'i:cu_blank=8')
    p(71, 360, 285, 'dust:Bronze=8 f:cutting=120', 'stick:Bronze=16 f:spent_cutting=120')
    p(71, 335, 290, 'dust:Brass=8 f:cutting=120', 'stick:Brass=16 f:spent_cutting=120')
    p(72, 315, 150, 'ingot:Steel=9 f:cutting=240', 'stick:Steel=16 i:swarf=2 f:spent_cutting=240')
    for j, metal in enumerate('Copper Bronze Aluminium StainlessSteel Invar Brass Iron Gold Electrum'.split()):
        p(72, 276 + j*11, 150 + j*5, f'ingot:{metal}=8 f:cutting=180',
          f'stick:{metal}=16 f:spent_cutting=180')
    for j, metal in enumerate('Copper Steel Bronze Aluminium StainlessSteel Invar Brass Iron Gold Electrum'.split()):
        p(72, 268 + j*11, 148 + j*5, f'stick:{metal}=8 f:cutting=140',
          f'ring:{metal}=16 f:spent_cutting=140')
    p(73, 285, 155, 'wireFine:Tin=16 dust:Coal=4 minecraft:paper=8 Glue=200', 'gt:Circuit_Parts_Resistor=8')
    p(73, 290, 170, 'foil:Aluminium=16 wireFine:Copper=16 plate:Polyethylene=4', 'gt:Circuit_Parts_Capacitor=8')
    p(73, 315, 180, 'gt:Circuit_Chip_ILC=4 wireFine:Copper=8 molten:Polyethylene=576', 'gt:Circuit_Parts_Diode=4')
    p(73, 320, 190, 'gt:Circuit_Chip_ILC=4 wireFine:Gold=12 molten:Polyethylene=576', 'gt:Circuit_Parts_Transistor=4')
    p(74, 302, 200, 'plate:Polyethylene=4 foil:Copper=16 Glue=200', 'i:laminate=4')
    p(74, 331, 270, 'i:laminate=4 i:etch IronIIIChloride=2000', 'gt:Circuit_Board_Plastic_Advanced=4 f:spent_etch=1650')
    p(74, 306, 220, 'gt:Circuit_Board_Phenolic=4 foil:Copper=8 i:etch SodiumPersulfate=2000', 'gt:Circuit_Board_Phenolic_Good=4 f:spent_etch=1650')
    p(74, 297, 160, 'gt:Circuit_Board_Coated=4 foil:Copper=8 i:etch SodiumPersulfate=1600', 'gt:Circuit_Board_Coated_Basic=4 f:spent_etch=1250')
    p(74, 285, 150, 'dust:Salt=4 dust:Quicklime=2 HydrochloricAcid=500', 'i:etch=12')
    p(75, 281, 220, 'f:waste=4000 i:floc', 'Water=3300 i:sludge')
    p(75, 294, 225, 'f:wash=4000 i:floc', 'Water=3750 i:sludge')
    p(75, 307, 255, 'f:oily_brine=4000 i:clarifier', 'f:waste=3150 i:sludge=2')
    p(75, 305, 225, 'f:blowdown=4000 i:clarifier', 'Water=3500 i:scale')
    p(75, 355, 220, 'i:sludge=4 dust:Clay=2', 'i:brick_mix=4')


def extreme(p):
    # 77 is the multi-chunk field platform. The integrated tower still needs H2, catalyst and cooling.
    for feed, heavy, light, naphtha, gas, hydrogen in [
            ('Oil',1100,3850,1400,4100,3000), ('OilHeavy',3880,1650,550,1900,3500),
            ('OilMedium',365,1870,5600,2100,3100), ('OilLight',250,460,720,6140,2100),
            ('OilExtraHeavy',3760,1230,490,1500,4000)]:
        p(76, 1680, 180, f'{feed}=4000 Hydrogen={hydrogen} f:cool=1500 i:hydro=2',
          f'HeavyFuel={heavy} LightFuel={light} Naphtha={naphtha} Gas={gas} i:spent_hydro=2 i:sulfur_mud')
    p(76, 1520, 160, 'f:sweet_feed=4000 Hydrogen=3000 f:cool=1000 i:hydro',
      'LightFuel=3980 Naphtha=1450 Gas=4300 f:bottoms=1300 i:spent_hydro i:sulfur_mud')
    p(78, 1580, 200, 'f:resid=4000 Hydrogen=5000 i:hydro', 'HeavyFuel=1680 f:offgas=1450 f:purge=750 i:spent_hydro')
    p(78, 1470, 190, 'f:bottoms=4000 Steam=8000 i:crack', 'f:cracked=1350 f:offgas=1300 f:resid=890 i:spent_crack')
    p(78, 1720, 210, 'f:bottom_feed=4000 Hydrogen=5500 i:hydro', 'HeavyFuel=2040 LightFuel=1010 f:resid=550 i:spent_hydro')
    p(79, 1320, 260, 'f:resid=4000 Steam=4000', 'i:coke=6 f:offgas=1550 f:cracked=1250')
    p(79, 1450, 220, 'f:bottoms=4000 Steam=2000', 'i:coke=4 f:offgas=1800 f:cracked=1760')
    p(79, 1160, 180, 'i:coke=8 f:soft=2000', 'dust:Carbon=6 dust:Ash f:blowdown=1800')
    p(80, 1640, 190, 'f:syngas=16000 i:wax_cat=2 Hydrogen=4000', 'LightFuel=1480 Naphtha=680 f:wax=880 i:spent_wax=2')
    p(80, 1580, 230, 'f:wax=8000 i:wax_cat=2 Hydrogen=4000', 'HeavyFuel=3520 LightFuel=2700 f:purge=650 i:spent_wax=2')
    p(80, 1700, 210, 'Methanol=8000 i:crack=2', 'Ethylene=2400 Propene=700 Water=5700 i:spent_crack=2')
    p(81, 1260, 170, 'f:fluoro=4000 f:cool=1000', 'molten:Polytetrafluoroethylene=3456 f:warm=1000')
    p(81, 1410, 210, 'Styrene=1080 Butadiene=3240 Oxygen=15000 i:initiator=2', 'dust:RawStyreneButadieneRubber=40')
    p(81, 1280, 180, 'molten:Epoxid=1152 i:curative Acetone=500', 'f:resin=1400')
    p(81, 1410, 170, 'molten:Polyethylene=2304 i:stabilizer f:cool=1000', 'foil:Polyethylene=64 f:warm=1000')
    p(82, 1530, 180, 'Chloroform=8000 HydrofluoricAcid=16000 i:stabilizer',
      'Tetrafluoroethylene=3900 HydrochloricAcid=23200')
    p(82, 1640, 245, 'Tetrafluoroethylene=4000 Oxygen=4000 i:stabilizer', 'f:fluoro=4000')
    p(82, 1280, 155, 'Hydrogen=8000 Fluorine=8000', 'HydrofluoricAcid=8000')
    p(82, 1180, 120, 'dust:Aluminiumoxide=2 dust:Salt=4 HydrofluoricAcid=1000', 'i:stabilizer=16')
    p(83, 1720, 245, 'CarbonDioxide=8000 f:cool=500', 'f:dense_co2=8000 f:warm=500')
    p(83, 1500, 175, 'Nitrogen=8000 Hydrogen=24000 i:promoter=2', 'Ammonia=7950')
    p(83, 1850, 250, 'CarbonDioxide=8000 Hydrogen=48000 i:meth_cat=2',
      'Methanol=7660 f:meth_water=600 Water=7550 i:spent_meth=2')
    p(84, 1430, 230, 'i:sand_tail=12 f:dense_co2=4000', 'f:loaded_co2=4000 minecraft:sand=6')
    p(84, 1560, 210, 'f:oily_brine=8000 f:dense_co2=4000', 'f:loaded_co2=4000 f:waste=6600')
    p(84, 1390, 190, 'f:spent_cutting=4000 f:dense_co2=4000', 'f:loaded_co2=4000 f:waste=2900')
    p(85, 1150, 150, 'f:loaded_co2=4000 i:membrane', 'f:dense_co2=3640 f:shale_oil=280 f:depleted=500')
    p(85, 1050, 160, 'f:waste=8000 i:membrane', 'f:soft=6800 f:depleted=1000')
    p(85, 1110, 160, 'f:oily_brine=8000 i:membrane', 'f:wash=5700 f:depleted=1800')
    p(85, 1240, 185, 'f:depleted=4000 i:floc', 'i:sludge=2 Water=2450')
    p(85, 1200, 120, 'plate:Polytetrafluoroethylene=2 foil:Steel=4', 'i:membrane=16')
    # Process hydrogen with a deuterium seed. No radioactive fuel products or downstream isotope chains.
    p(86, 1640, 410, 'Hydrogen=16000 Deuterium=250 LiquidNitrogen=500 i:membrane',
      'f:isotope_feed=4000 f:purge=6000 Nitrogen=450')
    p(86, 1370, 270, 'f:isotope_feed=4000 i:sieve', 'Deuterium=2000 Hydrogen=1400 i:spent_sieve')
    # Mineral products return to GT's existing downstream chemistry. No refined Pt/Ti/W.
    p(87, 1380, 255, 'crushedPurified:Bastnasite=8 i:chelate HydrochloricAcid=4000', 'i:rare_cake=8 f:waste=3000')
    p(87, 1490, 280, 'crushedPurified:Monazite=8 i:chelate SulfuricAcid=4500', 'i:rare_cake=6 f:waste=3750')
    p(87, 1230, 180, 'i:rare_cake=8 f:soft=3000', 'dust:RareEarth=6 f:wash=2500')
    p(87, 1160, 170, 'dust:Polystyrene=2 AceticAcid=500', 'i:chelate=8')
    p(88, 1680, 350, 'crushedPurified:Cooperite=9 i:chelate SulfuricAcid=9000', 'i:pg_cake=9 f:waste=8000')
    p(88, 1440, 300, 'crushedPurified:Pentlandite=9 i:chelate SulfuricAcid=9000', 'i:pg_cake=9 f:waste=8000')
    p(88, 1340, 195, 'i:pg_cake=9 i:wash_salt f:soft=2000', 'dust:PlatinumGroupSludge f:wash=1700')
    p(89, 1620, 290, 'crushedPurified:Ilmenite=8 i:wash_salt SulfuricAcid=8000',
      'i:rutile_cake=8 dust:IlmeniteSlag=6 f:waste=7000')
    p(89, 1340, 200, 'i:rutile_cake=8 f:soft=3000', 'dust:Rutile=14 f:wash=2500')
    p(89, 1560, 210, 'dust:Rutile=12 dust:Carbon=8 Chlorine=16000', 'Titaniumtetrachloride=4000 CarbonMonoxide=8000')
    p(89, 1150, 115, 'dust:Salt=4 dust:SodiumHydroxide=3', 'i:wash_salt=12')
    p(90, 1480, 240, 'crushed:Scheelite=8 i:wash_salt f:soft=2000', 'i:tung_cake=8 f:wash=1600')
    p(90, 1550, 235, 'i:tung_cake=8 i:chelate HydrochloricAcid=3000', 'dust:Scheelite=8 dustTiny:Scheelite=4 f:waste=2650')
    p(90, 1520, 215, 'crushed:Tungstate=8 i:wash_salt f:soft=3000', 'crushedPurified:Tungstate=8 dustTiny:Tungstate=4 f:wash=2600')
    p(91, 1370, 225, 'Trichlorosilane=8000 Hydrogen=16000', 'dust:SiliconSG=8 HydrochloricAcid=24000')
    p(91, 1450, 255, 'dust:SiliconSG=16 i:nucleator Hydrogen=4000', 'i:silicon_seed=16 f:purge=1400')
    p(91, 1280, 175, 'dust:SiliconSG=2 f:soft=1000', 'i:nucleator=8')
    p(92, 1670, 420, 'i:silicon_seed=16 Nitrogen=2000 f:cool=2000', 'i:silicon_rod f:warm=2000')
    p(92, 1490, 295, 'dust:Quartzite=8 i:nucleator raw:ic2distilledwater=2000', 'gem:Quartzite=7')
    p(92, 1670, 325, 'dust:CertusQuartz=8 i:nucleator raw:ic2distilledwater=2000', 'gem:CertusQuartz=7')
    # These recipes cut existing patterned wafers, retaining the GT upstream cleanroom requirement.
    p(93, 1220, 155, 'i:silicon_rod gt:Circuit_Silicon_Ingot f:cutting=250', 'gt:Circuit_Silicon_Wafer=26 dust:SiliconSG=4 f:spent_cutting=250')
    for chip, n in [('ILC',8), ('Ram',16), ('NAND',8), ('CPU',4)]:
        p(93, 1320, 195, f'gt:Circuit_Wafer_{chip} i:membrane f:cool=500',
          f'gt:Circuit_Chip_{chip}={n} f:warm=500')
    p(94, 1420, 150, 'i:alumina=2 plate:Steel=2 foil:Copper=4 f:resin=250', 'i:jig=8')
    p(94, 1220, 150, 'i:jig gt:Circuit_Parts_Resistor=8 wireFine:Gold=8 molten:Polyethylene=576',
      'gt:Circuit_Parts_ResistorSMD=8')
    p(94, 1290, 170, 'i:jig gt:Circuit_Parts_Capacitor=8 foil:Aluminium=8 molten:Polyethylene=576',
      'gt:Circuit_Parts_CapacitorSMD=8')
    p(94, 1340, 190, 'i:jig gt:Circuit_Parts_Diode=8 wireFine:Gold=8 molten:Polyethylene=576',
      'gt:Circuit_Parts_DiodeSMD=8')
    p(94, 1390, 200, 'i:jig gt:Circuit_Parts_Transistor=8 wireFine:Gold=16 molten:Polyethylene=576',
      'gt:Circuit_Parts_TransistorSMD=8')
    p(95, 1550, 230, 'i:ceramic_pre=8 Oxygen=1000', 'i:alumina=8')
    p(95, 1370, 180, 'i:ceramic_pre=8 i:flux Nitrogen=500', 'i:carrier=32')
    p(95, 1420, 150, 'i:alumina=2 dust:Zeolite=4', 'i:sieve=24')
    p(96, 1330, 180, 'dust:Quicklime=2 dust:Sulfur Acetone=500', 'i:curative=8')
    p(96, 1360, 185, 'gt:Circuit_Parts_GlassFiber=16 f:resin=1400', 'i:prepreg=8')
    p(96, 1400, 235, 'i:prepreg=8 i:curative f:cool=500', 'plate:EpoxidFiberReinforced=6 f:warm=500')
    p(96, 1270, 165, 'i:prepreg=4 i:alumina=2 foil:Copper=8', 'i:laminate=4')
    # Heat recovery is bounded by throughput and heat source. There is no fuel-free reheating.
    p(97, 600, 45, 'Lubricant=3000 HeavyFuel=1000', 'f:cold_loop=4000')
    p(97, 530, 28, 'f:cold_loop=4000 f:resid=4000', 'f:hot_loop=4000 SulfuricHeavyFuel=2200')
    p(97, 540, 28, 'f:cold_loop=4000 f:bottoms=4000', 'f:hot_loop=4000 SulfuricHeavyFuel=2300')
    p(97, 515, 20, 'f:hot_loop=4000 f:soft=400', 'Steam=64000 f:cold_loop=3980')
    p(97, 520, 28, 'f:warm=16000 f:soft=100', 'f:cool=14400 Steam=16000')
    # Independently supplied subassemblies. The final campaigns are unable to create their own tooling.
    p(100, 1240, 120, 'i:jig i:laminate=8 i:etch=2 IronIIIChloride=4000',
      'gt:Circuit_Board_Plastic_Advanced=8 f:spent_etch=3300')
    p(100, 1470, 135, 'i:jig i:prepreg=8 i:curative f:cool=500', 'plate:EpoxidFiberReinforced=6 f:warm=500')
    p(100, 1560, 165, 'i:jig i:steel_blank=16 f:cutting=500 Nitrogen=1000', 'ring:Steel=64 f:spent_cutting=500')
    p(100, 1490, 150, 'i:jig i:cu_blank=16 f:cutting=500 Nitrogen=1000', 'wireFine:Copper=64 wireGt01:Copper=16 f:spent_cutting=500')
    p(100, 1380, 145, 'i:jig i:polybead=16 f:cool=500', 'pipeSmall:Polyethylene=16 f:warm=500')
