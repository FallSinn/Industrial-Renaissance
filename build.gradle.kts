
plugins {
    id("com.gtnewhorizons.gtnhconvention")
}
repositories.withType<org.gradle.api.artifacts.repositories.MavenArtifactRepository>().configureEach {
    if (url.host == "gregtech.overminddl1.com") content { excludeGroupByRegex(".*") }
}
// Never include integration probes in normal builds.
if (providers.gradleProperty("gtirRuntimeTests").isPresent) {
    sourceSets.main.get().java.srcDir("tools/qa")
}
tasks.named<Jar>("jar") {
    archiveVersion.set("0.2.0" + if (providers.gradleProperty("gtirRuntimeTests").isPresent) "-qa" else "")
}
tasks.processResources {
    from("content") {
        include("catalog.json", "fabrication.json", "layout.json")
        into("assets/gtir/data")
    }
    from("logistics") { include("assets/**") }
}

tasks.register<JavaCompile>("compileIrChecks") {
    dependsOn("classes")
    source("tools/JobStateTest.java","logistics/test/FlowMathTest.java")
    classpath = sourceSets.main.get().compileClasspath.filter { !it.name.contains("jabel", true) } + sourceSets.main.get().output
    destinationDirectory.set(layout.buildDirectory.dir("ir-tests"))
    options.release.set(8)
}
for (test in listOf("gtir.JobStateTest", "gtir.logistics.FlowMathTest")) {
    val run = tasks.register<JavaExec>("run" + test.substringAfterLast('.')) {
        dependsOn("compileIrChecks")
        classpath = files(layout.buildDirectory.dir("ir-tests")) + sourceSets.main.get().output + sourceSets.main.get().compileClasspath
        mainClass.set(test)
    }
    tasks.named("check") { dependsOn(run) }
}


// Separate player-facing quest installer: uses checked-in data and does not invoke Python.
val questInstallerGson by configurations.creating
dependencies {
    val cachedGson = providers.gradleProperty("questInstallerGsonJar").orNull
    if (cachedGson == null) questInstallerGson("com.google.code.gson:gson:2.10.1")
    else questInstallerGson(files(cachedGson))
}
val compileQuestInstaller by tasks.registering(JavaCompile::class) {
    source("quests/installer/QuestInstaller.java")
    classpath = questInstallerGson
    destinationDirectory.set(layout.buildDirectory.dir("quest-installer-classes"))
    options.release.set(8)
    options.encoding = "UTF-8"
}
tasks.register<Jar>("questInstallerJar") {
    dependsOn(compileQuestInstaller)
    archiveFileName.set("gtir-quest-installer.jar")
    manifest.attributes("Main-Class" to "QuestInstaller")
    duplicatesStrategy = DuplicatesStrategy.EXCLUDE
    from(compileQuestInstaller.flatMap { it.destinationDirectory })
    from("quests/installer/resources")
    from({ questInstallerGson.map { zipTree(it) } }) {
        exclude("META-INF/MANIFEST.MF", "META-INF/versions/**", "module-info.class", "META-INF/*.SF", "META-INF/*.RSA", "META-INF/*.DSA")
    }
}
