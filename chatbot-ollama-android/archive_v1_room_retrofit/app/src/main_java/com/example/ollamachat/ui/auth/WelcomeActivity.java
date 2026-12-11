package com.example.ollamachat.ui.auth;

import android.content.Intent;
import android.os.Bundle;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;

import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.databinding.ActivityWelcomeBinding;
import com.example.ollamachat.util.Navigation;

/**
 * S6 Bienvenue : activité de lancement. Si une session est ouverte on passe directement à la suite
 * (avant même d'afficher quoi que ce soit, donc sans flash d'écran) ; sinon : créer un compte ou se connecter.
 */
public class WelcomeActivity extends AppCompatActivity {

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        if (SessionManager.getInstance(this).isLoggedIn()) {
            Navigation.openMain(this);
            return;
        }

        ActivityWelcomeBinding binding = ActivityWelcomeBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());

        binding.btnCreateAccount.setOnClickListener(v -> startActivity(new Intent(this, SignUpActivity.class)));
        binding.btnSignIn.setOnClickListener(v -> startActivity(new Intent(this, SignInActivity.class)));
    }
}
