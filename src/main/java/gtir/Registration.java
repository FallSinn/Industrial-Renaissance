package gtir;

import java.util.Collection;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

import net.minecraft.item.ItemStack;
import net.minecraft.item.crafting.CraftingManager;
import net.minecraft.item.crafting.IRecipe;

import gregtech.api.recipe.RecipeMap;
import gregtech.api.recipe.RecipeMaps;
import gregtech.api.util.GTRecipe;

/** Compare builder results against the live registries, including removals by later mods. */
public final class Registration {

    private static final Map<RecipeMap<?>, Map<GTRecipe, String>> accepted = new LinkedHashMap<>();
    private static int rejected;
    private static final Set<String> logistics = new HashSet<>(), atmosphere = new HashSet<>();

    public static void record(String id, RecipeMap<?> map, Collection<GTRecipe> added) {
        if (added.isEmpty()) {
            rejected++;
            IndustrialRenaissance.log.error("GTIR rejected {} on {}", id, map.unlocalizedName);
            return;
        }
        if (id.startsWith("logistics MTE")) logistics.add(id);
        if (id.startsWith("atmosphere MTE")) atmosphere.add(id);
        for (GTRecipe recipe : added) accepted.computeIfAbsent(map, k -> new IdentityHashMap<>())
            .put(recipe, id);
    }

    static void rejected(String id, RuntimeException error) {
        rejected++;
        IndustrialRenaissance.log.error("GTIR unresolved " + id, error);
    }

    static boolean assembly(GTRecipe r) {
        return r.mEnabled && !r.mFakeRecipe
            && r.mEUt > 0
            && r.mEUt <= 128
            && r.mSpecialValue == 0
            && r.mSpecialItems == null;
    }

    private static void verify(Catalog.Spec s, String name, String[][] mask, int offset, int minimum) {
        if (s.prototype.getStructureDefinition()
            .getStructureFor(name).length == 0)
            throw new IllegalStateException("Missing StructureLib piece " + s.l.meta + "/" + name);
        int markers = 0, frames = 0;
        boolean ok = mask.length == s.l.depth;
        for (int z = 0; z < mask.length; z++) {
            ok &= mask[z].length == s.l.height;
            for (int y = 0; y < mask[z].length; y++) {
                String row = mask[z][y];
                ok &= row.length() == s.l.width;
                for (int x = 0; x < row.length(); x++) {
                    if (row.charAt(x) == 'F') frames++;
                    if (row.charAt(x) == '~') {
                        markers++;
                        ok &= z == 0 && y == s.l.height - 2 && x == offset;
                    }
                }
            }
        }
        if (!ok || markers != 1 || frames < minimum + s.requiredPorts())
            throw new IllegalStateException("GTIR invalid layout " + s.l.meta + "/" + name);
    }

    static void finish() {
        int count = 0;
        for (Catalog.Spec s : Catalog.data.machines) {
            Catalog.Layout l = s.l;
            verify(s, "main", l.shape, l.front, l.casings / 2);
            verify(s, "previous", l.previous, l.width / 2, l.previousMin);
            count += 2;
            if (l.legacy != null) {
                verify(s, "legacy", l.legacy, l.width / 2, l.legacyMin);
                count++;
            }
        }
        IndustrialRenaissance.log.info("GTIR StructureLib compiled {} layouts", count);
        RecipeMap<?> industrial = Catalog.data.machines[100].map;
        if (Config.recipes && Catalog.data.machines[100].enabled()) {
            for (GTRecipe r : RecipeMaps.assemblerRecipes.getAllRecipes()) {
                if (!assembly(r)) continue;
                GTRecipe copy = r.copy();
                copy.setRecipeCategory(industrial.getDefaultRecipeCategory());
                industrial.getBackend()
                    .compileRecipe(copy);
            }
            IndustrialRenaissance.log.info(
                "GTIR #101 MV assembler map: {} recipes",
                industrial.getAllRecipes()
                    .size());
        }
        int present = 0, missing = 0;
        for (Map.Entry<RecipeMap<?>, Map<GTRecipe, String>> batch : accepted.entrySet()) {
            RecipeMap<?> map = batch.getKey();
            Map<GTRecipe, String> pending = batch.getValue();
            int planned = pending.size();
            for (GTRecipe r : map.getAllRecipes()) if (pending.remove(r) != null) present++;
            for (String key : pending.values())
                IndustrialRenaissance.log.error("GTIR missing from final map {}: {}", map.unlocalizedName, key);
            missing += pending.size();
            IndustrialRenaissance.log
                .info("GTIR map {} retained {}/{}", map.unlocalizedName, planned - pending.size(), planned);
        }
        accepted.clear();
        IndustrialRenaissance.log
            .info("GTIR builders: logistics={} atmosphere={}", logistics.size(), atmosphere.size());
        if (Config.recipes && Config.logistics && logistics.size() != 48)
            IndustrialRenaissance.log.error("GTIR incomplete logistics map");
        Set<Integer> crafted = new HashSet<>();
        if (Config.recipes) {
            ItemStack sample = Catalog.data.workshops[0].machines[0].getStackForm(1);
            for (Object entry : CraftingManager.getInstance()
                .getRecipeList()) {
                ItemStack stack = ((IRecipe) entry).getRecipeOutput();
                if (stack == null || stack.getItem() != sample.getItem()) continue;
                int id = stack.getItemDamage();
                if (id >= Workshops.FIRST && id < Workshops.FIRST + 165) crafted.add(id);
            }
            for (int i = Workshops.FIRST; i < Workshops.FIRST + 165; i++)
                if (!crafted.contains(i)) IndustrialRenaissance.log.error("GTIR no crafting output for MTE {}", i);
        }
        IndustrialRenaissance.log.info(
            "GTIR registry retained={} rejected={} missing={} workshopCrafts={} logistics={}",
            present,
            rejected,
            missing,
            crafted.size(),
            Config.logistics);
    }
}
