package com.example.ollamachat.ui.history;

import android.content.Intent;
import android.graphics.drawable.Drawable;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.widget.FrameLayout;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.widget.PopupMenu;
import androidx.core.content.ContextCompat;
import androidx.lifecycle.ViewModelProvider;
import androidx.recyclerview.widget.DividerItemDecoration;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.local.ConversationPreview;
import com.example.ollamachat.databinding.ActivityHistoryBinding;
import com.example.ollamachat.util.Navigation;
import com.example.ollamachat.util.SimpleTextWatcher;
import com.google.android.material.dialog.MaterialAlertDialogBuilder;

/**
 * S3 Historique : conversations du compte connecté. Choisir une conversation (ou « Nouvelle conversation »)
 * renvoie son identifiant à l'écran de chat (EXTRA_CONVERSATION_ID, -1 pour une nouvelle).
 */
public class HistoryActivity extends AppCompatActivity {

    public static final String EXTRA_CONVERSATION_ID = "conversation_id";
    private static final long SEARCH_DELAY_MS = 250;

    private ActivityHistoryBinding binding;
    private HistoryViewModel viewModel;
    private ConversationAdapter adapter;
    private final Handler searchHandler = new Handler(Looper.getMainLooper());
    private Runnable pendingSearch;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (!SessionManager.getInstance(this).isLoggedIn()) {
            Navigation.restartAtWelcome(this);
            return;
        }
        binding = ActivityHistoryBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());
        viewModel = new ViewModelProvider(this).get(HistoryViewModel.class);

        setupList();
        setupSearch();
        binding.btnBack.setOnClickListener(v -> finish());
        binding.fabNewChat.setOnClickListener(v -> returnConversation(-1L));

        viewModel.getConversations().observe(this, this::render);
    }

    @Override
    protected void onDestroy() {
        searchHandler.removeCallbacksAndMessages(null);
        super.onDestroy();
    }

    // ---------------------------------------------------------------------- mise en place

    private void setupList() {
        adapter = new ConversationAdapter(new ConversationAdapter.Listener() {
            @Override
            public void onClick(@NonNull ConversationPreview conversation) {
                returnConversation(conversation.id);
            }

            @Override
            public void onMore(@NonNull View anchor, @NonNull ConversationPreview conversation) {
                showItemMenu(anchor, conversation);
            }
        });
        binding.rvConversations.setAdapter(adapter);

        DividerItemDecoration divider = new DividerItemDecoration(this, DividerItemDecoration.VERTICAL);
        Drawable line = ContextCompat.getDrawable(this, R.drawable.divider_list);
        if (line != null) {
            divider.setDrawable(line);
        }
        binding.rvConversations.addItemDecoration(divider);
    }

    private void setupSearch() {
        binding.btnSearch.setOnClickListener(v -> {
            binding.etSearch.requestFocus();
            InputMethodManager imm = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
            if (imm != null) {
                imm.showSoftInput(binding.etSearch, InputMethodManager.SHOW_IMPLICIT);
            }
        });
        binding.btnClearSearch.setOnClickListener(v -> binding.etSearch.setText(""));
        binding.etSearch.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(final String text) {
                binding.btnClearSearch.setVisibility(text.isEmpty() ? View.GONE : View.VISIBLE);
                // On attend 250 ms après la dernière frappe avant de lancer la recherche.
                if (pendingSearch != null) {
                    searchHandler.removeCallbacks(pendingSearch);
                }
                pendingSearch = () -> viewModel.setQuery(text);
                searchHandler.postDelayed(pendingSearch, SEARCH_DELAY_MS);
            }
        });
    }

    // ---------------------------------------------------------------------- affichage

    private void render(@Nullable java.util.List<ConversationPreview> list) {
        adapter.submitList(list);
        boolean empty = list == null || list.isEmpty();
        boolean searching = !viewModel.getQuery().isEmpty();
        binding.cardList.setVisibility(empty ? View.GONE : View.VISIBLE);
        binding.llEmpty.setVisibility(empty ? View.VISIBLE : View.GONE);
        if (empty) {
            binding.tvEmptyTitle.setText(searching ? R.string.history_no_results_title : R.string.history_empty_title);
            binding.tvEmptySubtitle.setText(
                    searching ? R.string.history_no_results_subtitle : R.string.history_empty_subtitle);
        }
    }

    // ---------------------------------------------------------------------- actions

    private void returnConversation(long conversationId) {
        Intent result = new Intent().putExtra(EXTRA_CONVERSATION_ID, conversationId);
        setResult(RESULT_OK, result);
        finish();
    }

    private void showItemMenu(View anchor, ConversationPreview conversation) {
        PopupMenu popup = new PopupMenu(this, anchor);
        popup.getMenuInflater().inflate(R.menu.menu_conversation, popup.getMenu());
        popup.setOnMenuItemClickListener(item -> {
            int id = item.getItemId();
            if (id == R.id.action_rename) {
                showRenameDialog(conversation);
                return true;
            }
            if (id == R.id.action_delete) {
                showDeleteDialog(conversation);
                return true;
            }
            return false;
        });
        popup.show();
    }

    private void showDeleteDialog(ConversationPreview conversation) {
        new MaterialAlertDialogBuilder(this)
                .setTitle(R.string.dialog_delete_conversation_title)
                .setMessage(R.string.dialog_delete_conversation_message)
                .setPositiveButton(R.string.menu_delete, (dialog, which) -> viewModel.delete(conversation.id))
                .setNegativeButton(R.string.action_cancel, null)
                .show();
    }

    private void showRenameDialog(ConversationPreview conversation) {
        final EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setText(conversation.title);
        input.setSelection(input.getText().length());

        int horizontal = Math.round(24 * getResources().getDisplayMetrics().density);
        FrameLayout container = new FrameLayout(this);
        container.setPadding(horizontal, horizontal / 3, horizontal, 0);
        container.addView(input);

        new MaterialAlertDialogBuilder(this)
                .setTitle(R.string.dialog_rename_title)
                .setView(container)
                .setPositiveButton(R.string.action_save,
                        (dialog, which) -> viewModel.rename(conversation.id, input.getText().toString()))
                .setNegativeButton(R.string.action_cancel, null)
                .show();
    }
}
