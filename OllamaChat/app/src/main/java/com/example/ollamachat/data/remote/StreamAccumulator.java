package com.example.ollamachat.data.remote;

import org.json.JSONException;
import org.json.JSONObject;

/** Assemble le flux NDJSON de /api/chat : texte de la réponse et « réflexion ». Testable sur la JVM. */
public final class StreamAccumulator {

    private final StringBuilder content = new StringBuilder();
    private final StringBuilder thinking = new StringBuilder();
    private boolean done;
    private String error;

    /** @return {@code true} si du texte (réponse ou réflexion) a été ajouté. */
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
            return false;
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

    public String getError() {
        return error;
    }
}
