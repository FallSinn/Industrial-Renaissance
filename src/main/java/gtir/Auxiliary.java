package gtir;

import static gregtech.api.recipe.check.CheckRecipeResultRegistry.*;

import net.minecraft.init.Blocks;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.world.World;
import net.minecraft.world.WorldServer;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.common.util.FakePlayerFactory;
import net.minecraftforge.event.world.BlockEvent;
import net.minecraftforge.fluids.FluidStack;

import com.mojang.authlib.GameProfile;

import gregtech.api.enums.GTValues;
import gregtech.api.enums.Materials;
import gregtech.api.interfaces.tileentity.IGregTechTileEntity;
import gregtech.api.recipe.check.CheckRecipeResult;
import gregtech.api.util.GTUtility;
import gregtech.common.UndergroundOil;

/** Auxiliary jobs are paid before ejection. Buffers are server-side and never expose live references. */
final class Auxiliary extends JobState {

    final Plant p;
    final int id;
    final FluidStack[] tanks = new FluidStack[4];
    ItemStack stored;
    // Extracted batches are already paid for. Keep them until the output accepts them.
    ItemStack pendingItem;
    FluidStack pendingFluid;
    // Jobs saved before 0.2 paid up front. Absent tag therefore means already paid.
    private boolean waterDue;

    static final int STORE = 1, RELEASE = 2, DRILL = 3, QUARRY = 4;

    Auxiliary(Plant p) {
        this.p = p;
        id = p.spec.id;
    }

    int capacity() {
        return Balance.capacity(Config.tank, p.spec.tier, p.extensions, p.upgrade(), id == 25);
    }

    boolean occupied() {
        return total() > 0 || pendingItem != null || pendingFluid != null;
    }

    CheckRecipeResult recover() {
        return p.spec.storage() ? startRelease() : field();
    }

    int total() {
        long count = stock;
        for (FluidStack f : tanks) if (f != null) count += f.amount;
        return Bounds.clamp(count, 0, Integer.MAX_VALUE);
    }

    int pressure() {
        return id == 2 ? 100 + Bounds.clamp(700L * total() / capacity(), 0, 700) : 100;
    }

    private CheckRecipeResult run(int op, int ticks) {
        action = op;
        p.runningParallel = 1;
        p.mEfficiency = 10000 - (p.getIdealStatus() - p.getRepairStatus()) * 1000;
        p.mEfficiencyIncrease = 10000;
        p.lEUt = -Math.max(1L, (GTValues.V[p.spec.tier] * (p.spec.field() ? 40L : 10L) * Config.energy) / 10000);
        p.mMaxProgresstime = Math.max(5, ticks * 100 / Config.speed);
        p.mOutputFluids = null;
        p.mOutputItems = null;
        p.updateSlots();
        p.markDirty();
        return SUCCESSFUL;
    }

    CheckRecipeResult start() {
        p.runningParallel = 0;
        if (p.spec.field()) return field();
        IGregTechTileEntity t = p.getBaseMetaTileEntity();
        boolean release = t.getWorld()
            .isBlockIndirectlyGettingPowered(t.getXCoord(), t.getYCoord(), t.getZCoord());
        if (release) return startRelease();
        if (id == 99 && total() > 0 && action != RELEASE) {
            CheckRecipeResult result = startRelease();
            if (result.wasSuccessful()) return result;
            // Automatic release must not prevent filling another available channel.
        }
        if (id == 25) {
            int space = capacity() - stock;
            if (space <= 0) return ITEM_OUTPUT_FULL;
            for (ItemStack in : p.getStoredInputs()) {
                if (in == null || in.stackSize < 1
                    || in.getMaxStackSize() < 2
                    || GTUtility.getFluidForFilledItem(in, true) != null) continue;
                if (stored != null && (!stored.isItemEqual(in) || !ItemStack.areItemStackTagsEqual(stored, in)))
                    continue;
                ItemStack take = in.copy();
                take.stackSize = Math.min(space, Math.min(in.stackSize, in.getMaxStackSize()));
                if (!p.depleteInput(take)) continue;
                stock += take.stackSize;
                stored = take;
                stored.stackSize = 1;
                return run(STORE, 12);
            }
        } else for (FluidStack in : p.getStoredFluids()) {
            if (in == null || in.amount <= 0 || !accepts(in)) continue;
            int k = slot(in);
            if (k < 0) continue;
            FluidStack f = tanks[k];
            int room = capacity() - (f == null ? 0 : f.amount);
            if (room <= 0) continue;
            FluidStack take = in.copy();
            take.amount = Math.min(
                room,
                Math.min(in.amount, id == 2 ? Math.max(250, 5000 - 5 * pressure()) : 8000 * (1 + p.extensions)));
            int drained = p.depleteInputQuantity(take, false);
            if (drained <= 0) continue;
            if (f == null) {
                take.amount = drained;
                tanks[k] = take;
            } else f.amount += drained;
            return run(STORE, id == 2 ? 10 + pressure() / 50 : 10);
        }
        if (id == 99 && total() > 0) return startRelease();
        return NO_RECIPE;
    }

