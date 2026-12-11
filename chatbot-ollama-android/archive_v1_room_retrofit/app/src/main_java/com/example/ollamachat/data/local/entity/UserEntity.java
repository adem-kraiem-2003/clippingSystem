package com.example.ollamachat.data.local.entity;

import androidx.annotation.NonNull;
import androidx.room.Entity;
import androidx.room.Index;
import androidx.room.PrimaryKey;

/**
 * Compte utilisateur local. Le mot de passe n'est JAMAIS stocké en clair : seulement son empreinte
 * PBKDF2 ({@code passwordHash}) et le sel aléatoire ({@code salt}), tous deux en Base64.
 */
@Entity(tableName = "users", indices = {@Index(value = {"email"}, unique = true)})
public class UserEntity {

    @PrimaryKey(autoGenerate = true)
    public long id;

    @NonNull
    public String displayName = "";

    /** Toujours en minuscules (voir Validators.normalizeEmail) ; index unique. */
    @NonNull
    public String email = "";

    @NonNull
    public String passwordHash = "";

    @NonNull
    public String salt = "";

    public long createdAt;
}
