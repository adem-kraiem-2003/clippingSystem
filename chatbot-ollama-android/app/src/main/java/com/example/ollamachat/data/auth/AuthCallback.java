package com.example.ollamachat.data.auth;

import com.example.ollamachat.data.model.User;

/** Résultat d'une inscription ou d'une connexion. Toujours appelé sur le fil principal. */
public interface AuthCallback {

    void onSuccess(User user);

    void onError(AuthError error);
}
