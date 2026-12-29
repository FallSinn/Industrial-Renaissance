package gtir.logistics;

import java.util.Locale;

enum Line {

    BULK,
    STEAM,
    GAS,
    HOT,
    CRYO,
    CHEMICAL,
    PRESSURE,
    MULTI,
    PUMP,
    REGULATOR,
    MANIFOLD,
    FILTER,
    VALVE,
    METER;

    final String key = name().toLowerCase(Locale.ROOT);

    String nameFor(String tier) {
        return "gtir.pipe." + key + (tier.isEmpty() ? "" : "." + tier);
    }
}
