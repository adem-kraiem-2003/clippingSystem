package com.example.ollamachat.ui.auth;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.AuthCallback;
import com.example.ollamachat.data.auth.AuthError;
import com.example.ollamachat.data.auth.AuthRepository;
import com.example.ollamachat.data.auth.LocalAuthRepository;
import com.example.ollamachat.data.auth.Validators;
import com.example.ollamachat.data.model.User;
import com.example.ollamachat.util.InsetsHelper;
import com.example.ollamachat.util.Motion;
import com.example.ollamachat.util.Navigation;
import com.example.ollamachat.util.SimpleTextWatcher;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.textfield.TextInputLayout;

/** S7 Connexion (+ S7b : bandeau « E-mail ou mot de passe incorrect. »). */
public class SignInActivity extends AppCompatActivity {

    private TextInputLayout tilEmail;
    private TextInputLayout tilPassword;
    private EditText etEmail;
    private EditText etPassword;
    private View errorBanner;
    private View progress;
    private MaterialButton btnSignIn;

    private AuthRepository auth;
    private boolean loading;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_sign_in);
        InsetsHelper.apply(this, null, null);
        Motion.enterChildren(findViewById(R.id.ll_content));
        auth = new LocalAuthRepository(this);

        ImageButton btnBack = findViewById(R.id.btn_back);
        MaterialButton btnGoSignUp = findViewById(R.id.btn_go_sign_up);
        tilEmail = findViewById(R.id.til_email);
        tilPassword = findViewById(R.id.til_password);
        etEmail = findViewById(R.id.et_email);
        etPassword = findViewById(R.id.et_password);
        errorBanner = findViewById(R.id.ll_error_banner);
        progress = findViewById(R.id.progress_sign_in);
        btnSignIn = findViewById(R.id.btn_sign_in);

        btnBack.setOnClickListener(v -> finish());
        btnGoSignUp.setOnClickListener(v -> {
            startActivity(new Intent(this, SignUpActivity.class));
            finish();
        });
        btnSignIn.setOnClickListener(v -> submit());
        etPassword.setOnEditorActionListener((v, actionId, event) -> {
            if (actionId == EditorInfo.IME_ACTION_DONE) {
                submit();
                return true;
            }
            return false;
        });

        // Effacer l'erreur dès que l'utilisateur corrige (seulement s'il tape : pas à la restauration de l'écran).
        etEmail.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (etEmail.hasFocus()) {
                    tilEmail.setError(null);
                    errorBanner.setVisibility(View.GONE);
                }
            }
        });
        etPassword.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (etPassword.hasFocus()) {
                    tilPassword.setError(null);
                    errorBanner.setVisibility(View.GONE);
                }
            }
        });
    }

    private void submit() {
        if (loading) {
            return;
        }
        String email = textOf(etEmail);
        String password = textOf(etPassword);
        errorBanner.setVisibility(View.GONE);

        boolean valid = true;
        if (Validators.isEmailValid(email)) {
            tilEmail.setError(null);
        } else {
            tilEmail.setError(getString(R.string.error_email_invalid));
            valid = false;
        }
        if (password.isEmpty()) {
            tilPassword.setError(getString(R.string.error_password_required));
            valid = false;
        } else {
            tilPassword.setError(null);
        }
        if (!valid) {
            return;
        }

        setLoading(true);
        auth.signIn(email, password, new AuthCallback() {
            @Override
            public void onSuccess(User user) {
                if (isFinishing() || isDestroyed()) {
                    return;
                }
                setLoading(false);
                Navigation.openMain(SignInActivity.this);
            }

            @Override
            public void onError(AuthError error) {
                if (isFinishing() || isDestroyed()) {
                    return;
                }
                setLoading(false);
                if (error == AuthError.INVALID_CREDENTIALS) {
                    errorBanner.setVisibility(View.VISIBLE);
                } else {
                    Toast.makeText(SignInActivity.this, R.string.error_account_unknown, Toast.LENGTH_LONG).show();
                }
            }
        });
    }

    private void setLoading(boolean value) {
        loading = value;
        progress.setVisibility(value ? View.VISIBLE : View.GONE);
        btnSignIn.setEnabled(!value);
        btnSignIn.setText(value ? "" : getString(R.string.action_sign_in));
        if (value) {
            btnSignIn.setIcon(null);
        } else {
            btnSignIn.setIconResource(R.drawable.ic_arrow_forward);
        }
    }

    private static String textOf(EditText field) {
        return field.getText() == null ? "" : field.getText().toString();
    }
}
