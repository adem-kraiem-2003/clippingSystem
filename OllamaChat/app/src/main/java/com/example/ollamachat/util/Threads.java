package com.example.ollamachat.util;

import android.os.Handler;
import android.os.Looper;

/** Fils d'exécution : travail en arrière-plan et retour sur le fil principal. */
public final class Threads {

    private static final Handler MAIN = new Handler(Looper.getMainLooper());

    private Threads() {
    }

    public static void io(Runnable task) {
        new Thread(task).start();
    }

    public static void postMain(Runnable task) {
        MAIN.post(task);
    }
}
