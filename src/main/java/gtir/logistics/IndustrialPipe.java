package gtir.logistics;

import java.util.Arrays;

import net.minecraft.entity.Entity;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.util.ChatComponentTranslation;
import net.minecraft.util.StatCollector;
import net.minecraft.world.World;
import net.minecraftforge.common.util.ForgeDirection;
import net.minecraftforge.fluids.FluidStack;
import net.minecraftforge.fluids.IFluidHandler;

import com.gtnewhorizon.gtnhlib.chat.customcomponents.ChatComponentFluidName;

import cpw.mods.fml.common.FMLCommonHandler;
import gregtech.api.enums.Materials;
import gregtech.api.interfaces.ITexture;
import gregtech.api.interfaces.metatileentity.IMetaTileEntity;
import gregtech.api.interfaces.tileentity.IGregTechTileEntity;
import gregtech.api.metatileentity.implementations.MTEFluidPipe;
import gregtech.api.render.TextureFactory;
import gregtech.api.util.GTModHandler;
import gregtech.api.util.GTUtility;
import gregtech.client.iconContainers.blocks.GTCustomBlockIconContainer;

/**
 * GT provides pipe connections, paint, covers, tool interaction, rendering and channel NBT.
 * Traffic is local: no global graph, no chunk tickets, no cached neighbour references.
 */
final class IndustrialPipe extends MTEFluidPipe {

    private final Line line;
    private final ITexture badge;
    private final int[] used;
    private final byte[] inlets;
    private int setting;
    private ForgeDirection inlet = ForgeDirection.DOWN;
    private int cursor;
    private FluidStack sample;
    private int previous;
    private long total;
    private int elapsed;
    private boolean moving;

    IndustrialPipe(int id, Line kind, String tier, Materials metal, int rate, int heat, int channels) {
        super(id, kind.nameFor(tier), "gt.oreprefix.material_fluid_pipe", 0.875F, metal, rate, heat, true, channels);
        line = kind;
        used = new int[channels];
        inlets = new byte[channels];
        badge = FMLCommonHandler.instance()
            .getSide()
            .isClient() ? TextureFactory.of(GTCustomBlockIconContainer.create("gtir", "gtir_pipe/" + kind.key)) : null;
    }

    private IndustrialPipe(IndustrialPipe prototype) {
        super(
            prototype.mName,
            prototype.mThickNess,
            prototype.mMaterial,
            prototype.mCapacity,
            prototype.mHeatResistance,
            true,
            prototype.mPipeAmount);
        line = prototype.line;
        used = new int[mPipeAmount];
        inlets = new byte[mPipeAmount];
        badge = prototype.badge;
    }

    @Override
    public IMetaTileEntity newMetaEntity(IGregTechTileEntity base) {
        return new IndustrialPipe(this);
    }

    @Override
    public String getLocalizedName() {
        return StatCollector.translateToLocal(getLocalNameKey());
    }

    @Override
    protected ITexture getBaseTexture(boolean connected, int colorIndex) {
        ITexture body = super.getBaseTexture(connected, colorIndex);
        return connected || badge == null ? body : TextureFactory.of(body, badge);
    }

    @Override
    public String[] getDescription() {
        String[] gt = super.getDescription();
        // MTEFluidPipe may ask for item information during its super constructor.
        if (line == null) return gt;
        String[] desc = Arrays.copyOf(gt, gt.length + 1);
        desc[gt.length] = StatCollector.translateToLocal("gtir.pipe.desc." + line.key);
        return desc;
    }

    @Override
    public void onEntityCollidedWithBlock(World world, int x, int y, int z, Entity entity) {
        if (line != Line.CRYO && line != Line.HOT && line != Line.STEAM)
            super.onEntityCollidedWithBlock(world, x, y, z, entity);
    }

    private boolean open() {
        return line != Line.VALVE || getBaseMetaTileEntity().getRedstone() == (setting == 0);
    }

    private boolean directional() {
        return line == Line.PUMP || line == Line.MANIFOLD;
    }

    private boolean accepts(FluidStack fluid) {
        int temp = fluid.getFluid()
            .getTemperature(fluid);
        if (temp > mHeatResistance) return false;
        switch (line) {
            case BULK:
                return !fluid.getFluid()
                    .isGaseous(fluid);
            case STEAM:
                return GTModHandler.isAnySteam(fluid) || GTModHandler.isSuperHeatedSteam(fluid);
            case GAS:
                return fluid.getFluid()
                    .isGaseous(fluid);
            case FILTER:
                return sample == null || sample.isFluidEqual(fluid);
            default:
                return true;
        }
    }

