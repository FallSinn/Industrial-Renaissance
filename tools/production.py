"""Process-only maps. Formula vocabulary follows content/generate.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'content'))
from generate import side
families="""classifier|Ore Classifier|ORE|LSL/BHB/MCM|Screen crushed ore into impure dust and a separate gangue stream.
wet|Wet Separator|ORE|GPG/MHM/LCL|Wash crushed feed with water. Return the wash liquor to water treatment.
dry|Dry Separator|SEPARATION|BMB/LHL/SCS|Clean impure dust without a water supply. Collect the dry residue.
leach|Leaching Chamber|CHEM|GPG/CHC/LML|Dissolve copper-bearing feed in acid. Precipitate the copper from the liquor.
solvent|Solvent Extractor|SEPARATION|PGP/SHC/LML|Break emulsions and extract hydrocarbons and solvents from residues.
crystal|Crystallizer|CRYSTAL|GSG/CHC/PWP|Grow crystals from clean concentrates with a controlled carrier fluid.
precip|Precipitation Chamber|CHEM|LPL/GHG/BCB|Recover suspended solids from process liquor with flocculants or displacement metals.
gas|Gas Purifier|GAS|SPS/GHG/MCM|Scrub sour gas and isolate gas fractions. Remove spent sorbent before restarting.
water|Water Treatment Unit|WATER|GPG/LHL/PCP|Filter wastewater and boiler blowdown. Keep the solids outlet clear.
slurry|Slurry Processor|RECOVERY|BMB/PHP/LCL|Separate wet tailings into aggregate, filter cake and reusable process water.
alloy|Alloy Homogenizer|METAL|LML/CHC/TWT|Blend metal powders. Smelt the resulting dust in the appropriate furnace.
thermal|Thermal Treatment Unit|HEAT|LWL/WHW/MCM|Fire ceramic feed and anneal conductors in a controlled atmosphere.
reclaim|Material Recovery Unit|RECOVERY|BTB/MHM/LCL|Dismantle offcuts and redundant metal parts. Recovery losses apply.
evaporate|Evaporation Chamber|HEAT|GPG/WHW/LCL|Concentrate brine and separate dissolved salts from process water.
condense|Condensation Chamber|WATER|PMP/GHG/SCS|Condense steam or liquefy a clean gas. Drain the liquid before changing feed."""
styles={
 'ORE':[11,12,13,14,15,16,17,27,48,87,88,89,90],
 'WATER':[3,4,6,50,75,85],'GAS':[32,33,35,36,59,65,66,67,86],
 'HEAT':[7,9,20,21,28,40,68,79,95,97],
 'RECOVERY':[34,46,47,63,64,78],
 'CRYSTAL':[18,91,92],
 'SEPARATION':[19,22,29,30,31,49,53,57,84],
 'METAL':[41,42,43,44,45,69,70,71,72,94],
 'COMPLEX':[10,54,55,56,61,73,74,76,80,81,83,93,96,100]}
def install(cat):
 ms=cat['machines'];work=cat['workshops']=[]
 for m in ms:
  m['style']='ATMOSPHERE' if m['id']>101 else next((k for k,v in styles.items() if m['id'] in v),'CHEM')
 for row in families.splitlines():
  k,n,s,b,d=row.split('|')
  work.append(dict(key=k,name=n,style=s,pattern=b,description=d,recipes=[]))
 def add(target,eu,ticks,src,dst,chances=None):
  a,b=side(src);c,d=side(dst)
  rec=dict(items=a,fluids=b,out=c,liquids=d,eu=eu,ticks=ticks,industry=True)
  if chances:
   assert len(chances)==len(c)
   rec['chances']=chances
  for i in (target if isinstance(target,tuple) else (target,)):
   dest=ms[i-1] if i>0 else work[-1-i]
   if i<0:assert max(len(b),len(d))<=1
   dest['recipes'].append(rec)
 def batch(t,source):
  for row in source.splitlines():
   if not row:continue
   e,d,stacks=row.split(' ',2);a,b=stacks.split(' > ')
   add(t,int(e),int(d),a,b)
 # Use crushed forms proven in the RC1 ore washer first. No direct refining to elemental bars.
 ores=[k.split(':')[1] for r in ms[14]['recipes'] for k in r['items'] if k.startswith('crushed:')]
 refractory='Ilmenite Scheelite Tungstate Chromite Bastnasite Monazite Cooperite'.split()
 for ore in ores+refractory:
  late=ore in refractory
  add(-1,96 if late else 24,240 if late else 160,f'crushed:{ore}=4',f'dustImpure:{ore}=4 i:gangue',[10000,2300])
  add(-2,110 if late else 28,480,f'crushed:{ore}=4 Water=2000',f'crushedPurified:{ore}=4 f:wash=1600')
  add(-3,110 if late else 28,290,f'dustImpure:{ore}=8',f'dust:{ore}=7 i:fines')
  if not late:
   add(15,28,650,f'dustImpure:{ore}=8 Water=2200',f'dust:{ore}=8 f:wash=1900 i:cake',[10000,2500])
   add(16,24,305,f'dustPure:{ore}=8',f'dust:{ore}=8 i:fines',[10000,1200])
 for ore in 'Garnierite Malachite Bauxite Chalcopyrite Sphalerite Pentlandite'.split():
  add(14,28,400,f'crushed:{ore}=8 Water=950',f'crushedPurified:{ore}=7 i:gangue f:wash=700')
 for ore in 'Iron Magnetite BandedIron Pyrite Nickel Pentlandite'.split():
  add(48,92,230,f'dustImpure:{ore}=8',f'dust:{ore}=7 i:dross')
 for ore in 'Cooperite Pentlandite'.split():
  add(88,1750,550,f'crushed:{ore}=8 i:collector i:frother Water=4000',f'crushedPurified:{ore}=8 f:froth=3600')
 for ore in 'Bastnasite Monazite'.split():
  add(87,1200,360,f'crushed:{ore}=8 i:chelate Water=4000',f'crushedPurified:{ore}=8 f:wash=3400')
 # Acid leaching gives liquor, never refined metal. Copper must be recovered downstream.
 add(-4,24,340,"dust:RockSalt=8 Water=2000","f:brine=1400")
 for ore,cost in [('Malachite',6),('Chalcopyrite',5),('Tetrahedrite',8),('Copper',3)]:
  add(-4,105,540,f'dust:{ore}={cost} SulfuricAcid=1200','f:leach=1000 i:gangue')
  add((-4,46),116,480,f'crushedPurified:{ore}={cost*2} SulfuricAcid=2200','f:leach=2000 i:gangue=2')
 batch(-5,"""96 600 dust:Oilsands=6 Steam=4000 > f:bitumen_wash=1100 i:sand_tail
