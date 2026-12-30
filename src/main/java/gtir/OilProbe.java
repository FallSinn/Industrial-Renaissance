package gtir;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

import net.minecraft.world.World;
import net.minecraftforge.fluids.Fluid;
import net.minecraftforge.fluids.FluidStack;

import gregtech.api.objects.GTUOFluid;
import gregtech.api.util.GTChunkAssociatedData;
import gregtech.common.UndergroundOil;

/**
 * RC1 mutates small deposits even in undergroundOilReadInformation. Read its live
 * chunk record instead. Disable drilling on incompatible GT builds, never guess.
 */
final class OilProbe {

    private static Access access;
    private static boolean failed;

    private static final class Access {

        final GTChunkAssociatedData<?> store;
        final Method amount, fluid, vein;

        Access() throws ReflectiveOperationException {
            Field field = UndergroundOil.class.getDeclaredField("STORAGE");
            field.setAccessible(true);
            store = (GTChunkAssociatedData<?>) field.get(null);
            Class<?> data = Class.forName(UndergroundOil.class.getName() + "$ChunkData");
            amount = getter(data, "getAmount");
            fluid = getter(data, "getFluid");
            vein = getter(data, "getVein");
        }

        private Method getter(Class<?> data, String name) throws ReflectiveOperationException {
            Method method = data.getDeclaredMethod(name);
            method.setAccessible(true);
            return method;
        }
    }

    static FluidStack read(World world, int x, int z, float rate) {
        if (failed || world.isRemote) return null;
        try {
            if (access == null) access = new Access();
            Object record = access.store.get(world, x, z);
            GTUOFluid vein = (GTUOFluid) access.vein.invoke(record);
            Fluid fluid = (Fluid) access.fluid.invoke(record);
            if (vein == null || fluid == null) return null;
            int amount = Balance.yieldLitres(
                (Integer) access.amount.invoke(record),
                vein.DecreasePerOperationAmount,
                rate,
                UndergroundOil.DIVIDER);
            return amount > 0 ? new FluidStack(fluid, amount) : null;
        } catch (ReflectiveOperationException | RuntimeException | LinkageError error) {
            failed = true;
            IndustrialRenaissance.log.error("GTIR drilling disabled: cannot read GT live oil record", error);
            return null;
        }
    }
}
