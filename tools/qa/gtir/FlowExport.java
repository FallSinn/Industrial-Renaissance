package gtir;

import static gregtech.api.recipe.RecipeMaps.*;

import com.google.gson.Gson;
import gregtech.api.recipe.RecipeMap;
import gregtech.api.util.GTOreDictUnificator;
import gregtech.api.util.GTRecipe;
import java.io.*;
import java.util.*;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraftforge.fluids.FluidStack;

/** QA jar only. Exports signed material deltas from actual GT recipes for cycle testing. */
final class FlowExport {
    private static final Gson JSON=new Gson();

    static void write()throws IOException{
        Set<RecipeMap<?>> maps=new LinkedHashSet<>(Arrays.asList(assemblerRecipes,oreWasherRecipes,
            thermalCentrifugeRecipes,mixerRecipes,maceratorRecipes,centrifugeRecipes,electrolyzerRecipes,
            chemicalReactorRecipes,wiremillRecipes,benderRecipes,compressorRecipes,autoclaveRecipes,
            fluidSolidifierRecipes,fluidExtractionRecipes,distillationTowerRecipes,alloySmelterRecipes,
            latheRecipes,cutterRecipes,extruderRecipes,hammerRecipes));
        for(Catalog.Spec spec:Catalog.data.machines)if(spec.id<=100&&spec.map!=null)maps.add(spec.map);
        for(Workshops.Line line:Catalog.data.workshops)maps.add(line.map);
        try(PrintWriter out=new PrintWriter(new BufferedWriter(
            new OutputStreamWriter(new FileOutputStream("logs/gtir-flows.jsonl"),"UTF-8")))){
            for(RecipeMap<?> map:maps){
                int index=0;
                for(GTRecipe r:map.getAllRecipes()){
                    index++;
                    if(!r.mEnabled||r.mFakeRecipe||r.mSpecialItems!=null||r.mEUt<=0)continue;
                    Map<String,Double> delta=new TreeMap<>();
                    for(ItemStack s:r.mInputs)if(s!=null&&s.stackSize>0)
                        delta.merge(key(s),-(double)s.stackSize,Double::sum);
                    for(FluidStack s:r.mFluidInputs)if(s!=null&&s.amount>0)
                        delta.merge("fluid/"+s.getFluid().getName(),-(double)s.amount,Double::sum);
                    if(delta.isEmpty())continue;
                    for(int i=0;i<r.mOutputs.length;i++){
                        ItemStack s=r.mOutputs[i];
                        if(s!=null&&s.stackSize>0)delta.merge(key(s),s.stackSize*(r.getOutputChance(i)/10000.0),Double::sum);
                    }
                    for(FluidStack s:r.mFluidOutputs)if(s!=null&&s.amount>0)
                        delta.merge("fluid/"+s.getFluid().getName(),(double)s.amount,Double::sum);
                    out.println(JSON.toJson(new Object[]{map.unlocalizedName+"/"+index,r.mEUt,r.mDuration,delta}));
                }
            }
            if(out.checkError())throw new IOException("GTIR flow export failed");
        }
    }

    private static String key(ItemStack s){
        ItemStack canonical=GTOreDictUnificator.get_nocopy(true,s);
        if(canonical==null||canonical.getItem()==null)canonical=s;
        return Item.itemRegistry.getNameForObject(canonical.getItem())+"@"+canonical.getItemDamage()
            +(s.hasTagCompound()?s.getTagCompound().toString():"");
    }
}
