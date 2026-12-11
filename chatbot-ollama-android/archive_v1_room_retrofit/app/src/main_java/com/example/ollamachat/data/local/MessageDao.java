package com.example.ollamachat.data.local;

import androidx.annotation.Nullable;
import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.Query;

import com.example.ollamachat.data.local.entity.MessageEntity;

import java.util.List;

@Dao
public interface MessageDao {

    @Insert
    long insert(MessageEntity message);

    @Query("SELECT * FROM messages WHERE conversationId = :conversationId ORDER BY createdAt ASC, id ASC")
    LiveData<List<MessageEntity>> observeByConversation(long conversationId);

    /** Version synchrone (fil d'arrière-plan) pour construire la requête envoyée à Ollama. */
    @Query("SELECT * FROM messages WHERE conversationId = :conversationId ORDER BY createdAt ASC, id ASC")
    List<MessageEntity> getByConversation(long conversationId);

    @Query("UPDATE messages SET content = :content, thinking = :thinking, status = :status WHERE id = :id")
    void updateContent(long id, String content, @Nullable String thinking, String status);

    @Query("DELETE FROM messages WHERE id = :id")
    void deleteById(long id);

    /** Au démarrage : une réponse restée « en cours » (application tuée en pleine génération) devient « interrompue ». */
    @Query("UPDATE messages SET status = 'STOPPED' WHERE status = 'STREAMING'")
    void markStreamingAsStopped();
}
