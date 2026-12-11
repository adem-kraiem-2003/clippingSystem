package com.example.ollamachat.data.auth;

import android.content.Context;
import android.content.SharedPreferences;

import androidx.annotation.NonNull;

/**
 * Session = identifiant du compte connecté, mémorisé pour ne pas redemander le mot de passe à chaque ouverture.
 * C'est un repère local, pas un jeton de sécurité (voir docs/02_conception.md §5 bis).
 */
public final class SessionManager {

    private static final String PREFS = "session";
    private static final String KEY_USER_ID = "current_user_id";
    private static final long NO_USER = -1L;

    private static SessionManager instance;
    private final SharedPreferences prefs;

    private SessionManager(Context context) {
        prefs = context.getApplicationContext().getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    @NonNull
    public static synchronized SessionManager getInstance(@NonNull Context context) {
        if (instance == null) {
            instance = new SessionManager(context);
        }
        return instance;
    }

    /** Identifiant du compte connecté, ou -1. */
    public long getUserId() {
        return prefs.getLong(KEY_USER_ID, NO_USER);
    }

    public boolean isLoggedIn() {
        return getUserId() > 0;
    }

    public void saveUserId(long userId) {
        prefs.edit().putLong(KEY_USER_ID, userId).apply();
    }

    public void clear() {
        prefs.edit().remove(KEY_USER_ID).apply();
    }
}
