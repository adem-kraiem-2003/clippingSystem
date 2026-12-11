package com.example.ollamachat.data.remote;

import org.json.JSONException;
import org.json.JSONObject;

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
            JSONObject json = new JSONObject(text);
            if (json.has("error")) {
                return String.valueOf(json.opt("error"));
            }
        } catch (JSONException notJson) {
            // corps non JSON : on garde le texte brut ci-dessous
        }
        return text.length() > 300 ? text.substring(0, 300) : text;
    }
}
