package com.example.ollamachat.util;

import com.example.ollamachat.data.remote.ApiException;
import com.example.ollamachat.data.remote.InvalidUrlException;

import java.net.SocketException;
import java.net.SocketTimeoutException;
import java.net.UnknownHostException;
import java.net.UnknownServiceException;
import java.util.Locale;

/**
 * Transforme une exception réseau en une catégorie d'erreur ({@link Kind}).
 * Classe Java pure (aucune dépendance Android) : testable sur la JVM. Le texte affiché à l'utilisateur
 * est choisi par {@link ErrorMessages}.
 */
public final class ErrorMapper {

    public enum Kind {
        UNREACHABLE,        // serveur éteint, mauvaise adresse, pas de réseau
        TIMEOUT,            // le serveur ne répond pas à temps
        MODEL_NOT_FOUND,    // HTTP 404 sur /api/chat
        UNAUTHORIZED,       // HTTP 401 / 403
        INVALID_URL,        // adresse mal formée
        CLEARTEXT_BLOCKED,  // HTTP en clair interdit par la configuration Android
        SERVER,             // autre erreur renvoyée par le serveur
        EMPTY_RESPONSE,     // flux terminé sans aucun texte
        NO_MODELS,          // serveur joignable mais aucun modèle installé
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
        // UnknownHostException, ConnectException, NoRouteToHostException, « connection reset »…
        if (t instanceof UnknownHostException || t instanceof SocketException) {
            return Kind.UNREACHABLE;
        }
        return classify(t.getCause(), depth + 1);
    }
}