    private int dischargeAmount(FluidStack f) {
        return Math.min(f.amount, id == 2 ? pressure() * 10 : 8000 * (1 + p.extensions));
    }

    private CheckRecipeResult startRelease() {
        if (id == 25) {
            if (stock <= 0 || stored == null) return NO_RECIPE;
            ItemStack out = stored.copy();
            out.stackSize = Math.min(stock, out.getMaxStackSize());
            return p.transfer(out, false) ? run(RELEASE, 12) : ITEM_OUTPUT_FULL;
        }
        boolean hasFluid = false;
        for (int j = 0; j < tanks.length; j++) {
            int k = (cursor + j) % 4;
            FluidStack f = tanks[k];
            if (f == null || f.amount <= 0) continue;
            hasFluid = true;
            FluidStack out = f.copy();
            out.amount = dischargeAmount(f);
            if (!p.transfer(out, false)) continue;
            channel = k;
            return run(RELEASE, 10);
        }
        return hasFluid ? FLUID_OUTPUT_FULL : NO_RECIPE;
    }

    int slot(FluidStack input) {
        int empty = -1;
        for (int k = 0; k < (id == 99 ? 4 : 1); k++) {
            if (tanks[k] == null) {
                if (empty < 0) empty = k;
            } else if (tanks[k].isFluidEqual(input)) return k;
        }
        return empty;
    }

    boolean accepts(FluidStack f) {
        switch (id) {
            case 1:
                return !f.getFluid()
                    .isGaseous(f);
            case 2:
                return f.getFluid()
                    .isGaseous(f);
            case 5:
                return f.isFluidEqual(Materials.Steam.getGas(1));
            case 98:
                return f.getFluid()
                    .getTemperature(f) >= 400;
            default:
                return id == 99;
        }
    }

    void finish() {
        if (action == RELEASE && p.spec.storage()) {
            if (id == 25 && stored != null && stock > 0) {
                ItemStack out = stored.copy();
                int n = Math.min(stock, out.getMaxStackSize());
                out.stackSize = n;
                if (p.transfer(out, true)) {
                    stock -= n;
                    if (stock == 0) stored = null;
                }
            } else if (tanks[channel] != null) {
                FluidStack f = tanks[channel], out = f.copy();
                int n = out.amount = dischargeAmount(f);
                if (p.transfer(out, true)) {
                    f.amount -= n;
                    if (f.amount == 0) tanks[channel] = null;
                }
                cursor = (channel + 1) % 4;
            }
        } else if (p.spec.field()) {
            int paidJob = action;
            action = 0;
            if (pendingItem == null && pendingFluid == null
                && Config.extraction > 0
                && p.spec.enabled()
                && Config.recipes) {
                if (paidJob == QUARRY && id == 11) mine();
                else if (paidJob == DRILL && id != 11) pump(true);
            }
        }
        p.markDirty();
    }

