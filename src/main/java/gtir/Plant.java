package gtir;

import static com.gtnewhorizon.structurelib.structure.StructureUtility.*;
import static gregtech.api.enums.HatchElement.*;
import static gregtech.api.util.GTStructureUtility.buildHatchAdder;
import static gtir.Catalog.Spec.*;

import java.util.List;

import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.util.StatCollector;
import net.minecraftforge.common.util.ForgeDirection;

import com.gtnewhorizon.structurelib.alignment.constructable.ISurvivalConstructable;
import com.gtnewhorizon.structurelib.structure.IStructureDefinition;
import com.gtnewhorizon.structurelib.structure.IStructureElement;
import com.gtnewhorizon.structurelib.structure.ISurvivalBuildEnvironment;
import com.gtnewhorizon.structurelib.structure.StructureDefinition;

import bartworks.API.BorosilicateGlass;
import gregtech.api.casing.Casings;
import gregtech.api.enums.GTValues;
import gregtech.api.enums.HeatingCoilLevel;
import gregtech.api.enums.Materials;
import gregtech.api.interfaces.IHatchElement;
import gregtech.api.interfaces.ITexture;
import gregtech.api.interfaces.metatileentity.IMetaTileEntity;
import gregtech.api.interfaces.tileentity.IGregTechTileEntity;
import gregtech.api.logic.ProcessingLogic;
import gregtech.api.metatileentity.implementations.MTEExtendedPowerMultiBlockBase;
import gregtech.api.metatileentity.implementations.MTEHatchEnergy;
import gregtech.api.metatileentity.implementations.MTEHatchOutput;
import gregtech.api.recipe.RecipeMap;
import gregtech.api.recipe.check.CheckRecipeResult;
import gregtech.api.recipe.check.CheckRecipeResultRegistry;
import gregtech.api.recipe.check.SimpleCheckRecipeResult;
import gregtech.api.render.TextureFactory;
import gregtech.api.structure.error.StructureError;
import gregtech.api.structure.error.StructureErrorRegistry;
import gregtech.api.util.GTStructureUtility;
import gregtech.api.util.MultiblockTooltipBuilder;
import gregtech.common.gui.modularui.multiblock.base.MTEMultiBlockBaseGui;

public final class Plant extends MTEExtendedPowerMultiBlockBase<Plant> implements ISurvivalConstructable {

    final Catalog.Spec spec;
    final Auxiliary aux;
    boolean legacy, previous;
    HeatingCoilLevel coil = HeatingCoilLevel.None;
    int plainHearth;

    private Materials support() {
        return spec.tier == 4 ? Materials.Titanium
            : spec.tier == 3 ? Materials.StainlessSteel : spec.tier == 2 ? Materials.Aluminium : Materials.Steel;
    }

    private Casings foundation() {
        return spec.tier == 4 ? Casings.StableTitaniumMachineCasing
            : spec.tier == 3 ? Casings.CleanStainlessSteelMachineCasing
                : spec.tier == 2 ? Casings.SolidSteelMachineCasing : Casings.BronzePlatedBricks;
    }

    private String design() {
        return legacy ? "legacy" : previous ? "previous" : "main";
    }

    private int offset() {
        return previous || legacy ? spec.l.width / 2 : spec.l.front;
    }

    int humidity;
    int shells, extensions, conditioning, runningParallel;
    int lastReagents, lastCatalyst;

    Plant(Catalog.Spec s) {
        super(s.l.meta, s.key(), s.name);
        spec = s;
        aux = s.storage() || s.field() ? new Auxiliary(this) : null;
    }

    private Plant(String name, Catalog.Spec s) {
        super(name);
        spec = s;
        aux = s.storage() || s.field() ? new Auxiliary(this) : null;
    }

    @Override
    public IMetaTileEntity newMetaEntity(IGregTechTileEntity tile) {
        return new Plant(mName, spec);
    }

    @Override
    public RecipeMap<?> getRecipeMap() {
        return spec == null ? null : spec.map;
    }

    @Override
    public ITexture[] getTexture(IGregTechTileEntity tile, ForgeDirection side, ForgeDirection facing, int color,
        boolean on, boolean redstone) {
        ITexture skin = TextureFactory.of(spec.block("frame"), 0);
        if (side != facing || spec.front == null) return new ITexture[] { skin };
        return new ITexture[] { skin, TextureFactory.builder()
            .addIcon(on ? spec.active : spec.front)
            .extFacing()
            .build() };
    }

