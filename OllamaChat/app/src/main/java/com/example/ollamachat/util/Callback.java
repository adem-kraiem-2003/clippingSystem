package com.example.ollamachat.util;

/** Résultat d'un appel réseau : données ou catégorie d'erreur, toujours sur le fil principal. */
@FunctionalInterface
public interface Callback<T> {
    void onResult(T data, ErrorMapper.Kind error);
}
