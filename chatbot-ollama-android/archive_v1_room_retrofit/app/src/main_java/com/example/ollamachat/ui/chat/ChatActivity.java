package com.example.ollamachat.ui.chat;

import android.content.Intent;
import android.content.res.ColorStateList;
import android.os.Bundle;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.Toast;

import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.annotation.StringRes;
import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.widget.PopupMenu;
import androidx.core.content.ContextCompat;
import androidx.core.widget.ImageViewCompat;
import androidx.lifecycle.ViewModelProvider;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import androidx.recyclerview.widget.SimpleItemAnimator;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.local.entity.MessageEntity;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.databinding.ActivityChatBinding;
import com.example.ollamachat.ui.history.HistoryActivity;
import com.example.ollamachat.ui.settings.SettingsActivity;
import com.example.ollamachat.util.ClipboardHelper;
import com.example.ollamachat.util.Navigation;

/**
 * S2 Chat : écran principal. Affiche les messages de la conversation (liste observée dans la base), envoie les
 * messages, permet d'arrêter une réponse, de changer de modèle, d'ouvrir l'historique et les paramètres.
 */
public class ChatActivity extends AppCompatActivity {

    /** Extra facultatif : identifiant de la conversation à ouvrir (sinon nouvelle conversation). */
    public static final String EXTRA_CONVERSATION_ID = "conversation_id";

    private ActivityChatBinding binding;
    private ChatViewModel viewModel;
    private MessageAdapter adapter;
    private SettingsStore settings;

