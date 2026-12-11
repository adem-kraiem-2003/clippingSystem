package com.example.ollamachat.ui.history;

import android.app.Application;

import androidx.annotation.NonNull;
import androidx.lifecycle.AndroidViewModel;
import androidx.lifecycle.LiveData;
import androidx.lifecycle.MediatorLiveData;

import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.local.ConversationPreview;
import com.example.ollamachat.data.repository.ChatRepository;

import java.util.List;

/** Écran S3 : liste des conversations du compte connecté, avec recherche. */
public class HistoryViewModel extends AndroidViewModel {

    private final ChatRepository repo;
    private final SessionManager session;

    private final MediatorLiveData<List<ConversationPreview>> conversations = new MediatorLiveData<>();
    private LiveData<List<ConversationPreview>> source;
    private String query = "";

    public HistoryViewModel(@NonNull Application application) {
        super(application);
        repo = new ChatRepository(application);
        session = SessionManager.getInstance(application);
        rebind();
    }

    public LiveData<List<ConversationPreview>> getConversations() {
        return conversations;
    }

    public String getQuery() {
        return query;
    }

    /** Filtre la liste (titre ou texte des messages). Chaîne vide = toutes les conversations. */
    public void setQuery(String newQuery) {
        String normalized = newQuery == null ? "" : newQuery.trim();
        if (normalized.equals(query)) {
            return;
        }
        query = normalized;
        rebind();
    }

    public void delete(long conversationId) {
        repo.deleteConversation(session.getUserId(), conversationId);
    }

    public void rename(long conversationId, String title) {
        String trimmed = title == null ? "" : title.trim();
        if (!trimmed.isEmpty()) {
            repo.renameConversation(session.getUserId(), conversationId, trimmed);
        }
    }

    private void rebind() {
        if (source != null) {
            conversations.removeSource(source);
        }
        source = repo.observeConversations(session.getUserId(), query);
        conversations.addSource(source, conversations::setValue);
    }
}
