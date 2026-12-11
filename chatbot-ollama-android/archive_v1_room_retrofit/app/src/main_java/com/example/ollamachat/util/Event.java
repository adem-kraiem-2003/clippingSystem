package com.example.ollamachat.util;

import androidx.annotation.Nullable;

/**
 * Contenu à consommer UNE seule fois (navigation, message d'erreur affiché une fois) :
 * évite de rejouer l'événement à chaque rotation d'écran quand il est exposé par un LiveData.
 */
public class Event<T> {

    private final T content;
    private boolean handled;

    public Event(@Nullable T content) {
        this.content = content;
    }

    /** Retourne le contenu la première fois, puis {@code null}. */
    @Nullable
    public synchronized T getContentIfNotHandled() {
        if (handled) {
            return null;
        }
        handled = true;
        return content;
    }

    @Nullable
    public T peekContent() {
        return content;
    }
}
