package com.example.ollamachat.ui.auth;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;
import android.widget.Toast;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;
import androidx.lifecycle.ViewModelProvider;

import com.example.ollamachat.R;
import com.example.ollamachat.databinding.ActivitySignInBinding;
import com.example.ollamachat.util.Navigation;
import com.example.ollamachat.util.SimpleTextWatcher;

/** S7 Connexion (+ S7b : bandeau « E-mail ou mot de passe incorrect. »). */
public class SignInActivity extends AppCompatActivity {

    private ActivitySignInBinding binding;
    private AuthViewModel viewModel;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        binding = ActivitySignInBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());
        viewModel = new ViewModelProvider(this).get(AuthViewModel.class);

        binding.btnBack.setOnClickListener(v -> finish());
        binding.btnGoSignUp.setOnClickListener(v -> {
            startActivity(new Intent(this, SignUpActivity.class));
            finish();
        });
        binding.btnSignIn.setOnClickListener(v -> submit());
        binding.etPassword.setOnEditorActionListener((v, actionId, event) -> {
            if (actionId == EditorInfo.IME_ACTION_DONE) {
                submit();
                return true;
            }
            return false;
        });

        // Effacer l'erreur dès que l'utilisateur corrige (seulement s'il tape : pas à la restauration de l'écran).
        binding.etEmail.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (binding.etEmail.hasFocus()) {
                    viewModel.clearEmailError();
                    viewModel.clearLoginFailed();
                }
            }
        });
        binding.etPassword.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (binding.etPassword.hasFocus()) {
                    viewModel.clearPasswordError();
                    viewModel.clearLoginFailed();
                }
            }
        });

        viewModel.getEmailError().observe(this,
                res -> binding.tilEmail.setError(res == null ? null : getString(res)));
        viewModel.getPasswordError().observe(this,
                res -> binding.tilPassword.setError(res == null ? null : getString(res)));
        viewModel.getLoginFailed().observe(this, failed ->
                binding.llErrorBanner.setVisibility(Boolean.TRUE.equals(failed) ? View.VISIBLE : View.GONE));
        viewModel.getLoading().observe(this, loading -> showLoading(Boolean.TRUE.equals(loading)));
        viewModel.getSuccess().observe(this, event -> {
            if (event.getContentIfNotHandled() != null) {
                Navigation.openMain(this);
            }
        });
        viewModel.getMessage().observe(this, event -> {
            Integer res = event.getContentIfNotHandled();
            if (res != null) {
                Toast.makeText(this, res, Toast.LENGTH_LONG).show();
            }
        });
    }

    private void submit() {
        viewModel.signIn(textOf(binding.etEmail), textOf(binding.etPassword));
    }

    private void showLoading(boolean loading) {
        binding.progressSignIn.setVisibility(loading ? View.VISIBLE : View.GONE);
        binding.btnSignIn.setEnabled(!loading);
        binding.btnSignIn.setText(loading ? "" : getString(R.string.action_sign_in));
        if (loading) {
            binding.btnSignIn.setIcon(null);
        } else {
            binding.btnSignIn.setIconResource(R.drawable.ic_arrow_forward);
        }
    }

    private static String textOf(EditText field) {
        return field.getText() == null ? "" : field.getText().toString();
    }
}
