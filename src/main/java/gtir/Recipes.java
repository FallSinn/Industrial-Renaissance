package gtir;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

import net.minecraft.item.ItemStack;
import net.minecraftforge.fluids.FluidRegistry;
import net.minecraftforge.fluids.FluidStack;

import cpw.mods.fml.common.registry.GameRegistry;
import gregtech.api.enums.GTValues;
import gregtech.api.enums.ItemList;
import gregtech.api.enums.Materials;
import gregtech.api.enums.OrePrefixes;
import gregtech.api.recipe.RecipeMap;
import gregtech.api.recipe.RecipeMaps;
import gregtech.api.util.GTOreDictUnificator;
import gregtech.api.util.GTRecipe;
import gregtech.api.util.GTRecipeBuilder;
import gregtech.api.util.GTUtility;

final class Recipes {

    private static final Map<String, Materials> CACHE = new HashMap<>();

    static Materials material(String name) {
        return CACHE.computeIfAbsent(name, k -> {
            try {
                return Objects.requireNonNull(
                    (Materials) Materials.class.getField(k)
                        .get(null),
                    k);
            } catch (ReflectiveOperationException e) {
                throw new IllegalArgumentException("RC1 material " + k, e);
            }
        });
    }

    static ItemStack item(String token, int n) {
        String[] s = token.split(":");
        ItemStack result;
        switch (s[0]) {
            case "gt":
                result = ItemList.valueOf(s[1])
                    .get(n);
                break;
            case "m":
                result = Catalog.data.machines[Integer.parseInt(s[1]) - 1].prototype.getStackForm(n);
                break;
            case "i":
                result = new ItemStack(Objects.requireNonNull(Catalog.items.get(s[1]), token), n);
                break;
            case "circuit":
                result = GTUtility.getIntegratedCircuit(Integer.parseInt(s[1]));
                break;
            case "minecraft":
                result = GameRegistry.findItemStack("minecraft", s[1], n);
                if (result != null && s.length == 3) result.setItemDamage(Integer.parseInt(s[2]));
                break;
            default:
                result = GTOreDictUnificator.get(OrePrefixes.getPrefix(s[0]), material(s[1]), n);
        }
        if (result == null || result.getItem() == null) throw new IllegalArgumentException("Missing item " + token);
        return result;
    }

    static FluidStack fluid(String token, int n) {
        FluidStack result;
        if (token.startsWith("f:"))
            result = new FluidStack(Objects.requireNonNull(Catalog.liquids.get(token.substring(2)), token), n);
        else if (token.startsWith("raw:")) result = FluidRegistry.getFluidStack(token.substring(4), n);
        else if (token.startsWith("molten:")) result = material(token.substring(7)).getMolten(n);
        else if (java.util.Arrays.asList("Air", "Nitrogen", "Argon", "Oxygen", "Chlorine", "Hydrogen", "CarbonDioxide")
            .contains(token)) result = material(token).getGas(n);
        else if (token.equals("Steam")) result = Materials.Steam.getGas(n);
        else {
            Materials m = material(token);
            result = m.getFluid(n);
            if (result == null) result = m.getGas(n);
        }
        return Objects.requireNonNull(result, "Missing fluid " + token);
    }

    static FluidStack[] fluids(Map<String, Integer> table) {
        return table == null ? new FluidStack[0]
            : table.entrySet()
                .stream()
                .map(e -> fluid(e.getKey(), e.getValue()))
                .toArray(FluidStack[]::new);
    }

    static int registered, skipped;

