package com.example.ollamachat.data.auth;

import android.content.Context;
import android.content.SharedPreferences;
import android.database.sqlite.SQLiteConstraintException;
import android.util.Log;

import com.example.ollamachat.data.local.AppDatabase;
import com.example.ollamachat.data.model.User;
import com.example.ollamachat.util.Threads;

/** Comptes stockés en local : inscription, connexion, session et déconnexion. */
public final class AuthManager {

    /** Erreur métier renvoyée aux écrans. */
    public enum Error { EMAIL_TAKEN, INVALID_CREDENTIALS, UNKNOWN }

    /** Résultat d'une connexion ou d'une inscription, toujours sur le fil principal. */
    public interface Callback {
        void onResult(User user, Error error);
    }

    private static final String TAG = "AuthManager";
    private static final String PREFS = "session";
    private static final String KEY_USER_ID = "current_user_id";
    private static final long NO_USER = -1L;

    private static AuthManager instance;

    private final AppDatabase db;
    private final SharedPreferences prefs;

    private AuthManager(Context context) {
        Context app = context.getApplicationContext();
        db = AppDatabase.getInstance(app);
        prefs = app.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    public static synchronized AuthManager getInstance(Context context) {
        if (instance == null) {
            instance = new AuthManager(context);
        }
        return instance;
    }

    public void signUp(String displayName, String email, String password, Callback callback) {
        Threads.io(() -> {
            try {
                String mail = Validators.normalizeEmail(email);
                if (db.findUserByEmail(mail) != null) {
                    result(callback, null, Error.EMAIL_TAKEN);
                    return;
                }
                PasswordHasher.Hash hash = PasswordHasher.hash(password);
                User user = new User();
                user.displayName = displayName.trim();
                user.email = mail;
                user.passwordHash = hash.hash;
                user.salt = hash.salt;
                user.createdAt = System.currentTimeMillis();
                try {
                    user.id = db.insertUser(user);
                } catch (SQLiteConstraintException duplicate) {
                    result(callback, null, Error.EMAIL_TAKEN);
                    return;
                }
                saveUserId(user.id);
                result(callback, user, null);
            } catch (Exception e) {
                Log.e(TAG, "signUp a échoué", e);
                result(callback, null, Error.UNKNOWN);
            }
        });
    }

    public void signIn(String email, String password, Callback callback) {
        Threads.io(() -> {
            try {
                User user = db.findUserByEmail(Validators.normalizeEmail(email));
                if (user == null) {
                    PasswordHasher.hash(password);
                    result(callback, null, Error.INVALID_CREDENTIALS);
                    return;
                }
                if (!PasswordHasher.verify(password, user.salt, user.passwordHash)) {
                    result(callback, null, Error.INVALID_CREDENTIALS);
                    return;
                }
                saveUserId(user.id);
                result(callback, user, null);
            } catch (Exception e) {
                Log.e(TAG, "signIn a échoué", e);
                result(callback, null, Error.UNKNOWN);
            }
        });
    }

    private static void result(Callback callback, User user, Error error) {
        Threads.postMain(() -> callback.onResult(user, error));
    }

    public void signOut() {
        prefs.edit().remove(KEY_USER_ID).apply();
    }

    public long getUserId() {
        return prefs.getLong(KEY_USER_ID, NO_USER);
    }

    public boolean isLoggedIn() {
        return getUserId() > 0;
    }

    private void saveUserId(long userId) {
        prefs.edit().putLong(KEY_USER_ID, userId).apply();
    }

    public User findCurrentUser() {
        long id = getUserId();
        return id > 0 ? db.findUserById(id) : null;
    }
}
