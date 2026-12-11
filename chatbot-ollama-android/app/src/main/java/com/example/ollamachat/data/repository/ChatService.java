package com.example.ollamachat.data.repository;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.util.Log;

import com.example.ollamachat.data.local.DatabaseHelper;
import com.example.ollamachat.data.model.ChatMessage;
import com.example.ollamachat.data.model.Conversation;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.remote.ApiException;
import com.example.ollamachat.data.remote.OllamaClient;
import com.example.ollamachat.data.remote.StreamAccumulator;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.ErrorMessages;
import com.example.ollamachat.util.TitleHelper;

import java.io.BufferedReader;
import java.io.IOException;
import java.net.HttpURLConnection;
import java.util.List;
import java.util.Locale;

/**
 * Envoie un message à Ollama et écrit la réponse en streaming dans la base.
 *
 * <p>Principe : la réponse de l'assistant est une ligne de la table messages (statut STREAMING) mise à jour
 * environ 8 fois par seconde pendant que le texte arrive. L'écran de chat se contente de recharger les messages
 * depuis la base quand le service le prévient (« listener »). Si l'écran est fermé ou recréé pendant la
 * génération, le travail continue et le texte est déjà sauvegardé.</p>
 *
 * <p>Un seul exemplaire (singleton) : une seule génération à la fois pour toute l'application.</p>
 */
public final class ChatService {

    private static final String TAG = "ChatService";
    /** Nombre maximal de messages renvoyés au modèle à chaque requête. */
    private static final int MAX_CONTEXT_MESSAGES = 20;
    /** Intervalle minimal entre deux écritures du texte partiel en base. */
    private static final long FLUSH_INTERVAL_MS = 120;

    /** Résultat d'une génération, transmis à l'écran. */
    public static final class Outcome {
        /** {@code null} = succès (ou arrêt volontaire). */
        public final ErrorMapper.Kind error;
        /** Une partie de la réponse a été reçue puis conservée (l'écran affichera un message court). */
        public final boolean partialKept;

        Outcome(ErrorMapper.Kind error, boolean partialKept) {
            this.error = error;
            this.partialKept = partialKept;
        }
    }

    /** Rappels appelés sur le fil principal, seulement tant que l'écran de chat est affiché. */
    public interface Listener {
        /** Une nouvelle conversation vient d'être créée par le premier message. */
        void onConversationCreated(long conversationId, String title);

        /** Un message a été ajouté ou son texte a changé : recharger la liste depuis la base. */
        void onMessagesChanged(long conversationId);

        void onFinished(Outcome outcome);
    }

    private static ChatService instance;

    private final Context app;
    private final DatabaseHelper db;
    private final SettingsStore settings;
    private final Handler main = new Handler(Looper.getMainLooper());

    private volatile Listener listener;
    private volatile boolean generating;
    private volatile boolean cancelRequested;
    private volatile long generatingConversationId = -1;
    private volatile HttpURLConnection currentConnection;

    public static synchronized ChatService getInstance(Context context) {
        if (instance == null) {
            instance = new ChatService(context.getApplicationContext());
        }
        return instance;
    }

    private ChatService(Context app) {
        this.app = app;
        this.db = DatabaseHelper.getInstance(app);
        this.settings = SettingsStore.getInstance(app);
    }

    /** L'écran de chat s'inscrit dans onStart et se désinscrit ({@code null}) dans onStop. */
    public void setListener(Listener listener) {
        this.listener = listener;
    }

    public boolean isGenerating() {
        return generating;
    }

    /** Conversation en cours de génération (utile si l'écran a été recréé pendant la création), sinon -1. */
    public long getGeneratingConversationId() {
        return generatingConversationId;
    }

    // ------------------------------------------------------------------ actions

