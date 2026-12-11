package com.example.ollamachat.util;

import androidx.appcompat.app.AppCompatDelegate;

import com.example.ollamachat.data.prefs.SettingsStore;

/** Applique le choix « Système / Clair / Sombre » des paramètres. */
public final class ThemeHelper {

    private ThemeHelper() {
    }

    public static void apply(String mode) {
        AppCompatDelegate.setDefaultNightMode(toNightMode(mode));
    }

    public static int toNightMode(String mode) {
        if (SettingsStore.THEME_LIGHT.equals(mode)) {
            return AppCompatDelegate.MODE_NIGHT_NO;
        }
        if (SettingsStore.THEME_DARK.equals(mode)) {
            return AppCompatDelegate.MODE_NIGHT_YES;
        }
        return AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM;
    }
}
