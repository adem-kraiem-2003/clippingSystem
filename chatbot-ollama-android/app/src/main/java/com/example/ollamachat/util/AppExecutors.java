package com.example.ollamachat.util;

import android.os.Handler;
import android.os.Looper;

/**
 * Règle de base d'Android : aucun accès réseau ni calcul long sur le fil principal (l'écran se figerait).
 * Le travail part dans un {@link Thread}, le résultat revient sur le fil principal grâce à un {@link Handler}.
 */
public final class AppExecutors {

    private static final Handler MAIN = new Handler(Looper.getMainLooper());

    private AppExecutors() {
    }

    /** Exécute la tâche dans un nouveau fil d'arrière-plan (réseau, hachage de mot de passe…). */
    public static void io(Runnable task) {
        new Thread(task).start();
    }

    /** Exécute la tâche sur le fil principal (toujours en différé, même depuis le fil principal). */
    public static void postMain(Runnable task) {
        MAIN.post(task);
    }
}
