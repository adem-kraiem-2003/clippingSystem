package com.example.ollamachat.ui.chat;

import android.app.Application;

import androidx.annotation.NonNull;
import androidx.lifecycle.AndroidViewModel;
import androidx.lifecycle.LiveData;
import androidx.lifecycle.MediatorLiveData;
import androidx.lifecycle.MutableLiveData;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.local.entity.MessageEntity;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.repository.ChatRepository;
import com.example.ollamachat.util.ErrorMessages;
import com.example.ollamachat.util.Event;

import java.util.Collections;
import java.util.List;

/**
 * Logique de l'écran de chat. La liste des messages vient de la base (Room) : ce ViewModel ne la copie pas,
 * il se contente de rebrancher l'observation quand on change de conversation.
 */
public class ChatViewModel extends AndroidViewModel {

    private final ChatRepository repo;
    private final SettingsStore settings;
    private final SessionManager session;

    private final MutableLiveData<Long> conversationId = new MutableLiveData<>(-1L);
    private final MediatorLiveData<List<MessageEntity>> messages = new MediatorLiveData<>();
    private LiveData<List<MessageEntity>> messagesSource;
    private final MutableLiveData<Boolean> generating = new MutableLiveData<>(false);
    private final MutableLiveData<String> model = new MutableLiveData<>("");
    private final MutableLiveData<String> title = new MutableLiveData<>("");
    private final MutableLiveData<Event<String>> toast = new MutableLiveData<>();
    private boolean started;

    public ChatViewModel(@NonNull Application application) {
        super(application);
        repo = new ChatRepository(application);
        settings = SettingsStore.getInstance(application);
        session = SessionManager.getInstance(application);
        bindMessages(-1);
    }

    // ------------------------------------------------------------------ état exposé à l'écran

    public LiveData<List<MessageEntity>> getMessages() {
        return messages;
    }

    public LiveData<Boolean> getGenerating() {
        return generating;
    }

    /** Modèle actif (affiché dans la puce de l'en-tête). */
    public LiveData<String> getModel() {
        return model;
    }

    /** Titre de la conversation ouverte, vide pour une nouvelle conversation. */
    public LiveData<String> getTitle() {
        return title;
    }

    /** Message à afficher en Toast (une seule fois). */
    public LiveData<Event<String>> getToast() {
        return toast;
    }

    public boolean isGenerating() {
        return Boolean.TRUE.equals(generating.getValue());
    }

    // ------------------------------------------------------------------ conversations

    /** À appeler une seule fois, à la création de l'écran ; {@code requestedConversationId} <= 0 = nouvelle conversation. */
    public void start(long requestedConversationId) {
        if (started) {
            return;
        }
        started = true;
        model.setValue(settings.getDefaultModel());
        if (requestedConversationId > 0) {
            loadConversation(requestedConversationId);
        }
    }

    public void loadConversation(long id) {
        if (isGenerating()) {
            repo.cancelGeneration();
        }
        repo.findConversation(session.getUserId(), id, conversation -> {
            if (conversation == null) {
                resetToNew();
                return;
            }
            conversationId.setValue(conversation.id);
            bindMessages(conversation.id);
            title.setValue(conversation.title);
            model.setValue(conversation.modelName.isEmpty() ? settings.getDefaultModel() : conversation.modelName);
        });
    }

    public void newConversation() {
        if (isGenerating()) {
            repo.cancelGeneration();
        }
        resetToNew();
    }

    /** Au retour de l'historique : la conversation ouverte a peut-être été supprimée. */
    public void verifyConversationExists() {
        Long id = conversationId.getValue();
        if (id == null || id <= 0) {
            return;
        }
        repo.findConversation(session.getUserId(), id, conversation -> {
            if (conversation == null) {
                resetToNew();
            }
        });
    }

    public void setModel(@NonNull String name) {
        model.setValue(name);
        Long id = conversationId.getValue();
        if (id != null && id > 0) {
            repo.updateModel(session.getUserId(), id, name);
        }
    }

    // ------------------------------------------------------------------ envoi

    public void sendMessage(String text) {
        String trimmed = text == null ? "" : text.trim();
        if (trimmed.isEmpty() || isGenerating()) {
            return;
        }
        String currentModel = model.getValue();
        if (currentModel == null || currentModel.isEmpty()) {
            toast.setValue(new Event<>(getApplication().getString(R.string.chat_error_no_model)));
            return;
        }
        generating.setValue(true);
        Long id = conversationId.getValue();
        repo.sendMessage(session.getUserId(), id == null ? -1L : id, trimmed, currentModel, newListener());
    }

    /** Bouton « Réessayer » d'une bulle d'erreur. */
    public void retry(long errorMessageId) {
        Long id = conversationId.getValue();
        String currentModel = model.getValue();
        if (isGenerating() || id == null || id <= 0 || currentModel == null || currentModel.isEmpty()) {
            return;
        }
        generating.setValue(true);
        repo.retry(session.getUserId(), id, errorMessageId, currentModel, newListener());
    }

    /** Bouton Arrêter : le texte déjà reçu est conservé. */
    public void stopGeneration() {
        repo.cancelGeneration();
    }

    // ------------------------------------------------------------------ interne

    private ChatRepository.Listener newListener() {
        return new ChatRepository.Listener() {
            @Override
            public void onConversationReady(long id, @NonNull String conversationTitle) {
                conversationId.setValue(id);
                bindMessages(id);
                title.setValue(conversationTitle);
            }

            @Override
            public void onFinished(@NonNull ChatRepository.Outcome outcome) {
                generating.setValue(false);
                // Erreur sans bulle (réponse coupée après un début de texte) : message court.
                if (outcome.error != null && outcome.partialKept) {
                    toast.setValue(new Event<>(ErrorMessages.of(getApplication(), outcome.error)));
                }
            }
        };
    }

    private void resetToNew() {
        conversationId.setValue(-1L);
        bindMessages(-1);
        title.setValue("");
        model.setValue(settings.getDefaultModel());
    }

    /** Observe les messages de la conversation {@code id} (ou une liste vide si id <= 0). Fil principal uniquement. */
    private void bindMessages(long id) {
        if (messagesSource != null) {
            messages.removeSource(messagesSource);
            messagesSource = null;
        }
        if (id <= 0) {
            messages.setValue(Collections.<MessageEntity>emptyList());
            return;
        }
        messagesSource = repo.observeMessages(id);
        messages.addSource(messagesSource, messages::setValue);
    }
}
