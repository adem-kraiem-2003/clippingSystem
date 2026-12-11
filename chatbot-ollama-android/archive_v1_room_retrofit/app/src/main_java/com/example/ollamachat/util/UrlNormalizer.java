package com.example.ollamachat.util;

import java.net.URI;
import java.net.URISyntaxException;

/**
 * Adresse du serveur Ollama saisie par l'utilisateur → adresse utilisable par Retrofit.
 * Retrofit exige une adresse complète qui se termine par « / ». Classe pure (testable).
 */
public final class UrlNormalizer {

    private UrlNormalizer() {
    }

    /**
     * « localhost:11434 » → « http://localhost:11434/ ».
     *
     * @return l'adresse normalisée, ou {@code null} si elle est vide ou invalide
     */
    public static String normalize(String raw) {
        if (raw == null) {
            return null;
        }
        String s = raw.trim();
        if (s.isEmpty()) {
            return null;
        }
        if (!s.contains("://")) {
            s = "http://" + s;
        }
        while (s.endsWith("/")) {
            s = s.substring(0, s.length() - 1);
        }
        return isValid(s) ? s + "/" : null;
    }

    public static boolean isValid(String url) {
        try {
            URI u = new URI(url);
            String scheme = u.getScheme();
            boolean httpScheme = "http".equalsIgnoreCase(scheme) || "https".equalsIgnoreCase(scheme);
            return httpScheme && u.getHost() != null && !u.getHost().isEmpty();
        } catch (URISyntaxException e) {
            return false;
        }
    }

    /** Adresse affichée à l'utilisateur : sans la barre finale. */
    public static String display(String url) {
        if (url == null) {
            return "";
        }
        String s = url.trim();
        while (s.endsWith("/")) {
            s = s.substring(0, s.length() - 1);
        }
        return s;
    }
}
