package com.example.ollamachat.data.remote;

import com.example.ollamachat.data.model.ChatMessage;
import com.example.ollamachat.data.model.ModelInfo;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.MalformedURLException;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/**
 * Appels à l'API Ollama avec {@link HttpURLConnection} (fourni par Java/Android, aucune bibliothèque).
 * <ul>
 *   <li>GET  /api/version : test de connexion</li>
 *   <li>GET  /api/tags    : modèles installés</li>
 *   <li>POST /api/chat    : chat, réponse lue ligne par ligne (streaming)</li>
 * </ul>
 * Toutes les méthodes bloquent : à appeler depuis un fil d'arrière-plan, jamais depuis le fil principal.
 */
public final class OllamaClient {

    /** Résultat d'un test réussi du serveur. */
    public static final class Probe {
        public final String url;
        public final String version;
        public final List<ModelInfo> models;

        Probe(String url, String version, List<ModelInfo> models) {
            this.url = url;
            this.version = version;
            this.models = models;
        }
    }

    private static final int CONNECT_TIMEOUT_MS = 10_000;
    /**
     * Délai de lecture du chat : le premier chargement d'un modèle en mémoire peut durer plusieurs dizaines de
     * secondes avant le premier jeton.
     */
    private static final int CHAT_READ_TIMEOUT_MS = 120_000;
    private static final int PROBE_CONNECT_TIMEOUT_MS = 5_000;
    private static final int PROBE_READ_TIMEOUT_MS = 10_000;

    private OllamaClient() {
    }

    /** Teste le serveur : version d'Ollama + liste des modèles. {@code baseUrl} doit finir par « / ». */
    public static Probe probe(String baseUrl, String apiKey) throws IOException {
        JSONObject version = getJson(baseUrl, "api/version", apiKey);
        JSONObject tags = getJson(baseUrl, "api/tags", apiKey);

        List<ModelInfo> models = new ArrayList<>();
        JSONArray array = tags.optJSONArray("models");
        if (array != null) {
            for (int i = 0; i < array.length(); i++) {
                JSONObject item = array.optJSONObject(i);
                if (item != null) {
                    models.add(ModelInfo.fromJson(item));
                }
            }
        }
        return new Probe(baseUrl, version.optString("version", ""), models);
    }

    /**
     * Envoie la requête de chat et retourne la connexion ouverte, prête à être lue ligne par ligne. L'appelant
     * doit la fermer ({@code disconnect()}). Lève {@link ApiException} si le serveur répond par une erreur HTTP.
     */
    public static HttpURLConnection openChat(String baseUrl, String apiKey, String jsonBody) throws IOException {
        HttpURLConnection connection = open(baseUrl, "api/chat", "POST", apiKey, CONNECT_TIMEOUT_MS,
                CHAT_READ_TIMEOUT_MS);
        try {
            byte[] bytes = jsonBody.getBytes(StandardCharsets.UTF_8);
            connection.setDoOutput(true);
            connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
            connection.setFixedLengthStreamingMode(bytes.length);
            try (OutputStream out = connection.getOutputStream()) {
                out.write(bytes);
            }
            int code = connection.getResponseCode();
            if (code >= 400) {
                String body = readAll(connection.getErrorStream());
                throw new ApiException(code, ApiException.parseErrorBody(body));
            }
            return connection;
        } catch (IOException e) {
            connection.disconnect();
            throw e;
        }
    }

    /** Lecteur de la réponse en streaming (une ligne JSON par morceau de texte). */
    public static BufferedReader readerOf(HttpURLConnection connection) throws IOException {
        return new BufferedReader(new InputStreamReader(connection.getInputStream(), StandardCharsets.UTF_8));
    }

    /**
     * Corps JSON de POST /api/chat. {@code think} : {@code false} = pas de réflexion, {@code true} = réflexion,
     * {@code null} = champ absent (le modèle décide).
     */
    public static String buildChatBody(String model, List<ChatMessage> messages, double temperature, Boolean think) {
        try {
            JSONArray array = new JSONArray();
            for (ChatMessage m : messages) {
                JSONObject item = new JSONObject();
                item.put("role", m.role);
                item.put("content", m.content);
                array.put(item);
            }
            JSONObject body = new JSONObject();
            body.put("model", model);
            body.put("messages", array);
            body.put("stream", true);
            if (think != null) {
                body.put("think", think.booleanValue());
            }
            body.put("options", new JSONObject().put("temperature", temperature));
            return body.toString();
        } catch (JSONException e) {
            throw new IllegalArgumentException("Requête de chat impossible à écrire", e);
        }
    }

    // ------------------------------------------------------------------ interne

    private static JSONObject getJson(String baseUrl, String path, String apiKey) throws IOException {
        HttpURLConnection connection = open(baseUrl, path, "GET", apiKey, PROBE_CONNECT_TIMEOUT_MS,
                PROBE_READ_TIMEOUT_MS);
        try {
            int code = connection.getResponseCode();
            if (code >= 400) {
                throw new ApiException(code, ApiException.parseErrorBody(readAll(connection.getErrorStream())));
            }
            String body = readAll(connection.getInputStream());
            try {
                return new JSONObject(body);
            } catch (JSONException e) {
                throw new IOException("Réponse illisible : ce n'est probablement pas un serveur Ollama", e);
            }
        } finally {
            connection.disconnect();
        }
    }

    private static HttpURLConnection open(String baseUrl, String path, String method, String apiKey,
                                          int connectTimeoutMs, int readTimeoutMs) throws IOException {
        URL url;
        try {
            url = new URL(baseUrl + path);
        } catch (MalformedURLException e) {
            throw new InvalidUrlException(baseUrl, e);
        }
        HttpURLConnection connection = (HttpURLConnection) url.openConnection();
        connection.setConnectTimeout(connectTimeoutMs);
        connection.setReadTimeout(readTimeoutMs);
        connection.setRequestMethod(method);
        connection.setRequestProperty("Accept", "application/json");
        if (apiKey != null && !apiKey.trim().isEmpty()) {
            connection.setRequestProperty("Authorization", "Bearer " + apiKey.trim());
        }
        return connection;
    }

    private static String readAll(InputStream in) throws IOException {
        if (in == null) {
            return "";
        }
        StringBuilder sb = new StringBuilder();
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
            char[] buffer = new char[2048];
            int n;
            while ((n = reader.read(buffer)) != -1) {
                sb.append(buffer, 0, n);
            }
        }
        return sb.toString();
    }
}