    private int quota() {
        return FlowMath.quota(mCapacity * 20, line == Line.REGULATOR ? setting : 0);
    }

    @Override
    public int fill(ForgeDirection side, FluidStack fluid, boolean commit) {
        if (moving || fluid == null
            || fluid.amount <= 0
            || fluid.getFluid() == null
            || side == null
            || isInputDisabledAtSide(side)
            || (directional() && side != inlet)
            || !open()
            || !accepts(fluid)) return 0;
        int target = -1;
        for (int i = 0; i < mPipeAmount; i++) {
            if (mFluids[i] == null) {
                if (target < 0) target = i;
            } else if (mFluids[i].isFluidEqual(fluid)) {
                target = i;
                break;
            }
        }
        if (target < 0) return 0;
        FluidStack existing = mFluids[target];
        int supply = FlowMath.space(quota(), used[target], fluid.amount);
        int accepted = FlowMath.space(mCapacity * 20, existing == null ? 0 : existing.amount, supply);
        if (accepted > 0 && commit) {
            if (existing == null) {
                mFluids[target] = fluid.copy();
                mFluids[target].amount = accepted;
                inlets[target] = 0;
            } else {
                existing.amount += accepted;
            }
            inlets[target] |= side.flag;
            used[target] += accepted;
            if (line == Line.FILTER && sample == null) setSample(fluid);
            if (line == Line.METER) total = FlowMath.count(total, accepted);
            getBaseMetaTileEntity().markDirty();
        }
        return accepted;
    }

    private boolean canExtract(ForgeDirection side) {
        return !moving && open() && !(directional() && side == inlet);
    }

    @Override
    public FluidStack drain(ForgeDirection side, FluidStack fluid, boolean commit) {
        if (fluid == null || fluid.amount <= 0 || !canExtract(side)) return null;
        FluidStack drained = super.drain(side, fluid, commit);
        if (commit && drained != null) getBaseMetaTileEntity().markDirty();
        return drained;
    }

    @Override
    public FluidStack drain(ForgeDirection side, int maxDrain, boolean commit) {
        if (maxDrain <= 0 || !canExtract(side)) return null;
        FluidStack drained = super.drain(side, maxDrain, commit);
        if (commit && drained != null) getBaseMetaTileEntity().markDirty();
        return drained;
    }

    @Override
    public FluidStack drain(ForgeDirection side, FluidStack fluid, int amount, boolean commit) {
        if (fluid == null || amount <= 0) return null;
        FluidStack request = fluid.copy();
        request.amount = amount;
        return drain(side, request, commit);
    }

    @Override
    public void onPostTick(IGregTechTileEntity base, long tick) {
        if (!base.isServerSide()) return;
        if (++elapsed >= 20) {
            elapsed = 0;
            previous = used[0];
            Arrays.fill(used, 0);
        }
        if (tick % 5 != 0) return;
        if (!getGT6StyleConnection() || mCheckConnections) checkConnections();
        if (moving || !open()) return;
        if (line == Line.PUMP && isConnectedAtSide(inlet) && !isInputDisabledAtSide(inlet)) {
            IFluidHandler source = base.getITankContainerAtSide(inlet);
            if (source != null && source != base)
                GTUtility.moveFluid(source, base, inlet.getOpposite(), inlet, mCapacity * 5, null);
        }
        for (int index = 0; index < mPipeAmount; index++) {
            FluidStack stock = mFluids[index];
            if (stock == null || stock.amount <= 0) continue;
            int outputs = (mConnections & 63) & ~inlets[index];
            if (directional()) outputs &= ~inlet.flag;
            if (outputs != 0) push(base, index, outputs);
        }
        cursor = (cursor + 1) % 6;
    }

    /** Offer a copy and debit only actual acceptance. Guard against callbacks into this same pipe. */
    private void push(IGregTechTileEntity base, int index, int outputs) {
        FluidStack stock = mFluids[index];
        int budget = Math.min(stock.amount, mCapacity * 5);
        int branches = Integer.bitCount(outputs);
        moving = true;
        try {
            for (int n = 0; n < 6 && budget > 0; n++) {
                ForgeDirection side = ForgeDirection.VALID_DIRECTIONS[(cursor + n) % 6];
                if ((outputs & side.flag) == 0) continue;
                int offer = line == Line.MANIFOLD ? FlowMath.nextShare(budget, branches) : budget;
                branches--;
                if (!base.getCoverAtSide(side)
                    .letsFluidOut(stock.getFluid())) continue;
                IFluidHandler target = base.getITankContainerAtSide(side);
                if (target == null || target == base) continue;
                FluidStack packet = stock.copy();
                packet.amount = offer;
                int accepted = Math.max(0, Math.min(offer, target.fill(side.getOpposite(), packet, true)));
                if (accepted == 0) continue;
                stock.amount -= accepted;
                budget -= accepted;
                if (stock.amount == 0) mFluids[index] = null;
                base.markDirty();
            }
        } finally {
            moving = false;
        }
    }

