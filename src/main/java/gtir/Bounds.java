package gtir; public final class Bounds { private Bounds() {}
    static double duration(double ticks,int coilTier){
        return Math.max(1,Math.ceil(ticks*10.0/(10+Math.max(0,coilTier))));
    }
 public static int clamp(long n,int min,int max){ if(min>max)throw new IllegalArgumentException();return (int)Math.max(min, Math.min(n,max)); } }
