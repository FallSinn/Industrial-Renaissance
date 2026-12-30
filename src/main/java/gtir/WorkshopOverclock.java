package gtir;

/** Workshop machines use at most two ordinary overclocks, with no sub-tick waste. */
final class WorkshopOverclock {

    private WorkshopOverclock() {}

    static int limit(int ticks) {
        if (ticks < 2) return 0;
        return ticks < 4 ? 1 : 2;
    }
}