26 520 i:grist=8 Water=2000 > f:wort=900 i:fiber
96 370 i:breaker f:bitumen_wash=2000 > OilHeavy=950 i:sand_tail
102 425 i:breaker f:emulsion=2000 > f:sweet_feed=1650
410 380 i:clarifier f:dirty_solvent=2000 > f:aromatics=1000 i:cake
380 450 i:wick f:spent_cutting=4000 > Lubricant=260 i:cake
460 380 i:floc f:spent_etch=4000 > f:leach=1000 i:sludge
395 405 i:dryer f:meth_water=4000 > Methanol=800""")
 for salt in ('Salt','RockSalt'):
  add(-6,24,520,f'crushedPurified:{salt}=6 Water=2000',f'dust:{salt}=6')
  add(-14,26,650,f'crushed:{salt}=6 Water=2000',f'dust:{salt}=5 Water=1200')
 for ore in ('Quartzite','CertusQuartz','NetherQuartz','Fluix','Amethyst','Olivine'):
  add((-6,92),1650,790,f'dust:{ore}=8 i:nucleator raw:ic2distilledwater=3000' if ore not in ('Quartzite','CertusQuartz') else f'dust:{ore}=8 i:nucleator f:soft=3600',f'gem:{ore}=6')
 batch(-7,"""28 360 dust:Quicklime f:brine=2000 > i:scale f:wash=1450
