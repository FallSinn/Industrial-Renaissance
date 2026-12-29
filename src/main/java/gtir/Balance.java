package gtir;

final class Balance {

    static int yieldLitres(int reserve, int decay, float rate, int divider) {
        if (rate <= 0 || decay < 0 || reserve <= Math.ceil(decay * (double) rate)) return 0;
        return (int) Math.floor(reserve * (double) rate / divider);
    }

    static int lanes(int tier, int nominal, int cap, int ports, int banks, boolean module, boolean warm, int heat) {
        int floor = Bounds.baselineParallel(tier, nominal, 100, 0, false);
        int base = Math.min(nominal, floor + ports * Math.max(1, tier / 2));
        int limit = base + 2 * banks + (module ? tier : 0);
        if (warm) limit = Math.min(limit, 1 + heat * (limit - 1) / 100);
        return Math.max(1, Math.min(cap, limit));
    }

    static int capacity(int base, int tier, int banks, boolean module, boolean items) {
        long units = items ? Math.max(64, base / 16) : (long) base << (tier - 1);
        return Bounds.clamp(units * (1 + banks) * (module ? 2 : 1), 1, 320000000);
    }

    static int quarryX(int x, int index) {
        return x + index % 3 - 1;
    }

    static int quarryZ(int z, int index) {
        return z + index / 3 % 3 - 1;
    }

    static int quarryY(int y, int index) {
        return y - 3 - index / 9;
    }
}
