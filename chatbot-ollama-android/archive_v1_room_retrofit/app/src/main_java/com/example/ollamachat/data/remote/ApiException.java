package com.example.ollamachat.data.remote;

import com.google.gson.JsonElement;
import com.google.gson.JsonParser;

import java.io.IOException;

/** Réponse d'erreur du serveur Ollama (HTTP 4xx/5xx, ou ligne {"error":"…"} dans le flux). */
public class ApiException extends IOException {

    private final int httpCode;
    private final String serverMessage;

    public ApiException(int httpCode, String serverMessage) {
        super("HTTP " + httpCode + (serverMessage == null || serverMessage.isEmpty() ? "" : " : " + serverMessage));
        this.httpCode = httpCode;
        this.serverMessage = serverMessage == null ? "" : serverMessage;
    }

    public int getHttpCode() {
        return httpCode;
    }

    public String getServerMessage() {
        return serverMessage;
    }

    /** Extrait « error » d'un corps {"error":"…"} ; renvoie le texte tel quel si ce n'est pas du JSON. */
    public static String parseErrorBody(String body) {
        if (body == null) {
            return "";
        }
        String text = body.trim();
        if (text.isEmpty()) {
            return "";
        }
        try {
            JsonElement root = JsonParser.parseString(text);
            if (root.isJsonObject() && root.getAsJsonObject().has("error")) {
                JsonElement error = root.getAsJsonObject().get("error");
                return error.isJsonPrimitive() ? error.getAsString() : error.toString();
            }
        } catch (RuntimeException notJson) {
            // corps non JSON : on garde le texte brut ci-dessous
        }
        return text.length() > 300 ? text.substring(0, 300) : text;
    }
}
