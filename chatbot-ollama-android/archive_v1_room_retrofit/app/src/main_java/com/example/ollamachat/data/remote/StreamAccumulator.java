package com.example.ollamachat.data.remote;

import com.example.ollamachat.data.remote.dto.ChatResponse;
import com.google.gson.Gson;
import com.google.gson.JsonSyntaxException;

/**
 * Assemble le flux NDJSON de /api/chat : on lui donne les lignes une par une ({@link #feed(String)}),
 * il accumule le texte de la réponse et, à part, la « réflexion » des modèles qui réfléchissent.
 * Classe sans dépendance Android (testable sur la JVM).
 */
public final class StreamAccumulator {

    private static final Gson GSON = new Gson();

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
        ChatResponse response;
        try {
            response = GSON.fromJson(text, ChatResponse.class);
        } catch (JsonSyntaxException malformed) {
            return false; // ligne illisible : on l'ignore, la suivante peut être valide
        }
        if (response == null) {
            return false;
        }
        if (response.error != null && !response.error.isEmpty()) {
            error = response.error;
            done = true;
            return false;
        }
        boolean changed = false;
        if (response.message != null) {
            if (response.message.content != null && !response.message.content.isEmpty()) {
                content.append(response.message.content);
                changed = true;
            }
            if (response.message.thinking != null && !response.message.thinking.isEmpty()) {
                thinking.append(response.message.thinking);
                changed = true;
            }
        }
        if (response.done) {
            done = true;
        }
        return changed;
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
