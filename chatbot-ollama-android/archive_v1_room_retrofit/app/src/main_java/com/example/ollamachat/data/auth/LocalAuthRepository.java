package com.example.ollamachat.data.auth;

import android.content.Context;
import android.database.sqlite.SQLiteConstraintException;
import android.util.Log;

import androidx.annotation.NonNull;
import androidx.lifecycle.LiveData;

import com.example.ollamachat.data.local.AppDatabase;
import com.example.ollamachat.data.local.UserDao;
import com.example.ollamachat.data.local.entity.UserEntity;
import com.example.ollamachat.util.AppExecutors;

/** Comptes stockés dans Room sur l'appareil. Mots de passe : sel + PBKDF2 (voir {@link PasswordHasher}). */
public class LocalAuthRepository implements AuthRepository {

    private static final String TAG = "LocalAuthRepository";

    private final UserDao users;
    private final SessionManager session;

    public LocalAuthRepository(@NonNull Context context) {
        Context app = context.getApplicationContext();
        this.users = AppDatabase.getInstance(app).userDao();
        this.session = SessionManager.getInstance(app);
    }

    @Override
    public void signUp(@NonNull String displayName, @NonNull String email, @NonNull String password,
                       @NonNull AuthCallback callback) {
        AppExecutors.io(() -> {
            try {
                String mail = Validators.normalizeEmail(email);
                if (users.findByEmail(mail) != null) {
                    fail(callback, AuthError.EMAIL_TAKEN);
                    return;
                }
                PasswordHasher.Hash hash = PasswordHasher.hash(password);
                UserEntity user = new UserEntity();
                user.displayName = displayName.trim();
                user.email = mail;
                user.passwordHash = hash.hash;
                user.salt = hash.salt;
                user.createdAt = System.currentTimeMillis();
                try {
                    user.id = users.insert(user);
                } catch (SQLiteConstraintException duplicate) {
                    fail(callback, AuthError.EMAIL_TAKEN); // course entre deux inscriptions simultanées
                    return;
                }
                session.saveUserId(user.id);
                succeed(callback, user);
            } catch (Exception e) {
                Log.e(TAG, "signUp a échoué", e); // jamais le mot de passe dans les logs
                fail(callback, AuthError.UNKNOWN);
            }
        });
    }

    @Override
    public void signIn(@NonNull String email, @NonNull String password, @NonNull AuthCallback callback) {
        AppExecutors.io(() -> {
            try {
                UserEntity user = users.findByEmail(Validators.normalizeEmail(email));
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

    @NonNull
    @Override
    public LiveData<UserEntity> observeCurrentUser() {
        return users.observeById(session.getUserId());
    }

    private static void succeed(AuthCallback callback, UserEntity user) {
        AppExecutors.postMain(() -> callback.onSuccess(user));
    }

    private static void fail(AuthCallback callback, AuthError error) {
        AppExecutors.postMain(() -> callback.onError(error));
    }
}