    @Override
    public IStructureDefinition<Plant> getStructureDefinition() {
        if (spec.shape == null) {
            IStructureElement<Plant> shell = onElementPass(p -> p.shells++, ofBlock(spec.block("frame"), 0));
            StructureDefinition.Builder<Plant> b = StructureDefinition.<Plant>builder()
                .addShape("main", spec.l.shape)
                .addElement('L', ofBlock(spec.block("lining"), 0))
                .addElement('C', ofBlock(spec.block("core"), 0));
            b.addShape("previous", spec.l.previous);
            if (spec.l.frames > 0) b.addElement('B', GTStructureUtility.ofFrame(support()));
            if (spec.l.gt > 0) b.addElement('S', ofBlock(foundation().getBlock(), foundation().meta));
            if (spec.l.glass > 0) b.addElement(
                'G',
                ofChain(
                    ofBlock(net.minecraft.init.Blocks.glass, 0),
                    ofBlockAnyMeta(net.minecraft.init.Blocks.stained_glass),
                    ofBlockAnyMeta(BorosilicateGlass.getGlassBlock()),
                    ofBlockAnyMeta(BorosilicateGlass.getGlassBlock2())));
            if (spec.l.coils > 0) {
                IStructureElement<Plant> heating = GTStructureUtility.ofCoil((Plant p, HeatingCoilLevel level) -> {
                    if (level.getTier() < 0) return false;
                    p.coil = level;
                    return true;
                }, p -> p.coil);
                // Early kilns may use a passive lining instead of a full set of coils.
                b.addElement(
                    'H',
                    spec.tier == 1
                        ? ofChain(
                            onElementPass((Plant p) -> p.plainHearth++, ofBlock(spec.block("lining"), 0)),
                            heating)
                        : heating);
            }
            if (spec.l.legacy != null) b.addShape("legacy", spec.l.legacy);
            // Zero counts allow old ports without asking the survival builder to place them.
            java.util.Map<IHatchElement<? super Plant>, Integer> ports = new java.util.LinkedHashMap<>();
            ports.put(InputBus, spec.uses(IN) ? 1 : 0);
            ports.put(OutputBus, spec.uses(OUT) ? 1 : 0);
            ports.put(InputHatch, spec.uses(FILL) ? 1 : 0);
            ports.put(OutputHatch, spec.uses(DRAIN) ? 1 : 0);
            ports.put(Energy, 1);
            ports.put(Maintenance, 1);
            if (spec.l.muffler) ports.put(Muffler, 1);
            b.addElement(
                'F',
                buildHatchAdder(Plant.class).atLeast(ports)
                    .casingIndex(Casings.SolidSteelMachineCasing.textureId)
                    .hint(1)
                    .buildAndChain(shell));
            if (spec.l.expandable) b.addShape("bank", new String[][] { { "LLL" }, { "LCL" }, { "LLL" } });
            spec.shape = b.build();
        }
        return spec.shape;
    }

    @Override
    public void construct(ItemStack stack, boolean hints) {
        Catalog.Layout l = spec.l;
        buildPiece(design(), stack, hints, offset(), l.height - 2, 0);
        if (l.expandable) for (int j = 1; j <= Math.min(4, stack.stackSize - 1); j++)
            buildPiece("bank", stack, hints, 1, l.height - 2 + j, 1 - l.depth / 2);
    }

    @Override
    public int survivalConstruct(ItemStack stack, int budget, ISurvivalBuildEnvironment env) {
        Catalog.Layout l = spec.l;
        int n = survivalBuildPiece(design(), stack, offset(), l.height - 2, 0, budget, env, false, true);
        if (n < 0 && l.expandable) for (int j = 1; j <= Math.min(4, stack.stackSize - 1); j++) {
            n = survivalBuildPiece("bank", stack, 1, l.height - 2 + j, 1 - l.depth / 2, budget, env, false, true);
            if (n >= 0) break;
        }
        return n;
    }