24 430 dust:Clay f:wash=4000 > i:cake Water=2650
94 325 dust:Iron=2 f:leach=2000 > i:copper_mud=2 f:wash=1300
98 350 dust:Quicklime=2 f:leach=2000 > i:copper_mud i:scale f:wash=1400
84 290 i:floc f:oily_brine=2000 > i:scale f:wash=1100
368 275 i:floc f:waste=4000 > i:sludge Water=2400
112 340 dust:Quicklime f:ammoniacal=3000 > i:scale f:wash=1250
96 280 i:floc f:clay=2000 > dust:Clay=2 f:wash=1250""")
 batch(49,"""95 200 dust:Quicklime f:brine=2000 > i:scale f:wash=1500
85 190 i:floc f:clay=2000 > dust:Clay=2 f:wash=1450
112 250 dust:Quicklime f:ammoniacal=3000 > i:scale f:wash=1500
105 240 i:floc f:blowdown=3000 > i:scale=2 Water=2050""")
 batch(-8,"""30 740 dust:Charcoal Air=12000 > Nitrogen=3800
104 420 i:sour_guard NaturalGas=4000 > Gas=2900
112 440 i:sour_guard SulfuricGas=4000 > Gas=3150
110 395 i:sour_guard f:flash=2000 > Gas=900
444 510 i:sieve f:offgas=4000 > Methane=920 i:spent_sieve
394 430 i:sieve f:purge=4000 > Hydrogen=1850 i:spent_sieve
416 380 i:sieve f:reformate=2000 > Hydrogen=3300 i:spent_sieve
407 340 i:sieve f:cooled_air=8000 > Oxygen=1200 i:spent_sieve""")
 batch(32,"""114 820 NaturalGas=6000 f:cool=900 > Methane=2600 Ethane=450 Propane=180 f:warm=900
108 730 f:tail_gas=6000 f:cool=900 > Methane=650 CarbonDioxide=2100 f:warm=900
99 670 f:reformate=2000 f:cool=900 > Hydrogen=2600 CarbonDioxide=800 f:warm=900
105 690 f:ammoniacal=3000 f:cool=800 > Ammonia=950 f:wash=1700 f:warm=800""")
 batch(-9,"""18 350 i:wick f:dew=4000 > Water=3600
24 420 i:clarifier f:wash=4000 > Water=3000 i:cake
22 320 i:descaler f:blowdown=2000 > Water=1400 i:scale
24 320 i:clarifier Water=4000 > f:soft=3500
28 1200 i:dryer f:soft=2000 > raw:ic2distilledwater=1600
110 520 i:floc f:oily_brine=2000 > f:wash=1000 i:sand_tail
310 335 i:floc f:waste=4000 > Water=2700 i:sludge
1380 300 i:membrane f:depleted=4000 > Water=2000 i:sludge""")
 batch(4,"""24 240 i:wick f:dew=8000 > Water=7400
28 380 i:clarifier f:clay=4000 > f:wash=3200 i:cake=2
24 530 i:wick SaltWater=4000 > Water=1800 f:brine=1400
28 350 i:wick f:blowdown=2000 > f:wash=1500 i:scale""")
 batch(-10,"""24 320 f:clay=2000 > dust:Clay=2 f:wash=1200
