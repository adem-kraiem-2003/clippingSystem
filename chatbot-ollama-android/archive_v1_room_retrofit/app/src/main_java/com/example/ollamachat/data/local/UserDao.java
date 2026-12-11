package com.example.ollamachat.data.local;

import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.Query;

import com.example.ollamachat.data.local.entity.UserEntity;

@Dao
public interface UserDao {

    /** Lève SQLiteConstraintException si l'e-mail existe déjà (index unique). */
    @Insert
    long insert(UserEntity user);

    @Query("SELECT * FROM users WHERE email = :email LIMIT 1")
    UserEntity findByEmail(String email);

    @Query("SELECT * FROM users WHERE id = :id LIMIT 1")
    UserEntity findById(long id);

    @Query("SELECT * FROM users WHERE id = :id LIMIT 1")
    LiveData<UserEntity> observeById(long id);

    @Query("DELETE FROM users WHERE id = :id")
    void deleteById(long id);
}
