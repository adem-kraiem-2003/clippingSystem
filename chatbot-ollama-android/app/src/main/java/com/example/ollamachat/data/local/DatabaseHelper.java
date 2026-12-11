package com.example.ollamachat.data.local;

import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;

import com.example.ollamachat.data.model.ChatMessage;
import com.example.ollamachat.data.model.Conversation;
import com.example.ollamachat.data.model.User;

import java.util.ArrayList;
import java.util.List;

/**
 * Base SQLite locale : comptes, conversations, messages. SQLiteOpenHelper est la façon de base de gérer une
 * base SQLite sous Android. Les requêtes sont courtes : on peut les lancer sur le fil principal ; la base est
 * aussi écrite depuis un fil d'arrière-plan pendant le streaming (SQLite gère l'accès concurrent).
 *
 * <p>Les clés étrangères « ON DELETE CASCADE » sont activées : supprimer un compte supprime ses conversations,
 * supprimer une conversation supprime ses messages.</p>
 */
public class DatabaseHelper extends SQLiteOpenHelper {

    private static final String NAME = "ollamachat.db";
    private static final int VERSION = 1;

    private static DatabaseHelper instance;

    public static synchronized DatabaseHelper getInstance(Context context) {
        if (instance == null) {
            instance = new DatabaseHelper(context.getApplicationContext());
        }
        return instance;
    }

    private DatabaseHelper(Context context) {
        super(context, NAME, null, VERSION);
    }

    @Override
    public void onConfigure(SQLiteDatabase db) {
        super.onConfigure(db);
        db.setForeignKeyConstraintsEnabled(true);
    }

    @Override
    public void onCreate(SQLiteDatabase db) {
        db.execSQL("CREATE TABLE users ("
                + "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                + "displayName TEXT NOT NULL, "
                + "email TEXT NOT NULL UNIQUE, "
                + "passwordHash TEXT NOT NULL, "
                + "salt TEXT NOT NULL, "
                + "createdAt INTEGER NOT NULL)");
        db.execSQL("CREATE TABLE conversations ("
                + "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                + "userId INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, "
                + "title TEXT NOT NULL, "
                + "modelName TEXT NOT NULL, "
                + "createdAt INTEGER NOT NULL, "
                + "updatedAt INTEGER NOT NULL)");
        db.execSQL("CREATE INDEX idx_conversations_user ON conversations(userId)");
        db.execSQL("CREATE TABLE messages ("
                + "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                + "conversationId INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE, "
                + "role TEXT NOT NULL, "
                + "content TEXT NOT NULL, "
                + "thinking TEXT, "
                + "status TEXT NOT NULL, "
                + "createdAt INTEGER NOT NULL)");
        db.execSQL("CREATE INDEX idx_messages_conversation ON messages(conversationId)");
    }

    @Override
    public void onUpgrade(SQLiteDatabase db, int oldVersion, int newVersion) {
        // Version 1 : rien à migrer. Plus tard, écrire ici les ALTER TABLE de chaque version.
        db.execSQL("DROP TABLE IF EXISTS messages");
        db.execSQL("DROP TABLE IF EXISTS conversations");
        db.execSQL("DROP TABLE IF EXISTS users");
        onCreate(db);
    }

    // ================================================================== comptes

    /** Lève SQLiteConstraintException si l'e-mail existe déjà (colonne UNIQUE). */
    public long insertUser(User user) {
        ContentValues values = new ContentValues();
        values.put("displayName", user.displayName);
        values.put("email", user.email);
        values.put("passwordHash", user.passwordHash);
        values.put("salt", user.salt);
        values.put("createdAt", user.createdAt);
        return getWritableDatabase().insertOrThrow("users", null, values);
    }

    public User findUserByEmail(String email) {
        return queryUser("email = ?", email);
    }

    public User findUserById(long id) {
        return queryUser("id = ?", String.valueOf(id));
    }

    private User queryUser(String where, String arg) {
        Cursor c = getReadableDatabase().rawQuery(
                "SELECT id, displayName, email, passwordHash, salt, createdAt FROM users WHERE " + where
                        + " LIMIT 1", new String[]{arg});
        try {
            if (!c.moveToFirst()) {
                return null;
            }
            User u = new User();
            u.id = c.getLong(0);
            u.displayName = c.getString(1);
            u.email = c.getString(2);
            u.passwordHash = c.getString(3);
            u.salt = c.getString(4);
            u.createdAt = c.getLong(5);
            return u;
        } finally {
            c.close();
        }
    }

    // ================================================================== conversations

    public long insertConversation(Conversation conversation) {
        ContentValues values = new ContentValues();
        values.put("userId", conversation.userId);
        values.put("title", conversation.title);
        values.put("modelName", conversation.modelName);
        values.put("createdAt", conversation.createdAt);
        values.put("updatedAt", conversation.updatedAt);
        return getWritableDatabase().insertOrThrow("conversations", null, values);
    }

    /** Retourne la conversation si elle appartient à ce compte, sinon {@code null} (isolation des données). */
    public Conversation findConversation(long id, long userId) {
        Cursor c = getReadableDatabase().rawQuery(
                "SELECT id, userId, title, modelName, createdAt, updatedAt FROM conversations "
                        + "WHERE id = ? AND userId = ? LIMIT 1",
                new String[]{String.valueOf(id), String.valueOf(userId)});
        try {
            if (!c.moveToFirst()) {
                return null;
            }
            return readConversation(c, false);
        } finally {
            c.close();
        }
    }

