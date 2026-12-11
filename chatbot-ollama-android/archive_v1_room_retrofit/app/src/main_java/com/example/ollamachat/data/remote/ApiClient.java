package com.example.ollamachat.data.remote;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;

import java.io.IOException;
import java.util.concurrent.TimeUnit;

import okhttp3.OkHttpClient;
import okhttp3.ResponseBody;
import retrofit2.Call;
import retrofit2.Response;
import retrofit2.Retrofit;
import retrofit2.converter.gson.GsonConverterFactory;

/**
 * Fabrique des clients Retrofit vers le serveur Ollama. L'adresse et la clé API peuvent changer dans les
 * paramètres : le client est reconstruit quand elles changent.
 * <ul>
 *   <li>{@link #chat} : délais longs. Le premier chargement d'un modèle en mémoire peut durer plusieurs
 *       dizaines de secondes (lecture : 120 s).</li>
 *   <li>{@link #probe} : délais courts pour « Tester le serveur » et la liste des modèles.</li>
 * </ul>
 */
public final class ApiClient {

    private static final Object LOCK = new Object();
    private static Cached chatClient;
    private static Cached probeClient;

    private static final class Cached {
        final String key;
        final OllamaApi api;

        Cached(String key, OllamaApi api) {
            this.key = key;
            this.api = api;
        }
    }

    private ApiClient() {
    }

    @NonNull
    public static OllamaApi chat(@NonNull String baseUrl, @Nullable String apiKey) throws InvalidUrlException {
        synchronized (LOCK) {
            String key = baseUrl + "|" + (apiKey == null ? "" : apiKey);
            if (chatClient == null || !chatClient.key.equals(key)) {
                chatClient = new Cached(key, build(baseUrl, apiKey, 10, 120, 30));
            }
            return chatClient.api;
        }
    }

    @NonNull
    public static OllamaApi probe(@NonNull String baseUrl, @Nullable String apiKey) throws InvalidUrlException {
        synchronized (LOCK) {
            String key = baseUrl + "|" + (apiKey == null ? "" : apiKey);
            if (probeClient == null || !probeClient.key.equals(key)) {
                probeClient = new Cached(key, build(baseUrl, apiKey, 5, 10, 10));
            }
            return probeClient.api;
        }
    }

    private static OllamaApi build(String baseUrl, String apiKey, int connectSeconds, int readSeconds,
                                   int writeSeconds) throws InvalidUrlException {
        OkHttpClient.Builder http = new OkHttpClient.Builder()
                .connectTimeout(connectSeconds, TimeUnit.SECONDS)
                .readTimeout(readSeconds, TimeUnit.SECONDS)
                .writeTimeout(writeSeconds, TimeUnit.SECONDS);

        if (apiKey != null && !apiKey.trim().isEmpty()) {
            final String bearer = "Bearer " + apiKey.trim();
            http.addInterceptor(chain -> chain.proceed(
                    chain.request().newBuilder().header("Authorization", bearer).build()));
        }
        try {
            return new Retrofit.Builder()
                    .baseUrl(baseUrl)
                    .client(http.build())
                    .addConverterFactory(GsonConverterFactory.create())
                    .build()
                    .create(OllamaApi.class);
        } catch (IllegalArgumentException e) {
            throw new InvalidUrlException(baseUrl, e);
        }
    }

    /** Exécute un appel et transforme une réponse HTTP d'erreur en {@link ApiException}. */
    @NonNull
    public static <T> T execute(@NonNull Call<T> call) throws IOException {
        Response<T> response = call.execute();
        if (response.isSuccessful()) {
            T body = response.body();
            if (body == null) {
                throw new IOException("Réponse vide du serveur");
            }
            return body;
        }
        throw toException(response);
    }

    @NonNull
    public static ApiException toException(@NonNull Response<?> response) {
        String body = "";
        ResponseBody errorBody = response.errorBody();
        if (errorBody != null) {
            try {
                body = errorBody.string();
            } catch (IOException ignored) {
                // on garde le code HTTP seul
            }
        }
        return new ApiException(response.code(), ApiException.parseErrorBody(body));
    }
}
