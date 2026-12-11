plugins {
    alias(libs.plugins.android.application)
}

android {
    namespace = "com.example.ollamachat"
    compileSdk {
        version = release(37)
    }

    defaultConfig {
        applicationId = "com.example.ollamachat"
        minSdk = 26 // PBKDF2WithHmacSHA256 et java.util.Base64 exigent Android 8.0 (voir docs/03-DONNEES-ET-RESEAU.md, section 5)
        targetSdk = 36 // 36 et non 37 : Android 17 bloque le réseau local (10.0.2.2) sans la permission ACCESS_LOCAL_NETWORK
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            optimization {
                enable = true
                packageScope = setOf("androidx.**", "kotlin.**", "kotlinx.**")
            }
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
}

dependencies {
    implementation(libs.activity.ktx)
    implementation(libs.appcompat)
    implementation(libs.constraintlayout)
    implementation(libs.material)
    implementation("androidx.recyclerview:recyclerview:1.3.2") // listes de messages et de conversations
    testImplementation(libs.junit)
    testImplementation("org.json:json:20240303") // org.json reel pour les tests JVM (celui d'Android est un stub)
    androidTestImplementation(libs.espresso.core)
    androidTestImplementation(libs.ext.junit)
}