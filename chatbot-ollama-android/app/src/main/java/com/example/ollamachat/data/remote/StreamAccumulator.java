package com.example.ollamachat.data.remote;

import org.json.JSONException;
import org.json.JSONObject;

/**
 * Assemble le flux de /api/chat (une ligne JSON par morceau de texte, format « NDJSON »). On lui donne les
 * lignes une par une ({@link #feed(String)}), il accumule le texte de la réponse et, à part, la « réflexion »
 * des modèles qui réfléchissent. Classe sans dépendance Android (testable sur la JVM).
 */
public final class StreamAccumulator {

    private final StringBuilder content = new StringBuilder();
    private final StringBuilder thinking = new StringBuilder();
    private boolean done;
    private String error;

    /**
     * @param line une ligne du flux
     * @return {@code true} si du texte (réponse ou réflexion) a été ajouté
     */
    public boolean feed(String line) {
        if (line == null) {
            return false;
        }
        String text = line.trim();
        if (text.isEmpty()) {
            return false;
        }
        JSONObject json;
        try {
            json = new JSONObject(text);
        } catch (JSONException malformed) {
            return false; // ligne illisible : on l'ignore, la suivante peut être valide
        }

        String serverError = textOf(json, "error");
        if (!serverError.isEmpty()) {
            error = serverError;
            done = true;
            return false;
        }

        boolean changed = false;
        JSONObject message = json.optJSONObject("message");
        if (message != null) {
            String piece = textOf(message, "content");
            if (!piece.isEmpty()) {
                content.append(piece);
                changed = true;
            }
            String thought = textOf(message, "thinking");
            if (!thought.isEmpty()) {
                thinking.append(thought);
                changed = true;
            }
        }
        if (json.optBoolean("done", false)) {
            done = true;
        }
        return changed;
    }

    /** Texte d'un champ, « » s'il est absent ou null (org.json renverrait sinon la chaîne « null »). */
    private static String textOf(JSONObject json, String key) {
        return json.isNull(key) ? "" : json.optString(key, "");
    }

    public String content() {
        return content.toString();
    }

    public String thinking() {
        return thinking.toString();
    }

    public boolean isDone() {
        return done;
    }

    /** Message d'erreur envoyé par le serveur dans le flux, ou {@code null}. */
    public String getError() {
        return error;
    }
}
