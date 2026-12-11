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
import com.example.ollamachat.databinding.ActivitySignUpBinding;
import com.example.ollamachat.util.Navigation;
import com.example.ollamachat.util.SimpleTextWatcher;

/** S8 Inscription. Les erreurs (e-mail déjà utilisé, mots de passe différents…) s'affichent sous chaque champ. */
public class SignUpActivity extends AppCompatActivity {

    private ActivitySignUpBinding binding;
    private AuthViewModel viewModel;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        binding = ActivitySignUpBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());
        viewModel = new ViewModelProvider(this).get(AuthViewModel.class);

        binding.btnBack.setOnClickListener(v -> finish());
        binding.btnGoSignIn.setOnClickListener(v -> {
            startActivity(new Intent(this, SignInActivity.class));
            finish();
        });
        binding.btnSignUp.setOnClickListener(v -> submit());
        binding.etPasswordConfirm.setOnEditorActionListener((v, actionId, event) -> {
            if (actionId == EditorInfo.IME_ACTION_DONE) {
                submit();
                return true;
            }
            return false;
        });

        binding.etDisplayName.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (binding.etDisplayName.hasFocus()) {
                    viewModel.clearNameError();
                }
            }
        });
        binding.etEmail.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (binding.etEmail.hasFocus()) {
                    viewModel.clearEmailError();
                }
            }
        });
        binding.etPassword.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (binding.etPassword.hasFocus()) {
                    viewModel.clearPasswordError();
                }
            }
        });
        binding.etPasswordConfirm.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(String text) {
                if (binding.etPasswordConfirm.hasFocus()) {
                    viewModel.clearConfirmError();
                }
            }
        });

        viewModel.getNameError().observe(this,
                res -> binding.tilDisplayName.setError(res == null ? null : getString(res)));
        viewModel.getEmailError().observe(this,
                res -> binding.tilEmail.setError(res == null ? null : getString(res)));
        viewModel.getPasswordError().observe(this,
                res -> binding.tilPassword.setError(res == null ? null : getString(res)));
        viewModel.getConfirmError().observe(this,
                res -> binding.tilPasswordConfirm.setError(res == null ? null : getString(res)));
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
        viewModel.signUp(
                textOf(binding.etDisplayName),
                textOf(binding.etEmail),
                textOf(binding.etPassword),
                textOf(binding.etPasswordConfirm));
    }

    private void showLoading(boolean loading) {
        binding.progressSignUp.setVisibility(loading ? View.VISIBLE : View.GONE);
        binding.btnSignUp.setEnabled(!loading);
        binding.btnSignUp.setText(loading ? "" : getString(R.string.action_create_my_account));
        if (loading) {
            binding.btnSignUp.setIcon(null);
        } else {
            binding.btnSignUp.setIconResource(R.drawable.ic_arrow_forward);
        }
    }

    private static String textOf(EditText field) {
        return field.getText() == null ? "" : field.getText().toString();
    }
}
