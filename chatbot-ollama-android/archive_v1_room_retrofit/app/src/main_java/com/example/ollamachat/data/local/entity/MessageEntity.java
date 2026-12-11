package com.example.ollamachat.data.local.entity;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.room.Entity;
import androidx.room.ForeignKey;
import androidx.room.Index;
import androidx.room.PrimaryKey;

/** Un message d'une conversation. Supprimé avec sa conversation (CASCADE). */
@Entity(
        tableName = "messages",
        foreignKeys = @ForeignKey(
                entity = ConversationEntity.class,
                parentColumns = "id",
                childColumns = "conversationId",
                onDelete = ForeignKey.CASCADE),
        indices = {@Index("conversationId")})
public class MessageEntity {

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

    @PrimaryKey(autoGenerate = true)
    public long id;

    public long conversationId;

    @NonNull
    public String role = ROLE_USER;

    @NonNull
    public String content = "";

    /** Réflexion du modèle (qwen3.5…), sinon {@code null}. */
    @Nullable
    public String thinking;

    @NonNull
    public String status = STATUS_COMPLETE;

    public long createdAt;

    public static MessageEntity create(long conversationId, String role, String content, String status) {
        MessageEntity m = new MessageEntity();
        m.conversationId = conversationId;
        m.role = role;
        m.content = content;
        m.status = status;
        m.createdAt = System.currentTimeMillis();
        return m;
    }
}
