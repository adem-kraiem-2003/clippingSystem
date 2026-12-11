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
import com.example.ollamachat.data.auth.AuthManager;
import com.example.ollamachat.data.auth.Validators;
import com.example.ollamachat.util.UiKit;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.textfield.TextInputLayout;

/** Écran de connexion : validation du formulaire puis vérification du compte par AuthManager. */
public class SignInActivity extends AppCompatActivity {

    private TextInputLayout tilEmail;
    private TextInputLayout tilPassword;
    private EditText etEmail;
    private EditText etPassword;
    private View errorBanner;
    private View progress;
    private MaterialButton btnSignIn;

    private AuthManager auth;
    private boolean loading;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_sign_in);
        UiKit.insets(this, null, null);
        UiKit.enterChildren(findViewById(R.id.ll_content));
        auth = AuthManager.getInstance(this);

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

        clearErrorWhileTyping(etEmail, tilEmail);
        clearErrorWhileTyping(etPassword, tilPassword);
    }

    private void clearErrorWhileTyping(final EditText field, final TextInputLayout layout) {
        field.addTextChangedListener(new UiKit.SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (field.hasFocus()) {
                    layout.setError(null);
                    errorBanner.setVisibility(View.GONE);
                }
            }
        });
    }

    private void submit() {
        if (loading) {
            return;
        }
        String email = UiKit.text(etEmail);
        String password = UiKit.text(etPassword);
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
        auth.signIn(email, password, (user, error) -> {
            if (!UiKit.isAlive(this)) {
                return;
            }
            setLoading(false);
            if (error == null) {
                UiKit.openMain(this);
            } else if (error == AuthManager.Error.INVALID_CREDENTIALS) {
                errorBanner.setVisibility(View.VISIBLE);
            } else {
                Toast.makeText(this, R.string.error_account_unknown, Toast.LENGTH_LONG).show();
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

}
