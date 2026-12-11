package com.example.ollamachat.data.auth;

import androidx.annotation.NonNull;
import androidx.lifecycle.LiveData;

import com.example.ollamachat.data.local.entity.UserEntity;

/**
 * Accès aux comptes. Les écrans ne connaissent que cette interface : pour passer à Firebase Authentication
 * il suffit d'écrire un {@code FirebaseAuthRepository} et de le brancher dans {@code AuthViewModel}.
 */
public interface AuthRepository {

    void signUp(@NonNull String displayName, @NonNull String email, @NonNull String password,
                @NonNull AuthCallback callback);

    void signIn(@NonNull String email, @NonNull String password, @NonNull AuthCallback callback);

    void signOut();

    /** Identifiant du compte connecté, -1 si personne. */
    long currentUserId();

    /** Le compte connecté (se met à jour tout seul). */
    @NonNull
    LiveData<UserEntity> observeCurrentUser();
}
