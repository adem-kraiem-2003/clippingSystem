package com.example.ollamachat.ui.settings;

import android.content.res.ColorStateList;
import android.os.Bundle;
import android.view.View;
import android.widget.ArrayAdapter;
import android.widget.AutoCompleteTextView;
import android.widget.CompoundButton;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.widget.ImageViewCompat;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.AuthManager;
import com.example.ollamachat.data.local.AppDatabase;
import com.example.ollamachat.data.model.ModelInfo;
import com.example.ollamachat.data.model.User;
import com.example.ollamachat.data.prefs.Settings;
import com.example.ollamachat.data.remote.OllamaApi;
import com.example.ollamachat.data.manager.ModelManager;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.UiKit;
import com.example.ollamachat.util.Formats;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.button.MaterialButtonToggleGroup;
import com.google.android.material.slider.Slider;
import com.google.android.material.textfield.TextInputLayout;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** Paramètres : compte, serveur, modèle, température, prompt système, réflexion, thème. */
public class SettingsActivity extends AppCompatActivity {

    private Settings settings;
    private AppDatabase db;
    private AuthManager auth;
    private ModelManager models;

    private TextInputLayout tilServerUrl;
    private EditText etServerUrl;
    private EditText etApiKey;
    private EditText etSystemPrompt;
    private MaterialButton btnTestServer;
    private View serverStatusBox;
    private ImageView serverStatusIcon;
    private TextView serverStatusText;
    private AutoCompleteTextView actDefaultModel;
    private TextView tvTemperature;
    private Slider slTemperature;
    private boolean testing;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        auth = AuthManager.getInstance(this);
        if (!auth.isLoggedIn()) {
            UiKit.restartAtWelcome(this);
            return;
        }
        setContentView(R.layout.activity_settings);
        UiKit.insets(this, findViewById(R.id.header), null);
        settings = Settings.getInstance(this);
        db = AppDatabase.getInstance(this);
        models = new ModelManager(this);

