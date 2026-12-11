package com.example.ollamachat.ui.auth;

import android.content.Intent;
import android.os.Bundle;
import android.view.ViewGroup;
import android.widget.Button;

import androidx.appcompat.app.AppCompatActivity;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.AuthManager;
import com.example.ollamachat.util.UiKit;

/** Écran de lancement : redirige si une session est ouverte, sinon propose compte ou connexion. */
public class WelcomeActivity extends AppCompatActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (AuthManager.getInstance(this).isLoggedIn()) {
            UiKit.openMain(this);
            return;
        }

        setContentView(R.layout.activity_welcome);
        UiKit.insets(this, null, null);

        Button btnCreateAccount = findViewById(R.id.btn_create_account);
        Button btnSignIn = findViewById(R.id.btn_sign_in);
        btnCreateAccount.setOnClickListener(v -> startActivity(new Intent(this, SignUpActivity.class)));
        btnSignIn.setOnClickListener(v -> startActivity(new Intent(this, SignInActivity.class)));

        if (savedInstanceState == null) {
            ViewGroup features = findViewById(R.id.ll_features);
            UiKit.popIn(findViewById(R.id.iv_logo), 0);
            UiKit.stagger(90,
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