    /**
     * Conversations du compte, la plus récente d'abord, avec l'aperçu du dernier message. {@code query} non vide :
     * recherche dans le titre et dans le texte des messages.
     */
    public List<Conversation> listConversations(long userId, String query) {
        boolean search = query != null && !query.trim().isEmpty();
        String sql = "SELECT c.id, c.userId, c.title, c.modelName, c.createdAt, c.updatedAt, "
                + "(SELECT m.content FROM messages m WHERE m.conversationId = c.id "
                + "AND m.status NOT IN ('ERROR', 'STREAMING') ORDER BY m.createdAt DESC, m.id DESC LIMIT 1) "
                + "FROM conversations c WHERE c.userId = ?";
        String[] args;
        if (search) {
            sql += " AND (c.title LIKE ? OR EXISTS (SELECT 1 FROM messages x "
                    + "WHERE x.conversationId = c.id AND x.content LIKE ?))";
            String like = "%" + query.trim() + "%";
            args = new String[]{String.valueOf(userId), like, like};
        } else {
            args = new String[]{String.valueOf(userId)};
        }
        sql += " ORDER BY c.updatedAt DESC";

        List<Conversation> result = new ArrayList<>();
        Cursor c = getReadableDatabase().rawQuery(sql, args);
        try {
            while (c.moveToNext()) {
                result.add(readConversation(c, true));
            }
        } finally {
            c.close();
        }
        return result;
    }

    private static Conversation readConversation(Cursor c, boolean withPreview) {
        Conversation conv = new Conversation();
        conv.id = c.getLong(0);
        conv.userId = c.getLong(1);
        conv.title = c.getString(2);
        conv.modelName = c.getString(3);
        conv.createdAt = c.getLong(4);
        conv.updatedAt = c.getLong(5);
        if (withPreview && !c.isNull(6)) {
            conv.lastMessage = c.getString(6);
        }
        return conv;
    }

    public void renameConversation(long id, long userId, String title) {
        ContentValues values = new ContentValues();
        values.put("title", title);
        getWritableDatabase().update("conversations", values, "id = ? AND userId = ?",
                new String[]{String.valueOf(id), String.valueOf(userId)});
    }

    public void updateConversationModel(long id, long userId, String modelName) {
        ContentValues values = new ContentValues();
        values.put("modelName", modelName);
        getWritableDatabase().update("conversations", values, "id = ? AND userId = ?",
                new String[]{String.valueOf(id), String.valueOf(userId)});
    }

    /** Remonte la conversation en tête de l'historique. */
    public void touchConversation(long id, long updatedAt) {
        ContentValues values = new ContentValues();
        values.put("updatedAt", updatedAt);
        getWritableDatabase().update("conversations", values, "id = ?", new String[]{String.valueOf(id)});
    }

    public void deleteConversation(long id, long userId) {
        getWritableDatabase().delete("conversations", "id = ? AND userId = ?",
                new String[]{String.valueOf(id), String.valueOf(userId)});
    }

    public void deleteAllConversations(long userId) {
        getWritableDatabase().delete("conversations", "userId = ?", new String[]{String.valueOf(userId)});
    }

    // ================================================================== messages

    public long insertMessage(ChatMessage message) {
        ContentValues values = new ContentValues();
        values.put("conversationId", message.conversationId);
        values.put("role", message.role);
        values.put("content", message.content);
        if (message.thinking == null) {
            values.putNull("thinking");
        } else {
            values.put("thinking", message.thinking);
        }
        values.put("status", message.status);
        values.put("createdAt", message.createdAt);
        return getWritableDatabase().insertOrThrow("messages", null, values);
    }

    public List<ChatMessage> getMessages(long conversationId) {
        List<ChatMessage> result = new ArrayList<>();
        Cursor c = getReadableDatabase().rawQuery(
                "SELECT id, conversationId, role, content, thinking, status, createdAt FROM messages "
                        + "WHERE conversationId = ? ORDER BY createdAt ASC, id ASC",
                new String[]{String.valueOf(conversationId)});
        try {
            while (c.moveToNext()) {
                ChatMessage m = new ChatMessage();
                m.id = c.getLong(0);
                m.conversationId = c.getLong(1);
                m.role = c.getString(2);
                m.content = c.getString(3);
                m.thinking = c.isNull(4) ? null : c.getString(4);
                m.status = c.getString(5);
                m.createdAt = c.getLong(6);
                result.add(m);
            }
        } finally {
            c.close();
        }
        return result;
    }

    public void updateMessage(long id, String content, String thinking, String status) {
        ContentValues values = new ContentValues();
        values.put("content", content);
        if (thinking == null) {
            values.putNull("thinking");
        } else {
            values.put("thinking", thinking);
        }
        values.put("status", status);
        getWritableDatabase().update("messages", values, "id = ?", new String[]{String.valueOf(id)});
    }

    public void deleteMessage(long id) {
        getWritableDatabase().delete("messages", "id = ?", new String[]{String.valueOf(id)});
    }

    /** Au démarrage : une réponse restée « en cours » (application tuée en pleine génération) devient « interrompue ». */
    public void markStreamingAsStopped() {
        getWritableDatabase().execSQL("UPDATE messages SET status = 'STOPPED' WHERE status = 'STREAMING'");
    }
}
