package com.example.ollamachat.util;

import java.util.Locale;

/** Mise en forme du nom de l'utilisateur (avatar, salutation). Classe pure (testable sans Android). */
public final class NameFormat {

    private NameFormat() {
    }

    /** Initiale en majuscule pour l'avatar : « adem » → « A » ; nom vide → « ? ». */
    public static String initialOf(String name) {
        String trimmed = name == null ? "" : name.trim();
        return trimmed.isEmpty() ? "?" : trimmed.substring(0, 1).toUpperCase(Locale.getDefault());
    }

    /** Premier mot du nom pour la salutation : « Adem Ben Ali » → « Adem » ; nom vide → « ». */
    public static String firstNameOf(String name) {
        String trimmed = name == null ? "" : name.trim();
        int space = trimmed.indexOf(' ');
        return space < 0 ? trimmed : trimmed.substring(0, space);
    }
}
