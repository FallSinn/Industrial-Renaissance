# GTIR Better Questing integration

The player-facing quest book installer is now a standalone Java 8+ JAR, available from the current release. See the [installation guide](installer/README.md). The tool prepares a separate named GTIR book using 464 addon quests and 15 progression links across 22 chapters, without modifying the original database or a game save. Existing GTIR worlds need separate upgrade testing and backups.

The payload and static Java-installer data remain here. Optional Python authoring and reference tests are preserved in the [developer-tools branch](https://github.com/FallSinn/Industrial-Renaissance/tree/developer-tools), not needed by players or standard builds.
