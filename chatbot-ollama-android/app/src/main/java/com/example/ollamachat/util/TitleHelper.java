package com.example.ollamachat.util;

/** Titre automatique d'une conversation : les 40 premiers caractères du premier message. Classe pure (testable). */
public final class TitleHelper {

    public static final int MAX_LENGTH = 40;

    private TitleHelper() {
    }

    public static String fromMessage(String text) {
        return fromMessage(text, MAX_LENGTH);
    }

    public static String fromMessage(String text, int maxLength) {
        String s = text == null ? "" : text.replaceAll("\\s+", " ").trim();
        if (s.length() <= maxLength) {
            return s;
        }
        return s.substring(0, maxLength).trim() + "…";
    }
}
