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

/** Écran d'inscription : validation du formulaire puis création du compte. */
public class SignUpActivity extends AppCompatActivity {

    private TextInputLayout tilName;
    private TextInputLayout tilEmail;
    private TextInputLayout tilPassword;
    private TextInputLayout tilConfirm;
    private EditText etName;
    private EditText etEmail;
    private EditText etPassword;
    private EditText etConfirm;
    private View progress;
    private MaterialButton btnSignUp;

    private AuthManager auth;
    private boolean loading;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_sign_up);
        UiKit.insets(this, null, null);
        UiKit.enterChildren(findViewById(R.id.ll_content));
        auth = AuthManager.getInstance(this);

        ImageButton btnBack = findViewById(R.id.btn_back);
        MaterialButton btnGoSignIn = findViewById(R.id.btn_go_sign_in);
        tilName = findViewById(R.id.til_display_name);
        tilEmail = findViewById(R.id.til_email);
        tilPassword = findViewById(R.id.til_password);
        tilConfirm = findViewById(R.id.til_password_confirm);
        etName = findViewById(R.id.et_display_name);
        etEmail = findViewById(R.id.et_email);
        etPassword = findViewById(R.id.et_password);
        etConfirm = findViewById(R.id.et_password_confirm);
        progress = findViewById(R.id.progress_sign_up);
        btnSignUp = findViewById(R.id.btn_sign_up);

        btnBack.setOnClickListener(v -> finish());
        btnGoSignIn.setOnClickListener(v -> {
            startActivity(new Intent(this, SignInActivity.class));
            finish();
        });
        btnSignUp.setOnClickListener(v -> submit());
        etConfirm.setOnEditorActionListener((v, actionId, event) -> {
            if (actionId == EditorInfo.IME_ACTION_DONE) {
                submit();
                return true;
            }
            return false;
        });

        clearErrorWhileTyping(etName, tilName);
        clearErrorWhileTyping(etEmail, tilEmail);
        clearErrorWhileTyping(etPassword, tilPassword);
        clearErrorWhileTyping(etConfirm, tilConfirm);
    }

    private void clearErrorWhileTyping(final EditText field, final TextInputLayout layout) {
        field.addTextChangedListener(new UiKit.SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (field.hasFocus()) {
                    layout.setError(null);
                }
            }
        });
    }

    private void submit() {
        if (loading) {
            return;
        }
        String name = UiKit.text(etName);
        String email = UiKit.text(etEmail);
        String password = UiKit.text(etPassword);
        String confirm = UiKit.text(etConfirm);

        boolean valid = true;
        valid &= check(tilName, Validators.isDisplayNameValid(name), R.string.error_name_length);
        valid &= check(tilEmail, Validators.isEmailValid(email), R.string.error_email_invalid);
        valid &= check(tilPassword, Validators.isPasswordValid(password), R.string.error_password_rules);
        valid &= check(tilConfirm, password.equals(confirm), R.string.error_password_mismatch);
        if (!valid) {
            return;
        }

        setLoading(true);
        auth.signUp(name, email, password, (user, error) -> {
            if (!UiKit.isAlive(this)) {
                return;
            }
            setLoading(false);
            if (error == null) {
                UiKit.openMain(this);
            } else if (error == AuthManager.Error.EMAIL_TAKEN) {
                tilEmail.setError(getString(R.string.error_email_taken));
            } else {
                Toast.makeText(this, R.string.error_account_unknown, Toast.LENGTH_LONG).show();
            }
        });
    }

    private boolean check(TextInputLayout layout, boolean ok, int errorText) {
        layout.setError(ok ? null : getString(errorText));
        return ok;
    }

    private void setLoading(boolean value) {
        loading = value;
        progress.setVisibility(value ? View.VISIBLE : View.GONE);
        btnSignUp.setEnabled(!value);
        btnSignUp.setText(value ? "" : getString(R.string.action_create_my_account));
        if (value) {
            btnSignUp.setIcon(null);
        } else {
            btnSignUp.setIconResource(R.drawable.ic_arrow_forward);
        }
    }

}
