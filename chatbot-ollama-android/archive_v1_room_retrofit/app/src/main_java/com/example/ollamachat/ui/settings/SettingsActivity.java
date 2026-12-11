package com.example.ollamachat.ui.settings;

import android.content.res.ColorStateList;
import android.os.Bundle;
import android.view.View;
import android.widget.ArrayAdapter;
import android.widget.EditText;
import android.widget.Toast;

import androidx.annotation.ColorRes;
import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.widget.ImageViewCompat;
import androidx.lifecycle.ViewModelProvider;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.databinding.ActivitySettingsBinding;
import com.example.ollamachat.ui.server.ServerStatus;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.ErrorMessages;
import com.example.ollamachat.util.Navigation;
import com.example.ollamachat.util.ThemeHelper;
import com.example.ollamachat.util.UrlNormalizer;
import com.google.android.material.dialog.MaterialAlertDialogBuilder;

import java.util.Locale;

/**
 * S4 Paramètres : compte (déconnexion), serveur, modèle par défaut, température, prompt système,
 * réflexion, thème, suppression des conversations. Chaque réglage est enregistré dès qu'il change
 * (les champs texte à la sortie du champ et quand l'écran se ferme).
 */
public class SettingsActivity extends AppCompatActivity {

    private ActivitySettingsBinding binding;
    private SettingsViewModel viewModel;
    private SettingsStore settings;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (!SessionManager.getInstance(this).isLoggedIn()) {
            Navigation.restartAtWelcome(this);
            return;
        }
        binding = ActivitySettingsBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());
        settings = SettingsStore.getInstance(this);
        viewModel = new ViewModelProvider(this).get(SettingsViewModel.class);

        bindInitialValues(savedInstanceState == null);
        setupListeners();
        observeViewModel();
        viewModel.loadModels();
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (binding != null) {
            saveTexts();
        }
    }

    // ---------------------------------------------------------------------- valeurs de départ

    /** Remplit l'écran avec les réglages enregistrés (les champs texte seulement au premier affichage : Android restaure le reste). */
    private void bindInitialValues(boolean fillTexts) {
        if (fillTexts) {
            binding.etServerUrl.setText(UrlNormalizer.display(settings.getServerUrl()));
            binding.etApiKey.setText(settings.getApiKey());
            binding.etSystemPrompt.setText(settings.getSystemPrompt());
        }
        binding.actDefaultModel.setText(settings.getDefaultModel(), false);

        float temperature = Math.round(settings.getTemperature() * 10) / 10f;
        binding.slTemperature.setValue(temperature);
        binding.tvTemperatureValue.setText(formatTemperature(temperature));

        binding.swShowThinking.setChecked(settings.isThinkEnabled());

        String mode = settings.getThemeMode();
        int checked = SettingsStore.THEME_LIGHT.equals(mode) ? R.id.btn_theme_light
                : SettingsStore.THEME_DARK.equals(mode) ? R.id.btn_theme_dark : R.id.btn_theme_system;
        binding.toggleTheme.check(checked); // avant d'ajouter l'écouteur : ne déclenche rien
    }

    // ---------------------------------------------------------------------- actions

    private void setupListeners() {
        binding.btnBack.setOnClickListener(v -> finish());

        binding.btnSignOut.setOnClickListener(v -> {
            viewModel.signOut();
            Navigation.restartAtWelcome(this);
        });

        binding.btnTestServer.setOnClickListener(v ->
                viewModel.testServer(textOf(binding.etServerUrl), textOf(binding.etApiKey)));
        View.OnFocusChangeListener saveOnBlur = (v, hasFocus) -> {
            if (!hasFocus) {
                saveTexts();
            }
        };
        binding.etServerUrl.setOnFocusChangeListener(saveOnBlur);
        binding.etApiKey.setOnFocusChangeListener(saveOnBlur);
        binding.etSystemPrompt.setOnFocusChangeListener(saveOnBlur);

        binding.actDefaultModel.setOnItemClickListener((parent, view, position, id) ->
                viewModel.setDefaultModel((String) parent.getItemAtPosition(position)));

        binding.slTemperature.addOnChangeListener((slider, value, fromUser) -> {
            binding.tvTemperatureValue.setText(formatTemperature(value));
            if (fromUser) {
                viewModel.setTemperature(value);
            }
        });

        binding.swShowThinking.setOnCheckedChangeListener((button, checked) -> viewModel.setThinkEnabled(checked));

        binding.toggleTheme.addOnButtonCheckedListener((group, checkedId, isChecked) -> {
            if (!isChecked) {
                return;
            }
            String mode = checkedId == R.id.btn_theme_light ? SettingsStore.THEME_LIGHT
                    : checkedId == R.id.btn_theme_dark ? SettingsStore.THEME_DARK : SettingsStore.THEME_SYSTEM;
            if (mode.equals(settings.getThemeMode())) {
                return;
            }
            viewModel.setThemeMode(mode);
            ThemeHelper.apply(mode); // Android recrée l'écran avec les couleurs claires ou sombres
        });

        binding.btnDeleteAll.setOnClickListener(v -> new MaterialAlertDialogBuilder(this)
                .setTitle(R.string.dialog_delete_all_title)
                .setMessage(R.string.dialog_delete_all_message)
                .setPositiveButton(R.string.menu_delete, (dialog, which) -> viewModel.deleteAllConversations())
                .setNegativeButton(R.string.action_cancel, null)
                .show());
    }

    private void observeViewModel() {
        viewModel.getUser().observe(this, user -> {
            if (user == null) {
                return;
            }
            binding.tvUserName.setText(user.displayName);
            binding.tvUserEmail.setText(user.email);
            binding.tvAvatar.setText(initialOf(user.displayName));
        });

        viewModel.getModelNames().observe(this, names -> {
            binding.actDefaultModel.setAdapter(
                    new ArrayAdapter<>(this, android.R.layout.simple_dropdown_item_1line, names));
            binding.actDefaultModel.setText(settings.getDefaultModel(), false);
        });

        viewModel.getServerStatus().observe(this, status -> {
            binding.btnTestServer.setEnabled(status.state != ServerStatus.State.TESTING);
            switch (status.state) {
                case OK:
                    showServerStatus(true, getString(R.string.server_status_ok_short, status.version));
                    break;
                case ERROR:
                    ErrorMapper.Kind kind = status.error != null ? status.error : ErrorMapper.Kind.UNKNOWN;
                    showServerStatus(false, ErrorMessages.forServerTest(this, kind));
                    break;
                default:
                    binding.llServerStatus.setVisibility(View.GONE);
                    break;
            }
        });

        viewModel.getMessage().observe(this, event -> {
            Integer res = event.getContentIfNotHandled();
            if (res != null) {
                Toast.makeText(this, res, Toast.LENGTH_SHORT).show();
            }
        });
    }

    /** Enregistre les champs texte ; signale une adresse de serveur invalide sous le champ. */
    private void saveTexts() {
        viewModel.setSystemPrompt(textOf(binding.etSystemPrompt));
        boolean validUrl = viewModel.saveServer(textOf(binding.etServerUrl), textOf(binding.etApiKey));
        binding.tilServerUrl.setError(validUrl ? null : getString(R.string.error_invalid_url));
    }

    // ---------------------------------------------------------------------- affichage

    private void showServerStatus(boolean ok, String text) {
        binding.llServerStatus.setVisibility(View.VISIBLE);
        binding.llServerStatus.setBackgroundResource(ok ? R.drawable.bg_status_ok : R.drawable.bg_status_error);
        binding.ivServerStatus.setImageResource(ok ? R.drawable.ic_check_circle : R.drawable.ic_error);
        int color = ok ? R.color.color_primary_strong : R.color.color_error;
        ImageViewCompat.setImageTintList(binding.ivServerStatus, tint(color));
        binding.tvServerStatus.setText(text);
        binding.tvServerStatus.setTextColor(ContextCompat.getColor(this, color));
    }

    private ColorStateList tint(@ColorRes int color) {
        return ColorStateList.valueOf(ContextCompat.getColor(this, color));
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
