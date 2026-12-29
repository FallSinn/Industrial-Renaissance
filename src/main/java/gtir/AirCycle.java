package gtir;

final class AirCycle {

    static final int TICKS = 60;

    static int percent(float rain) {
        return Math.min(100, Math.max(0, (int) Math.floor((double) rain * 100)));
    }

    static int effectivePower(int basePower, int energyPercent) {
        return Bounds.clamp((long) basePower * energyPercent / 100L, 1, Integer.MAX_VALUE);
    }

    static int batch(int perMinute) {
        if (perMinute <= 0 || perMinute % 20 != 0) throw new IllegalArgumentException("Air yield");
        return perMinute / 20;
    }
}
