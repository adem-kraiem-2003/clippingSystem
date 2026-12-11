package com.example.ollamachat;

import android.app.Application;

import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.repository.ChatRepository;
import com.example.ollamachat.util.ThemeHelper;

/** Initialisation globale : thème choisi dans les paramètres, réponses restées « en cours » après un arrêt brutal. */
public class OllamaChatApp extends Application {

    @Override
    public void onCreate() {
        super.onCreate();
        ThemeHelper.apply(SettingsStore.getInstance(this).getThemeMode());
        new ChatRepository(this).markInterruptedMessages();
    }
}