    private void setSample(FluidStack fluid) {
        sample = fluid == null ? null : fluid.copy();
        if (sample != null) sample.amount = 1;
    }

    @Override
    public boolean onRightclick(IGregTechTileEntity base, EntityPlayer player, ForgeDirection side, float x, float y,
        float z) {
        if (base.isServerSide()) {
            if (line == Line.FILTER) {
                FluidStack held = GTUtility.getFluidForFilledItem(player.inventory.getCurrentItem(), true);
                if (held != null) {
                    setSample(held);
                    base.markDirty();
                }
            }
            showStatus(player);
        }
        return true;
    }

    @Override
    public void onScrewdriverRightClick(ForgeDirection side, EntityPlayer player, float x, float y, float z,
        ItemStack tool) {
        IGregTechTileEntity base = getBaseMetaTileEntity();
        if (!base.isServerSide() || base.hasCoverAtSide(side)) return;
        switch (line) {
            case PUMP:
            case MANIFOLD:
                if (side != ForgeDirection.UNKNOWN) inlet = side;
                break;
            case REGULATOR:
                setting = (setting + 1) % 7;
                break;
            case VALVE:
                setting ^= 1;
                break;
            case FILTER:
                setSample(null);
                break;
            case METER:
                total = 0;
                break;
            default:
                break;
        }
        base.markDirty();
        showStatus(player);
    }

    private void showStatus(EntityPlayer player) {
        GTUtility.sendChatTrans(player, "gtir.pipe.status", getFluidAmount(), getCapacity());
        for (FluidStack part : mFluids) {
            if (part != null)
                GTUtility.sendChatTrans(player, "gtir.pipe.fluid", new ChatComponentFluidName(part), part.amount);
        }
        switch (line) {
            case PUMP:
            case MANIFOLD:
                GTUtility.sendChatTrans(
                    player,
                    "gtir.pipe.inlet",
                    new ChatComponentTranslation("gtir.side." + inlet.ordinal()));
                break;
            case REGULATOR:
                GTUtility.sendChatTrans(player, "gtir.pipe.limit", quota());
                break;
            case VALVE:
                GTUtility.sendChatTrans(player, "gtir.pipe.polarity." + setting);
                break;
            case FILTER:
                if (sample == null) GTUtility.sendChatTrans(player, "gtir.pipe.unset");
                else GTUtility.sendChatTrans(player, "gtir.pipe.locked", new ChatComponentFluidName(sample));
                break;
            case METER:
                GTUtility.sendChatTrans(player, "gtir.pipe.reading", previous, total);
                break;
            default:
                break;
        }
    }

    @Override
    public void saveNBTData(NBTTagCompound tag) {
        super.saveNBTData(tag);
        tag.setInteger("irMode", setting);
        tag.setInteger("irSide", inlet.ordinal());
        tag.setInteger("irElapsed", elapsed);
        tag.setInteger("irPrevious", previous);
        tag.setLong("irTotal", total);
        tag.setByteArray("irInlets", inlets.clone());
        tag.setIntArray("irUsed", used.clone());
        if (sample != null) tag.setTag("irFilter", sample.writeToNBT(new NBTTagCompound()));
        else tag.removeTag("irFilter");
    }

    @Override
    public void loadNBTData(NBTTagCompound tag) {
        super.loadNBTData(tag);
        setting = Math.max(0, Math.min(line == Line.REGULATOR ? 6 : 1, tag.getInteger("irMode")));
        inlet = ForgeDirection.getOrientation(Math.max(0, Math.min(5, tag.getInteger("irSide"))));
        elapsed = Math.max(0, Math.min(19, tag.getInteger("irElapsed")));
        previous = Math.max(0, tag.getInteger("irPrevious"));
        total = Math.max(0L, tag.getLong("irTotal"));
        byte[] sides = tag.getByteArray("irInlets");
        int[] counts = tag.getIntArray("irUsed");
        for (int i = 0; i < mPipeAmount; i++) {
            inlets[i] = (byte) (i < sides.length ? sides[i] & 63 : 0);
            used[i] = i < counts.length ? Math.max(0, Math.min(mCapacity * 20, counts[i])) : 0;
            if (mFluids[i] != null && mFluids[i].amount <= 0) mFluids[i] = null;
        }
        setSample(FluidStack.loadFluidStackFromNBT(tag.getCompoundTag("irFilter")));
    }
}
