package com.example.ollamachat.ui.settings;

import android.app.Application;

import androidx.annotation.NonNull;
import androidx.lifecycle.AndroidViewModel;
import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.AuthRepository;
import com.example.ollamachat.data.auth.LocalAuthRepository;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.local.entity.UserEntity;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.remote.dto.ModelInfo;
import com.example.ollamachat.data.repository.ChatRepository;
import com.example.ollamachat.data.repository.ModelRepository;
import com.example.ollamachat.ui.server.ServerStatus;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.Event;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Écran S4 : compte, serveur, modèle par défaut, température, prompt système, réflexion, thème, données. */
public class SettingsViewModel extends AndroidViewModel {

    private final SettingsStore settings;
    private final AuthRepository auth;
    private final ChatRepository chat;
    private final ModelRepository models;
    private final SessionManager session;

    private final LiveData<UserEntity> user;
    private final MutableLiveData<ServerStatus> serverStatus = new MutableLiveData<>(ServerStatus.idle());
    private final MutableLiveData<List<String>> modelNames = new MutableLiveData<>(Collections.<String>emptyList());
    private final MutableLiveData<Event<Integer>> message = new MutableLiveData<>();

    public SettingsViewModel(@NonNull Application application) {
        super(application);
        settings = SettingsStore.getInstance(application);
        auth = new LocalAuthRepository(application);
        chat = new ChatRepository(application);
        models = new ModelRepository(application);
        session = SessionManager.getInstance(application);
        user = auth.observeCurrentUser();
    }

    public LiveData<UserEntity> getUser() {
        return user;
    }

    public LiveData<ServerStatus> getServerStatus() {
        return serverStatus;
    }

    /** Noms des modèles installés (liste déroulante du modèle par défaut). */
    public LiveData<List<String>> getModelNames() {
        return modelNames;
    }

    public LiveData<Event<Integer>> getMessage() {
        return message;
    }

    // ------------------------------------------------------------------ serveur

    /** Enregistre l'adresse et la clé API. Retourne {@code false} si l'adresse est invalide (rien n'est modifié). */
    public boolean saveServer(String url, String apiKey) {
        boolean validUrl = settings.setServerUrl(url);
        settings.setApiKey(apiKey);
        return validUrl;
    }

    /** « Tester le serveur » : si ça répond, l'adresse et la clé testées sont enregistrées. */
    public void testServer(String url, String apiKey) {
        ServerStatus current = serverStatus.getValue();
        if (current != null && current.state == ServerStatus.State.TESTING) {
            return;
        }
        final String key = apiKey == null ? "" : apiKey.trim();
        serverStatus.setValue(ServerStatus.testing());
        models.probe(url, key, result -> {
            if (!result.isSuccess() || result.data == null) {
                serverStatus.setValue(ServerStatus.error(result.error != null ? result.error : ErrorMapper.Kind.UNKNOWN));
                return;
            }
            ModelRepository.ProbeResult probe = result.data;
            settings.setServerUrl(probe.url);
            settings.setApiKey(key);
            serverStatus.setValue(ServerStatus.ok(probe.version, probe.models.size()));
            modelNames.setValue(namesOf(probe.models));
        });
    }

    /** Charge la liste des modèles du serveur configuré (silencieux en cas d'échec : la liste reste vide). */
    public void loadModels() {
        models.fetchModels(result -> {
            if (result.isSuccess() && result.data != null) {
                modelNames.setValue(namesOf(result.data));
            }
        });
    }

    // ------------------------------------------------------------------ modèle

    public void setDefaultModel(String name) {
        settings.setDefaultModel(name);
    }

    public void setTemperature(float value) {
        settings.setTemperature(value);
    }

    public void setSystemPrompt(String prompt) {
        settings.setSystemPrompt(prompt);
    }

    public void setThinkEnabled(boolean enabled) {
        settings.setThinkEnabled(enabled);
    }

    // ------------------------------------------------------------------ apparence, données, compte

    public void setThemeMode(String mode) {
        settings.setThemeMode(mode);
    }

    /** Supprime les conversations du compte connecté uniquement. */
    public void deleteAllConversations() {
        chat.deleteAllForUser(session.getUserId(),
                () -> message.setValue(new Event<>(R.string.settings_conversations_deleted)));
    }

    public void signOut() {
        auth.signOut();
    }

    private static List<String> namesOf(List<ModelInfo> installed) {
        List<String> names = new ArrayList<>();
        for (ModelInfo m : installed) {
            if (m.name != null) {
                names.add(m.name);
            }
        }
        return names;
    }
}
