package com.example.ollamachat.ui.auth;

import android.app.Application;

import androidx.annotation.NonNull;
import androidx.annotation.StringRes;
import androidx.lifecycle.AndroidViewModel;
import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.AuthCallback;
import com.example.ollamachat.data.auth.AuthError;
import com.example.ollamachat.data.auth.AuthRepository;
import com.example.ollamachat.data.auth.LocalAuthRepository;
import com.example.ollamachat.data.auth.Validators;
import com.example.ollamachat.data.local.entity.UserEntity;
import com.example.ollamachat.util.Event;

/**
 * Logique des écrans Connexion et Inscription : validation des champs, appel du dépôt, état d'attente.
 * Les erreurs de champs sont des identifiants de texte (R.string.…) : l'activité les affiche sous le bon champ
 * avec TextInputLayout.setError. {@code null} = pas d'erreur.
 */
public class AuthViewModel extends AndroidViewModel {

    private final AuthRepository auth;

    private final MutableLiveData<Integer> nameError = new MutableLiveData<>();
    private final MutableLiveData<Integer> emailError = new MutableLiveData<>();
    private final MutableLiveData<Integer> passwordError = new MutableLiveData<>();
    private final MutableLiveData<Integer> confirmError = new MutableLiveData<>();
    /** Bandeau « E-mail ou mot de passe incorrect. » de la connexion (maquette S7b). */
    private final MutableLiveData<Boolean> loginFailed = new MutableLiveData<>(false);
    private final MutableLiveData<Boolean> loading = new MutableLiveData<>(false);
    /** Compte connecté : l'activité passe à l'écran suivant. */
    private final MutableLiveData<Event<Boolean>> success = new MutableLiveData<>();
    /** Erreur sans champ associé (affichée en Toast). */
    private final MutableLiveData<Event<Integer>> message = new MutableLiveData<>();

    public AuthViewModel(@NonNull Application application) {
        super(application);
        this.auth = new LocalAuthRepository(application);
    }

    public LiveData<Integer> getNameError() {
        return nameError;
    }

    public LiveData<Integer> getEmailError() {
        return emailError;
    }

    public LiveData<Integer> getPasswordError() {
        return passwordError;
    }

    public LiveData<Integer> getConfirmError() {
        return confirmError;
    }

    public LiveData<Boolean> getLoginFailed() {
        return loginFailed;
    }

    public LiveData<Boolean> getLoading() {
        return loading;
    }

    public LiveData<Event<Boolean>> getSuccess() {
        return success;
    }

    public LiveData<Event<Integer>> getMessage() {
        return message;
    }

    // ------------------------------------------------------------------ connexion

    public void signIn(String email, String password) {
        if (isLoading()) {
            return;
        }
        loginFailed.setValue(false);
        boolean valid = true;
        if (!Validators.isEmailValid(email)) {
            emailError.setValue(R.string.error_email_invalid);
            valid = false;
        } else {
            emailError.setValue(null);
        }
        if (password == null || password.isEmpty()) {
            passwordError.setValue(R.string.error_password_required);
            valid = false;
        } else {
            passwordError.setValue(null);
        }
        if (!valid) {
            return;
        }

        loading.setValue(true);
        auth.signIn(email, password, new AuthCallback() {
            @Override
            public void onSuccess(@NonNull UserEntity user) {
                loading.setValue(false);
                success.setValue(new Event<>(true));
            }

            @Override
            public void onError(@NonNull AuthError error) {
                loading.setValue(false);
                if (error == AuthError.INVALID_CREDENTIALS) {
                    loginFailed.setValue(true);
                } else {
                    message.setValue(new Event<>(R.string.error_account_unknown));
                }
            }
        });
    }

    // ------------------------------------------------------------------ inscription

    public void signUp(String name, String email, String password, String confirm) {
        if (isLoading()) {
            return;
        }
        boolean valid = true;
        valid &= check(nameError, Validators.isDisplayNameValid(name), R.string.error_name_length);
        valid &= check(emailError, Validators.isEmailValid(email), R.string.error_email_invalid);
        boolean passwordOk = Validators.isPasswordValid(password);
        valid &= check(passwordError, passwordOk, R.string.error_password_rules);
        valid &= check(confirmError, password != null && password.equals(confirm), R.string.error_password_mismatch);
        if (!valid) {
            return;
        }

        loading.setValue(true);
        auth.signUp(name, email, password, new AuthCallback() {
            @Override
            public void onSuccess(@NonNull UserEntity user) {
                loading.setValue(false);
                success.setValue(new Event<>(true));
            }

            @Override
            public void onError(@NonNull AuthError error) {
                loading.setValue(false);
                if (error == AuthError.EMAIL_TAKEN) {
                    emailError.setValue(R.string.error_email_taken);
                } else {
                    message.setValue(new Event<>(R.string.error_account_unknown));
                }
            }
        });
    }

    // ------------------------------------------------------------------ effacer les erreurs quand l'utilisateur retape

    public void clearNameError() {
        clear(nameError);
    }

    public void clearEmailError() {
        clear(emailError);
    }

    public void clearPasswordError() {
        clear(passwordError);
    }

    public void clearConfirmError() {
        clear(confirmError);
    }

    public void clearLoginFailed() {
        if (Boolean.TRUE.equals(loginFailed.getValue())) {
            loginFailed.setValue(false);
        }
    }

    // ------------------------------------------------------------------ interne

    private boolean isLoading() {
        return Boolean.TRUE.equals(loading.getValue());
    }

    private static boolean check(MutableLiveData<Integer> error, boolean ok, @StringRes int message) {
        error.setValue(ok ? null : message);
        return ok;
    }

    private static void clear(MutableLiveData<Integer> error) {
        if (error.getValue() != null) {
            error.setValue(null);
        }
    }
}