24 300 f:froth=4000 > i:gangue f:wash=1800
28 380 i:grit=8 Water=750 > minecraft:gravel=5 i:fines f:wash=500
26 350 i:fines=8 Water=700 > minecraft:sand=3 f:clay=300
26 385 i:gangue=8 Water=1000 > i:grit=2 i:fines f:wash=740
92 320 i:sand_tail=8 Water=800 > minecraft:sand=3 f:oily_brine=550
96 360 i:slag=6 Water=800 > i:grit=2 i:fines f:wash=550
350 380 i:sludge=6 Water=800 > i:cake=2 f:waste=1000""")
 # Dust blends still require smelting. Never turn refractory dust into an ingot.
 for a,x,b,y,alloy,e in [('Copper',3,'Tin',1,'Bronze',24),('Copper',3,'Zinc',1,'Brass',28),('Copper',1,'Nickel',1,'Cupronickel',96),('Iron',2,'Nickel',1,'Invar',90),('Gold',1,'Silver',1,'Electrum',110),('Iron',1,'Tin',1,'TinAlloy',84),('Niobium',1,'Titanium',1,'NiobiumTitanium',7000),('Tungsten',1,'Steel',1,'TungstenSteel',6000)]:
  add(-11,e,400,f'dust:{a}={x*2} dust:{b}={y*2}',f'dust:{alloy}={(x+y)*2}')
  if e<480:add(70,440,260,f'dust:{a}={x*4} dust:{b}={y*4} Nitrogen=1000',f'dust:{alloy}={(x+y)*4}')
 batch(-12,"""24 300 minecraft:clay_ball=4 > minecraft:brick=4
30 450 minecraft:sand=4 > minecraft:glass=4
24 540 minecraft:clay=4 > minecraft:hardened_clay=4
28 420 minecraft:cobblestone=8 > minecraft:stone=8
29 580 minecraft:log=4 > gem:Charcoal=3
398 450 ingot:Copper=8 Nitrogen=750 > ingot:AnnealedCopper=8
415 550 i:cu_blank=4 Nitrogen=500 > plate:Copper=4
432 560 i:steel_blank=4 Nitrogen=500 > plate:Steel=4
1590 450 i:ceramic_pre=8 Oxygen=1500 > i:alumina=8""")
 # Reprocessing costs one eighth of the stock. Keeps every metal in dust form.
 for tier,group in enumerate(['Iron Copper Tin Lead Gold Silver','Bronze Brass Steel Aluminium','Electrum Invar Cupronickel','StainlessSteel Titanium','TungstenSteel','NiobiumTitanium','Iridium','Osmium','Neutronium','Duranium','Tritanium'],1):
  for metal in group.split():
   e=24*4**(tier-1)
   for form,n in [('plate',8),('stick',16)]:
    add(-13,e,220 if form=='plate' else 260,f'{form}:{metal}={n}',f'dust:{metal}=7')
    if tier<=2:add(46,104,170,f'{form}:{metal}={n} f:cutting=180',f'dust:{metal}=7 f:spent_cutting=150')
 batch(-14,"""28 1120 SaltWater=4000 > f:brine=1500
30 1150 f:brine=1800 > dust:Salt=6
26 820 f:blowdown=4000 > i:scale=2
26 1200 f:clay=3000 > dust:Clay=3
112 800 f:oily_brine=4000 > i:scale f:wash=1250
384 750 f:waste=6000 > i:sludge Steam=16000""")
 batch(-15,"""24 260 Steam=16000 > raw:ic2distilledwater=94
