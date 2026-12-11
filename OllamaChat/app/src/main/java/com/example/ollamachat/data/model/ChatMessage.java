package com.example.ollamachat.data.model;

/** Un message d'une conversation (ligne de la table messages). */
public class ChatMessage {

    public static final String ROLE_USER = "user";
    public static final String ROLE_ASSISTANT = "assistant";
    public static final String ROLE_SYSTEM = "system";

    /** Réponse terminée. */
    public static final String STATUS_COMPLETE = "COMPLETE";
    /** Réponse en cours d'écriture (le modèle génère encore). */
    public static final String STATUS_STREAMING = "STREAMING";
    /** Réponse interrompue par l'utilisateur : le texte partiel est conservé. */
    public static final String STATUS_STOPPED = "STOPPED";
    /** Échec : {@code content} contient le message d'erreur affiché dans la bulle rouge. */
    public static final String STATUS_ERROR = "ERROR";

    public long id;
    public long conversationId;
    public String role = ROLE_USER;
    public String content = "";
    /** Réflexion du modèle (qwen3.5…), sinon {@code null}. */
    public String thinking;
    public String status = STATUS_COMPLETE;
    public long createdAt;

    public ChatMessage() {
    }

    /** Message « léger » (rôle + texte) utilisé pour construire la requête envoyée à Ollama. */
    public ChatMessage(String role, String content) {
        this.role = role;
        this.content = content;
    }

    public static ChatMessage create(long conversationId, String role, String content, String status) {
        ChatMessage m = new ChatMessage(role, content);
        m.conversationId = conversationId;
        m.status = status;
        m.createdAt = System.currentTimeMillis();
        return m;
    }
}
