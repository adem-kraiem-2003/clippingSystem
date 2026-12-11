package com.example.ollamachat.ui.auth;

import android.content.Intent;
import android.os.Bundle;
import android.view.ViewGroup;
import android.widget.Button;

import androidx.appcompat.app.AppCompatActivity;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.util.InsetsHelper;
import com.example.ollamachat.util.Motion;
import com.example.ollamachat.util.Navigation;

/**
 * S6 Bienvenue : activité de lancement. Si une session est ouverte on passe directement à la suite
 * (avant même d'afficher quoi que ce soit, donc sans flash d'écran) ; sinon : créer un compte ou se connecter.
 */
public class WelcomeActivity extends AppCompatActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        if (SessionManager.getInstance(this).isLoggedIn()) {
            Navigation.openMain(this);
            return;
        }

        setContentView(R.layout.activity_welcome);
        InsetsHelper.apply(this, null, null);

        Button btnCreateAccount = findViewById(R.id.btn_create_account);
        Button btnSignIn = findViewById(R.id.btn_sign_in);

        btnCreateAccount.setOnClickListener(v -> startActivity(new Intent(this, SignUpActivity.class)));
        btnSignIn.setOnClickListener(v -> startActivity(new Intent(this, SignInActivity.class)));

        // Entrée : le logo grandit légèrement, puis le reste monte en cascade (util/Motion).
        if (savedInstanceState == null) {
            ViewGroup features = findViewById(R.id.ll_features);
            Motion.popIn(findViewById(R.id.iv_logo), 0);
            Motion.stagger(90,
                    findViewById(R.id.tv_app_name),
                    findViewById(R.id.tv_tagline),
                    features.getChildAt(0),
                    features.getChildAt(1),
                    features.getChildAt(2),
                    btnCreateAccount,
                    btnSignIn);
        }
    }
}
