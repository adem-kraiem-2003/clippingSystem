package com.example.ollamachat.data.local.entity;

import androidx.annotation.NonNull;
import androidx.room.Entity;
import androidx.room.ForeignKey;
import androidx.room.Index;
import androidx.room.PrimaryKey;

/**
 * Une conversation appartient à UN compte ({@code userId}) : supprimer le compte supprime ses conversations
 * (CASCADE). Chaque requête sur les conversations est filtrée par {@code userId} (RF-33, isolation des données).
 */
@Entity(
        tableName = "conversations",
        foreignKeys = @ForeignKey(
                entity = UserEntity.class,
                parentColumns = "id",
                childColumns = "userId",
                onDelete = ForeignKey.CASCADE),
        indices = {@Index("userId")})
public class ConversationEntity {

    @PrimaryKey(autoGenerate = true)
    public long id;

    public long userId;

    @NonNull
    public String title = "";

    /** Modèle utilisé pour cette conversation (modifiable depuis la puce du chat). */
    @NonNull
    public String modelName = "";

    public long createdAt;
    public long updatedAt;
}
