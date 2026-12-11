package com.example.ollamachat.data.auth;

import androidx.annotation.NonNull;

import com.example.ollamachat.data.local.entity.UserEntity;

/** Résultat d'une inscription ou d'une connexion. Toujours appelé sur le fil principal. */
public interface AuthCallback {

    void onSuccess(@NonNull UserEntity user);

    void onError(@NonNull AuthError error);
}