    private CheckRecipeResult flushPending() {
        if (pendingItem != null) {
            if (!p.transfer(pendingItem.copy(), false) || !p.transfer(pendingItem, true)) return ITEM_OUTPUT_FULL;
            pendingItem = null;
            p.markDirty();
        }
        if (pendingFluid != null) {
            if (!p.transfer(pendingFluid.copy(), false) || !p.transfer(pendingFluid, true)) return FLUID_OUTPUT_FULL;
            pendingFluid = null;
            p.markDirty();
        }
        return SUCCESSFUL;
    }

    CheckRecipeResult field() {
        // A pending batch must be delivered before probing/depleting a new deposit.
        if (pendingItem != null || pendingFluid != null) {
            CheckRecipeResult result = flushPending();
            if (!result.wasSuccessful()) return result;
            return NO_RECIPE;
        }
        if (Config.extraction == 0) return NO_RECIPE;
        FluidStack water = Materials.Water.getFluid(id == 11 ? 100 : 250 * p.spec.tier);
        if (!p.depleteInput(water, true)) return NO_DRILLING_FLUID;
        if (id == 11) {
            if (!p.transfer(new ItemStack(Blocks.cobblestone), false)) return ITEM_OUTPUT_FULL;
            if (!armed(t()) || !stone()) return NO_RECIPE;
        } else if (!pump(false)) return NO_RECIPE;
        waterDue = true;
        return run(id == 11 ? QUARRY : DRILL, (id == 11 ? 160 : 240) * 100 / Config.extraction);
    }

    private boolean payWater() {
        if (!waterDue) return true;
        FluidStack water = Materials.Water.getFluid(id == 11 ? 100 : 250 * p.spec.tier);
        if (!p.depleteInput(water, true) || !p.depleteInput(water)) return false;
        waterDue = false;
        p.updateSlots();
        return true;
    }

    boolean pump(boolean commit) {
        IGregTechTileEntity t = p.getBaseMetaTileEntity();
        World w = t.getWorld();
        int range = id == 77 ? 9 : 1;
        float rate = (id == 26 ? 1 : id == 51 ? 3 : id == 52 ? 2 : 6) * (p.upgrade() ? 1.5f : 1f);
        for (int j = 0; j < range; j++) {
            int k = (cursor + j) % range;
            int x = (t.getXCoord() >> 4) + (range == 1 ? 0 : k % 3 - 1),
                z = (t.getZCoord() >> 4) + (range == 1 ? 0 : k / 3 - 1);
            if (!w.getChunkProvider()
                .chunkExists(x, z)) continue;
            FluidStack f = OilProbe.read(w, x, z, rate);
            if (f == null || f.amount <= 0) continue;
            boolean oil = f.isFluidEqual(Materials.Oil.getFluid(1)) || f.isFluidEqual(Materials.OilMedium.getFluid(1));
            if (id == 26 && !oil) continue;
            if (id == 51 && !oil
                && !f.isFluidEqual(Materials.OilHeavy.getFluid(1))
                && !f.isFluidEqual(Materials.OilExtraHeavy.getFluid(1))) continue;
            if (!p.transfer(f, false)) continue;
            if (commit) {
                if (!payWater()) return false;
                FluidStack real = UndergroundOil.undergroundOil(w, x, z, rate);
                if (real == null || real.amount <= 0) return false;
                cursor = (k + 1) % range;
                pendingFluid = real.copy();
                p.markDirty();
                flushPending();
                return true;
            }
            return true;
        }
        return false;
    }

    // Obsidian marks the centre ABOVE the cut. The marker and live signal must
    // still be present at commit. Never retarget a paid operation to another block.
    private IGregTechTileEntity t() {
        return p.getBaseMetaTileEntity();
    }

    private boolean armed(IGregTechTileEntity t) {
        World w = t.getWorld();
        int x = t.getXCoord(), y = t.getYCoord(), z = t.getZCoord();
        return t.getOwnerUuid() != null && y >= 4
            && w.isBlockIndirectlyGettingPowered(x, y, z)
            && w.getBlock(x, y - 2, z) == Blocks.obsidian;
    }

