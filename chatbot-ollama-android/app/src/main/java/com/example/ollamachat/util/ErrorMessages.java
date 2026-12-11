package com.example.ollamachat.util;

import android.content.Context;

import androidx.annotation.NonNull;
import androidx.annotation.StringRes;

import com.example.ollamachat.R;

/** Texte français affiché pour chaque {@link ErrorMapper.Kind}. */
public final class ErrorMessages {

    private ErrorMessages() {
    }

    @StringRes
    public static int resOf(@NonNull ErrorMapper.Kind kind) {
        switch (kind) {
            case UNREACHABLE:
                return R.string.chat_error_unreachable;
            case TIMEOUT:
                return R.string.error_timeout;
            case MODEL_NOT_FOUND:
                return R.string.error_model_not_found;
            case UNAUTHORIZED:
                return R.string.error_unauthorized;
            case INVALID_URL:
                return R.string.error_invalid_url;
            case CLEARTEXT_BLOCKED:
                return R.string.error_cleartext;
            case SERVER:
                return R.string.error_server;
            case EMPTY_RESPONSE:
                return R.string.error_empty_response;
            case NO_MODELS:
                return R.string.error_no_models;
            default:
                return R.string.error_unknown;
        }
    }

    @NonNull
    public static String of(@NonNull Context context, @NonNull ErrorMapper.Kind kind) {
        return context.getString(resOf(kind));
    }

    /** Variante pour les écrans de configuration du serveur (« Vérifiez l'adresse » sans « dans les paramètres »). */
    @NonNull
    public static String forServerTest(@NonNull Context context, @NonNull ErrorMapper.Kind kind) {
        if (kind == ErrorMapper.Kind.UNREACHABLE) {
            return context.getString(R.string.server_status_error);
        }
        return of(context, kind);
    }
}
