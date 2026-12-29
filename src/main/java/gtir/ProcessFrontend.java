package gtir;

import static gregtech.api.gui.modularui.GTUITextures.*;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

import net.minecraft.item.ItemStack;

import com.gtnewhorizons.modularui.api.drawable.UITexture;
import com.gtnewhorizons.modularui.api.math.Pos2d;

import gregtech.api.recipe.BasicUIPropertiesBuilder;
import gregtech.api.recipe.NEIRecipePropertiesBuilder;
import gregtech.api.recipe.RecipeMap;
import gregtech.api.recipe.RecipeMapBuilder;
import gregtech.api.recipe.RecipeMapFrontend;

/** One NEI template per map. Basic machines have at most one tank per direction. */
final class ProcessFrontend extends RecipeMapFrontend {

    enum Style {

        ORE(2, 3, 2, 2, PROGRESSBAR_SIFT),
        CHEM(3, 2, 3, 2, PROGRESSBAR_MIXER),
        METAL(3, 1, 2, 2, PROGRESSBAR_BENDING),
        GAS(1, 1, 3, 3, PROGRESSBAR_ARROW_MULTIPLE),
        WATER(1, 2, 3, 3, PROGRESSBAR_BATH),
        RECOVERY(2, 3, 1, 2, PROGRESSBAR_RECYCLE),
        HEAT(2, 2, 2, 2, PROGRESSBAR_BOILER_HEAT),
        CRYSTAL(1, 2, 2, 1, PROGRESSBAR_COMPRESS),
        SEPARATION(2, 2, 2, 3, PROGRESSBAR_EXTRACT),
        ATMOSPHERE(1, 1, 1, 1, PROGRESSBAR_ARROW),
        COMPLEX(3, 3, 3, 3, PROGRESSBAR_ASSEMBLE);

        final int[] widths;
        final UITexture bar;

        Style(int a, int b, int c, int d, UITexture bar) {
            widths = new int[] { a, b, c, d };
            this.bar = bar;
        }
    }

    static int[] limits(Catalog.Formula[] rules) {
        int[] n = new int[4];
        for (Catalog.Formula r : rules) {
            n[0] = Math.max(n[0], r.items.size());
            n[1] = Math.max(n[1], r.out.size());
            n[2] = Math.max(n[2], r.fluids.size());
            n[3] = Math.max(n[3], r.liquids.size());
        }
        return n;
    }

    static RecipeMap<?> create(String key, String style, int[] n, Supplier<ItemStack> stack) {
        Style s = Style.valueOf(style);
        Slots grid = new Slots(s, n, key.startsWith("gtir.line."));
        return RecipeMapBuilder.of(key)
            .maxIO(n[0], n[1], n[2], n[3])
            .minInputs(0, 0)
            .progressBar(s.bar)
            .progressBarPos(78, 25)
            .logoPos(79, 62)
            .frontend((ui, nei) -> new ProcessFrontend(ui, nei, grid))
            .neiHandlerInfo(b -> b.setDisplayStack(stack.get()))
            .build();
    }

    static final class Slots {

        final int[] cols, rows = new int[4], y = new int[4];

        Slots(Style style, int[] n, boolean basic) {
            cols = style.widths.clone();
            for (int j = 0; j < 4; j++) rows[j] = (n[j] + cols[j] - 1) / cols[j];
            for (int j = 0; j < 2; j++) {
                int k = j + 2;
                if (rows[j] + rows[k] > 4) {
                    cols[j] = cols[k] = 3;
                    rows[j] = (n[j] + 2) / 3;
                    rows[k] = (n[k] + 2) / 3;
                }
                if (rows[j] + rows[k] > 4) throw new IllegalArgumentException("NEI height: " + style);
                boolean split = n[j] * n[k] != 0;
                y[j] = split ? 6 : (basic ? 33 : 42) - 9 * rows[j];
                y[k] = split ? (basic ? 61 : 79) - 18 * rows[k] : (basic ? 33 : 42) - 9 * rows[k];
                if (split && y[j] + 18 * rows[j] > y[k]) throw new IllegalArgumentException("Slot overlap: " + style);
            }
        }

        List<Pos2d> positions(int j, int n) {
            ArrayList<Pos2d> list = new ArrayList<>(n);
            int start = (j % 2 == 0 ? 40 : 136) - 9 * Math.min(n, cols[j]);
            for (int i = 0; i < n; i++) list.add(new Pos2d(start + 18 * (i % cols[j]), y[j] + 18 * (i / cols[j])));
            return list;
        }
    }

    private final Slots slots;

    ProcessFrontend(BasicUIPropertiesBuilder ui, NEIRecipePropertiesBuilder nei, Slots slots) {
        super(ui, nei);
        this.slots = slots;
    }

    @Override
    public List<Pos2d> getItemInputPositions(int n) {
        return slots.positions(0, n);
    }

    @Override
    public List<Pos2d> getItemOutputPositions(int n) {
        return slots.positions(1, n);
    }

    @Override
    public List<Pos2d> getFluidInputPositions(int n) {
        return slots.positions(2, n);
    }

    @Override
    public List<Pos2d> getFluidOutputPositions(int n) {
        return slots.positions(3, n);
    }
}
