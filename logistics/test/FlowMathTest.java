package gtir.logistics;

import java.util.Random;

/** Standalone JVM regression tests for the arithmetic used in IndustrialPipe. */
public final class FlowMathTest {

    private static void require(boolean ok) {
        if (!ok) throw new AssertionError();
    }

    public static void main(String[] args) {
        int[] settings = { Integer.MIN_VALUE, -1, 0, 1, 10, 100, 1000, Integer.MAX_VALUE };
        int[] nominal = { 1, 960, 1200, 1280, 1600, 1800, 1920, 2200, 2700, 3200, 3840, 7600, 7680, 2400, 3600, 4800, 5400, 6400, 12800, 100000 };
        for (int n : nominal) {
            for (int p : settings) {
                int rate = FlowMath.scale(n, p);
                require(rate > 0 && 20L * rate * 4 < Integer.MAX_VALUE);
                if (p == 100) require(rate == n);
                for (int setting = 0; setting <= 6; setting++) {
                    int volume = 20 * rate;
                    int quota = FlowMath.quota(volume, setting);
                    require(quota >= 1 && quota <= volume);
                    if (setting == 0) require(quota == volume);
                }
            }
        }
        require(FlowMath.count(Long.MAX_VALUE - 10, Integer.MAX_VALUE) == Long.MAX_VALUE);
        require(FlowMath.count(0, -2) == 0);
        require(FlowMath.space(10, 100, 10) == 0);
        require(FlowMath.space(10, 0, Integer.MAX_VALUE) == 10);
        require(FlowMath.space(10, 0, Integer.MIN_VALUE) == 0);
        require(FlowMath.nextShare(Integer.MAX_VALUE, 2) == 1073741824);
        for (int branches = 1; branches <= 6; branches++) {
            for (int volume = 0; volume < 65536; volume++) {
                int remaining = volume;
                int max = -1;
                for (int i = branches; i > 0; i--) {
                    int share = FlowMath.nextShare(remaining, i);
                    require(share >= 0 && share <= remaining);
                    if (max == -1) max = share;
                    require(max - share <= 1);
                    remaining -= share;
                }
                require(remaining == 0);
            }
        }
        Random random = new Random(1);
        for (int i = 0; i < 100000; i++) {
            int stored = random.nextInt() & Integer.MAX_VALUE;
            int capacity = random.nextInt() & Integer.MAX_VALUE;
            int request = random.nextInt();
            int accepted = FlowMath.space(capacity, stored, request);
            long expected = Math.max(0L, Math.min((long) capacity - stored, (long) request));
            require(accepted == expected);
        }
        System.out.println("PASS: scale/quota bounds, saturation, 393216 branch divisions, 100000 intake cases");
    }
}
