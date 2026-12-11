package com.example.ollamachat.util;

import android.content.Context;

import com.example.ollamachat.R;
import com.example.ollamachat.data.remote.ApiException;
import com.example.ollamachat.data.remote.InvalidUrlException;

import java.net.SocketException;
import java.net.SocketTimeoutException;
import java.net.UnknownHostException;
import java.net.UnknownServiceException;
import java.util.Locale;

/** Transforme une exception réseau en catégorie d'erreur et en texte affichable. */
public final class ErrorMapper {

    public enum Kind {
        UNREACHABLE,
        TIMEOUT,
        MODEL_NOT_FOUND,
        UNAUTHORIZED,
        INVALID_URL,
        CLEARTEXT_BLOCKED,
        SERVER,
        EMPTY_RESPONSE,
        NO_MODELS,
        UNKNOWN
    }

    private ErrorMapper() {
    }

    public static Kind classify(Throwable t) {
        return classify(t, 0);
    }

    private static Kind classify(Throwable t, int depth) {
        if (t == null || depth > 4) {
            return Kind.UNKNOWN;
        }
        if (t instanceof ApiException) {
            int code = ((ApiException) t).getHttpCode();
            if (code == 404) {
                return Kind.MODEL_NOT_FOUND;
            }
            if (code == 401 || code == 403) {
                return Kind.UNAUTHORIZED;
            }
            return Kind.SERVER;
        }
        if (t instanceof InvalidUrlException) {
            return Kind.INVALID_URL;
        }
        if (t instanceof UnknownServiceException) {
            String msg = t.getMessage();
            if (msg != null && msg.toUpperCase(Locale.ROOT).contains("CLEARTEXT")) {
                return Kind.CLEARTEXT_BLOCKED;
            }
            return Kind.UNKNOWN;
        }
        if (t instanceof SocketTimeoutException) {
            return Kind.TIMEOUT;
        }
        if (t instanceof UnknownHostException || t instanceof SocketException) {
            return Kind.UNREACHABLE;
        }
        return classify(t.getCause(), depth + 1);
    }

    private static int resOf(Kind kind) {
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

    public static String of(Context context, Kind kind) {
        return context.getString(resOf(kind));
    }

    public static String forServerTest(Context context, Kind kind) {
        if (kind == Kind.UNREACHABLE) {
            return context.getString(R.string.server_status_error);
        }
        return of(context, kind);
    }
}
