package com.example.ollamachat.data.local;

import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.Query;

import com.example.ollamachat.data.local.entity.ConversationEntity;

import java.util.List;

/**
 * Toutes les requêtes reçoivent {@code userId} : un compte ne voit et ne modifie jamais les conversations
 * d'un autre compte.
 */
@Dao
public interface ConversationDao {

    /** Début commun des requêtes de l'historique : la conversation + son dernier message affichable. */
    String PREVIEW_SELECT =
            "SELECT c.id AS id, c.title AS title, c.modelName AS modelName, c.updatedAt AS updatedAt, "
                    + "(SELECT m.content FROM messages m WHERE m.conversationId = c.id "
                    + "AND m.status NOT IN ('ERROR', 'STREAMING') "
                    + "ORDER BY m.createdAt DESC, m.id DESC LIMIT 1) AS lastMessage "
                    + "FROM conversations c ";

    @Insert
    long insert(ConversationEntity conversation);

    @Query("SELECT * FROM conversations WHERE id = :id AND userId = :userId LIMIT 1")
    ConversationEntity findById(long id, long userId);

    @Query(PREVIEW_SELECT + "WHERE c.userId = :userId ORDER BY c.updatedAt DESC")
    LiveData<List<ConversationPreview>> observeAll(long userId);

    /** Recherche dans le titre et dans le texte des messages (RF-21). */
    @Query(PREVIEW_SELECT + "WHERE c.userId = :userId AND (c.title LIKE '%' || :query || '%' "
            + "OR EXISTS (SELECT 1 FROM messages x WHERE x.conversationId = c.id "
            + "AND x.content LIKE '%' || :query || '%')) ORDER BY c.updatedAt DESC")
    LiveData<List<ConversationPreview>> search(long userId, String query);

    @Query("UPDATE conversations SET title = :title WHERE id = :id AND userId = :userId")
    void rename(long id, long userId, String title);

    @Query("UPDATE conversations SET modelName = :modelName WHERE id = :id AND userId = :userId")
    void updateModel(long id, long userId, String modelName);

    /** Remonte la conversation en tête de l'historique. */
    @Query("UPDATE conversations SET updatedAt = :updatedAt WHERE id = :id")
    void touch(long id, long updatedAt);

    @Query("DELETE FROM conversations WHERE id = :id AND userId = :userId")
    void deleteById(long id, long userId);

    @Query("DELETE FROM conversations WHERE userId = :userId")
    void deleteAllForUser(long userId);
}
