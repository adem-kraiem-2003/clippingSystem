package com.example.ollamachat;

import android.app.Application;

import com.example.ollamachat.data.local.AppDatabase;
import com.example.ollamachat.data.prefs.Settings;
import com.example.ollamachat.util.Threads;
import com.example.ollamachat.util.UiKit;

/** Point d'entrée : restaure le thème et corrige les réponses restées « en cours » après un arrêt brutal. */
public class OllamaChatApp extends Application {

    @Override
    public void onCreate() {
        super.onCreate();
        UiKit.applyTheme(Settings.getInstance(this).getThemeMode());
        Threads.io(() -> AppDatabase.getInstance(this).markStreamingAsStopped());
    }
}
