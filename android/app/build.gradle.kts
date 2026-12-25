import java.io.File

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

kotlin {
    compilerOptions {
        jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
    }
}

// La version es la misma que la de la PC: sale de server.py. -PappVersion y -PupdateUrl son solo para probar las actualizaciones.
val appVersion = (findProperty("appVersion") as String?)
    ?: Regex("(?m)^VERSION = \"([0-9.]+)\"").find(rootDir.resolve("../server.py").readText())!!.groupValues[1]
val updateUrl = (findProperty("updateUrl") as String?)
    ?: "https://github.com/pablowdev/chino-tv/releases/latest/download/version.json"

android {
    namespace = "com.chinotv.app"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.chinotv.app"
        minSdk = 24
        targetSdk = 35
        versionCode = appVersion.split(".").map { it.toInt() }.let { (a, b, c) -> a * 10_000 + b * 100 + c }
        versionName = appVersion
        buildConfigField("String", "UPDATE_URL", "\"$updateUrl\"")
    }

    buildFeatures {
        buildConfig = true
    }

    val ksPath = System.getenv("CHINOTV_KEYSTORE") ?: ""
    val ksPass = System.getenv("CHINOTV_KEYSTORE_PASS") ?: ""
    val keyAliasEnv = System.getenv("CHINOTV_KEY_ALIAS") ?: "chinotv"
    val keyPassEnv = System.getenv("CHINOTV_KEY_PASS") ?: ksPass
    val hasReleaseKey = ksPath.isNotBlank() && File(ksPath).isFile && ksPass.isNotBlank()

    signingConfigs {
        if (hasReleaseKey) {
            create("release") {
                storeFile = File(ksPath)
                storePassword = ksPass
                keyAlias = keyAliasEnv
                keyPassword = keyPassEnv
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            isShrinkResources = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
            signingConfig = if (hasReleaseKey) {
                signingConfigs.getByName("release")
            } else {
                signingConfigs.getByName("debug")
            }
        }
        debug {
            isDebuggable = true
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    packaging {
        resources {
            excludes += setOf("/META-INF/{AL2.0,LGPL2.1}")
        }
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.activity:activity-ktx:1.10.0")
    implementation("androidx.webkit:webkit:1.12.1")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("com.google.mlkit:translate:17.0.3")
    implementation("com.google.android.gms:play-services-code-scanner:16.1.0")

    testImplementation("junit:junit:4.13.2")
}
