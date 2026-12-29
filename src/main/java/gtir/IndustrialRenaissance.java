package gtir;

import java.io.File;

import org.apache.logging.log4j.Logger;

import cpw.mods.fml.common.Mod;
import cpw.mods.fml.common.event.FMLInitializationEvent;
import cpw.mods.fml.common.event.FMLLoadCompleteEvent;
import cpw.mods.fml.common.event.FMLPostInitializationEvent;
import cpw.mods.fml.common.event.FMLPreInitializationEvent;
import gregtech.api.GregTechAPI;
import gtir.logistics.Logistics;

@Mod(
    modid = "gtir",
    name = "GTNH: Industrial Renaissance",
    version = "0.2.0",
    acceptedMinecraftVersions = "[1.7.10]",
    dependencies = "required-after:gregtech;required-after:structurelib;required-after:gtnhlib;after:betterquesting")
public final class IndustrialRenaissance {

    public static final int FIRST = 23640;
    static Logger log;

    @Mod.EventHandler
    public void preInit(FMLPreInitializationEvent e) {
        log = e.getModLog();
        Config.read(new File(e.getModConfigurationDirectory(), "gtir.cfg"));
        Catalog.load();
        net.minecraftforge.common.MinecraftForge.EVENT_BUS.register(this);
        if (e.getSide()
            .isClient()) {
            ClientTextures.bind();
            Workshops.client();
        }
    }

    @cpw.mods.fml.common.eventhandler.SubscribeEvent
    public void protectStock(net.minecraftforge.event.world.BlockEvent.BreakEvent event) {
        net.minecraft.tileentity.TileEntity tile = event.world.getTileEntity(event.x, event.y, event.z);
        if (!(tile instanceof gregtech.api.interfaces.tileentity.IGregTechTileEntity)) return;
        Object meta = ((gregtech.api.interfaces.tileentity.IGregTechTileEntity) tile).getMetaTileEntity();
        if (!(meta instanceof Plant)) return;
        Auxiliary job = ((Plant) meta).aux;
        if (job == null || !job.occupied()) return;
        event.setCanceled(true);
        event.getPlayer()
            .addChatMessage(new net.minecraft.util.ChatComponentTranslation("gtir.drain_first"));
    }

    @Mod.EventHandler
    public void init(FMLInitializationEvent e) {
        for (int id = FIRST; id < FIRST + 109 + Logistics.COUNT; id++) if (GregTechAPI.METATILEENTITIES[id] != null)
            throw new IllegalStateException("GTIR MTE collision " + id + " with " + GregTechAPI.METATILEENTITIES[id]);
        for (Catalog.Spec s : Catalog.data.machines) s.prototype = new Plant(s);
        Catalog.maps();
        Workshops.register();
        Logistics.register(FIRST + 100, Config.pipeRate);
        log.info(
            "GTIR registered 109 controllers, {} components and casings, {} fluids and {} logistics devices",
            Catalog.items.size(),
            Catalog.liquids.size(),
            Logistics.COUNT);
    }

    @Mod.EventHandler
    public void complete(FMLLoadCompleteEvent e) {
        Registration.finish();
    }

    @Mod.EventHandler
    public void postInit(FMLPostInitializationEvent e) {
        if (!Config.recipes) return;
        for (Catalog.Spec s : Catalog.data.machines) if (s.id > 101) {
            net.minecraftforge.fluids.FluidStack stack = Recipes.fluid(s.l.gas, AirCycle.batch(s.l.rate));
            if (s.enabled()) Registration.record(
                "atmosphere MTE " + s.l.meta,
                s.map,
                gregtech.api.enums.GTValues.RA.stdBuilder()
                    .fake()
                    .ignoreCollision()
                    .fluidOutputs(stack.copy())
                    .duration(AirCycle.TICKS)
                    .eut(AirCycle.effectivePower(s.l.power, Config.energy))
                    .setNEIDesc(Plant.tr("gtir.air"))
                    .addTo(s.map));
            log.info(
                "GTIR atmosphere {} -> {} {} L/60t",
                s.id,
                stack.getFluid()
                    .getName(),
                stack.amount);
        }
        Recipes.install();
        if (Config.logistics) Logistics.recipes(FIRST + 100);
    }
}
