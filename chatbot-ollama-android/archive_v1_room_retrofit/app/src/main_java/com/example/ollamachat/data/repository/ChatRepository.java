package com.example.ollamachat.data.repository;

import android.content.Context;
import android.os.SystemClock;
import android.util.Log;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.lifecycle.LiveData;

import com.example.ollamachat.data.local.AppDatabase;
import com.example.ollamachat.data.local.ConversationDao;
import com.example.ollamachat.data.local.ConversationPreview;
import com.example.ollamachat.data.local.MessageDao;
import com.example.ollamachat.data.local.entity.ConversationEntity;
import com.example.ollamachat.data.local.entity.MessageEntity;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.remote.ApiClient;
import com.example.ollamachat.data.remote.ApiException;
import com.example.ollamachat.data.remote.StreamAccumulator;
import com.example.ollamachat.data.remote.dto.ChatOptions;
import com.example.ollamachat.data.remote.dto.ChatRequest;
import com.example.ollamachat.util.AppExecutors;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.ErrorMessages;
import com.example.ollamachat.util.ResultCallback;
import com.example.ollamachat.util.TitleHelper;

import java.io.IOException;
import java.util.List;
import java.util.concurrent.atomic.AtomicBoolean;

import okhttp3.ResponseBody;
import okio.BufferedSource;
import retrofit2.Call;
import retrofit2.Response;

/**
 * Conversations, messages et envoi d'un message à Ollama avec réponse en streaming.
 *
 * <p>Principe : la réponse de l'assistant est une ligne de la table messages (statut STREAMING) mise à jour
 * environ 8 fois par seconde pendant que les jetons arrivent. L'écran observe la base (LiveData) : il se met à
 * jour tout seul, survit à la rotation et le texte est déjà sauvegardé si l'application est fermée.</p>
 */
public class ChatRepository {

    private static final String TAG = "ChatRepository";
    /** Nombre maximal de messages renvoyés au modèle à chaque requête. */
    static final int MAX_CONTEXT_MESSAGES = 20;
    /** Intervalle minimal entre deux écritures du texte partiel en base. */
    private static final long FLUSH_INTERVAL_MS = 120;

    /** Résultat d'une génération, transmis à l'écran. */
    public static final class Outcome {
        /** {@code null} = succès (ou arrêt volontaire). */
        @Nullable
        public final ErrorMapper.Kind error;
        /** Une partie de la réponse a été reçue puis conservée (l'écran affichera un message court). */
        public final boolean partialKept;

        Outcome(@Nullable ErrorMapper.Kind error, boolean partialKept) {
            this.error = error;
            this.partialKept = partialKept;
        }
    }

    /** Rappels appelés sur le fil principal. */
    public interface Listener {
        /** Une nouvelle conversation vient d'être créée par le premier message. */
        void onConversationReady(long conversationId, @NonNull String title);

        void onFinished(@NonNull Outcome outcome);
    }

    private interface Task {
        Outcome run() throws Exception;
    }

    private final Context app;
    private final ConversationDao conversations;
    private final MessageDao messages;
    private final SettingsStore settings;
    private final AtomicBoolean busy = new AtomicBoolean(false);
    private volatile boolean cancelRequested;
    private volatile Call<ResponseBody> currentCall;

    public ChatRepository(@NonNull Context context) {
        this.app = context.getApplicationContext();
        AppDatabase db = AppDatabase.getInstance(app);
        this.conversations = db.conversationDao();
        this.messages = db.messageDao();
        this.settings = SettingsStore.getInstance(app);
    }

    // ------------------------------------------------------------------ lecture

    @NonNull
    public LiveData<List<MessageEntity>> observeMessages(long conversationId) {
        return messages.observeByConversation(conversationId);
    }

    @NonNull
    public LiveData<List<ConversationPreview>> observeConversations(long userId, @Nullable String query) {
        if (query == null || query.trim().isEmpty()) {
            return conversations.observeAll(userId);
        }
        return conversations.search(userId, query.trim());
    }

    /** Retourne la conversation si elle appartient à ce compte, sinon {@code null}. */
    public void findConversation(long userId, long conversationId,
                                 @NonNull ResultCallback<ConversationEntity> callback) {
        AppExecutors.io(() -> {
            ConversationEntity found = conversations.findById(conversationId, userId);
            AppExecutors.postMain(() -> callback.onResult(found));
        });
    }

