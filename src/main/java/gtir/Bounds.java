package gtir;

public final class Bounds {

    private Bounds() {}

    static double duration(double ticks, int coilTier) {
        return Math.max(1, Math.ceil(ticks * 10.0 / (10 + Math.max(0, coilTier))));
    }

    // Baseline progresses LV–EV; extras still depend on structure and modules.
    static int baselineParallel(int tier, int nominal, int conditioning, int extensions, boolean warmup) {
        int target = tier == 1 ? 2 : tier == 2 ? 3 : tier == 3 ? 4 : 6;
        int floor = Math.max(1, Math.min(nominal, target));
        return warmup ? Math.min(floor, 1 + conditioning / 10 + extensions) : floor;
    }

    public static int clamp(long n, int min, int max) {
        if (min > max) throw new IllegalArgumentException();
        return (int) Math.max(min, Math.min(n, max));
    }
}
