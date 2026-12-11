package com.example.ollamachat.data.manager;

import android.content.Context;
import android.os.SystemClock;
import android.util.Log;

import com.example.ollamachat.data.local.AppDatabase;
import com.example.ollamachat.data.model.ChatMessage;
import com.example.ollamachat.data.model.Conversation;
import com.example.ollamachat.data.prefs.Settings;
import com.example.ollamachat.data.remote.ApiException;
import com.example.ollamachat.data.remote.OllamaApi;
import com.example.ollamachat.data.remote.StreamAccumulator;
import com.example.ollamachat.util.Threads;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.Formats;

import java.io.BufferedReader;
import java.io.IOException;
import java.net.HttpURLConnection;
import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;

/** Génère une réponse Ollama en streaming et l'écrit dans la base. Une seule génération à la fois. */
public final class ChatManager {

    private static final String TAG = "ChatManager";
    private static final int MAX_CONTEXT_MESSAGES = 20;
    private static final long FLUSH_INTERVAL_MS = 120;

    /** Résultat d'une génération, transmis à l'écran. */
    public static final class Outcome {
        public final ErrorMapper.Kind error;
        public final boolean partialKept;

        Outcome(ErrorMapper.Kind error, boolean partialKept) {
            this.error = error;
            this.partialKept = partialKept;
        }
    }

    /** Rappels appelés sur le fil principal, seulement tant que l'écran de chat est affiché. */
    public interface Listener {
        void onConversationCreated(long conversationId, String title);

        void onMessagesChanged(long conversationId);

        void onFinished(Outcome outcome);
    }

    private static ChatManager instance;

    private final Context app;
    private final AppDatabase db;
    private final Settings settings;

    private volatile Listener listener;
    private volatile boolean generating;
    private volatile boolean cancelRequested;
    private volatile long generatingConversationId = -1;
    private volatile HttpURLConnection currentConnection;

    public static synchronized ChatManager getInstance(Context context) {
        if (instance == null) {
            instance = new ChatManager(context.getApplicationContext());
        }
        return instance;
    }

    private ChatManager(Context app) {
        this.app = app;
        this.db = AppDatabase.getInstance(app);
        this.settings = Settings.getInstance(app);
    }

    public void setListener(Listener listener) {
        this.listener = listener;
    }

    public boolean isGenerating() {
        return generating;
    }

    public long getGeneratingConversationId() {
        return generatingConversationId;
    }

    public void sendMessage(long userId, long conversationId, String text, String model) {
        if (!begin(conversationId)) {
            return;
        }
        Threads.io(() -> {
            Outcome outcome;
            try {
                long id = conversationId;
                if (id <= 0) {
                    Conversation created = new Conversation();
                    created.userId = userId;
                    created.title = Formats.titleFrom(text);
                    created.modelName = model;
                    created.createdAt = System.currentTimeMillis();
                    created.updatedAt = created.createdAt;
                    id = db.insertConversation(created);
                    generatingConversationId = id;
                    postConversationCreated(id, created.title);
                } else if (db.findConversation(id, userId) == null) {
                    throw new IllegalStateException("Conversation d'un autre compte");
                }
                db.insertMessage(ChatMessage.create(id, ChatMessage.ROLE_USER, text, ChatMessage.STATUS_COMPLETE));
                db.touchConversation(id, System.currentTimeMillis());
                postMessagesChanged(id);
                outcome = generate(id, model);
            } catch (Exception e) {
                Log.e(TAG, "Envoi impossible", e);
                outcome = new Outcome(ErrorMapper.Kind.UNKNOWN, false);
            }
            end(outcome);
        });
    }

    public void retry(long userId, long conversationId, long errorMessageId, String model) {
        if (!begin(conversationId)) {
            return;
        }
        Threads.io(() -> {
            Outcome outcome;
            try {
                if (db.findConversation(conversationId, userId) == null) {
                    throw new IllegalStateException("Conversation d'un autre compte");
                }
                db.deleteMessage(errorMessageId);
                postMessagesChanged(conversationId);
                outcome = generate(conversationId, model);
            } catch (Exception e) {
                Log.e(TAG, "Nouvel essai impossible", e);
                outcome = new Outcome(ErrorMapper.Kind.UNKNOWN, false);
            }
            end(outcome);
        });
    }

    /** Bouton Arrêter : coupe la connexion ; le texte déjà reçu est conservé. */
    public void cancel() {
        cancelRequested = true;
        final HttpURLConnection connection = currentConnection;
        if (connection != null) {
            Threads.io(connection::disconnect);
        }
    }

