package com.example.ollamachat.data.local;

import android.content.Context;

import androidx.annotation.NonNull;
import androidx.room.Database;
import androidx.room.Room;
import androidx.room.RoomDatabase;

import com.example.ollamachat.data.local.entity.ConversationEntity;
import com.example.ollamachat.data.local.entity.MessageEntity;
import com.example.ollamachat.data.local.entity.UserEntity;

/** Base SQLite locale (Room) : comptes, conversations, messages. Room refuse les requêtes sur le fil principal. */
@Database(
        entities = {UserEntity.class, ConversationEntity.class, MessageEntity.class},
        version = 1,
        exportSchema = false)
public abstract class AppDatabase extends RoomDatabase {

    private static final String NAME = "ollamachat.db";
    private static volatile AppDatabase instance;

    public abstract UserDao userDao();

    public abstract ConversationDao conversationDao();

    public abstract MessageDao messageDao();

    @NonNull
    public static AppDatabase getInstance(@NonNull Context context) {
        if (instance == null) {
            synchronized (AppDatabase.class) {
                if (instance == null) {
                    instance = Room.databaseBuilder(context.getApplicationContext(), AppDatabase.class, NAME).build();
                }
            }
        }
        return instance;
    }
}
