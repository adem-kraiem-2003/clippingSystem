package com.example.ollamachat.ui.settings;

import android.content.DialogInterface;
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
import com.example.ollamachat.data.auth.AuthRepository;
import com.example.ollamachat.data.auth.LocalAuthRepository;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.local.DatabaseHelper;
import com.example.ollamachat.data.model.ModelInfo;
import com.example.ollamachat.data.model.User;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.remote.OllamaClient;
import com.example.ollamachat.data.repository.ModelRepository;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.ErrorMessages;
import com.example.ollamachat.util.InsetsHelper;
import com.example.ollamachat.util.Navigation;
import com.example.ollamachat.util.Result;
import com.example.ollamachat.util.ResultCallback;
import com.example.ollamachat.util.ThemeHelper;
import com.example.ollamachat.util.UrlNormalizer;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.button.MaterialButtonToggleGroup;
import com.google.android.material.slider.Slider;
import com.google.android.material.textfield.TextInputLayout;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * S4 Paramètres : compte (déconnexion), serveur, modèle par défaut, température, prompt système,
 * réflexion, thème, suppression des conversations. Chaque réglage est enregistré dès qu'il change
 * (les champs texte à la sortie du champ et quand l'écran se ferme).
 */
public class SettingsActivity extends AppCompatActivity {

    private SettingsStore settings;
    private SessionManager session;
    private DatabaseHelper db;
    private AuthRepository auth;
    private ModelRepository models;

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
        session = SessionManager.getInstance(this);
        if (!session.isLoggedIn()) {
            Navigation.restartAtWelcome(this);
            return;
        }
        setContentView(R.layout.activity_settings);
        InsetsHelper.apply(this, findViewById(R.id.header), null);
        settings = SettingsStore.getInstance(this);
        db = DatabaseHelper.getInstance(this);
        auth = new LocalAuthRepository(this);
        models = new ModelRepository(this);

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

    // ---------------------------------------------------------------------- mise en place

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

    /** Remplit l'écran avec les réglages enregistrés (les champs texte seulement au premier affichage : Android restaure le reste). */
    private void bindInitialValues(boolean fillTexts) {
        if (fillTexts) {
            etServerUrl.setText(UrlNormalizer.display(settings.getServerUrl()));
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
        int checked = SettingsStore.THEME_LIGHT.equals(mode) ? R.id.btn_theme_light
                : SettingsStore.THEME_DARK.equals(mode) ? R.id.btn_theme_dark : R.id.btn_theme_system;
        toggleTheme.check(checked); // avant d'ajouter l'écouteur : ne déclenche rien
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
            Navigation.restartAtWelcome(this);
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
            String mode = checkedId == R.id.btn_theme_light ? SettingsStore.THEME_LIGHT
                    : checkedId == R.id.btn_theme_dark ? SettingsStore.THEME_DARK : SettingsStore.THEME_SYSTEM;
            if (mode.equals(settings.getThemeMode())) {
                return;
            }
            settings.setThemeMode(mode);
            ThemeHelper.apply(mode); // Android recrée l'écran avec les couleurs claires ou sombres
        });

        btnDeleteAll.setOnClickListener(v -> new AlertDialog.Builder(this)
                .setTitle(R.string.dialog_delete_all_title)
                .setMessage(R.string.dialog_delete_all_message)
                .setPositiveButton(R.string.menu_delete, new DialogInterface.OnClickListener() {
                    @Override
                    public void onClick(DialogInterface dialog, int which) {
                        db.deleteAllConversations(session.getUserId());
                        Toast.makeText(SettingsActivity.this, R.string.settings_conversations_deleted,
                                Toast.LENGTH_SHORT).show();
                    }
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
        tvAvatar.setText(initialOf(user.displayName));
    }

    // ---------------------------------------------------------------------- serveur et modèles

    /** Enregistre les champs texte ; signale une adresse de serveur invalide sous le champ. */
    private void saveTexts() {
        settings.setSystemPrompt(textOf(etSystemPrompt));
        settings.setApiKey(textOf(etApiKey));
        boolean validUrl = settings.setServerUrl(textOf(etServerUrl));
        tilServerUrl.setError(validUrl ? null : getString(R.string.error_invalid_url));
    }

    /** « Tester le serveur » : si ça répond, l'adresse et la clé testées sont enregistrées. */
    private void testServer() {
        if (testing) {
            return;
        }
        testing = true;
        btnTestServer.setEnabled(false);
        serverStatusBox.setVisibility(View.GONE);
        final String key = textOf(etApiKey).trim();
        models.probe(textOf(etServerUrl), key, new ResultCallback<Result<OllamaClient.Probe>>() {
            @Override
            public void onResult(Result<OllamaClient.Probe> result) {
                if (isFinishing() || isDestroyed()) {
                    return;
                }
                testing = false;
                btnTestServer.setEnabled(true);
                if (!result.isSuccess() || result.data == null) {
                    ErrorMapper.Kind kind = result.error != null ? result.error : ErrorMapper.Kind.UNKNOWN;
                    showServerStatus(false, ErrorMessages.forServerTest(SettingsActivity.this, kind));
                    return;
                }
                OllamaClient.Probe probe = result.data;
                settings.setServerUrl(probe.url);
                settings.setApiKey(key);
                showServerStatus(true, getString(R.string.server_status_ok_short, probe.version));
                showModelNames(probe.models);
            }
        });
    }

    /** Charge la liste des modèles du serveur configuré (silencieux en cas d'échec : la liste reste vide). */
    private void loadModelNames() {
        models.fetchModels(new ResultCallback<Result<List<ModelInfo>>>() {
            @Override
            public void onResult(Result<List<ModelInfo>> result) {
                if (isFinishing() || isDestroyed()) {
                    return;
                }
                if (result.isSuccess() && result.data != null) {
                    showModelNames(result.data);
                }
            }
        });
    }

    private void showModelNames(List<ModelInfo> installed) {
        List<String> names = new ArrayList<>();
        for (ModelInfo m : installed) {
            names.add(m.name);
        }
        actDefaultModel.setAdapter(new ArrayAdapter<String>(this, android.R.layout.simple_dropdown_item_1line, names));
        actDefaultModel.setText(settings.getDefaultModel(), false);
    }

    // ---------------------------------------------------------------------- affichage

    private void showServerStatus(boolean ok, String text) {
        serverStatusBox.setVisibility(View.VISIBLE);
        serverStatusBox.setBackgroundResource(ok ? R.drawable.bg_status_ok : R.drawable.bg_status_error);
        serverStatusIcon.setImageResource(ok ? R.drawable.ic_check_circle : R.drawable.ic_error);
        int color = ContextCompat.getColor(this, ok ? R.color.color_primary_strong : R.color.color_error);
        ImageViewCompat.setImageTintList(serverStatusIcon, ColorStateList.valueOf(color));
        serverStatusText.setText(text);
        serverStatusText.setTextColor(color);
    }

    /** 0.7 → « 0,7 » (séparateur décimal de la langue du téléphone). */
    private static String formatTemperature(float value) {
        return String.format(Locale.getDefault(), "%.1f", value);
    }

    private static String initialOf(String name) {
        String trimmed = name == null ? "" : name.trim();
        return trimmed.isEmpty() ? "?" : trimmed.substring(0, 1).toUpperCase(Locale.getDefault());
    }

    private static String textOf(EditText field) {
        return field.getText() == null ? "" : field.getText().toString();
    }
}
