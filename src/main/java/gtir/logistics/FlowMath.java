package gtir.logistics;

/** Arithmetic for one 20-tick metering window. Rates are per channel. */
final class FlowMath {

    private FlowMath() {}

    static int scale(int nominal, int percent) {
        if (nominal < 1 || nominal > 100000) throw new IllegalArgumentException("GTIR nominal pipe rate");
        int safe = Math.max(1, Math.min(1000, percent));
        return Math.max(1, (int) (((long) nominal * safe) / 100L));
    }

    static int space(int capacity, int stored, int request) {
        if (capacity <= 0 || stored < 0 || stored >= capacity || request <= 0) return 0;
        return Math.min(capacity - stored, request);
    }

    static int quota(int full, int setting) {
        return Math.max(1, full >> Math.max(0, Math.min(6, setting)));
    }

    static int nextShare(int available, int branches) {
        if (available <= 0 || branches <= 0) return 0;
        return 1 + (available - 1) / branches;
    }

    static long count(long prior, int increment) {
        if (prior < 0) prior = 0;
        if (increment <= 0) return prior;
        return prior > Long.MAX_VALUE - increment ? Long.MAX_VALUE : prior + increment;
    }
}
