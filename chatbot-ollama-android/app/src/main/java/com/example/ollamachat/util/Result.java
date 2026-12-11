package com.example.ollamachat.util;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;

/** Résultat d'une opération réseau : soit des données, soit une catégorie d'erreur. */
public final class Result<T> {

    @Nullable
    public final T data;
    @Nullable
    public final ErrorMapper.Kind error;

    private Result(@Nullable T data, @Nullable ErrorMapper.Kind error) {
        this.data = data;
        this.error = error;
    }

    @NonNull
    public static <T> Result<T> success(@Nullable T data) {
        return new Result<>(data, null);
    }

    @NonNull
    public static <T> Result<T> failure(@NonNull ErrorMapper.Kind error) {
        return new Result<>(null, error);
    }

    public boolean isSuccess() {
        return error == null;
    }
}
