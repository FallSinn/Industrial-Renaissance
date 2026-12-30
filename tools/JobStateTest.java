package gtir;

import java.io.*;
import net.minecraft.nbt.*;

public final class JobStateTest {
    public static void main(String[] args)throws Exception{
        for(int reserve:new int[]{4999,5000,5001}){
            for(int chunk=0;chunk<9;chunk++){
                if(Balance.yieldLitres(reserve,5,1,5000)!=(reserve<5000?0:1))throw new AssertionError("oil boundary");
                if(Balance.yieldLitres(reserve,5,6,5000)!=(reserve<5000?5:6))throw new AssertionError("regional oil");
            }
        }
        if(Balance.yieldLitres(5000,5000,1,5000)!=0)throw new AssertionError("exhausted vein");
        java.util.Set<String> cells=new java.util.HashSet<>();
        for(int i=0;i<144;i++){
            int x=Balance.quarryX(-16,i),z=Balance.quarryZ(15,i),y=Balance.quarryY(40,i);
            if(Math.abs(x+16)>1||Math.abs(z-15)>1||y<22||y>37||!cells.add(x+","+y+","+z))throw new AssertionError("cut");
        }
        if(Balance.capacity(256000,4,4,true,false)!=20480000
            ||Balance.capacity(32000000,4,4,true,false)!=320000000
            ||Balance.capacity(256000,1,0,false,true)!=16000)throw new AssertionError("stock limit");
        for(int ticks=1;ticks<=1024;ticks++){
            int cap=WorkshopOverclock.limit(ticks);
            if(cap<0||cap>2||ticks/(1<<cap)<1)throw new AssertionError("Workshop overclock: "+ticks);
        }
        if(WorkshopOverclock.limit(1)!=0||WorkshopOverclock.limit(2)!=1||WorkshopOverclock.limit(260)!=2)
            throw new AssertionError("Workshop overclock tiers");
        System.out.println("Workshop overclock limits (1024 durations) OK");
        if(AirCycle.percent(Math.nextDown(.5f))>=50||AirCycle.percent(.5f)!=50||AirCycle.percent(.9f)<50)throw new AssertionError();
        for(int rate:new int[]{3000,6000,8000,12000,4000,1500,24000,18000})
            if(AirCycle.batch(rate)*1200/AirCycle.TICKS!=rate)throw new AssertionError();
        int[] configured={50,100,150,200}, expectedPower={180,360,540,720};
        for(int i=0;i<configured.length;i++)if(AirCycle.effectivePower(360,configured[i])!=expectedPower[i])throw new AssertionError("Air effective power");
        System.out.println("Air thresholds, 8 rates and configured power OK");

        for(int level=0;level<=13;level++){
            for(int base:new int[]{1,2,10,11,19,100,9999,32767,Integer.MAX_VALUE}){
                long expected=(10L*base+9+level)/(10+level);
                if(Bounds.duration(base,level)!=expected)throw new AssertionError("coil duration");
            }
        }
        System.out.println("126 coil duration and rounding checks OK");
        int[] industrialBaseline={2,3,4,6};
        for(int tier=1;tier<=4;tier++){
            int expected=industrialBaseline[tier-1];
            if(Bounds.baselineParallel(tier,10,0,0,false)!=expected)throw new AssertionError("baseline parallel");
            if(Bounds.baselineParallel(tier,10,0,0,true)!=1)throw new AssertionError("cold start");
            if(Bounds.baselineParallel(tier,10,100,0,true)!=expected)throw new AssertionError("warm baseline");
            if(Bounds.baselineParallel(tier,1,100,0,true)!=1)throw new AssertionError("nominal cap");
        }
        System.out.println("4 industrial parallel floors and warmup checks OK");
        for(int tier=1;tier<=4;tier++)for(int cap=1;cap<=64;cap++)for(int ports=0;ports<=6;ports++)
            for(int heat=0;heat<=100;heat++){
                int lanes=Balance.lanes(tier,10,cap,ports,0,false,true,heat);
                if(lanes<1||lanes>Math.min(10,cap)||heat==0&&lanes!=1)throw new AssertionError("lane limits");
                if(heat==100&&lanes<Math.min(cap,industrialBaseline[tier-1]))throw new AssertionError("warm floor");
            }
        if(Balance.lanes(4,10,16,0,0,false,false,0)!=6||Balance.lanes(4,10,16,2,0,false,false,0)!=10)
            throw new AssertionError("EV cooling expansion");
        int count=0;
        for(int stock:new int[]{0,1,64,16000,320000000})
            for(int job=0;job<=4;job++)
                for(int channel=0;channel<4;channel++){
                    JobState a=new JobState();
                    a.stock=stock;a.action=job;a.channel=channel;a.cursor=32767;
                    NBTTagCompound tag=new NBTTagCompound();
                    a.writeCounters(tag);
                    ByteArrayOutputStream buffer=new ByteArrayOutputStream();
                    CompressedStreamTools.writeCompressed(tag,buffer);
                    NBTTagCompound restored=CompressedStreamTools.readCompressed(new ByteArrayInputStream(buffer.toByteArray()));
                    JobState b=new JobState();
                    b.loadCounters(restored,true);
                    if(b.stock!=stock||b.action!=job||b.channel!=channel||b.cursor!=32767)throw new AssertionError();
                    b.loadCounters(restored,false);
                    if(b.stock!=0)throw new AssertionError("Phantom inventory");
                    count++;
                }
        NBTTagCompound invalid=new NBTTagCompound();
        invalid.setInteger("stock",Integer.MAX_VALUE);
        invalid.setInteger("cursor",Integer.MIN_VALUE);
        invalid.setInteger("action",99);
        invalid.setInteger("channel",-1);
        JobState b=new JobState();b.loadCounters(invalid,true);
        if(b.stock!=320000000||b.cursor!=0||b.channel!=0||b.action!=0)throw new AssertionError();
        if(Bounds.clamp(Long.MAX_VALUE,1,320000000)!=320000000||Bounds.clamp(Long.MIN_VALUE,1,64)!=1)throw new AssertionError();
        System.out.println(count+" compressed NBT counter round trips OK, invalid job, missing sample and long bounds OK");
    }
}
