package com.example.ollamachat.util;

import android.content.Context;
import android.content.Intent;

import androidx.annotation.NonNull;

import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.ui.auth.WelcomeActivity;
import com.example.ollamachat.ui.chat.ChatActivity;
import com.example.ollamachat.ui.server.ServerSetupActivity;

/** Parcours de l'application : S6 → S7/S8 → S1 (si le serveur n'est pas configuré) → S2. */
public final class Navigation {

    private Navigation() {
    }

    /** Après connexion (ou au lancement avec une session ouverte) : S1 si le serveur n'est pas configuré, sinon S2. */
    public static void openMain(@NonNull Context from) {
        boolean configured = SettingsStore.getInstance(from).isServerConfigured();
        Class<?> target = configured ? ChatActivity.class : ServerSetupActivity.class;
        startAsNewTask(from, target);
    }

    /** Après déconnexion, ou si la session a disparu : retour à la page de bienvenue, pile d'écrans vidée. */
    public static void restartAtWelcome(@NonNull Context from) {
        startAsNewTask(from, WelcomeActivity.class);
    }

    private static void startAsNewTask(Context from, Class<?> target) {
        Intent intent = new Intent(from, target);
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        from.startActivity(intent);
    }
}