    // ------------------------------------------------------------------ gestion

    public void updateModel(long userId, long conversationId, @NonNull String model) {
        AppExecutors.io(() -> conversations.updateModel(conversationId, userId, model));
    }

    public void renameConversation(long userId, long conversationId, @NonNull String title) {
        AppExecutors.io(() -> conversations.rename(conversationId, userId, title));
    }

    public void deleteConversation(long userId, long conversationId) {
        AppExecutors.io(() -> conversations.deleteById(conversationId, userId));
    }

    public void deleteAllForUser(long userId, @Nullable Runnable onDone) {
        AppExecutors.io(() -> {
            conversations.deleteAllForUser(userId);
            if (onDone != null) {
                AppExecutors.postMain(onDone);
            }
        });
    }

    /** À appeler au démarrage de l'application (voir OllamaChatApp). */
    public void markInterruptedMessages() {
        AppExecutors.io(messages::markStreamingAsStopped);
    }

    // ------------------------------------------------------------------ envoi

    /**
     * Envoie un message. Si {@code conversationId} vaut -1, la conversation est créée (titre = début du
     * message). La réponse arrive ensuite dans la base ; {@link Listener#onFinished} dit comment ça s'est passé.
     */
    public void sendMessage(long userId, long conversationId, @NonNull String text, @NonNull String model,
                            @NonNull Listener listener) {
        launch(listener, () -> {
            long id = conversationId;
            if (id <= 0) {
                ConversationEntity created = new ConversationEntity();
                created.userId = userId;
                created.title = TitleHelper.fromMessage(text);
                created.modelName = model;
                created.createdAt = System.currentTimeMillis();
                created.updatedAt = created.createdAt;
                id = conversations.insert(created);
                final long newId = id;
                final String title = created.title;
                AppExecutors.postMain(() -> listener.onConversationReady(newId, title));
            } else if (conversations.findById(id, userId) == null) {
                throw new IllegalStateException("Conversation d'un autre compte");
            }
            MessageEntity userMessage = MessageEntity.create(id, MessageEntity.ROLE_USER, text,
                    MessageEntity.STATUS_COMPLETE);
            userMessage.id = messages.insert(userMessage);
            conversations.touch(id, System.currentTimeMillis());
            return generate(id, model);
        });
    }

    /** « Réessayer » : supprime la bulle d'erreur et relance la génération avec le même historique. */
    public void retry(long userId, long conversationId, long errorMessageId, @NonNull String model,
                      @NonNull Listener listener) {
        launch(listener, () -> {
            if (conversations.findById(conversationId, userId) == null) {
                throw new IllegalStateException("Conversation d'un autre compte");
            }
            messages.deleteById(errorMessageId);
            return generate(conversationId, model);
        });
    }

    /** Bouton Arrêter : coupe la connexion ; le texte déjà reçu est conservé (statut STOPPED). */
    public void cancelGeneration() {
        cancelRequested = true;
        Call<ResponseBody> call = currentCall;
        if (call != null) {
            call.cancel();
        }
    }

    // ------------------------------------------------------------------ interne

    /** Une seule génération à la fois ; le résultat est transmis au fil principal. */
    private void launch(Listener listener, Task task) {
        if (!busy.compareAndSet(false, true)) {
            AppExecutors.postMain(() -> listener.onFinished(new Outcome(ErrorMapper.Kind.UNKNOWN, false)));
            return;
        }
        AppExecutors.io(() -> {
            Outcome outcome;
            try {
                outcome = task.run();
            } catch (Exception e) {
                Log.e(TAG, "Génération impossible", e);
                outcome = new Outcome(ErrorMapper.Kind.UNKNOWN, false);
            }
            busy.set(false); // libéré AVANT de prévenir l'écran : il peut renvoyer un message tout de suite
            final Outcome result = outcome;
            AppExecutors.postMain(() -> listener.onFinished(result));
        });
    }

