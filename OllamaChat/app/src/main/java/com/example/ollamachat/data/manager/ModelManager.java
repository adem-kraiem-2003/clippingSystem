package com.example.ollamachat.data.manager;

import android.content.Context;

import com.example.ollamachat.data.model.ModelInfo;
import com.example.ollamachat.data.prefs.Settings;
import com.example.ollamachat.data.remote.OllamaApi;
import com.example.ollamachat.util.Threads;
import com.example.ollamachat.util.Callback;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.Formats;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Test du serveur Ollama et liste des modèles installés. */
public class ModelManager {

    /** Dernière liste connue : sert à savoir si un modèle gère la « réflexion ». */
    private static volatile List<ModelInfo> cached = Collections.emptyList();

    private final Settings settings;

    public ModelManager(Context context) {
        settings = Settings.getInstance(context);
    }

    public static boolean supportsThinking(String modelName) {
        for (ModelInfo m : cached) {
            if (m.name.equals(modelName)) {
                return m.supportsThinking();
            }
        }
        return false;
    }

    public void probe(String rawUrl, String apiKey, Callback<OllamaApi.Probe> callback) {
        Threads.io(() -> {
            String url = Formats.normalizeUrl(rawUrl);
            if (url == null) {
                post(callback, null, ErrorMapper.Kind.INVALID_URL);
                return;
            }
            try {
                OllamaApi.Probe probe = OllamaApi.probe(url, apiKey);
                cached = new ArrayList<>(probe.models);
                post(callback, probe, null);
            } catch (IOException e) {
                post(callback, null, ErrorMapper.classify(e));
            } catch (RuntimeException e) {
                post(callback, null, ErrorMapper.Kind.UNKNOWN);
            }
        });
    }

    public void fetchModels(Callback<List<ModelInfo>> callback) {
        probe(settings.getServerUrl(), settings.getApiKey(), (probe, error) -> {
            if (probe != null) {
                callback.onResult(probe.models, null);
            } else {
                callback.onResult(null, error != null ? error : ErrorMapper.Kind.UNKNOWN);
            }
        });
    }

    private static <T> void post(Callback<T> callback, T data, ErrorMapper.Kind error) {
        Threads.postMain(() -> callback.onResult(data, error));
    }
}