26 300 f:wetsteam=16000 > Water=90 i:scale
28 700 f:dew=8000 > Water=7000
98 360 f:flash=4000 > f:emulsion=480
390 460 f:cooled_air=8000 > LiquidAir=3100
425 3400 Nitrogen=4000 > LiquidNitrogen=3400
420 3400 Oxygen=4000 > LiquidOxygen=3400
450 3900 Air=12000 > LiquidAir=4300""")
 for feed,target in [('Air','LiquidAir'),('Oxygen','LiquidOxygen'),('Nitrogen','LiquidNitrogen')]:
  add(66,468,1910,f'{feed}=6000 raw:ic2distilledwater=2000',f'{target}={2200 if feed=="Air" else 4800} Steam=16000')
 for ore in ('Iron','Copper','Gold','Silver','Tin','Lead','Steel','Bronze','Brass','Aluminium'):
  add(42,114,220,f'molten:{ore}=576 circuit:2 i:foundry_sand',f'ingot:{ore}=4')
  add(69,390,125,f'molten:{ore}=576 circuit:2 i:getter',f'ingot:{ore}=4')
 # Sintered billets and annealing. Limit stick pressing to conventional alloys.
 for ore in ('Iron','Copper','Gold','Tin','Lead','Silver'):
  add(71,395,310,f'dust:{ore}=8 f:cutting=250',f'stick:{ore}=14 f:spent_cutting=200')
 for name in ('Hydrogen','Argon','Nitrogen'):
  add(68,380,210,f'plate:Copper=8 {name}=1000','plate:AnnealedCopper=8')
 # Secondary inputs and wear-free construction remain in the assembler, never in the production maps.


 # Conventional building materials, a separate return for filtration sludge and fines.
 batch(4,"""22 320 f:froth=4000 i:wick > f:wash=3000 i:gangue
26 510 SaltWater=6000 i:dryer > f:brine=2300 Water=2500 i:scale
24 450 f:wash=6000 i:descaler > f:soft=4000 i:cake i:scale
24 360 f:clay=4000 i:wick > f:wash=3000 dust:Clay=2""")
 batch(7,"""18 360 gem:Charcoal=2 Water=200 > f:wetsteam=28000 dustTiny:Ash=2
16 345 minecraft:coal Water=90 > f:wetsteam=13300 dustTiny:Ash
22 390 dust:Wood=16 Water=100 > f:wetsteam=14000 dustTiny:Ash""")
 batch(8,"""19 500 minecraft:wheat=8 i:malt Water=2000 > f:wort=1600 i:meal=2
26 650 minecraft:potato=16 i:malt Water=2000 > f:wort=1250 i:meal=2
24 730 minecraft:apple=12 i:malt Water=1500 > f:wort=1300 i:fiber""")
 batch(9,"""24 870 minecraft:planks=16 > gem:Charcoal=2 f:pitch=150
25 840 minecraft:stick=32 > gem:Charcoal=2 f:pitch=110
26 620 minecraft:sapling=24 > gem:Charcoal f:pitch=90""")
 batch(12,"""20 180 minecraft:hardened_clay=4 > dust:Clay=10 i:fines
22 210 minecraft:glass=8 > dust:Glass=7
25 340 minecraft:stonebrick=8 > minecraft:cobblestone=7 i:grit
27 400 minecraft:netherrack=8 > dust:Netherrack=7""")
 batch(13,"""24 260 minecraft:sand=16 Water=2000 > minecraft:sand=14 i:fines f:wash=1600
21 310 dust:Stone=12 Water=1100 > i:fines=3 i:grit=4 f:wash=950
22 400 i:cake=12 Water=1200 > i:fines=2 f:clay=950
24 380 i:scale=16 Water=1500 > dust:Calcite=3 i:grit f:wash=1150""")
 batch(18,"""26 540 f:blowdown=4000 > i:scale=2
25 420 dust:RockSalt=8 Water=1800 > f:brine=1550 i:scale
20 800 dust:Salt=8 Water=2000 > f:brine=1700
28 680 i:scale=12 Water=2000 > dust:Calcite=2 f:blowdown=1500""")
 batch(19,"""23 460 minecraft:clay=8 Water=1500 > f:clay=4000
26 400 i:cake=8 f:wash=1500 > f:clay=900 i:fines
26 300 dust:Clay=8 Water=2400 > f:clay=1000
28 540 minecraft:brick=12 Water=2000 > dust:Brick=10 f:wash=1600""")
 batch(20,"""22 410 minecraft:cobblestone=16 > minecraft:stone=16
