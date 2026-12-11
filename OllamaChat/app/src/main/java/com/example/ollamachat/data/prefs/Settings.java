package com.example.ollamachat.data.prefs;

import android.content.Context;
import android.content.SharedPreferences;

import com.example.ollamachat.util.Formats;

/** Réglages communs à l'appareil (partagés entre les comptes). */
public final class Settings {

    /** Alias de l'ordinateur hôte vu depuis l'émulateur Android. */
    public static final String DEFAULT_SERVER_URL = "http://10.0.2.2:11434/";
    public static final float DEFAULT_TEMPERATURE = 0.7f;

    public static final String THEME_SYSTEM = "system";
    public static final String THEME_LIGHT = "light";
    public static final String THEME_DARK = "dark";

    private static final String PREFS = "settings";
    private static final String KEY_SERVER_URL = "server_url";
    private static final String KEY_API_KEY = "api_key";
    private static final String KEY_DEFAULT_MODEL = "default_model";
    private static final String KEY_TEMPERATURE = "temperature";
    private static final String KEY_SYSTEM_PROMPT = "system_prompt";
    private static final String KEY_THINK_ENABLED = "think_enabled";
    private static final String KEY_THEME_MODE = "theme_mode";
    private static final String KEY_SERVER_CONFIGURED = "server_configured";

    private static Settings instance;
    private final SharedPreferences prefs;

    private Settings(Context context) {
        prefs = context.getApplicationContext().getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    public static synchronized Settings getInstance(Context context) {
        if (instance == null) {
            instance = new Settings(context);
        }
        return instance;
    }

    /** Adresse normalisée (finit par « / »). */
    public String getServerUrl() {
        return prefs.getString(KEY_SERVER_URL, DEFAULT_SERVER_URL);
    }

    /** Enregistre l'adresse si elle est valide ; retourne {@code false} sinon. */
    public boolean setServerUrl(String raw) {
        String normalized = Formats.normalizeUrl(raw);
        if (normalized == null) {
            return false;
        }
        prefs.edit().putString(KEY_SERVER_URL, normalized).apply();
        return true;
    }

    public String getApiKey() {
        return prefs.getString(KEY_API_KEY, "");
    }

    public void setApiKey(String key) {
        prefs.edit().putString(KEY_API_KEY, key == null ? "" : key.trim()).apply();
    }

    public String getDefaultModel() {
        return prefs.getString(KEY_DEFAULT_MODEL, "");
    }

    public void setDefaultModel(String model) {
        prefs.edit().putString(KEY_DEFAULT_MODEL, model == null ? "" : model).apply();
    }

    public float getTemperature() {
        return prefs.getFloat(KEY_TEMPERATURE, DEFAULT_TEMPERATURE);
    }

    public void setTemperature(float value) {
        prefs.edit().putFloat(KEY_TEMPERATURE, Math.max(0f, Math.min(2f, value))).apply();
    }

    /** Vide = aucun prompt système envoyé. */
    public String getSystemPrompt() {
        return prefs.getString(KEY_SYSTEM_PROMPT, "");
    }

    public void setSystemPrompt(String prompt) {
        prefs.edit().putString(KEY_SYSTEM_PROMPT, prompt == null ? "" : prompt.trim()).apply();
    }

    public boolean isThinkEnabled() {
        return prefs.getBoolean(KEY_THINK_ENABLED, false);
    }

    public void setThinkEnabled(boolean enabled) {
        prefs.edit().putBoolean(KEY_THINK_ENABLED, enabled).apply();
    }

    public String getThemeMode() {
        return prefs.getString(KEY_THEME_MODE, THEME_SYSTEM);
    }

    public void setThemeMode(String mode) {
        prefs.edit().putString(KEY_THEME_MODE, mode).apply();
    }

    public boolean isServerConfigured() {
        return prefs.getBoolean(KEY_SERVER_CONFIGURED, false);
    }

    public void setServerConfigured(boolean configured) {
        prefs.edit().putBoolean(KEY_SERVER_CONFIGURED, configured).apply();
    }
}
