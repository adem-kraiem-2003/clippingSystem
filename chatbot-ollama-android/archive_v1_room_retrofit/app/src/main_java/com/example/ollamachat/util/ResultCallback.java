package com.example.ollamachat.util;

/** Rappel appelé sur le fil principal quand un travail d'arrière-plan est terminé. */
public interface ResultCallback<T> {
    void onResult(T result);
}