    static void add(RecipeMap<?> map, Catalog.Formula r, String id) {
        if (r.out != null) for (String token : r.out.keySet())
            if (token.startsWith("m:") && !Catalog.data.machines[Integer.parseInt(token.substring(2)) - 1].enabled())
                return;
        try {
            List<Object> input = new ArrayList<>();
            if (r.items != null) r.items.forEach((key, n) -> {
                if (key.startsWith("tierCircuit:")) {
                    Materials[] tiers = { Materials.LV, Materials.MV, Materials.HV, Materials.EV };
                    input.add(new Object[] { OrePrefixes.circuit.get(tiers[Integer.parseInt(key.substring(12))]), n });
                } else input.add(item(key, n));
            });
            List<ItemStack> output = new ArrayList<>();
            if (r.out != null) r.out.forEach((k, n) -> output.add(item(k, n)));
            if (r.eu < 1 || r.ticks < 1 || (input.isEmpty() && (r.fluids == null || r.fluids.isEmpty())))
                throw new IllegalArgumentException("Empty recipe");
            GTRecipeBuilder b = GTValues.RA.stdBuilder();
            if (input.stream()
                .allMatch(x -> x instanceof ItemStack)) b.itemInputs(input.toArray(new ItemStack[0]));
            else b.itemInputs(input.toArray());
            b.itemOutputs(output.toArray(new ItemStack[0]));
            if (r.chances != null) b.outputChances(r.chances);
            Collection<GTRecipe> result = b.fluidInputs(fluids(r.fluids))
                .fluidOutputs(fluids(r.liquids))
                .duration(r.ticks)
                .eut(r.eu)
                .addTo(map);
            Registration.record(id + " " + r.items + " " + r.fluids + " -> " + r.out + " " + r.liquids, map, result);
            if (result.isEmpty()) {
                skipped++;
                return;
            }
            registered++;
        } catch (RuntimeException ex) {
            skipped++;
            Registration.rejected(id + " " + r.items + " + " + r.fluids + " -> " + r.out + " + " + r.liquids, ex);
        }
    }

    private static void diagnoseProfile() {
        if (!Config.modes.containsValue(false)) return;
        Map<Catalog.Formula, String> active = new LinkedHashMap<>();
        for (Catalog.Spec s : Catalog.data.machines)
            if (s.enabled()) for (Catalog.Formula r : s.recipes) active.put(r, "MTE " + s.l.meta);
        for (Workshops.Line line : Catalog.data.workshops)
            for (Catalog.Formula r : line.recipes) active.put(r, line.key);
        for (Catalog.Formula r : Catalog.shop.recipes) active.put(r, "fabrication " + r.out);
        Set<String> reachable = new HashSet<>();
        boolean changed;
        do {
            changed = false;
            for (Catalog.Formula r : active.keySet()) {
                if (!blocked(r, reachable).isEmpty()) continue;
                if (r.out != null) changed |= reachable.addAll(r.out.keySet());
                if (r.liquids != null) changed |= reachable.addAll(r.liquids.keySet());
            }
        } while (changed);
        Set<String> warnings = new LinkedHashSet<>();
        active.forEach((r, k) -> {
            Set<String> deps = blocked(r, reachable);
            if (!deps.isEmpty()) warnings.add(k + " requires " + deps);
        });
        for (String warning : warnings) IndustrialRenaissance.log.warn("GTIR disabled production path: {}", warning);
    }

    private static Set<String> blocked(Catalog.Formula r, Set<String> reachable) {
        Set<String> inputs = new LinkedHashSet<>();
        if (r.items != null) inputs.addAll(r.items.keySet());
        if (r.fluids != null) inputs.addAll(r.fluids.keySet());
        inputs.removeIf(k -> !(k.startsWith("i:") || k.startsWith("f:")) || reachable.contains(k));
        return inputs;
    }

    static void install() {
        diagnoseProfile();
        int number = 0;
        for (Catalog.Formula r : Catalog.shop.recipes) add(RecipeMaps.assemblerRecipes, r, "fabrication/" + (++number));
        if (Catalog.data.assembler != null) for (Catalog.Formula r : Catalog.data.assembler)
            add(RecipeMaps.assemblerRecipes, r, "assembler/" + (++number));
        for (Catalog.Spec s : Catalog.data.machines) if (s.map != null && s.enabled())
            for (int i = 0; i < s.recipes.length; i++) add(s.map, s.recipes[i], "MTE " + s.l.meta + "/" + (i + 1));
        if (Config.integration && Catalog.data.machines[6].enabled()
            && !net.minecraftforge.oredict.OreDictionary.getOres("fuelCoke", false)
                .isEmpty()) {
            Collection<GTRecipe> result = GTValues.RA.stdBuilder()
                .itemInputs(new Object[] { new Object[] { "fuelCoke", 1 } })
                .fluidInputs(Materials.Water.getFluid(120))
                .fluidOutputs(fluid("f:wetsteam", 18000))
                .duration(380)
                .eut(16)
                .addTo(Catalog.data.machines[6].map);
            Registration.record("integration/fuelCoke", Catalog.data.machines[6].map, result);
            if (!result.isEmpty()) registered++;
        }
        Workshops.install();
        IndustrialRenaissance.log
            .info("GTIR recipe audit: {} accepted, {} rejected (excluding logistics)", registered, skipped);
    }
}
