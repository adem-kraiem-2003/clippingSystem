package com.example.ollamachat.ui.server;

import android.content.res.ColorStateList;
import android.os.Bundle;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.widget.ImageViewCompat;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.model.ModelInfo;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.remote.OllamaClient;
import com.example.ollamachat.data.repository.ModelRepository;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.ErrorMessages;
import com.example.ollamachat.util.InsetsHelper;
import com.example.ollamachat.util.Motion;
import com.example.ollamachat.util.Navigation;
import com.example.ollamachat.util.UrlNormalizer;
import com.google.android.material.button.MaterialButton;

import java.util.List;

/** S1 Configuration du serveur : affiché une seule fois, après la première connexion au compte. */
public class ServerSetupActivity extends AppCompatActivity {

    private EditText etUrl;
    private EditText etKey;
    private MaterialButton btnTest;
    private MaterialButton btnStart;
    private View progress;
    private View statusBox;
    private ImageView statusIcon;
    private TextView statusText;

    private SettingsStore settings;
    private ModelRepository models;
    private boolean busy;
    /** Dernier test réussi : évite de tester une 2e fois quand on appuie sur « Commencer ». */
    private OllamaClient.Probe lastOk;
    private String lastOkKey = "";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (!SessionManager.getInstance(this).isLoggedIn()) {
            Navigation.restartAtWelcome(this);
            return;
        }
        setContentView(R.layout.activity_server_setup);
        InsetsHelper.apply(this, null, null);
        Motion.enterChildren(findViewById(R.id.ll_content));
        settings = SettingsStore.getInstance(this);
        models = new ModelRepository(this);

        etUrl = findViewById(R.id.et_server_url);
        etKey = findViewById(R.id.et_api_key);
        btnTest = findViewById(R.id.btn_test_server);
        btnStart = findViewById(R.id.btn_start);
        progress = findViewById(R.id.progress_test);
        statusBox = findViewById(R.id.ll_status);
        statusIcon = findViewById(R.id.iv_status);
        statusText = findViewById(R.id.tv_status);

        if (savedInstanceState == null) {
            etUrl.setText(UrlNormalizer.display(settings.getServerUrl()));
            etKey.setText(settings.getApiKey());
        }

        btnTest.setOnClickListener(v -> test(false));
        btnStart.setOnClickListener(v -> start());
        etKey.setOnEditorActionListener((v, actionId, event) -> {
            if (actionId == EditorInfo.IME_ACTION_DONE) {
                start();
                return true;
            }
            return false;
        });
    }

    /** « Commencer » : teste d'abord le serveur si ce n'est pas déjà fait pour cette adresse et cette clé. */
    private void start() {
        String normalized = UrlNormalizer.normalize(textOf(etUrl));
        if (normalized == null) {
            showError(ErrorMapper.Kind.INVALID_URL);
            return;
        }
        String key = textOf(etKey).trim();
        if (lastOk != null && lastOkKey.equals(normalized + "|" + key)) {
            complete(lastOk, key);
        } else {
            test(true);
        }
    }

    private void test(final boolean thenStart) {
        if (busy) {
            return;
        }
        final String key = textOf(etKey).trim();
        setBusy(true);
        models.probe(textOf(etUrl), key, result -> {
            if (isFinishing() || isDestroyed()) {
                return;
            }
            setBusy(false);
            if (!result.isSuccess() || result.data == null) {
                showError(result.error != null ? result.error : ErrorMapper.Kind.UNKNOWN);
                return;
            }
            OllamaClient.Probe probe = result.data;
            lastOk = probe;
            lastOkKey = probe.url + "|" + key;
            showOk(probe);
            if (thenStart) {
                complete(probe, key);
            }
        });
    }

    /** Enregistre l'adresse, la clé et un modèle par défaut, puis marque le serveur comme configuré. */
    private void complete(OllamaClient.Probe probe, String key) {
        if (probe.models.isEmpty()) {
            showError(ErrorMapper.Kind.NO_MODELS);
            return;
        }
        settings.setServerUrl(probe.url);
        settings.setApiKey(key);
        String defaultModel = settings.getDefaultModel();
        if (defaultModel.isEmpty() || !isInstalled(probe.models, defaultModel)) {
            settings.setDefaultModel(probe.models.get(0).name);
        }
        settings.setServerConfigured(true);
        Navigation.openMain(this);
    }

    private static boolean isInstalled(List<ModelInfo> installed, String name) {
        for (ModelInfo m : installed) {
            if (name.equals(m.name)) {
                return true;
            }
        }
        return false;
    }

    // ---------------------------------------------------------------------- affichage

    private void setBusy(boolean value) {
        busy = value;
        progress.setVisibility(value ? View.VISIBLE : View.GONE);
        btnTest.setEnabled(!value);
        btnStart.setEnabled(!value);
        btnTest.setText(value ? "" : getString(R.string.action_test_server));
        if (value) {
            statusBox.setVisibility(View.GONE);
        }
    }

    private void showOk(OllamaClient.Probe probe) {
        String modelCount = getResources().getQuantityString(R.plurals.models_found, probe.models.size(),
                probe.models.size());
        showStatus(true, getString(R.string.server_status_ok, probe.version, modelCount));
    }

    private void showError(ErrorMapper.Kind kind) {
        showStatus(false, ErrorMessages.forServerTest(this, kind));
    }

    private void showStatus(boolean ok, String text) {
        statusBox.setVisibility(View.VISIBLE);
        statusBox.setBackgroundResource(ok ? R.drawable.bg_status_ok : R.drawable.bg_status_error);
        statusIcon.setImageResource(ok ? R.drawable.ic_check : R.drawable.ic_error);
        statusIcon.setBackgroundResource(ok ? R.drawable.bg_circle_primary : R.drawable.bg_circle_error);
        int iconColor = ContextCompat.getColor(this, ok ? R.color.color_on_primary : R.color.color_error);
        ImageViewCompat.setImageTintList(statusIcon, ColorStateList.valueOf(iconColor));
        statusText.setText(text);
        statusText.setTextColor(ContextCompat.getColor(this, ok ? R.color.color_primary_strong : R.color.color_error));
    }

    private static String textOf(EditText field) {
        return field.getText() == null ? "" : field.getText().toString();
    }
}