    @Override
    public void checkMachine(IGregTechTileEntity tile, ItemStack stack, List<StructureError> errors) {
        shells = extensions = plainHearth = 0;
        coil = HeatingCoilLevel.None;
        Catalog.Layout l = spec.l;
        if (!checkPiece(design(), offset(), l.height - 2, 0, errors)) return;
        if (plainHearth > 0 && coil != HeatingCoilLevel.None) errors.add(StructureErrorRegistry.UNKNOWN_TIER);
        checkCasingMin(errors, shells, legacy ? l.legacyMin : previous ? l.previousMin : l.casings / 2);
        if (spec.uses(IN)) checkHasInputBus(errors);
        if (spec.uses(OUT)) checkHasOutputBus(errors);
        if (spec.uses(FILL)) checkHasInputHatch(errors);
        if (spec.uses(DRAIN)) checkHasOutputHatch(errors);
        checkOneMaintenanceHatch(errors);
        checkHasEnergyHatch(errors);
        checkHatchMax(errors, Energy, 4);
        for (MTEHatchEnergy h : mEnergyHatches) if (h.mTier != spec.tier) {
            errors.add(StructureErrorRegistry.UNKNOWN_TIER);
            break;
        }
        if (l.muffler) checkHasMufflerHatch(errors);
        if (l.expandable) for (int j = 1; j <= 4; j++) {
            if (!checkPiece("bank", 1, l.height - 2 + j, 1 - l.depth / 2, null)) break;
            extensions++;
        }
    }

    @Override
    public boolean shouldCheckMaintenance() {
        return false;
    }

    static String tr(String key) {
        return StatCollector.translateToLocal(key);
    }

    @Override
    protected MultiblockTooltipBuilder createTooltip() {
        Catalog.Layout l = spec.l;
        MultiblockTooltipBuilder t = new MultiblockTooltipBuilder();
        String loc = tr("gtir.structure.shell");
        t.addMachineType(tr(spec.recipeKey()))
            .addInfo(
                tr("gtir.voltage") + " "
                    + GTValues.VN[spec.tier]
                    + " ("
                    + GTValues.V[spec.tier]
                    + " EU/t) · 1–4 "
                    + tr("gtir.matched"))
            .addInfo(
                spec.id > 101 ? tr("gtir.fixed") + " 60 t"
                    : aux != null ? tr("gtir.auxiliary")
                        : tr("gtir.duration") + " "
                            + (spec.id == 101 ? 7500 : 7000) / Config.speed
                            + "% · EU/t "
                            + Config.energy * (spec.id == 101 ? 95 : 90) / 100
                            + "%")
            .addInfo(tr("gtir.tip." + spec.id))
            .addInfo(tr("gtir.rule." + spec.mode))
            .addInfo(
                spec.id > 101
                    ? AirCycle.effectivePower(spec.l.power, Config.energy) + " EU/t ("
                        + tr("gtir.base")
                        + " "
                        + spec.l.power
                        + ") · "
                        + AirCycle.batch(spec.l.rate)
                        + " L / 60 t"
                    : tr("gtir.upgrade") + " "
                        + new ItemStack(Catalog.items.get("module_" + spec.group)).getDisplayName())
            .addInfo(tr("gtir.limit") + " " + l.parallel)
            .beginStructureBlock(l.width, l.height, l.depth, false)
            .addController(tr("gtir.structure.front") + " " + (l.front + 1))
            .addCasing(
                (l.casings / 2) + "–" + (l.casings - spec.requiredPorts()),
                new ItemStack(spec.block("frame")).getDisplayName(),
                false)
            .addCasing("" + l.cores, new ItemStack(spec.block("core")).getDisplayName(), false)
            .addCasing("" + l.linings, new ItemStack(spec.block("lining")).getDisplayName(), false)
            .addEnergyHatch("1–4 " + GTValues.VN[spec.tier], loc, 1)
            .addMaintenanceHatch("1", loc, 1);
        if (spec.uses(IN)) t.addInputBus("1+", loc, 1);
        if (spec.uses(OUT)) t.addOutputBus("1+", loc, 1);
        if (spec.uses(FILL)) t.addInputHatch("1+", loc, 1);
        if (spec.uses(DRAIN)) t.addOutputHatch("1+", loc, 1);
        // GT caches the item tooltip per MTE, never cache an individual world's active design.
        oldShape(t, l.previous, l.previousMin, "previous");
        if (l.legacy != null) oldShape(t, l.legacy, l.legacyMin, "legacy");
        if (l.gt > 0) t
            .addCasing("" + l.gt, new ItemStack(foundation().getBlock(), 1, foundation().meta).getDisplayName(), false);
        if (l.frames > 0) t.addCasing("" + l.frames, support().mDefaultLocalName + " " + tr("gtir.frame"), false);
        if (l.glass > 0) t.addCasing("" + l.glass, tr("gtir.glass"), false);
        if (l.coils > 0) {
            t.addCasing("" + l.coils, tr("gtir.coil"), false);
            if (spec.tier == 1) t.addStructureInfo(tr("gtir.passive"));
            t.addStructureInfo(tr("gtir.boost"));
        }
        if (l.muffler) t.addMufflerHatch("1+", loc, 1);
        if (l.expandable) t.addStructureInfo(tr("gtir.structure.bank"));
        t.toolTipFinisher();
        return t;
    }

