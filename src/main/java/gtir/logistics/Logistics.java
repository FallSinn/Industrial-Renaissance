package gtir.logistics;

import net.minecraft.item.ItemStack;

import gregtech.api.GregTechAPI;
import gregtech.api.enums.GTValues;
import gregtech.api.enums.ItemList;
import gregtech.api.enums.Materials;
import gregtech.api.enums.OrePrefixes;
import gregtech.api.interfaces.metatileentity.IMetaTileEntity;
import gregtech.api.recipe.RecipeMaps;
import gregtech.api.util.GTOreDictUnificator;
import gregtech.api.util.GTUtility;

/** IDs are save data. Never move existing offsets, even when disabling recipes. */
public final class Logistics {

    public static final int COUNT = 48;
    private static final int[] ENERGY = { 0, 24, 96, 384, 1536 };
    private static final int[] RATE = { 0, 1600, 3200, 6400, 12800 };
    private static final int[] TEMP = { 0, 1500, 2100, 3000, 5000 };
    static final String[] TIER = { "", "lv", "mv", "hv", "ev" };

    private Logistics() {}

    private static Materials metal(int tier) {
        switch (tier) {
            case 1:
                return Materials.Steel;
            case 2:
                return Materials.Aluminium;
            case 3:
                return Materials.StainlessSteel;
            case 4:
                return Materials.Titanium;
            default:
                throw new IllegalArgumentException("GTIR tier");
        }
    }

    private static int device(int base, int tier) {
        return base + 8 + (tier - 1) * 6;
    }

    private static int port(int base, int tier) {
        return base + 32 + (tier - 1) * 4;
    }

    public static void register(int base, int throughputPercent) {
        IMetaTileEntity[] all = GregTechAPI.METATILEENTITIES;
        if (base < 2048 || base > Math.min(32768, all.length) - COUNT)
            throw new IllegalStateException("GTIR logistics MTE range " + base);
        for (int id = base; id < base + COUNT; id++) {
            if (all[id] != null) throw new IllegalStateException("GTIR logistics MTE collision " + id);
        }

        // Distinct GT-compatible fluid lines, ordered independently of enum declaration.
        trunk(base, Line.BULK, Materials.Steel, 2400, 650, 1, throughputPercent);
        trunk(base + 1, Line.STEAM, Materials.Bronze, 3200, 1200, 1, throughputPercent);
        trunk(base + 2, Line.GAS, Materials.Aluminium, 3600, 850, 1, throughputPercent);
        trunk(base + 3, Line.HOT, Materials.StainlessSteel, 4800, 4500, 1, throughputPercent);
        trunk(base + 4, Line.CRYO, Materials.Silver, 6400, 260, 1, throughputPercent);
        trunk(base + 5, Line.CHEMICAL, Materials.Polytetrafluoroethylene, 5400, 600, 1, throughputPercent);
        trunk(base + 6, Line.PRESSURE, Materials.Titanium, 12800, 4200, 1, throughputPercent);
        trunk(base + 7, Line.MULTI, Materials.StainlessSteel, 3200, 2400, 4, throughputPercent);

        Line[] fittings = { Line.PUMP, Line.REGULATOR, Line.MANIFOLD, Line.FILTER, Line.VALVE, Line.METER };
        for (int tier = 1; tier <= 4; tier++) {
            for (int i = 0; i < fittings.length; i++) {
                new IndustrialPipe(
                    device(base, tier) + i,
                    fittings[i],
                    TIER[tier],
                    metal(tier),
                    FlowMath.scale(RATE[tier], throughputPercent),
                    TEMP[tier],
                    1);
            }
            Ports.register(port(base, tier), tier);
        }
    }

    private static void trunk(int id, Line line, Materials material, int rate, int heat, int channels, int percent) {
        new IndustrialPipe(id, line, "", material, FlowMath.scale(rate, percent), heat, channels);
    }

    private static ItemStack ore(OrePrefixes form, Materials material, int count) {
        return GTOreDictUnificator.get(form, material, count);
    }

    private static ItemStack plate(Materials material, int count) {
        return ore(OrePrefixes.plate, material, count);
    }

    private static ItemStack stack(int id, int count) {
        return GregTechAPI.METATILEENTITIES[id].getStackForm(count);
    }

    private static void assemble(int id, int count, int tier, int seconds, ItemStack... ingredients) {
        for (ItemStack input : ingredients) {
            if (input == null || input.getItem() == null)
                throw new IllegalStateException("Missing GTIR logistics ingredient for MTE " + id);
        }
        gtir.Registration.record(
            "logistics MTE " + id,
            RecipeMaps.assemblerRecipes,
            GTValues.RA.stdBuilder()
                .itemInputs(ingredients)
                .itemOutputs(stack(id, count))
                .duration(seconds * 20)
                .eut(ENERGY[tier])
                .addTo(RecipeMaps.assemblerRecipes));
    }

