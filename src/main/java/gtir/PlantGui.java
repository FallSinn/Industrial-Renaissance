package gtir;

import java.util.function.IntSupplier;

import net.minecraft.util.StatCollector;

import com.cleanroommc.modularui.api.drawable.IKey;
import com.cleanroommc.modularui.api.widget.IWidget;
import com.cleanroommc.modularui.screen.ModularPanel;
import com.cleanroommc.modularui.value.sync.IntSyncValue;
import com.cleanroommc.modularui.value.sync.PanelSyncManager;
import com.cleanroommc.modularui.widgets.ListWidget;

import gregtech.common.gui.modularui.multiblock.base.MTEMultiBlockBaseGui;

final class PlantGui extends MTEMultiBlockBaseGui<Plant> {

    PlantGui(Plant p) {
        super(p);
    }

    private void row(ListWidget<IWidget, ?> view, PanelSyncManager manager, String key, IntSupplier read) {
        IntSyncValue value = new IntSyncValue(read);
        manager.syncValue("ir_" + key, value);
        view.child(
            IKey.dynamic(() -> StatCollector.translateToLocal("gtir.ui." + key) + " " + value.getValue())
                .asWidget()
                .fullWidth());
    }

    @Override
    protected ListWidget<IWidget, ?> createTerminalTextWidget(PanelSyncManager manager, ModularPanel parent) {
        ListWidget<IWidget, ?> view = super.createTerminalTextWidget(manager, parent);
        Plant p = multiblock;
        view.child(
            IKey.lang("gtir.mode." + p.spec.mode)
                .asWidget()
                .fullWidth());
        row(view, manager, "parallel", () -> p.mMaxProgresstime > 0 ? p.runningParallel : 0);
        row(view, manager, "eu", () -> p.mMaxProgresstime > 0 ? (int) Math.abs(p.lEUt) : 0);
        row(view, manager, "column", p::column);
        row(view, manager, "banks", () -> p.extensions);
        if (p.spec.l.coils > 0) {
            IntSyncValue winding = new IntSyncValue(() -> p.coil.ordinal());
            manager.syncValue("ir_coil", winding);
            view.child(IKey.dynamic(() -> {
                gregtech.api.enums.HeatingCoilLevel level = gregtech.api.enums.HeatingCoilLevel.values()[winding
                    .getValue()];
                return level.getTier() < 0 ? Plant.tr("gtir.hearth") + " · +0%"
                    : level.getName() + " · +" + (level.getTier() * 10) + "%";
            })
                .asWidget()
                .fullWidth());
        }
        if (p.spec.id > 101) {
            row(view, manager, "humidity", () -> p.humidity);
            row(view, manager, "batch", () -> AirCycle.batch(p.spec.l.rate));
            row(view, manager, "rate", () -> p.mMaxProgresstime > 0 ? p.spec.l.rate : 0);
            row(view, manager, "stored", () -> p.tankLevel(false));
            row(view, manager, "capacity", () -> p.tankLevel(true));
        } else if (p.spec.storage()) {
            row(view, manager, "stored", p.aux::total);
            row(view, manager, "capacity", p.aux::capacity);
            if (p.spec.id == 2) row(view, manager, "pressure", p.aux::pressure);
            if (p.spec.id == 99) row(view, manager, "channel", () -> 1 + p.aux.channel);
        } else if (p.spec.field()) {
            row(view, manager, "cursor", () -> p.aux.cursor);
        } else {
            row(view, manager, "fluids", () -> p.lastReagents);
            row(view, manager, "reagent", () -> p.lastCatalyst);
            switch (p.spec.mode) {
                case "heat":
                    row(view, manager, "heat", () -> 300 + p.conditioning * 5 * p.spec.tier);
                    break;
                case "pressure":
                    row(view, manager, "pressure", () -> 100 + p.conditioning * 4 * p.spec.tier);
                    break;
                case "vacuum":
                    row(view, manager, "pressure", () -> 101 - p.conditioning);
                    break;
                case "cooling":
                    row(view, manager, "cooling", () -> p.mInputHatches.size());
                    break;
                case "rotary":
                    row(view, manager, "rpm", () -> p.conditioning * 20 * p.spec.tier);
                    break;
                default:
                    break;
            }
        }
        return view;
    }
}