    /** L'historique renvoie l'identifiant de la conversation choisie (ou -1 pour « Nouvelle conversation »). */
    private final ActivityResultLauncher<Intent> historyLauncher = registerForActivityResult(
            new ActivityResultContracts.StartActivityForResult(), result -> {
                Intent data = result.getData();
                if (result.getResultCode() != RESULT_OK || data == null) {
                    return;
                }
                long id = data.getLongExtra(HistoryActivity.EXTRA_CONVERSATION_ID, -1L);
                if (id > 0) {
                    viewModel.loadConversation(id);
                } else {
                    viewModel.newConversation();
                }
            });

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (!SessionManager.getInstance(this).isLoggedIn()) {
            Navigation.restartAtWelcome(this);
            return;
        }
        binding = ActivityChatBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());
        settings = SettingsStore.getInstance(this);
        viewModel = new ViewModelProvider(this).get(ChatViewModel.class);

        setupList();
        setupHeader();
        setupComposer();
        setupSuggestions();
        observeViewModel();

        viewModel.start(getIntent().getLongExtra(EXTRA_CONVERSATION_ID, -1L));
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (binding == null) {
            return; // redirigé vers la page de bienvenue
        }
        adapter.setShowThinking(settings.isThinkEnabled());
        viewModel.verifyConversationExists(); // la conversation a pu être supprimée depuis l'historique
    }

    // ---------------------------------------------------------------------- mise en place

    private void setupList() {
        adapter = new MessageAdapter(this, new MessageAdapter.Listener() {
            @Override
            public void onRetry(long messageId) {
                viewModel.retry(messageId);
            }

            @Override
            public void onMessageLongClick(@NonNull View anchor, @NonNull MessageEntity message) {
                PopupMenu popup = new PopupMenu(ChatActivity.this, anchor);
                popup.getMenuInflater().inflate(R.menu.menu_message, popup.getMenu());
                popup.setOnMenuItemClickListener(item -> {
                    if (item.getItemId() == R.id.action_copy_message) {
                        ClipboardHelper.copy(ChatActivity.this, "message", message.content);
                        return true;
                    }
                    return false;
                });
                popup.show();
            }

            @Override
            public void onCopyCode(@NonNull String code) {
                ClipboardHelper.copy(ChatActivity.this, "code", code);
            }
        });
        binding.rvMessages.setAdapter(adapter);
        // Pas d'animation de « changement » : le texte de la dernière bulle est mis à jour ~8 fois par seconde.
        RecyclerView.ItemAnimator animator = binding.rvMessages.getItemAnimator();
        if (animator instanceof SimpleItemAnimator) {
            ((SimpleItemAnimator) animator).setSupportsChangeAnimations(false);
        }
    }

    private void setupHeader() {
        binding.btnHistory.setOnClickListener(v ->
                historyLauncher.launch(new Intent(this, HistoryActivity.class)));
        binding.chipModel.setOnClickListener(v ->
                new ModelPickerBottomSheet().show(getSupportFragmentManager(), "model_picker"));
        binding.btnMore.setOnClickListener(this::showMenu);
        binding.ivAccount.setOnClickListener(v -> openSettings());
    }

    private void setupComposer() {
        binding.btnSend.setOnClickListener(v -> {
            if (viewModel.isGenerating()) {
                viewModel.stopGeneration();
            } else {
                send();
            }
        });
    }

    private void setupSuggestions() {
        binding.layoutEmpty.chipExplain.setOnClickListener(v -> prefill(R.string.suggestion_explain));
        binding.layoutEmpty.chipCode.setOnClickListener(v -> prefill(R.string.suggestion_code));
        binding.layoutEmpty.chipSummarize.setOnClickListener(v -> prefill(R.string.suggestion_summarize));
        binding.layoutEmpty.chipIdeas.setOnClickListener(v -> prefill(R.string.suggestion_ideas));
    }

    private void observeViewModel() {
        viewModel.getMessages().observe(this, messages -> {
            boolean empty = messages.isEmpty();
            binding.layoutEmpty.getRoot().setVisibility(empty ? View.VISIBLE : View.GONE);
            binding.rvMessages.setVisibility(empty ? View.GONE : View.VISIBLE);

            final boolean wasAtBottom = !binding.rvMessages.canScrollVertically(1);
            final int countBefore = adapter.getItemCount();
            adapter.submitMessages(messages, () -> {
                int count = adapter.getItemCount();
                // Suivre la réponse qui s'écrit si on était déjà en bas ; toujours descendre sur un nouveau message.
                if (count > 0 && (wasAtBottom || count > countBefore)) {
                    scrollToBottom();
                }
            });
        });

        viewModel.getGenerating().observe(this, generating -> renderSendButton(Boolean.TRUE.equals(generating)));

        viewModel.getModel().observe(this, name -> binding.tvModelName.setText(
                name == null || name.isEmpty() ? getString(R.string.chat_model_none) : name));

        viewModel.getTitle().observe(this, title -> binding.tvTitle.setText(
                title == null || title.isEmpty() ? getString(R.string.chat_title_default) : title));

        viewModel.getToast().observe(this, event -> {
            String text = event.getContentIfNotHandled();
            if (text != null) {
                Toast.makeText(this, text, Toast.LENGTH_LONG).show();
            }
        });
    }

    // ---------------------------------------------------------------------- actions

    private void send() {
        String text = binding.etMessage.getText() == null ? "" : binding.etMessage.getText().toString().trim();
        if (text.isEmpty()) {
            return;
        }
        binding.etMessage.setText("");
        viewModel.sendMessage(text);
    }

    /** Suggestion : on pré-remplit la zone de saisie pour que l'utilisateur complète sa demande. */
    private void prefill(@StringRes int suggestion) {
        String text = getString(suggestion) + " ";
        binding.etMessage.setText(text);
        binding.etMessage.setSelection(text.length());
        binding.etMessage.requestFocus();
        InputMethodManager imm = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
        if (imm != null) {
            imm.showSoftInput(binding.etMessage, InputMethodManager.SHOW_IMPLICIT);
        }
    }

    private void showMenu(View anchor) {
        PopupMenu popup = new PopupMenu(this, anchor);
        popup.getMenuInflater().inflate(R.menu.menu_chat, popup.getMenu());
        popup.setOnMenuItemClickListener(item -> {
            int id = item.getItemId();
            if (id == R.id.action_new_chat) {
                viewModel.newConversation();
                return true;
            }
            if (id == R.id.action_settings) {
                openSettings();
                return true;
            }
            return false;
        });
        popup.show();
    }

    private void openSettings() {
        startActivity(new Intent(this, SettingsActivity.class));
    }

    // ---------------------------------------------------------------------- affichage

    /** Bouton Envoyer ↔ Arrêter pendant qu'une réponse s'écrit. */
    private void renderSendButton(boolean generating) {
        binding.btnSend.setBackgroundResource(generating ? R.drawable.bg_stop_button : R.drawable.bg_send_button);
        binding.btnSend.setImageResource(generating ? R.drawable.ic_stop : R.drawable.ic_arrow_upward);
        int iconColor = ContextCompat.getColor(this,
                generating ? R.color.color_on_stop_button : R.color.color_on_primary);
        ImageViewCompat.setImageTintList(binding.btnSend, ColorStateList.valueOf(iconColor));
        binding.btnSend.setContentDescription(getString(generating ? R.string.cd_stop : R.string.cd_send));
    }

    /** Aligne le bas du dernier message sur le bas de la liste (la liste est empilée depuis le bas : stackFromEnd). */
    private void scrollToBottom() {
        int last = adapter.getItemCount() - 1;
        RecyclerView.LayoutManager manager = binding.rvMessages.getLayoutManager();
        if (last >= 0 && manager instanceof LinearLayoutManager) {
            ((LinearLayoutManager) manager).scrollToPositionWithOffset(last, 0);
        }
    }
}
