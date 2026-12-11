package com.example.ollamachat.data.repository;

import android.content.Context;

import com.example.ollamachat.data.model.ModelInfo;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.remote.OllamaClient;
import com.example.ollamachat.util.AppExecutors;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.Result;
import com.example.ollamachat.util.ResultCallback;
import com.example.ollamachat.util.UrlNormalizer;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Test du serveur Ollama (GET /api/version) et liste des modèles installés (GET /api/tags). */
public class ModelRepository {

    /** Dernière liste connue : sert à savoir si un modèle gère la « réflexion » avant d'envoyer think:true. */
    private static volatile List<ModelInfo> cachedModels = Collections.emptyList();

    private final SettingsStore settings;

    public ModelRepository(Context context) {
        this.settings = SettingsStore.getInstance(context);
    }

    /** {@code true} seulement si le dernier /api/tags lu annonce la capacité « thinking » pour ce modèle. */
    public static boolean supportsThinking(String modelName) {
        for (ModelInfo m : cachedModels) {
            if (m.name.equals(modelName)) {
                return m.supportsThinking();
            }
        }
        return false;
    }

    /** Teste une adresse saisie (pas encore enregistrée). Le résultat arrive sur le fil principal. */
    public void probe(final String rawUrl, final String apiKey, final ResultCallback<Result<OllamaClient.Probe>> callback) {
        AppExecutors.io(new Runnable() {
            @Override
            public void run() {
                final Result<OllamaClient.Probe> result = probeBlocking(rawUrl, apiKey);
                AppExecutors.postMain(new Runnable() {
                    @Override
                    public void run() {
                        callback.onResult(result);
                    }
                });
            }
        });
    }

    /** Liste des modèles du serveur déjà configuré (sélecteur de modèle, liste des paramètres). */
    public void fetchModels(final ResultCallback<Result<List<ModelInfo>>> callback) {
        AppExecutors.io(new Runnable() {
            @Override
            public void run() {
                Result<OllamaClient.Probe> probe = probeBlocking(settings.getServerUrl(), settings.getApiKey());
                final Result<List<ModelInfo>> result;
                if (probe.isSuccess() && probe.data != null) {
                    result = Result.success(probe.data.models);
                } else {
                    result = Result.failure(probe.error != null ? probe.error : ErrorMapper.Kind.UNKNOWN);
                }
                AppExecutors.postMain(new Runnable() {
                    @Override
                    public void run() {
                        callback.onResult(result);
                    }
                });
            }
        });
    }

    private Result<OllamaClient.Probe> probeBlocking(String rawUrl, String apiKey) {
        String url = UrlNormalizer.normalize(rawUrl);
        if (url == null) {
            return Result.failure(ErrorMapper.Kind.INVALID_URL);
        }
        try {
            OllamaClient.Probe probe = OllamaClient.probe(url, apiKey);
            cachedModels = new ArrayList<>(probe.models);
            return Result.success(probe);
        } catch (IOException e) {
            return Result.failure(ErrorMapper.classify(e));
        } catch (RuntimeException e) {
            return Result.failure(ErrorMapper.Kind.UNKNOWN);
        }
    }
}