    /**
     * Envoie un message. Si {@code conversationId} vaut -1, la conversation est créée (titre = début du
     * message). À appeler sur le fil principal.
     */
    public void sendMessage(final long userId, final long conversationId, final String text, final String model) {
        if (!begin(conversationId)) {
            return;
        }
        new Thread(new Runnable() {
            @Override
            public void run() {
                Outcome outcome;
                try {
                    long id = conversationId;
                    if (id <= 0) {
                        Conversation created = new Conversation();
                        created.userId = userId;
                        created.title = TitleHelper.fromMessage(text);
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
            }
        }).start();
    }

    /** « Réessayer » : supprime la bulle d'erreur et relance la génération avec le même historique. */
    public void retry(final long userId, final long conversationId, final long errorMessageId, final String model) {
        if (!begin(conversationId)) {
            return;
        }
        new Thread(new Runnable() {
            @Override
            public void run() {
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
            }
        }).start();
    }

    /** Bouton Arrêter : coupe la connexion ; le texte déjà reçu est conservé (statut STOPPED). */
    public void cancel() {
        cancelRequested = true;
        final HttpURLConnection connection = currentConnection;
        if (connection != null) {
            // disconnect() ferme la connexion réseau : interdit sur le fil principal.
            new Thread(new Runnable() {
                @Override
                public void run() {
                    connection.disconnect();
                }
            }).start();
        }
    }

    // ------------------------------------------------------------------ génération

    /** Lit la réponse en streaming (fil d'arrière-plan). Ne lève jamais : toute erreur devient un Outcome. */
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
            String body = OllamaClient.buildChatBody(
                    model,
                    ChatContextBuilder.build(settings.getSystemPrompt(), history, MAX_CONTEXT_MESSAGES),
                    Math.round(settings.getTemperature() * 10) / 10.0,
                    thinkOption(model));

            connection = OllamaClient.openChat(settings.getServerUrl(), settings.getApiKey(), body);
            currentConnection = connection;
            reader = OllamaClient.readerOf(connection);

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
            // 1) Arrêt volontaire : on garde ce qui a été reçu.
            if (hasText) {
                db.updateMessage(placeholder.id, content, thinking, ChatMessage.STATUS_STOPPED);
            } else {
                db.deleteMessage(placeholder.id);
            }
            outcome = new Outcome(null, false);
        } else if (failure != null) {
            // 2) Échec.
            ErrorMapper.Kind kind = ErrorMapper.classify(failure);
            Log.w(TAG, "Génération échouée : " + kind, failure);
            if (!content.isEmpty()) { // coupure en cours de route : on garde le début de la réponse
                db.updateMessage(placeholder.id, content, thinking, ChatMessage.STATUS_STOPPED);
                outcome = new Outcome(kind, true);
            } else {
                markError(placeholder.id, kind);
                outcome = new Outcome(kind, false);
            }
        } else if (content.isEmpty()) {
            // 3) Flux terminé sans aucun texte.
            markError(placeholder.id, ErrorMapper.Kind.EMPTY_RESPONSE);
            outcome = new Outcome(ErrorMapper.Kind.EMPTY_RESPONSE, false);
        } else {
            // 4) Succès.
            db.updateMessage(placeholder.id, content, thinking, ChatMessage.STATUS_COMPLETE);
            outcome = new Outcome(null, false);
        }
        db.touchConversation(conversationId, System.currentTimeMillis());
        postMessagesChanged(conversationId);
        return outcome;
    }

    /**
     * think:false par défaut (réponse plus rapide, pas de bulle vide). think:true seulement si le réglage est
     * activé ET que le modèle annonce la capacité « thinking » (sinon Ollama répond par une erreur).
     */
    private Boolean thinkOption(String model) {
        if (!settings.isThinkEnabled()) {
            return Boolean.FALSE;
        }
        return ModelRepository.supportsThinking(model) ? Boolean.TRUE : null;
    }

    private void markError(long messageId, ErrorMapper.Kind kind) {
        db.updateMessage(messageId, ErrorMessages.of(app, kind), null, ChatMessage.STATUS_ERROR);
    }

    // ------------------------------------------------------------------ état et notifications

    /** Une seule génération à la fois. Appelé sur le fil principal avant de démarrer le fil de travail. */
    private synchronized boolean begin(long conversationId) {
        if (generating) {
            main.post(new Runnable() {
                @Override
                public void run() {
                    Listener l = listener;
                    if (l != null) {
                        l.onFinished(new Outcome(ErrorMapper.Kind.UNKNOWN, false));
                    }
                }
            });
            return false;
        }
        generating = true;
        generatingConversationId = conversationId;
        return true;
    }

    private void end(final Outcome outcome) {
        generating = false; // libéré AVANT de prévenir l'écran : il peut renvoyer un message tout de suite
        generatingConversationId = -1;
        main.post(new Runnable() {
            @Override
            public void run() {
                Listener l = listener;
                if (l != null) {
                    l.onFinished(outcome);
                }
            }
        });
    }

    private void postConversationCreated(final long id, final String title) {
        main.post(new Runnable() {
            @Override
            public void run() {
                Listener l = listener;
                if (l != null) {
                    l.onConversationCreated(id, title);
                }
            }
        });
    }

    private void postMessagesChanged(final long conversationId) {
        main.post(new Runnable() {
            @Override
            public void run() {
                Listener l = listener;
                if (l != null) {
                    l.onMessagesChanged(conversationId);
                }
            }
        });
    }

    private static String nullIfEmpty(String s) {
        return s == null || s.isEmpty() ? null : s;
    }
}
