package gtir;

import gtPlusPlus.xmod.gregtech.common.blocks.textures.TexturesGtBlock.CustomIcon;
import cpw.mods.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.client.event.TextureStitchEvent;
import net.minecraftforge.common.MinecraftForge;

public final class ClientTextures {
    static void bind(){
        for(Catalog.Spec s:Catalog.data.machines){
            s.front=new CustomIcon("gtir","panel_"+s.id);
            s.active=new CustomIcon("gtir","active_"+s.id);
        }
        MinecraftForge.EVENT_BUS.register(new ClientTextures());
    }
    @SubscribeEvent public void stitch(TextureStitchEvent.Pre event){
        if(event.map.getTextureType()==0) Catalog.liquids.forEach((k,f) ->
            f.setIcons(event.map.registerIcon("gtir:fluid_"+k)));
    }
}
