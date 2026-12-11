package com.example.ollamachat.ui.server;

import android.content.res.ColorStateList;
import android.os.Bundle;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;

import androidx.annotation.ColorRes;
import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.widget.ImageViewCompat;
import androidx.lifecycle.ViewModelProvider;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.databinding.ActivityServerSetupBinding;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.ErrorMessages;
import com.example.ollamachat.util.Navigation;
import com.example.ollamachat.util.UrlNormalizer;

/** S1 Configuration du serveur : affiché une seule fois, après la première connexion au compte. */
public class ServerSetupActivity extends AppCompatActivity {

    private ActivityServerSetupBinding binding;
    private ServerSetupViewModel viewModel;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (!SessionManager.getInstance(this).isLoggedIn()) {
            Navigation.restartAtWelcome(this);
            return;
        }
        binding = ActivityServerSetupBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());
        viewModel = new ViewModelProvider(this).get(ServerSetupViewModel.class);

        if (savedInstanceState == null) {
            SettingsStore settings = SettingsStore.getInstance(this);
            binding.etServerUrl.setText(UrlNormalizer.display(settings.getServerUrl()));
            binding.etApiKey.setText(settings.getApiKey());
        }

        binding.btnTestServer.setOnClickListener(v ->
                viewModel.test(textOf(binding.etServerUrl), textOf(binding.etApiKey)));
        binding.btnStart.setOnClickListener(v -> start());
        binding.etApiKey.setOnEditorActionListener((v, actionId, event) -> {
            if (actionId == EditorInfo.IME_ACTION_DONE) {
                start();
                return true;
            }
            return false;
        });

        viewModel.getStatus().observe(this, this::render);
        viewModel.getFinished().observe(this, event -> {
            if (event.getContentIfNotHandled() != null) {
                Navigation.openMain(this);
            }
        });
    }

    private void start() {
        viewModel.start(textOf(binding.etServerUrl), textOf(binding.etApiKey));
    }

    private void render(ServerStatus status) {
        boolean testing = status.state == ServerStatus.State.TESTING;
        binding.progressTest.setVisibility(testing ? View.VISIBLE : View.GONE);
        binding.btnTestServer.setEnabled(!testing);
        binding.btnStart.setEnabled(!testing);
        binding.btnTestServer.setText(testing ? "" : getString(R.string.action_test_server));

        switch (status.state) {
            case OK:
                String models = getResources().getQuantityString(
                        R.plurals.models_found, status.modelCount, status.modelCount);
                showStatus(true, getString(R.string.server_status_ok, status.version, models));
                break;
            case ERROR:
                ErrorMapper.Kind kind = status.error != null ? status.error : ErrorMapper.Kind.UNKNOWN;
                showStatus(false, ErrorMessages.forServerTest(this, kind));
                break;
            default:
                binding.llStatus.setVisibility(View.GONE);
                break;
        }
    }

    private void showStatus(boolean ok, String text) {
        binding.llStatus.setVisibility(View.VISIBLE);
        binding.llStatus.setBackgroundResource(ok ? R.drawable.bg_status_ok : R.drawable.bg_status_error);
        binding.ivStatus.setImageResource(ok ? R.drawable.ic_check : R.drawable.ic_error);
        binding.ivStatus.setBackgroundResource(ok ? R.drawable.bg_circle_primary : R.drawable.bg_circle_error);
        ImageViewCompat.setImageTintList(binding.ivStatus,
                tint(ok ? R.color.color_on_primary : R.color.color_error));
        binding.tvStatus.setText(text);
        binding.tvStatus.setTextColor(ContextCompat.getColor(this,
                ok ? R.color.color_primary_strong : R.color.color_error));
    }

    private ColorStateList tint(@ColorRes int color) {
        return ColorStateList.valueOf(ContextCompat.getColor(this, color));
    }

    private static String textOf(EditText field) {
        return field.getText() == null ? "" : field.getText().toString();
    }
}