    private void oldShape(MultiblockTooltipBuilder t, String[][] shape, int minimum, String key) {
        int shells = 0;
        for (String[] layer : shape)
            for (String row : layer) for (int i = 0; i < row.length(); i++) if (row.charAt(i) == 'F') shells++;
        t.addStructureInfo(
            tr("gtir.layout." + key) + " "
                + (spec.l.width / 2 + 1)
                + " · "
                + minimum
                + "–"
                + (shells - spec.requiredPorts()));
    }

    int column() {
        return offset() + 1;
    }

    // Simulate the same GT transactions used for delivery even in void mode.
    boolean transfer(ItemStack stack, boolean commit) {
        gregtech.api.util.ItemEjectionHelper tx = new gregtech.api.util.ItemEjectionHelper(
            getOutputBusses(),
            true,
            !commit);
        ItemStack copy = stack.copy();
        tx.ejectStack(copy);
        if (copy.stackSize != 0) return false;
        if (commit) tx.commit();
        return true;
    }

    boolean transfer(net.minecraftforge.fluids.FluidStack stack, boolean commit) {
        gregtech.api.util.FluidEjectionHelper tx = new gregtech.api.util.FluidEjectionHelper(
            getOutputHatches(),
            true,
            !commit);
        net.minecraftforge.fluids.FluidStack copy = stack.copy();
        tx.ejectStack(copy);
        if (copy.amount != 0) return false;
        if (commit) tx.commit();
        return true;
    }

    boolean upgrade() {
        ItemStack slot = getControllerSlot();
        return slot != null && slot.getItem() == Catalog.items.get("module_" + spec.group) && slot.stackSize > 0;
    }

    @Override
    public int getPollutionPerSecond(ItemStack stack) {
        return spec != null && spec.l.muffler ? spec.tier * 12 * Config.pollution / 100 : 0;
    }

    @Override
    public boolean supportsVoidProtection() {
        return true;
    }

    @Override
    public boolean supportsInputSeparation() {
        return spec != null && spec.map != null;
    }

    @Override
    public int getMaxParallelRecipes() {
        if (spec == null || aux != null || spec.id > 101) return 1;
        if (spec.id == 101) return Math.min(Config.cap, 4 + (upgrade() ? 2 : 0));
        int extra = Math.max(
            0,
            mInputBusses.size() + mInputHatches.size()
                + mOutputBusses.size()
                + mOutputHatches.size()
                - Integer.bitCount(spec.ports));
        boolean warm = spec.mode.equals("heat") || spec.mode.equals("pressure")
            || spec.mode.equals("rotary")
            || spec.mode.equals("vacuum");
        return Balance.lanes(spec.tier, spec.l.parallel, Config.cap, extra, extensions, upgrade(), warm, conditioning);
    }

    @Override
    protected ProcessingLogic createProcessingLogic() {
        return new ProcessingLogic() {

            @Override
            protected double calculateDuration(gregtech.api.util.GTRecipe recipe,
                gregtech.api.util.ParallelHelper helper, gregtech.api.util.OverclockCalculator calculator) {
                double base = super.calculateDuration(recipe, helper, calculator);
                return coil.getTier() > 0 ? Bounds.duration(base, coil.getTier()) : base;
            }

            @Override
            protected CheckRecipeResult validateRecipe(gregtech.api.util.GTRecipe r) {
                if (r.mEUt > GTValues.V[spec.tier] || (spec.id == 101 && !Registration.assembly(r)))
                    return CheckRecipeResultRegistry.NO_RECIPE;
                return super.validateRecipe(r);
            }
        }.setMaxParallelSupplier(this::getTrueParallel)
            .setSpeedBonusSupplier(() -> (spec.id == 101 ? 75.0 : 70.0) / Config.speed * (upgrade() ? 0.85 : 1.0))
            .setEuModifierSupplier(() -> Config.energy * (spec.id == 101 ? 0.95 : 0.90) / 100.0);
    }

