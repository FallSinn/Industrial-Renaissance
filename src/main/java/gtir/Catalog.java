package gtir;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

import net.minecraft.block.Block;
import net.minecraft.block.material.Material;
import net.minecraft.creativetab.CreativeTabs;
import net.minecraft.item.Item;
import net.minecraftforge.fluids.Fluid;
import net.minecraftforge.fluids.FluidRegistry;

import com.google.gson.Gson;
import com.gtnewhorizon.structurelib.structure.IStructureDefinition;

import cpw.mods.fml.common.registry.GameRegistry;
import gregtech.api.interfaces.IIconContainer;
import gregtech.api.recipe.RecipeMap;
import gregtech.api.recipe.RecipeMapBuilder;

final class Catalog {

    static final Set<Item> catalysts = new HashSet<>();
    static final Map<String, Item> items = new HashMap<>();
    static final Map<String, Block> blocks = new HashMap<>();
    static final Map<String, Fluid> liquids = new LinkedHashMap<>();

    static class Part {

        String key, name, kind, icon;
        int temp;
        boolean gas;
    }

    static class Layout {

        int id, meta, width, height, depth, casings, cores, linings, parallel;
        boolean muffler, expandable;
        String[][] shape, legacy, previous;
        int front, previousMin, frames, glass, coils, gt;
        int tier, group, rate, power, legacyMin;
        String gas;
    }

    static class Formula {

        Map<String, Integer> items, fluids, out, liquids;
        int ticks, eu;
        int[] chances;
    }

    static class Spec {

        int id;
        String name, mode, style;
        Formula[] recipes;
        transient int group, tier;
        transient Layout l;
        transient RecipeMap<?> map;
        transient Plant prototype;
        transient IIconContainer front, active;
        transient IStructureDefinition<Plant> shape;
        transient int ports;
        static final int IN = 1, OUT = 2, FILL = 4, DRAIN = 8;

        boolean uses(int bit) {
            return (ports & bit) != 0;
        }

        int requiredPorts() {
            return 2 + Integer.bitCount(ports) + (l.muffler ? 1 : 0);
        }

        int portMask() {
            if (id == 25) return IN | OUT;
            if (id == 11) return FILL | OUT;
            if (storage() || field()) return FILL | DRAIN;
            if (id == 101) return IN | FILL | OUT;
            if (id > 101) return DRAIN;
            int mask = 0;
            int[] limits = ProcessFrontend.limits(recipes);
            for (int i = 0; i < 4; i++) if (limits[i] > 0) mask |= 1 << i;
            return mask;
        }

        boolean storage() {
            return id == 1 || id == 2 || id == 5 || id == 25 || id == 98 || id == 99;
        }

        boolean field() {
            return id == 11 || id == 26 || id == 51 || id == 52 || id == 77;
        }

        boolean enabled() {
            return Config.modes.get(storage() ? "storage" : field() ? "mining" : mode);
        }

        Block block(String type) {
            return blocks.get(type + "_" + group);
        }

        String key() {
            return "gtir.machine." + id;
        }

        String recipeKey() {
            return "gtir.recipe." + id;
        }
    }

    static class Processes {

        Workshops.Line[] workshops;
        Part[] items, fluids;
        Spec[] machines;
        Formula[] assembler;
    }

    static class Workshop {

        Part[] parts;
        Formula[] recipes;
    }

    static Processes data;
    static Workshop shop;

    private static <T> T read(String name, Class<T> type) {
        try (Reader reader = new InputStreamReader(
            Objects.requireNonNull(Catalog.class.getResourceAsStream("/assets/gtir/data/" + name + ".json"), name),
            StandardCharsets.UTF_8)) {
            return new Gson().fromJson(reader, type);
        } catch (IOException e) {
            throw new IllegalStateException(name, e);
        }
    }

    static void load() {
        data = read("catalog", Processes.class);
        shop = read("fabrication", Workshop.class);
        Layout[] layouts = read("layout", Layout[].class);
        if (layouts.length != 109 || data.machines.length != 109)
            throw new IllegalStateException("GTIR catalog length");
        for (Part p : shop.parts) add(p);
        for (Part p : data.items) add(p);
        for (Part p : data.fluids) {
            Fluid f = new Fluid("gtir." + p.key).setTemperature(p.temp)
                .setGaseous(p.gas)
                .setDensity(p.gas ? -100 : 1000)
                .setViscosity(p.gas ? 200 : 1000);
            if (!FluidRegistry.registerFluid(f)) throw new IllegalStateException(f.getName());
            liquids.put(p.key, f);
        }
        for (int i = 0; i < layouts.length; i++) {
            Spec s = data.machines[i];
            s.l = layouts[i];
            s.tier = s.l.tier;
            s.group = s.l.group;
            s.ports = s.portMask();
            if (s.id != i + 1 || s.id != s.l.id || s.l.meta != IndustrialRenaissance.FIRST + i + (i >= 100 ? 48 : 0))
                throw new IllegalStateException("GTIR catalog order");
        }
    }

    static void maps() {
        for (Spec s : data.machines) if (!s.field() && !s.storage()) {
            if (s.id == 101) {
                s.map = RecipeMapBuilder.of(s.recipeKey(), gregtech.api.recipe.maps.AssemblerBackend::new)
                    .maxIO(9, 1, 1, 0)
                    .minInputs(1, 0)
                    .progressBar(gregtech.api.gui.modularui.GTUITextures.PROGRESSBAR_ASSEMBLE)
                    .neiHandlerInfo(b -> b.setDisplayStack(s.prototype.getStackForm(1)))
                    .build();
                continue;
            }
            int[] io = s.id > 101 ? new int[] { 0, 0, 0, 1 } : ProcessFrontend.limits(s.recipes);
            s.map = ProcessFrontend.create(s.recipeKey(), s.style, io, () -> s.prototype.getStackForm(1));
        }
    }

    private static void add(Part p) {
        String n = "gtir." + p.key;
        if ("block".equals(p.kind)) {
            Block b = new Shell().setBlockName(n)
                .setBlockTextureName("gtir:" + p.key)
                .setCreativeTab(CreativeTabs.tabBlock)
                .setHardness(4)
                .setResistance(12);
            GameRegistry.registerBlock(b, p.key);
            blocks.put(p.key, b);
            items.put(p.key, Item.getItemFromBlock(b));
        } else {
            Item item = new Item().setUnlocalizedName(n)
                .setTextureName("gtir:" + (p.icon == null ? p.key : p.icon))
                .setCreativeTab(CreativeTabs.tabMaterials);
            GameRegistry.registerItem(item, p.key);
            items.put(p.key, item);
            if ("catalyst".equals(p.kind)) catalysts.add(item);
        }
    }

    private static final class Shell extends Block {

        Shell() {
            super(Material.iron);
            setHarvestLevel("pickaxe", 1);
        }
    }
}
