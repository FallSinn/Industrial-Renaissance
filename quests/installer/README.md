# GTIR quest installer (Java 8+)

Download `gtir-quest-installer.jar` from Releases. It is a separate utility, **not a Minecraft mod**; do not put it in `mods`. For a fresh GTNH 2.9.0-RC-1 installation, close Minecraft, back up your world and `config/betterquesting`, then run:

```console
java -jar gtir-quest-installer.jar "PATH_TO_MINECRAFT/config/betterquesting/DefaultQuests" en_US --check
java -jar gtir-quest-installer.jar "PATH_TO_MINECRAFT/config/betterquesting/DefaultQuests" en_US
```

Use `uk_UA` instead for Ukrainian. This creates `config/betterquesting/saved_quests/GTIR`, never changes the original `DefaultQuests` or saves, and refuses to overwrite an existing book. Enable the GTIR quest configuration if it exists. Then load the named book in a disposable test world with `/bq_admin default load GTIR`. This installer is for a clean book; migrating an existing GTIR world requires separate testing and a backup.

The standalone installer and the mod need Java, not Python. The static installer payload is generated at development time. Build the installer from checked-in resources with `gradlew questInstallerJar`. The optional Python authoring/reference utilities remain available in the developer-tools branch. Gson 2.10.1 is bundled under Apache License 2.0 (license inside the jar). Regression tests compare JSON with the reference implementation on an isolated fixture; full in-game acceptance remains pending.