22 660 minecraft:stonebrick=12 > minecraft:stonebrick:2=12
26 700 minecraft:netherrack=16 > minecraft:netherbrick=16
26 510 dust:Clay=16 > minecraft:brick=12""")
 batch(21,"""28 540 minecraft:sand=12 > minecraft:glass=11
25 420 minecraft:glass_bottle=16 > minecraft:glass=8
25 460 minecraft:glass_pane=16 > minecraft:glass=5
30 660 dust:Quartzite=12 dust:SodaAsh=2 > minecraft:glass=12
26 650 minecraft:stained_glass=8 > minecraft:glass=6""")
 # Direct feed to a stripping column sacrifices the light fraction when compared with desalting.
 for oil,light,heavy in [('Oil',450,665),('OilLight',730,240),('OilMedium',530,520),('OilHeavy',240,810),('OilExtraHeavy',100,950)]:
  add(31,120,980,f'{oil}=2000 Steam=4500',f'SulfuricLightFuel={light} SulfuricHeavyFuel={heavy} f:bottoms=180 f:tail_gas=300')
  add(30,110,520,f'{oil}=2000 i:breaker Water=1400',f'f:{"heavy_blend" if heavy>700 else "emulsion"}=1550 f:oily_brine=1200 i:sand_tail')
  add(53,438,960,f'{oil}=4000 f:cool=1500',f'f:vacuum_cut={heavy*2} f:resid={heavy//2} SulfuricNaphtha={light} f:warm=1500')
 for src,yield1,yield2 in [('f:bottoms',470,340),('f:resid',300,500),('f:bottom_feed',510,310),('LightFuel',740,520),('f:wax',570,420)]:
  add(54,460,660,f'{src}=4000 i:crack Steam=6000',f'Ethylene={yield1} Propene={yield2} f:offgas=1400 i:spent_crack')
 for src,light,gas in [('f:bottoms',1250,460),('f:bottom_feed',1520,510),('f:resid',790,360),('Naphtha',0,1420),('LightFuel',0,950)]:
  prod=f'LightFuel={light}' if light else f'Ethane={gas//2}'
  add(55,472,570,f'{src}=4000 i:hydro Hydrogen=8000',f'{prod} Methane={gas} f:purge=1450 i:spent_hydro')
 for src,vol in [('f:bottom_feed',1750),('f:heavy_blend',1810),('f:shale_oil',1320),('f:bitumen_wash',940),('f:vacuum_cut',1620)]:
  add(79,1720,410,f'{src}=4000 Steam=6000',f'i:coke=3 f:offgas={vol} f:cracked={vol//2}')
 for src,vol in [('f:heavy_blend',1760),('f:bottom_feed',1900),('f:shale_oil',1200)]:
  add(76,1850,330,f'{src}=4000 Hydrogen=5400 f:cool=2000 i:hydro=2',f'LightFuel={vol//2} HeavyFuel={vol} f:resid=340 f:warm=2000 i:spent_hydro=2')
 batch(75,"""420 330 i:floc f:spent_etch=4000 > f:leach=800 i:sludge f:wash=2200
380 330 i:floc f:spent_cutting=4000 > i:sludge f:wash=3050
390 440 i:clarifier f:meth_water=4000 > Methanol=450 f:wash=2450
412 310 i:floc f:dirty_solvent=4000 > f:aromatics=980 i:cake f:wash=1650""")
 # Dry powder recovery of intermediate forms avoids direct access to end metals.
 for ore in ('Scheelite','Tungstate','Ilmenite','Cooperite','Pentlandite','Monazite','Bastnasite'):
  idx={'Scheelite':90,'Tungstate':90,'Ilmenite':89,'Cooperite':88,'Pentlandite':88}.get(ore,87)
  for prefix,out in [('dustImpure',7),('dustPure',8)]:
   add(idx,1460,220,f'{prefix}:{ore}=8 i:wash_salt f:soft=2000',f'dust:{ore}={out} i:gangue f:wash=1500')