    @Override
    public CheckRecipeResult checkProcessing() {
        if (!Config.recipes || !spec.enabled()) {
            if (aux != null && aux.occupied()) return aux.recover();
            return CheckRecipeResultRegistry.NO_RECIPE;
        }
        if (spec.id > 101) return collectAir();
        if (aux != null) return aux.start();
        if (spec.id == 3) {
            IGregTechTileEntity base = getBaseMetaTileEntity();
            if (!base.getWorld()
                .canBlockSeeTheSky(base.getXCoord(), base.getYCoord() + spec.l.height, base.getZCoord()))
                return CheckRecipeResultRegistry.NO_SEE_SKY;
        }
        lastReagents = 0;
        lastCatalyst = 0;
        for (net.minecraftforge.fluids.FluidStack f : getStoredFluids()) if (f != null && f.amount > 0)
            lastReagents = Bounds.clamp((long) lastReagents + f.amount, 0, Integer.MAX_VALUE);
        for (ItemStack i : getStoredInputs()) if (i != null && Catalog.catalysts.contains(i.getItem()))
            lastCatalyst = Bounds.clamp((long) lastCatalyst + i.stackSize, 0, Integer.MAX_VALUE);
        CheckRecipeResult result = super.checkProcessing();
        runningParallel = result.wasSuccessful() ? processingLogic.getCurrentParallels() : 0;
        return result;
    }

    int moisture() {
        IGregTechTileEntity t = getBaseMetaTileEntity();
        return AirCycle.percent(
            t.getWorld()
                .getBiomeGenForCoords(t.getXCoord(), t.getZCoord()).rainfall);
    }

    int tankLevel(boolean capacity) {
        long n = 0;
        for (MTEHatchOutput h : mOutputHatches)
            if (h != null) n += Math.max(0, capacity ? h.getCapacity() : h.getFluidAmount());
        return Bounds.clamp(n, 0, Integer.MAX_VALUE);
    }

    private CheckRecipeResult collectAir() {
        humidity = moisture();
        runningParallel = 0;
        if (humidity < 50) return SimpleCheckRecipeResult.ofFailure("gtir_dry");
        net.minecraftforge.fluids.FluidStack batch = Recipes.fluid(spec.l.gas, AirCycle.batch(spec.l.rate));
        long space = 0;
        for (MTEHatchOutput h : mOutputHatches) if (h != null) space += Math.max(0, h.fill(batch.copy(), false));
        if (space < batch.amount || !transfer(batch, false)) return CheckRecipeResultRegistry.FLUID_OUTPUT_FULL;
        mEfficiency = 10000 - (getIdealStatus() - getRepairStatus()) * 1000;
        mEfficiencyIncrease = 10000;
        lEUt = -AirCycle.effectivePower(spec.l.power, Config.energy);
        mMaxProgresstime = AirCycle.TICKS;
        mOutputFluids = new net.minecraftforge.fluids.FluidStack[] { batch };
        mOutputItems = null;
        runningParallel = 1;
        return CheckRecipeResultRegistry.SUCCESSFUL;
    }

    @Override
    protected void outputAfterRecipe() {
        super.outputAfterRecipe();
        if (aux != null) aux.finish();
        else conditioning = Math.min(100, conditioning + 10 * spec.tier);
    }

    @Override
    public void onPostTick(IGregTechTileEntity base, long tick) {
        super.onPostTick(base, tick);
        if (base.isServerSide() && spec.id > 101 && tick % 100 == 0) humidity = moisture();
        if (base.isServerSide() && tick % 40 == 0 && mMaxProgresstime <= 0 && conditioning > 0)
            conditioning = Math.max(0, conditioning - 5);
    }

    @Override
    public void setItemNBT(NBTTagCompound n) {
        super.setItemNBT(n);
        // Fallback for non-player dismantlers that honour GT drops but bypass BreakEvent.
        if (aux != null && aux.occupied()) aux.write(n);
    }

    @Override
    public void saveNBTData(NBTTagCompound n) {
        super.saveNBTData(n);
        n.setBoolean("irLegacy", legacy);
        n.setBoolean("irPrevious", previous);
        n.setInteger("irCondition", conditioning);
        n.setInteger("irParallel", runningParallel);
        if (aux != null) aux.write(n);
    }

    @Override
    public void loadNBTData(NBTTagCompound n) {
        super.loadNBTData(n);
        legacy = spec.id <= 100 && (n.hasKey("irLegacy") ? n.getBoolean("irLegacy") : n.hasKey("irCondition"));
        conditioning = Bounds.clamp(n.getInteger("irCondition"), 0, 100);
        previous = !legacy && (n.hasKey("irPrevious") ? n.getBoolean("irPrevious") : n.hasKey("irLegacy"));
        runningParallel = Bounds.clamp(n.getInteger("irParallel"), 0, 64);
        if (aux != null) aux.read(n);
    }

    @Override
    protected MTEMultiBlockBaseGui<?> getGui() {
        return new PlantGui(this);
    }
}
