
plugins {
    id("com.gtnewhorizons.gtnhconvention")
}
repositories.withType<org.gradle.api.artifacts.repositories.MavenArtifactRepository>().configureEach {
    if (url.host == "gregtech.overminddl1.com") content { excludeGroupByRegex(".*") }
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
