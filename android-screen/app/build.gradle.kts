plugins {
 id("com.android.application")
 id("org.jetbrains.kotlin.android")
}
android {
 namespace = "br.com.mcpscreencapture"
 compileSdk = 35
 defaultConfig {
  applicationId = "br.com.mcpscreencapture"
  minSdk = 26
  targetSdk = 35
  versionCode = 1
  versionName = "1.0"
 }
 compileOptions {
  sourceCompatibility = JavaVersion.VERSION_17
  targetCompatibility = JavaVersion.VERSION_17
 }
 kotlinOptions {
  jvmTarget = "17"
 }
}
dependencies {
 implementation("com.squareup.okhttp3:okhttp:4.12.0")
 implementation("androidx.activity:activity-ktx:1.10.0")
}
