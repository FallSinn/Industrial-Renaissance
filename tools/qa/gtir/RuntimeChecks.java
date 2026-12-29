package gtir;

import cpw.mods.fml.common.Mod;
import cpw.mods.fml.common.event.FMLLoadCompleteEvent;
import gregtech.api.enums.Materials;
import gregtech.api.enums.OrePrefixes;
import gregtech.api.recipe.check.CheckRecipeResultRegistry;
import net.minecraftforge.oredict.OreDictionary;
import gregtech.api.util.GTRecipe;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import net.minecraft.init.Blocks;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.CompressedStreamTools;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraftforge.fluids.FluidStack;

/** Included only in the explicitly requested QA jar. No Minecraft world needed. */
@Mod(modid="gtirchecks",name="GTIR integration checks",version="1",dependencies="required-after:gtir")
public final class RuntimeChecks {
    private static void check(boolean condition,String name){
        if(!condition)throw new AssertionError(name);
    }
    static Plant fresh(int id){
        return (Plant)Catalog.data.machines[id-1].prototype.newMetaEntity(null);
    }
    static Auxiliary restart(Auxiliary source)throws Exception{
        NBTTagCompound tag=new NBTTagCompound();
        source.write(tag);
        ByteArrayOutputStream bytes=new ByteArrayOutputStream();
        CompressedStreamTools.writeCompressed(tag,bytes);
        Auxiliary copy=fresh(source.id).aux;
        copy.read(CompressedStreamTools.readCompressed(new ByteArrayInputStream(bytes.toByteArray())));
        return copy;
    }
    @Mod.EventHandler public void run(FMLLoadCompleteEvent event)throws Exception{
        for(int id:new int[]{1,2,5,98,99}){
            Auxiliary a=fresh(id).aux;
            a.action=Auxiliary.RELEASE;
            a.channel=id==99?3:0;
            FluidStack[] samples={Materials.Water.getFluid(1),Materials.Oxygen.getGas(1),
                Materials.Steam.getGas(1),Materials.Nitrogen.getGas(1)};
            for(int i=0;i<=a.channel;i++){
                a.tanks[i]=samples[i];
                a.tanks[i].amount=30000000+i;
            }
            Auxiliary b=restart(a);
            check(b.total()==a.total()&&b.occupied()&&b.action==Auxiliary.RELEASE,"stock "+id);
            for(int i=0;i<=a.channel;i++)check(b.tanks[i].isFluidEqual(samples[i])&&b.tanks[i].amount==30000000+i,"channel");
            check(!b.recover().wasSuccessful()&&b.total()==a.total(),"no fluid outputs "+id);
        }
        Auxiliary a=fresh(25).aux;
        a.stored=new ItemStack(Blocks.cobblestone);
        a.stored.setTagCompound(new NBTTagCompound());
        a.stored.getTagCompound().setString("marker","batch-25");
        a.stock=30000000;
        a.action=Auxiliary.STORE;
        Auxiliary b=restart(a);
        check(b.stock==a.stock&&b.action==Auxiliary.STORE&&ItemStack.areItemStackTagsEqual(a.stored,b.stored),"item NBT");
        check(!b.recover().wasSuccessful()&&b.stock==a.stock,"no item outputs");
        for(int id:new int[]{11,26,51,52,77}){
            a=fresh(id).aux;
            check(a.field()==CheckRecipeResultRegistry.NO_DRILLING_FLUID,"missing water "+id);
            a.cursor=8;
            if(id==11)a.pendingItem=new ItemStack(Blocks.cobblestone);
            else a.pendingFluid=Materials.Oil.getFluid(312);
            b=restart(a);
            check(!b.field().wasSuccessful(),"blocked output");
            b=restart(b);
            check(b.cursor==8&&b.occupied()&&(id==11?b.pendingItem.stackSize==1:b.pendingFluid.amount==312),"retry "+id);
        }
        check(!Catalog.data.machines[100].map.getAllRecipes().isEmpty(),"empty MV assembler");
        for(GTRecipe r:Catalog.data.machines[100].map.getAllRecipes())check(Registration.assembly(r),"invalid assembler recipe");
        for(Workshops.Line line:Catalog.data.workshops){
            int bits=0;
            for(GTRecipe r:line.map.getAllRecipes()){
                int t=0;
                while(t<12&&r.mEUt>gregtech.api.enums.GTValues.V[t])t++;
                bits|=1<<t;
            }
            check((bits&4094)==4094,"missing voltage tier "+line.key);
        }
        for(Materials tier:new Materials[]{Materials.UEV,Materials.UIV}){
            String key=OrePrefixes.circuit.get(tier).toString();
            check(!OreDictionary.getOres(key,false).isEmpty(),"empty OreDict "+key);
        }
        FlowExport.write();
        IndustrialRenaissance.log.info("GTIR QA PASS: 6 stores, 5 blocked batches, compressed NBT, MV map, 165 recipe tiers");
    }
}
