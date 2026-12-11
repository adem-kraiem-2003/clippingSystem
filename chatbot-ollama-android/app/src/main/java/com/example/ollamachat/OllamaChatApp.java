package com.example.ollamachat;

import android.app.Application;

import com.example.ollamachat.data.local.DatabaseHelper;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.util.AppExecutors;
import com.example.ollamachat.util.ThemeHelper;

/** Initialisation globale : thème choisi dans les paramètres, réponses restées « en cours » après un arrêt brutal. */
public class OllamaChatApp extends Application {

    @Override
    public void onCreate() {
        super.onCreate();
        ThemeHelper.apply(SettingsStore.getInstance(this).getThemeMode());
        AppExecutors.io(new Runnable() {
            @Override
            public void run() {
                DatabaseHelper.getInstance(OllamaChatApp.this).markStreamingAsStopped();
            }
        });
    }
}
