package gtir.logistics;

import java.util.Arrays;

import net.minecraft.item.ItemStack;
import net.minecraft.util.StatCollector;
import net.minecraftforge.common.util.ForgeDirection;

import gregtech.api.interfaces.metatileentity.IMetaTileEntity;
import gregtech.api.interfaces.tileentity.IGregTechTileEntity;
import gregtech.api.metatileentity.MetaTileEntity;
import gregtech.api.metatileentity.implementations.MTEHatchInput;
import gregtech.api.metatileentity.implementations.MTEHatchInputBus;
import gregtech.api.metatileentity.implementations.MTEHatchOutput;
import gregtech.api.metatileentity.implementations.MTEHatchOutputBus;

/** Keep native GT slot layout, output reservations, circuit selector and recipe watchers. */
final class Ports {

    private Ports() {}

    static void register(int base, int tier) {
        new Intake(base, tier);
        new Outlet(base + 1, tier);
        new Interlock(base + 2, tier);
        new Dispatch(base + 3, tier);
    }

    private static String[] note(String[] lines, String key) {
        String[] text = Arrays.copyOf(lines, lines.length + 1);
        text[lines.length] = StatCollector.translateToLocal("gtir.port." + key);
        return text;
    }

    @IMetaTileEntity.SkipGenerateName
    private static final class Intake extends MTEHatchInput {

        Intake(int id, int tier) {
            super(id, 3, "gtir.intake." + Logistics.TIER[tier], "", tier);
        }

        private Intake(Intake prototype) {
            super(prototype.mName, 3, prototype.mTier, prototype.mDescriptionArray, prototype.mTextures);
        }

        @Override
        public int getCapacity() {
            return 16000 << mTier;
        }

        @Override
        public String getLocalName() {
            return StatCollector.translateToLocal(getLocalNameKey());
        }

        @Override
        public MetaTileEntity newMetaEntity(IGregTechTileEntity base) {
            return new Intake(this);
        }
    }

    @IMetaTileEntity.SkipGenerateName
    private static final class Outlet extends MTEHatchOutput {

        Outlet(int id, int tier) {
            super(id, "gtir.outlet." + Logistics.TIER[tier], "", tier);
        }

        private Outlet(Outlet prototype) {
            super(prototype.mName, prototype.mTier, prototype.mDescriptionArray, prototype.mTextures);
        }

        @Override
        public int getCapacity() {
            return 16000 << mTier;
        }

        @Override
        public String getLocalName() {
            return StatCollector.translateToLocal(getLocalNameKey());
        }

        @Override
        public MetaTileEntity newMetaEntity(IGregTechTileEntity base) {
            return new Outlet(this);
        }
    }

    @IMetaTileEntity.SkipGenerateName
    private static final class Interlock extends MTEHatchInputBus {

        Interlock(int id, int tier) {
            super(id, "gtir.interlock." + Logistics.TIER[tier], "", tier);
        }

        private Interlock(Interlock prototype) {
            super(prototype.mName, prototype.mTier, prototype.mDescriptionArray, prototype.mTextures);
        }

        @Override
        public boolean allowPutStack(IGregTechTileEntity base, int slot, ForgeDirection side, ItemStack item) {
            return !base.getRedstone() && super.allowPutStack(base, slot, side, item);
        }

        @Override
        public String[] getDescription() {
            return note(super.getDescription(), "interlock");
        }

        @Override
        public String getLocalName() {
            return StatCollector.translateToLocal(getLocalNameKey());
        }

        @Override
        public MetaTileEntity newMetaEntity(IGregTechTileEntity base) {
            return new Interlock(this);
        }
    }

    @IMetaTileEntity.SkipGenerateName
    private static final class Dispatch extends MTEHatchOutputBus {

        Dispatch(int id, int tier) {
            super(id, "gtir.dispatch." + Logistics.TIER[tier], "", tier);
        }

        private Dispatch(Dispatch prototype) {
            super(prototype.mName, prototype.mTier, prototype.mDescriptionArray, prototype.mTextures);
        }

        @Override
        public boolean pushOutputInventory() {
            return getBaseMetaTileEntity().getRedstone();
        }

        @Override
        public boolean allowPullStack(IGregTechTileEntity base, int slot, ForgeDirection side, ItemStack item) {
            return base.getRedstone() && super.allowPullStack(base, slot, side, item);
        }

        @Override
        public String[] getDescription() {
            return note(super.getDescription(), "dispatch");
        }

        @Override
        public String getLocalName() {
            return StatCollector.translateToLocal(getLocalNameKey());
        }

        @Override
        public MetaTileEntity newMetaEntity(IGregTechTileEntity base) {
            return new Dispatch(this);
        }
    }
}