    /** Lit la réponse en streaming (fil d'arrière-plan). Ne lève jamais : toute erreur devient un Outcome. */
    private Outcome generate(long conversationId, String model) {
        cancelRequested = false;
        MessageEntity placeholder = MessageEntity.create(conversationId, MessageEntity.ROLE_ASSISTANT, "",
                MessageEntity.STATUS_STREAMING);
        placeholder.id = messages.insert(placeholder);

        StreamAccumulator acc = new StreamAccumulator();
        Exception failure = null;
        ResponseBody body = null;
        long lastFlush = 0;

        try {
            List<MessageEntity> history = messages.getByConversation(conversationId);
            ChatRequest request = buildRequest(model, history);

            Call<ResponseBody> call = ApiClient.chat(settings.getServerUrl(), settings.getApiKey()).chat(request);
            currentCall = call;
            Response<ResponseBody> response = call.execute();
            if (!response.isSuccessful()) {
                throw ApiClient.toException(response);
            }
            body = response.body();
            if (body == null) {
                throw new IOException("Réponse vide du serveur");
            }

            BufferedSource source = body.source();
            String line;
            while (!cancelRequested && (line = source.readUtf8Line()) != null) {
                boolean changed = acc.feed(line);
                if (acc.getError() != null) {
                    break;
                }
                long now = SystemClock.uptimeMillis();
                if (changed && now - lastFlush >= FLUSH_INTERVAL_MS) {
                    messages.updateContent(placeholder.id, acc.content(), nullIfEmpty(acc.thinking()),
                            MessageEntity.STATUS_STREAMING);
                    lastFlush = now;
                }
                if (acc.isDone()) {
                    break;
                }
            }
            if (acc.getError() != null) {
                boolean notFound = acc.getError().toLowerCase().contains("not found");
                throw new ApiException(notFound ? 404 : 500, acc.getError());
            }
        } catch (Exception e) {
            failure = e;
        } finally {
            currentCall = null;
            if (body != null) {
                body.close();
            }
        }

        String content = acc.content();
        String thinking = nullIfEmpty(acc.thinking());
        boolean hasText = !content.isEmpty() || thinking != null;

        // 1) Arrêt volontaire : on garde ce qui a été reçu.
        if (cancelRequested) {
            if (hasText) {
                messages.updateContent(placeholder.id, content, thinking, MessageEntity.STATUS_STOPPED);
            } else {
                messages.deleteById(placeholder.id);
            }
            conversations.touch(conversationId, System.currentTimeMillis());
            return new Outcome(null, false);
        }

        // 2) Échec.
        if (failure != null) {
            ErrorMapper.Kind kind = ErrorMapper.classify(failure);
            Log.w(TAG, "Génération échouée : " + kind, failure);
            if (!content.isEmpty()) { // coupure en cours de route : on garde le début de la réponse
                messages.updateContent(placeholder.id, content, thinking, MessageEntity.STATUS_STOPPED);
                conversations.touch(conversationId, System.currentTimeMillis());
                return new Outcome(kind, true);
            }
            markError(placeholder.id, kind);
            return new Outcome(kind, false);
        }

        // 3) Flux terminé sans aucun texte.
        if (content.isEmpty()) {
            markError(placeholder.id, ErrorMapper.Kind.EMPTY_RESPONSE);
            return new Outcome(ErrorMapper.Kind.EMPTY_RESPONSE, false);
        }

        // 4) Succès.
        messages.updateContent(placeholder.id, content, thinking, MessageEntity.STATUS_COMPLETE);
        conversations.touch(conversationId, System.currentTimeMillis());
        return new Outcome(null, false);
    }

    private ChatRequest buildRequest(String model, List<MessageEntity> history) {
        ChatRequest request = new ChatRequest();
        request.model = model;
        request.stream = true;
        request.messages = ChatContextBuilder.build(settings.getSystemPrompt(), history, MAX_CONTEXT_MESSAGES);
        request.options = new ChatOptions(Math.round(settings.getTemperature() * 10) / 10.0);
        if (!settings.isThinkEnabled()) {
            request.think = Boolean.FALSE; // pas de réflexion : réponse plus rapide, pas de bulle vide
        } else if (ModelRepository.supportsThinking(model)) {
            request.think = Boolean.TRUE;  // seulement si le modèle l'annonce (sinon Ollama répond par une erreur)
        }
        return request;
    }

    private void markError(long messageId, ErrorMapper.Kind kind) {
        messages.updateContent(messageId, ErrorMessages.of(app, kind), null, MessageEntity.STATUS_ERROR);
    }

    @Nullable
    private static String nullIfEmpty(String s) {
        return s == null || s.isEmpty() ? null : s;
    }
}
