package com.example.ollamachat.data.auth;

import com.example.ollamachat.data.model.User;

/**
 * Accès aux comptes. Les écrans ne connaissent que cette interface : pour passer à Firebase Authentication
 * il suffit d'écrire un {@code FirebaseAuthRepository} et de le brancher dans les écrans de connexion.
 */
public interface AuthRepository {

    void signUp(String displayName, String email, String password, AuthCallback callback);

    void signIn(String email, String password, AuthCallback callback);

    void signOut();

    /** Identifiant du compte connecté, -1 si personne. */
    long currentUserId();

    /** Le compte connecté (lecture rapide dans la base), {@code null} si personne. */
    User findCurrentUser();
}
