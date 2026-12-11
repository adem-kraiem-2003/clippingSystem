package com.example.ollamachat.ui.server;

import android.app.Application;

import androidx.annotation.NonNull;
import androidx.lifecycle.AndroidViewModel;
import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;

import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.remote.dto.ModelInfo;
import com.example.ollamachat.data.repository.ModelRepository;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.Event;
import com.example.ollamachat.util.UrlNormalizer;

import java.util.List;

/** Écran S1 : tester l'adresse du serveur, puis « Commencer » (enregistre les réglages et ouvre le chat). */
public class ServerSetupViewModel extends AndroidViewModel {

    private final ModelRepository models;
    private final SettingsStore settings;

    private final MutableLiveData<ServerStatus> status = new MutableLiveData<>(ServerStatus.idle());
    /** Configuration terminée : l'activité ouvre le chat. */
    private final MutableLiveData<Event<Boolean>> finished = new MutableLiveData<>();

    private ModelRepository.ProbeResult lastOk;
    private String lastOkKey = "";

    public ServerSetupViewModel(@NonNull Application application) {
        super(application);
        this.models = new ModelRepository(application);
        this.settings = SettingsStore.getInstance(application);
    }

    public LiveData<ServerStatus> getStatus() {
        return status;
    }

    public LiveData<Event<Boolean>> getFinished() {
        return finished;
    }

    /** Bouton « Tester le serveur ». */
    public void test(String url, String apiKey) {
        runProbe(url, apiKey, false);
    }

    /** Bouton « Commencer » : teste d'abord le serveur si ce n'est pas déjà fait pour cette adresse. */
    public void start(String url, String apiKey) {
        String normalized = UrlNormalizer.normalize(url);
        if (normalized == null) {
            status.setValue(ServerStatus.error(ErrorMapper.Kind.INVALID_URL));
            return;
        }
        String key = apiKey == null ? "" : apiKey.trim();
        if (lastOk != null && lastOkKey.equals(normalized + "|" + key)) {
            complete(lastOk, key);
        } else {
            runProbe(url, key, true);
        }
    }

    private void runProbe(String url, String apiKey, boolean thenStart) {
        ServerStatus current = status.getValue();
        if (current != null && current.state == ServerStatus.State.TESTING) {
            return;
        }
        final String key = apiKey == null ? "" : apiKey.trim();
        status.setValue(ServerStatus.testing());
        models.probe(url, key, result -> {
            if (!result.isSuccess() || result.data == null) {
                status.setValue(ServerStatus.error(result.error != null ? result.error : ErrorMapper.Kind.UNKNOWN));
                return;
            }
            ModelRepository.ProbeResult probe = result.data;
            lastOk = probe;
            lastOkKey = probe.url + "|" + key;
            status.setValue(ServerStatus.ok(probe.version, probe.models.size()));
            if (thenStart) {
                complete(probe, key);
            }
        });
    }

    /** Enregistre l'adresse, la clé et un modèle par défaut, puis marque le serveur comme configuré. */
    private void complete(ModelRepository.ProbeResult probe, String key) {
        if (probe.models.isEmpty()) {
            status.setValue(ServerStatus.error(ErrorMapper.Kind.NO_MODELS));
            return;
        }
        settings.setServerUrl(probe.url);
        settings.setApiKey(key);
        String defaultModel = settings.getDefaultModel();
        if (defaultModel.isEmpty() || !isInstalled(probe.models, defaultModel)) {
            settings.setDefaultModel(probe.models.get(0).name);
        }
        settings.setServerConfigured(true);
        finished.setValue(new Event<>(true));
    }

    private static boolean isInstalled(List<ModelInfo> installed, String name) {
        for (ModelInfo m : installed) {
            if (name.equals(m.name)) {
                return true;
            }
        }
        return false;
    }
}