    private Outcome generate(long conversationId, String model) {
        cancelRequested = false;
        ChatMessage placeholder = ChatMessage.create(conversationId, ChatMessage.ROLE_ASSISTANT, "",
                ChatMessage.STATUS_STREAMING);
        placeholder.id = db.insertMessage(placeholder);
        postMessagesChanged(conversationId);

        StreamAccumulator acc = new StreamAccumulator();
        Exception failure = null;
        HttpURLConnection connection = null;
        BufferedReader reader = null;
        long lastFlush = 0;
        try {
            List<ChatMessage> history = db.getMessages(conversationId);
            String body = OllamaApi.buildChatBody(model,
                    ChatContextBuilder.build(settings.getSystemPrompt(), history, MAX_CONTEXT_MESSAGES),
                    Math.round(settings.getTemperature() * 10) / 10.0,
                    thinkOption(model));
            connection = OllamaApi.openChat(settings.getServerUrl(), settings.getApiKey(), body);
            currentConnection = connection;
            reader = OllamaApi.readerOf(connection);

            String line;
            while (!cancelRequested && (line = reader.readLine()) != null) {
                boolean changed = acc.feed(line);
                if (acc.getError() != null) {
                    break;
                }
                long now = SystemClock.uptimeMillis();
                if (changed && now - lastFlush >= FLUSH_INTERVAL_MS) {
                    db.updateMessage(placeholder.id, acc.content(), nullIfEmpty(acc.thinking()),
                            ChatMessage.STATUS_STREAMING);
                    lastFlush = now;
                    postMessagesChanged(conversationId);
                }
                if (acc.isDone()) {
                    break;
                }
            }
            if (acc.getError() != null) {
                boolean notFound = acc.getError().toLowerCase(Locale.ROOT).contains("not found");
                throw new ApiException(notFound ? 404 : 500, acc.getError());
            }
        } catch (Exception e) {
            failure = e;
        } finally {
            currentConnection = null;
            if (reader != null) {
                try {
                    reader.close();
                } catch (IOException ignored) {
                    // rien à faire
                }
            }
            if (connection != null) {
                connection.disconnect();
            }
        }

        String content = acc.content();
        String thinking = nullIfEmpty(acc.thinking());
        boolean hasText = !content.isEmpty() || thinking != null;
        Outcome outcome;
        if (cancelRequested) {
            if (hasText) {
                db.updateMessage(placeholder.id, content, thinking, ChatMessage.STATUS_STOPPED);
            } else {
                db.deleteMessage(placeholder.id);
            }
            outcome = new Outcome(null, false);
        } else if (failure != null) {
            ErrorMapper.Kind kind = ErrorMapper.classify(failure);
            Log.w(TAG, "Génération échouée : " + kind, failure);
            if (!content.isEmpty()) {
                db.updateMessage(placeholder.id, content, thinking, ChatMessage.STATUS_STOPPED);
                outcome = new Outcome(kind, true);
            } else {
                markError(placeholder.id, kind);
                outcome = new Outcome(kind, false);
            }
        } else if (content.isEmpty()) {
            markError(placeholder.id, ErrorMapper.Kind.EMPTY_RESPONSE);
            outcome = new Outcome(ErrorMapper.Kind.EMPTY_RESPONSE, false);
        } else {
            db.updateMessage(placeholder.id, content, thinking, ChatMessage.STATUS_COMPLETE);
            outcome = new Outcome(null, false);
        }
        db.touchConversation(conversationId, System.currentTimeMillis());
        postMessagesChanged(conversationId);
        return outcome;
    }

    /** think:true seulement si le réglage est actif et que le modèle gère la réflexion. */
    private Boolean thinkOption(String model) {
        if (!settings.isThinkEnabled()) {
            return Boolean.FALSE;
        }
        return ModelManager.supportsThinking(model) ? Boolean.TRUE : null;
    }

    private void markError(long messageId, ErrorMapper.Kind kind) {
        db.updateMessage(messageId, ErrorMapper.of(app, kind), null, ChatMessage.STATUS_ERROR);
    }

    private synchronized boolean begin(long conversationId) {
        if (generating) {
            post(l -> l.onFinished(new Outcome(ErrorMapper.Kind.UNKNOWN, false)));
            return false;
        }
        generating = true;
        generatingConversationId = conversationId;
        return true;
    }

    private void end(Outcome outcome) {
        generating = false;
        generatingConversationId = -1;
        post(l -> l.onFinished(outcome));
    }

    private void postConversationCreated(long id, String title) {
        post(l -> l.onConversationCreated(id, title));
    }

    private void postMessagesChanged(long conversationId) {
        post(l -> l.onMessagesChanged(conversationId));
    }

    private void post(Consumer<Listener> action) {
        Threads.postMain(() -> {
            Listener l = listener;
            if (l != null) {
                action.accept(l);
            }
        });
    }

    private static String nullIfEmpty(String s) {
        return s == null || s.isEmpty() ? null : s;
    }
}
