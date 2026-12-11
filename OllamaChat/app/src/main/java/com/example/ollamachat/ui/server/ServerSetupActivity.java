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
import com.example.ollamachat.data.auth.AuthManager;
import com.example.ollamachat.data.model.ModelInfo;
import com.example.ollamachat.data.prefs.Settings;
import com.example.ollamachat.data.remote.OllamaApi;
import com.example.ollamachat.data.manager.ModelManager;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.UiKit;
import com.example.ollamachat.util.Formats;
import com.google.android.material.button.MaterialButton;

import java.util.List;

/** Configuration du serveur : affichée une fois, après la première connexion. */
public class ServerSetupActivity extends AppCompatActivity {

    private EditText etUrl;
    private EditText etKey;
    private MaterialButton btnTest;
    private MaterialButton btnStart;
    private View progress;
    private View statusBox;
    private ImageView statusIcon;
    private TextView statusText;

    private Settings settings;
    private ModelManager models;
    private boolean busy;
    private OllamaApi.Probe lastOk;
    private String lastOkKey = "";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (!AuthManager.getInstance(this).isLoggedIn()) {
            UiKit.restartAtWelcome(this);
            return;
        }
        setContentView(R.layout.activity_server_setup);
        UiKit.insets(this, null, null);
        UiKit.enterChildren(findViewById(R.id.ll_content));
        settings = Settings.getInstance(this);
        models = new ModelManager(this);

        etUrl = findViewById(R.id.et_server_url);
        etKey = findViewById(R.id.et_api_key);
        btnTest = findViewById(R.id.btn_test_server);
        btnStart = findViewById(R.id.btn_start);
        progress = findViewById(R.id.progress_test);
        statusBox = findViewById(R.id.ll_status);
        statusIcon = findViewById(R.id.iv_status);
        statusText = findViewById(R.id.tv_status);

        if (savedInstanceState == null) {
            etUrl.setText(Formats.displayUrl(settings.getServerUrl()));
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

    private void start() {
        String normalized = Formats.normalizeUrl(UiKit.text(etUrl));
        if (normalized == null) {
            showError(ErrorMapper.Kind.INVALID_URL);
            return;
        }
        String key = UiKit.text(etKey).trim();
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
        final String key = UiKit.text(etKey).trim();
        setBusy(true);
        models.probe(UiKit.text(etUrl), key, (probe, error) -> {
            if (!UiKit.isAlive(this)) {
                return;
            }
            setBusy(false);
            if (probe == null) {
                showError(error != null ? error : ErrorMapper.Kind.UNKNOWN);
                return;
            }
            lastOk = probe;
            lastOkKey = probe.url + "|" + key;
            showOk(probe);
            if (thenStart) {
                complete(probe, key);
            }
        });
    }

    private void complete(OllamaApi.Probe probe, String key) {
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
        UiKit.openMain(this);
    }

    private static boolean isInstalled(List<ModelInfo> installed, String name) {
        for (ModelInfo m : installed) {
            if (name.equals(m.name)) {
                return true;
            }
        }
        return false;
    }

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

    private void showOk(OllamaApi.Probe probe) {
        String modelCount = getResources().getQuantityString(R.plurals.models_found, probe.models.size(),
                probe.models.size());
        showStatus(true, getString(R.string.server_status_ok, probe.version, modelCount));
    }

    private void showError(ErrorMapper.Kind kind) {
        showStatus(false, ErrorMapper.forServerTest(this, kind));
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

}