        findViews();
        bindInitialValues(savedInstanceState == null);
        setupListeners();
        showCurrentUser();
        loadModelNames();
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (etServerUrl != null) {
            saveTexts();
        }
    }

    private void findViews() {
        tilServerUrl = findViewById(R.id.til_server_url);
        etServerUrl = findViewById(R.id.et_server_url);
        etApiKey = findViewById(R.id.et_api_key);
        etSystemPrompt = findViewById(R.id.et_system_prompt);
        btnTestServer = findViewById(R.id.btn_test_server);
        serverStatusBox = findViewById(R.id.ll_server_status);
        serverStatusIcon = findViewById(R.id.iv_server_status);
        serverStatusText = findViewById(R.id.tv_server_status);
        actDefaultModel = findViewById(R.id.act_default_model);
        tvTemperature = findViewById(R.id.tv_temperature_value);
        slTemperature = findViewById(R.id.sl_temperature);
    }

    private void bindInitialValues(boolean fillTexts) {
        if (fillTexts) {
            etServerUrl.setText(Formats.displayUrl(settings.getServerUrl()));
            etApiKey.setText(settings.getApiKey());
            etSystemPrompt.setText(settings.getSystemPrompt());
        }
        actDefaultModel.setText(settings.getDefaultModel(), false);

        float temperature = Math.round(settings.getTemperature() * 10) / 10f;
        slTemperature.setValue(temperature);
        tvTemperature.setText(formatTemperature(temperature));

        CompoundButton swShowThinking = findViewById(R.id.sw_show_thinking);
        swShowThinking.setChecked(settings.isThinkEnabled());

        MaterialButtonToggleGroup toggleTheme = findViewById(R.id.toggle_theme);
        String mode = settings.getThemeMode();
        int checked = Settings.THEME_LIGHT.equals(mode) ? R.id.btn_theme_light
                : Settings.THEME_DARK.equals(mode) ? R.id.btn_theme_dark : R.id.btn_theme_system;
        toggleTheme.check(checked);
    }

    private void setupListeners() {
        ImageButton btnBack = findViewById(R.id.btn_back);
        View btnSignOut = findViewById(R.id.btn_sign_out);
        View btnDeleteAll = findViewById(R.id.btn_delete_all);
        CompoundButton swShowThinking = findViewById(R.id.sw_show_thinking);
        MaterialButtonToggleGroup toggleTheme = findViewById(R.id.toggle_theme);

        btnBack.setOnClickListener(v -> finish());
        btnSignOut.setOnClickListener(v -> {
            auth.signOut();
            UiKit.restartAtWelcome(this);
        });
        btnTestServer.setOnClickListener(v -> testServer());

        View.OnFocusChangeListener saveOnBlur = (v, hasFocus) -> {
            if (!hasFocus) {
                saveTexts();
            }
        };
        etServerUrl.setOnFocusChangeListener(saveOnBlur);
        etApiKey.setOnFocusChangeListener(saveOnBlur);
        etSystemPrompt.setOnFocusChangeListener(saveOnBlur);

        actDefaultModel.setOnItemClickListener((parent, view, position, id) ->
                settings.setDefaultModel((String) parent.getItemAtPosition(position)));

        slTemperature.addOnChangeListener((slider, value, fromUser) -> {
            tvTemperature.setText(formatTemperature(value));
            if (fromUser) {
                settings.setTemperature(value);
            }
        });

        swShowThinking.setOnCheckedChangeListener((button, checked) -> settings.setThinkEnabled(checked));

        toggleTheme.addOnButtonCheckedListener((group, checkedId, isChecked) -> {
            if (!isChecked) {
                return;
            }
            String mode = checkedId == R.id.btn_theme_light ? Settings.THEME_LIGHT
                    : checkedId == R.id.btn_theme_dark ? Settings.THEME_DARK : Settings.THEME_SYSTEM;
            if (mode.equals(settings.getThemeMode())) {
                return;
            }
            settings.setThemeMode(mode);
            UiKit.applyTheme(mode);
        });

        btnDeleteAll.setOnClickListener(v -> new AlertDialog.Builder(this)
                .setTitle(R.string.dialog_delete_all_title)
                .setMessage(R.string.dialog_delete_all_message)
                .setPositiveButton(R.string.menu_delete, (dialog, which) -> {
                    db.deleteAllConversations(auth.getUserId());
                    Toast.makeText(this, R.string.settings_conversations_deleted, Toast.LENGTH_SHORT).show();
                })
                .setNegativeButton(R.string.action_cancel, null)
                .show());
    }

    private void showCurrentUser() {
        User user = auth.findCurrentUser();
        if (user == null) {
            return;
        }
        TextView tvAvatar = findViewById(R.id.tv_avatar);
        TextView tvUserName = findViewById(R.id.tv_user_name);
        TextView tvUserEmail = findViewById(R.id.tv_user_email);
        tvUserName.setText(user.displayName);
        tvUserEmail.setText(user.email);
        tvAvatar.setText(Formats.initialOf(user.displayName));
    }

    private void saveTexts() {
        settings.setSystemPrompt(UiKit.text(etSystemPrompt));
        settings.setApiKey(UiKit.text(etApiKey));
        boolean validUrl = settings.setServerUrl(UiKit.text(etServerUrl));
        tilServerUrl.setError(validUrl ? null : getString(R.string.error_invalid_url));
    }

    private void testServer() {
        if (testing) {
            return;
        }
        testing = true;
        btnTestServer.setEnabled(false);
        serverStatusBox.setVisibility(View.GONE);
        final String key = UiKit.text(etApiKey).trim();
        models.probe(UiKit.text(etServerUrl), key, (probe, error) -> {
            if (!UiKit.isAlive(this)) {
                return;
            }
            testing = false;
            btnTestServer.setEnabled(true);
            if (probe == null) {
                ErrorMapper.Kind kind = error != null ? error : ErrorMapper.Kind.UNKNOWN;
                showServerStatus(false, ErrorMapper.forServerTest(this, kind));
                return;
            }
            settings.setServerUrl(probe.url);
            settings.setApiKey(key);
            showServerStatus(true, getString(R.string.server_status_ok_short, probe.version));
            showModelNames(probe.models);
        });
    }

    private void loadModelNames() {
        models.fetchModels((installed, error) -> {
            if (!UiKit.isAlive(this)) {
                return;
            }
            if (installed != null) {
                showModelNames(installed);
            }
        });
    }

    private void showModelNames(List<ModelInfo> installed) {
        List<String> names = new ArrayList<>();
        for (ModelInfo m : installed) {
            names.add(m.name);
        }
        actDefaultModel.setAdapter(new ArrayAdapter<>(this, android.R.layout.simple_dropdown_item_1line, names));
        actDefaultModel.setText(settings.getDefaultModel(), false);
    }

    private void showServerStatus(boolean ok, String text) {
        serverStatusBox.setVisibility(View.VISIBLE);
        serverStatusBox.setBackgroundResource(ok ? R.drawable.bg_status_ok : R.drawable.bg_status_error);
        serverStatusIcon.setImageResource(ok ? R.drawable.ic_check_circle : R.drawable.ic_error);
        int color = ContextCompat.getColor(this, ok ? R.color.color_primary_strong : R.color.color_error);
        ImageViewCompat.setImageTintList(serverStatusIcon, ColorStateList.valueOf(color));
        serverStatusText.setText(text);
        serverStatusText.setTextColor(color);
    }

    private static String formatTemperature(float value) {
        return String.format(Locale.getDefault(), "%.1f", value);
    }

}
