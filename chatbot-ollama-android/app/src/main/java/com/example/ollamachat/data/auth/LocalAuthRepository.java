package com.example.ollamachat.data.auth;

import android.content.Context;
import android.database.sqlite.SQLiteConstraintException;
import android.util.Log;

import com.example.ollamachat.data.local.DatabaseHelper;
import com.example.ollamachat.data.model.User;
import com.example.ollamachat.util.AppExecutors;

/** Comptes stockés dans SQLite sur l'appareil. Mots de passe : sel + PBKDF2 (voir {@link PasswordHasher}). */
public class LocalAuthRepository implements AuthRepository {

    private static final String TAG = "LocalAuthRepository";

    private final DatabaseHelper db;
    private final SessionManager session;

    public LocalAuthRepository(Context context) {
        Context app = context.getApplicationContext();
        this.db = DatabaseHelper.getInstance(app);
        this.session = SessionManager.getInstance(app);
    }

    @Override
    public void signUp(final String displayName, final String email, final String password,
                       final AuthCallback callback) {
        AppExecutors.io(new Runnable() {
            @Override
            public void run() {
                try {
                    String mail = Validators.normalizeEmail(email);
                    if (db.findUserByEmail(mail) != null) {
                        fail(callback, AuthError.EMAIL_TAKEN);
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
                        fail(callback, AuthError.EMAIL_TAKEN); // deux inscriptions simultanées avec le même e-mail
                        return;
                    }
                    session.saveUserId(user.id);
                    succeed(callback, user);
                } catch (Exception e) {
                    Log.e(TAG, "signUp a échoué", e); // jamais le mot de passe dans les logs
                    fail(callback, AuthError.UNKNOWN);
                }
            }
        });
    }

    @Override
    public void signIn(final String email, final String password, final AuthCallback callback) {
        AppExecutors.io(new Runnable() {
            @Override
            public void run() {
                try {
                    User user = db.findUserByEmail(Validators.normalizeEmail(email));
                    if (user == null) {
                        PasswordHasher.hash(password); // même durée de calcul que pour un vrai compte
                        fail(callback, AuthError.INVALID_CREDENTIALS);
                        return;
                    }
                    if (!PasswordHasher.verify(password, user.salt, user.passwordHash)) {
                        fail(callback, AuthError.INVALID_CREDENTIALS);
                        return;
                    }
                    session.saveUserId(user.id);
                    succeed(callback, user);
                } catch (Exception e) {
                    Log.e(TAG, "signIn a échoué", e);
                    fail(callback, AuthError.UNKNOWN);
                }
            }
        });
    }

    @Override
    public void signOut() {
        session.clear();
    }

    @Override
    public long currentUserId() {
        return session.getUserId();
    }

    @Override
    public User findCurrentUser() {
        long id = session.getUserId();
        return id > 0 ? db.findUserById(id) : null;
    }

    private static void succeed(final AuthCallback callback, final User user) {
        AppExecutors.postMain(new Runnable() {
            @Override
            public void run() {
                callback.onSuccess(user);
            }
        });
    }

    private static void fail(final AuthCallback callback, final AuthError error) {
        AppExecutors.postMain(new Runnable() {
            @Override
            public void run() {
                callback.onError(error);
            }
        });
    }
}
