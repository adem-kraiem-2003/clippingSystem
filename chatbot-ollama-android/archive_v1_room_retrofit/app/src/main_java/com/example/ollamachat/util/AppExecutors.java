package com.example.ollamachat.util;

import android.os.Handler;
import android.os.Looper;

import androidx.annotation.NonNull;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Fils d'exécution de l'application. Règle du projet : aucun accès réseau ni base de données sur le fil
 * principal. Le travail part sur {@link #io(Runnable)}, le résultat revient par {@link #postMain(Runnable)}.
 */
public final class AppExecutors {

    private static final ExecutorService IO = Executors.newFixedThreadPool(3);
    private static final Handler MAIN = new Handler(Looper.getMainLooper());

    private AppExecutors() {
    }

    /** Exécute la tâche sur un fil d'arrière-plan (réseau, Room, hachage de mot de passe). */
    public static void io(@NonNull Runnable task) {
        IO.execute(task);
    }

    /** Exécute la tâche sur le fil principal (toujours en différé, même depuis le fil principal). */
    public static void postMain(@NonNull Runnable task) {
        MAIN.post(task);
    }
}
