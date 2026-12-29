package gtir;

import java.io.File;
import java.util.HashMap;
import java.util.Map;

import net.minecraftforge.common.config.Configuration;

final class Config {

    static int cap, speed, energy, tank, pipeRate, pollution, extraction;
    static boolean recipes, quests, logistics, integration;
    static final Map<String, Boolean> modes = new HashMap<>();

    static void read(File file) {
        Configuration c = new Configuration(file);
        c.load();
        cap = c.getInt("maxParallel", "production", 16, 1, 64, "Absolute limit per machine");
        speed = c.getInt("speedPercent", "production", 100, 25, 400, "Processing speed");
        energy = c.getInt("energyPercent", "production", 100, 50, 200, "Input EU per tick");
        tank = c.getInt("tankLitres", "production", 256000, 16000, 32000000, "Base capacity before modules");
        pipeRate = c.getInt("pipePercent", "production", 100, 10, 400, "GTIR throughput");
        pollution = c.getInt("pollutionPercent", "production", 100, 0, 400, "Exhaust multiplier");
        extraction = c.getInt("extractionPercent", "production", 100, 0, 200, "0 disables field operations");
        recipes = c.getBoolean("recipes", "features", true, "Enable fabrication and processes");
        quests = c.getBoolean("quests", "features", true, "Read by the separate quest installer");
        integration = c.getBoolean("modIntegration", "features", true, "Enable optional external mod recipes");
        logistics = c.getBoolean("logistics", "features", true, "Enable new pipe and port recipes");
        for (String mode : new String[] { "heat", "pressure", "rotary", "cooling", "settling", "filter", "chemical",
            "catalyst", "vacuum", "storage", "mining", "atmosphere", "assembly" })
            modes.put(mode, c.getBoolean(mode, "machines", true, "Enable operation and controller assembly"));
        if (c.hasChanged()) c.save();
    }
}
