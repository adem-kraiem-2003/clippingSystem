package com.example.ollamachat.data.repository;

import android.content.Context;

import androidx.annotation.NonNull;

import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.remote.ApiClient;
import com.example.ollamachat.data.remote.OllamaApi;
import com.example.ollamachat.data.remote.dto.ModelInfo;
import com.example.ollamachat.data.remote.dto.TagsResponse;
import com.example.ollamachat.data.remote.dto.VersionResponse;
import com.example.ollamachat.util.AppExecutors;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.Result;
import com.example.ollamachat.util.ResultCallback;
import com.example.ollamachat.util.UrlNormalizer;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Test du serveur Ollama (GET /api/version) et liste des modèles installés (GET /api/tags). */
public class ModelRepository {

    /** Résultat d'un test réussi : version d'Ollama + modèles installés. */
    public static final class ProbeResult {
        public final String url;
        public final String version;
        public final List<ModelInfo> models;

        ProbeResult(String url, String version, List<ModelInfo> models) {
            this.url = url;
            this.version = version;
            this.models = models;
        }
    }

    /** Dernière liste connue : sert à savoir si un modèle gère la « réflexion » avant d'envoyer think:true. */
    private static volatile List<ModelInfo> cachedModels = Collections.emptyList();

    private final SettingsStore settings;

    public ModelRepository(@NonNull Context context) {
        this.settings = SettingsStore.getInstance(context);
    }

    /** {@code true} seulement si le dernier /api/tags lu annonce la capacité « thinking » pour ce modèle. */
    public static boolean supportsThinking(String modelName) {
        for (ModelInfo m : cachedModels) {
            if (m.name != null && m.name.equals(modelName)) {
                return m.supportsThinking();
            }
        }
        return false;
    }

    /** Teste une adresse saisie (pas encore enregistrée) : version puis liste des modèles. */
    public void probe(String rawUrl, String apiKey, @NonNull ResultCallback<Result<ProbeResult>> callback) {
        AppExecutors.io(() -> {
            Result<ProbeResult> result = probeBlocking(rawUrl, apiKey);
            AppExecutors.postMain(() -> callback.onResult(result));
        });
    }

    /** Liste des modèles du serveur déjà configuré (sélecteur de modèle, liste des paramètres). */
    public void fetchModels(@NonNull ResultCallback<Result<List<ModelInfo>>> callback) {
        AppExecutors.io(() -> {
            Result<ProbeResult> probe = probeBlocking(settings.getServerUrl(), settings.getApiKey());
            Result<List<ModelInfo>> result;
            if (probe.isSuccess() && probe.data != null) {
                result = Result.success(probe.data.models);
            } else {
                result = Result.failure(probe.error != null ? probe.error : ErrorMapper.Kind.UNKNOWN);
            }
            AppExecutors.postMain(() -> callback.onResult(result));
        });
    }

    private Result<ProbeResult> probeBlocking(String rawUrl, String apiKey) {
        String url = UrlNormalizer.normalize(rawUrl);
        if (url == null) {
            return Result.failure(ErrorMapper.Kind.INVALID_URL);
        }
        try {
            OllamaApi api = ApiClient.probe(url, apiKey);
            VersionResponse version = ApiClient.execute(api.version());
            TagsResponse tags = ApiClient.execute(api.tags());
            List<ModelInfo> models = tags.models == null ? new ArrayList<ModelInfo>() : tags.models;
            cachedModels = models;
            return Result.success(new ProbeResult(url, version.version == null ? "" : version.version, models));
        } catch (java.io.IOException e) {
            return Result.failure(ErrorMapper.classify(e));
        } catch (RuntimeException e) { // JSON illisible : ce n'est probablement pas un serveur Ollama
            return Result.failure(ErrorMapper.Kind.UNKNOWN);
        }
    }
}