    private boolean valid(World w, int x, int y, int z) {
        return y > 0 && w.getChunkProvider()
            .chunkExists(x >> 4, z >> 4)
            && w.getBlock(x, y, z) == Blocks.stone
            && w.getBlockMetadata(x, y, z) == 0
            && w.getTileEntity(x, y, z) == null;
    }

    boolean stone() {
        IGregTechTileEntity t = t();
        while (cursor < 144) {
            int x = Balance.quarryX(t.getXCoord(), cursor), z = Balance.quarryZ(t.getZCoord(), cursor);
            if (!t.getWorld()
                .getChunkProvider()
                .chunkExists(x >> 4, z >> 4)) return false;
            if (valid(t.getWorld(), x, Balance.quarryY(t.getYCoord(), cursor), z)) return true;
            cursor++;
        }
        return false;
    }

    void mine() {
        IGregTechTileEntity t = t();
        if (!armed(t) || cursor >= 144) return;
        WorldServer w = (WorldServer) t.getWorld();
        int x = Balance.quarryX(t.getXCoord(), cursor), z = Balance.quarryZ(t.getZCoord(), cursor);
        int y = Balance.quarryY(t.getYCoord(), cursor);
        if (!valid(w, x, y, z)) return;
        FakePlayer actor = FakePlayerFactory.get(w, new GameProfile(t.getOwnerUuid(), t.getOwnerName()));
        actor.setPosition(x + .5, y + 1, z + .5);
        if (!w.canMineBlock(actor, x, y, z)
            || MinecraftForge.EVENT_BUS.post(new BlockEvent.BreakEvent(x, y, z, w, Blocks.stone, 0, actor))) {
            cursor++;
            return;
        }
        ItemStack out = new ItemStack(Blocks.cobblestone);
        if (armed(t) && valid(w, x, y, z) && p.transfer(out, false) && payWater() && w.setBlockToAir(x, y, z)) {
            cursor++;
            pendingItem = out.copy();
            p.markDirty();
            flushPending();
        }
    }

    void write(NBTTagCompound root) {
        NBTTagCompound n = new NBTTagCompound();
        writeCounters(n);
        n.setBoolean("waterDue", waterDue);
        if (id == 11) n.setBoolean("markedCut", true);
        if (stored != null) n.setTag("sample", stored.writeToNBT(new NBTTagCompound()));
        if (pendingItem != null) n.setTag("pendingItem", pendingItem.writeToNBT(new NBTTagCompound()));
        if (pendingFluid != null) n.setTag("pendingFluid", pendingFluid.writeToNBT(new NBTTagCompound()));
        for (int j = 0; j < tanks.length; j++)
            if (tanks[j] != null) n.setTag("tank" + j, tanks[j].writeToNBT(new NBTTagCompound()));
        root.setTag("gtirStore", n);
    }

    void read(NBTTagCompound root) {
        NBTTagCompound n = root.getCompoundTag("gtirStore");
        stored = ItemStack.loadItemStackFromNBT(n.getCompoundTag("sample"));
        pendingItem = ItemStack.loadItemStackFromNBT(n.getCompoundTag("pendingItem"));
        if (pendingItem != null && pendingItem.stackSize <= 0) pendingItem = null;
        pendingFluid = FluidStack.loadFluidStackFromNBT(n.getCompoundTag("pendingFluid"));
        if (pendingFluid != null && pendingFluid.amount <= 0) pendingFluid = null;
        loadCounters(n, stored != null);
        waterDue = n.getBoolean("waterDue");
        if (id == 11 && !n.getBoolean("markedCut")) {
            cursor = 0;
            action = 0;
        }
        if (stock == 0) stored = null;
        for (int j = 0; j < tanks.length; j++) {
            FluidStack f = FluidStack.loadFluidStackFromNBT(n.getCompoundTag("tank" + j));
            tanks[j] = f == null || f.amount <= 0 ? null : f;
        }
    }
}
