package gtir;

import java.util.*;
import net.minecraft.item.ItemStack;
import gregtech.api.GregTechAPI;
import gregtech.api.enums.*;
import gregtech.api.interfaces.ITexture;
import gregtech.api.metatileentity.implementations.MTEBasicMachineWithRecipe;
import gregtech.api.metatileentity.implementations.MTEBasicMachineWithRecipe.X;
import gregtech.api.recipe.RecipeMap;
import gregtech.api.render.TextureFactory;
import gregtech.api.util.GTModHandler;
import static gregtech.api.enums.GTValues.*;
import gtPlusPlus.xmod.gregtech.common.blocks.textures.TexturesGtBlock.CustomIcon;

final class Workshops {
    static final int FIRST=31320, TIERS=11;
    static final class Line {
        String key,name,description,style,pattern;
        Catalog.Formula[] recipes;
        transient RecipeMap<?> map;
        transient MTEBasicMachineWithRecipe[] machines;
        transient ITexture[] skins;
    }
    static void client(){
        for(Line l:Catalog.data.workshops){
            l.skins=new ITexture[8];
            l.skins[2]=TextureFactory.of(new CustomIcon("gtir","workshop/"+l.key+"_active"));
            l.skins[3]=TextureFactory.of(new CustomIcon("gtir","workshop/"+l.key));
        }
    }
    static void register(){
        if(Catalog.data.workshops.length!=15)throw new IllegalStateException("Incomplete GTIR machine series");
        int id=FIRST;
        for(int n=id;n<FIRST+TIERS*15;n++)if(GregTechAPI.METATILEENTITIES[n]!=null)
            throw new IllegalStateException("Occupied GTIR ID "+n+": "+GregTechAPI.METATILEENTITIES[n]);
        for(Line l:Catalog.data.workshops){
            int[] io=ProcessFrontend.limits(l.recipes);
            if(l.recipes.length==0||io[2]>1||io[3]>1)throw new IllegalStateException(l.key);
            l.machines=new MTEBasicMachineWithRecipe[TIERS];
            l.map=ProcessFrontend.create("gtir.line."+l.key,l.style,io,()->l.machines[0].getStackForm(1));
            for(int t=1;t<=TIERS;t++){
                String voltage=VN[t]+" ("+V[t]+" EU/t)";
                String[] help={"Machine Type: "+l.name,l.description,"Operating and maximum voltage: "+voltage,
                    "One operation at a time. Standard GT overclocking.","Base duration and power: 100%"};
                l.machines[t-1]=new MTEBasicMachineWithRecipe(id++,"gtir."+l.key+"."+t,
                    VN[t]+" Industrial "+l.name,t,help,l.map,io[0],io[1],io[2]>0,io[3]>0,
                    io[2]+io[3]==0?0:16000*Math.min(16,t),SoundResource.IC2_MACHINES_EXTRACTOR_OP,
                    MTEBasicMachineWithRecipe.SpecialEffects.NONE,l.skins==null?new ITexture[8]:l.skins,null);
            }
        }
        IndustrialRenaissance.log.info("GTIR workshops: 15 families, {} machines",id-FIRST);
    }
    static Object component(char key,int t){
        switch(key){
            case 'H':return ItemList.MACHINE_HULLS[t];
            case 'C':return X.CIRCUIT;
            case 'P':return X.PUMP;
            case 'M':return X.MOTOR;
            case 'B':return X.CONVEYOR;
            case 'S':return X.SENSOR;
            case 'E':return X.EMITTER;
            case 'R':return X.ROBOT_ARM;
            case 'T':return X.PISTON;
            case 'L':return X.PLATE;
            case 'W':return X.COIL_HEATING;
            case 'G':return X.GLASS;
            default:throw new IllegalArgumentException("Part "+key);
        }
    }
    static void install(){
        for(Line l:Catalog.data.workshops){
            for(int t=1;t<=TIERS;t++){
                List<Object> grid=new ArrayList<>(Arrays.asList(l.pattern.split("/")));
                Set<Character> keys=new LinkedHashSet<>();
                for(char k:l.pattern.toCharArray())if(k!='/'&&k!=' ')keys.add(k);
                for(char k:keys){grid.add(k);grid.add(component(k,t));}
                GTModHandler.addMachineCraftingRecipe(l.machines[t-1].getStackForm(1),grid.toArray(),t);
            }
            int before=Recipes.registered;
            for(Catalog.Formula f:l.recipes)Recipes.add(l.map,f);
            IndustrialRenaissance.log.info("GTIR workshop {}: {}/{} formulas accepted",l.key,Recipes.registered-before,l.recipes.length);
        }
    }
}