    public static void recipes(int base) {
        assemble(
            base,
            4,
            1,
            12,
            ore(OrePrefixes.pipeHuge, Materials.Steel, 4),
            plate(Materials.Rubber, 4),
            plate(Materials.Steel, 4),
            GTUtility.getIntegratedCircuit(11));
        assemble(
            base + 1,
            4,
            1,
            12,
            ore(OrePrefixes.pipeHuge, Materials.Bronze, 4),
            plate(Materials.Invar, 8),
            GTUtility.getIntegratedCircuit(12));
        assemble(
            base + 2,
            4,
            2,
            14,
            ore(OrePrefixes.pipeLarge, Materials.Steel, 4),
            plate(Materials.Aluminium, 8),
            plate(Materials.Rubber, 4),
            GTUtility.getIntegratedCircuit(13));
        assemble(
            base + 3,
            4,
            3,
            18,
            ore(OrePrefixes.pipeHuge, Materials.StainlessSteel, 4),
            plate(Materials.Invar, 8),
            plate(Materials.BlackSteel, 4),
            GTUtility.getIntegratedCircuit(14));
        assemble(
            base + 4,
            4,
            3,
            20,
            ore(OrePrefixes.pipeLarge, Materials.StainlessSteel, 4),
            plate(Materials.Silver, 8),
            plate(Materials.Polyethylene, 8),
            GTUtility.getIntegratedCircuit(15));
        assemble(
            base + 5,
            4,
            3,
            16,
            ore(OrePrefixes.pipeHuge, Materials.Polytetrafluoroethylene, 4),
            plate(Materials.StainlessSteel, 4),
            GTUtility.getIntegratedCircuit(16));
        assemble(
            base + 6,
            4,
            4,
            22,
            ore(OrePrefixes.pipeHuge, Materials.Titanium, 4),
            plate(Materials.Titanium, 8),
            plate(Materials.Polytetrafluoroethylene, 4),
            GTUtility.getIntegratedCircuit(17));
        assemble(
            base + 7,
            2,
            4,
            24,
            ore(OrePrefixes.pipeLarge, Materials.StainlessSteel, 8),
            plate(Materials.Titanium, 4),
            plate(Materials.Polytetrafluoroethylene, 8),
            GTUtility.getIntegratedCircuit(18));

        ItemList[] pumps = { null, ItemList.Electric_Pump_LV, ItemList.Electric_Pump_MV, ItemList.Electric_Pump_HV,
            ItemList.Electric_Pump_EV };
        ItemList[] sensors = { null, ItemList.Sensor_LV, ItemList.Sensor_MV, ItemList.Sensor_HV, ItemList.Sensor_EV };
        ItemList[] pistons = { null, ItemList.Electric_Piston_LV, ItemList.Electric_Piston_MV,
            ItemList.Electric_Piston_HV, ItemList.Electric_Piston_EV };
        ItemList[] conveyors = { null, ItemList.Conveyor_Module_LV, ItemList.Conveyor_Module_MV,
            ItemList.Conveyor_Module_HV, ItemList.Conveyor_Module_EV };
        ItemList[] regulators = { null, ItemList.FluidRegulator_LV, ItemList.FluidRegulator_MV,
            ItemList.FluidRegulator_HV, ItemList.FluidRegulator_EV };
        for (int tier = 1; tier <= 4; tier++) {
            int body = tier <= 2 ? base : tier == 3 ? base + 3 : base + 6;
            int node = device(base, tier);
            int hatch = port(base, tier);
            Materials frame = metal(tier);
            assemble(node, 1, tier, 10, stack(body, 1), pumps[tier].get(2), plate(frame, 2));
            assemble(node + 1, 1, tier, 12, stack(body, 1), regulators[tier].get(1), plate(frame, 2));
            assemble(node + 2, 1, tier, 15, stack(body, 3), pistons[tier].get(2), plate(frame, 4));
            assemble(
                node + 3,
                1,
                tier,
                12,
                stack(body, 1),
                ItemList.FluidFilter.get(1),
                pumps[tier].get(1),
                plate(frame, 2));
            assemble(
                node + 4,
                1,
                tier,
                8,
                stack(body, 1),
                pistons[tier].get(1),
                ore(OrePrefixes.dust, Materials.Redstone, 2),
                plate(frame, 2));
            assemble(node + 5, 1, tier, 10, stack(body, 1), sensors[tier].get(1), plate(frame, 2));
            assemble(hatch, 1, tier, 18, ItemList.HATCHES_INPUT[tier].get(2), stack(node, 1), plate(frame, 4));
            assemble(hatch + 1, 1, tier, 18, ItemList.HATCHES_OUTPUT[tier].get(2), stack(node + 1, 1), plate(frame, 4));
            // Retain native bus slot indices. Faster assembly offsets the extra gating hardware.
            assemble(
                hatch + 2,
                1,
                tier,
                14 - 2 * tier,
                ItemList.HATCHES_INPUT_BUS[tier].get(1),
                conveyors[tier].get(1),
                pistons[tier].get(1),
                ore(OrePrefixes.dust, Materials.Redstone, 4));
            assemble(
                hatch + 3,
                1,
                tier,
                14 - 2 * tier,
                ItemList.HATCHES_OUTPUT_BUS[tier].get(1),
                conveyors[tier].get(1),
                pistons[tier].get(1),
                ore(OrePrefixes.dust, Materials.Redstone, 4));
        }
    }
}
