package com.example.ollamachat.ui.history;

import android.content.DialogInterface;
import android.content.Intent;
import android.graphics.drawable.Drawable;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageButton;
import android.widget.PopupMenu;
import android.widget.TextView;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.recyclerview.widget.DividerItemDecoration;
import androidx.recyclerview.widget.RecyclerView;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.SessionManager;
import com.example.ollamachat.data.local.DatabaseHelper;
import com.example.ollamachat.data.model.Conversation;
import com.example.ollamachat.util.InsetsHelper;
import com.example.ollamachat.util.Navigation;
import com.example.ollamachat.util.SimpleTextWatcher;

import java.util.List;

/**
 * S3 Historique : conversations du compte connecté. Choisir une conversation (ou « Nouvelle conversation »)
 * renvoie son identifiant à l'écran de chat (EXTRA_CONVERSATION_ID, -1 pour une nouvelle).
 */
public class HistoryActivity extends AppCompatActivity {

    public static final String EXTRA_CONVERSATION_ID = "conversation_id";
    private static final long SEARCH_DELAY_MS = 250;

    private DatabaseHelper db;
    private SessionManager session;
    private ConversationAdapter adapter;

    private View cardList;
    private View emptyBox;
    private TextView emptyTitle;
    private TextView emptySubtitle;
    private EditText etSearch;
    private ImageButton btnClearSearch;

    private final Handler searchHandler = new Handler(Looper.getMainLooper());
    private Runnable pendingSearch;
    private String query = "";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        session = SessionManager.getInstance(this);
        if (!session.isLoggedIn()) {
            Navigation.restartAtWelcome(this);
            return;
        }
        setContentView(R.layout.activity_history);
        InsetsHelper.apply(this, findViewById(R.id.header), null);
        db = DatabaseHelper.getInstance(this);

        ImageButton btnBack = findViewById(R.id.btn_back);
        ImageButton btnSearch = findViewById(R.id.btn_search);
        View fabNewChat = findViewById(R.id.fab_new_chat);
        RecyclerView rvConversations = findViewById(R.id.rv_conversations);
        cardList = findViewById(R.id.card_list);
        emptyBox = findViewById(R.id.ll_empty);
        emptyTitle = findViewById(R.id.tv_empty_title);
        emptySubtitle = findViewById(R.id.tv_empty_subtitle);
        etSearch = findViewById(R.id.et_search);
        btnClearSearch = findViewById(R.id.btn_clear_search);

        adapter = new ConversationAdapter(new ConversationAdapter.Listener() {
            @Override
            public void onClick(Conversation conversation) {
                returnConversation(conversation.id);
            }

            @Override
            public void onMore(View anchor, Conversation conversation) {
                showItemMenu(anchor, conversation);
            }
        });
        rvConversations.setAdapter(adapter);

        // Trait fin entre les lignes de la carte.
        DividerItemDecoration divider = new DividerItemDecoration(this, DividerItemDecoration.VERTICAL);
        Drawable line = ContextCompat.getDrawable(this, R.drawable.divider_list);
        if (line != null) {
            divider.setDrawable(line);
        }
        rvConversations.addItemDecoration(divider);

        btnBack.setOnClickListener(v -> finish());
        fabNewChat.setOnClickListener(v -> returnConversation(-1L));
        btnSearch.setOnClickListener(v -> {
            etSearch.requestFocus();
            InputMethodManager imm = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
            if (imm != null) {
                imm.showSoftInput(etSearch, InputMethodManager.SHOW_IMPLICIT);
            }
        });
        btnClearSearch.setOnClickListener(v -> etSearch.setText(""));
        etSearch.addTextChangedListener(new SimpleTextWatcher() {
            @Override
            protected void onChanged(final String text) {
                btnClearSearch.setVisibility(text.isEmpty() ? View.GONE : View.VISIBLE);
                // On attend 250 ms après la dernière frappe avant de lancer la recherche.
                if (pendingSearch != null) {
                    searchHandler.removeCallbacks(pendingSearch);
                }
                pendingSearch = new Runnable() {
                    @Override
                    public void run() {
                        query = text.trim();
                        refresh();
                    }
                };
                searchHandler.postDelayed(pendingSearch, SEARCH_DELAY_MS);
            }
        });
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (adapter != null) {
            refresh();
        }
    }

    @Override
    protected void onDestroy() {
        searchHandler.removeCallbacksAndMessages(null);
        super.onDestroy();
    }

    // ---------------------------------------------------------------------- affichage

    /** Relit la liste dans la base (avec le filtre de recherche) et affiche la liste ou l'état vide. */
    private void refresh() {
        List<Conversation> list = db.listConversations(session.getUserId(), query);
        adapter.setItems(list);

        boolean empty = list.isEmpty();
        boolean searching = !query.isEmpty();
        cardList.setVisibility(empty ? View.GONE : View.VISIBLE);
        emptyBox.setVisibility(empty ? View.VISIBLE : View.GONE);
        if (empty) {
            emptyTitle.setText(searching ? R.string.history_no_results_title : R.string.history_empty_title);
            emptySubtitle.setText(searching ? R.string.history_no_results_subtitle : R.string.history_empty_subtitle);
        }
    }

    // ---------------------------------------------------------------------- actions

    private void returnConversation(long conversationId) {
        Intent result = new Intent();
        result.putExtra(EXTRA_CONVERSATION_ID, conversationId);
        setResult(RESULT_OK, result);
        finish();
    }

    private void showItemMenu(View anchor, final Conversation conversation) {
        PopupMenu popup = new PopupMenu(this, anchor);
        popup.getMenuInflater().inflate(R.menu.menu_conversation, popup.getMenu());
        popup.setOnMenuItemClickListener(new PopupMenu.OnMenuItemClickListener() {
            @Override
            public boolean onMenuItemClick(android.view.MenuItem item) {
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
            }
        });
        popup.show();
    }

    private void showDeleteDialog(final Conversation conversation) {
        new AlertDialog.Builder(this)
                .setTitle(R.string.dialog_delete_conversation_title)
                .setMessage(R.string.dialog_delete_conversation_message)
                .setPositiveButton(R.string.menu_delete, new DialogInterface.OnClickListener() {
                    @Override
                    public void onClick(DialogInterface dialog, int which) {
                        db.deleteConversation(conversation.id, session.getUserId());
                        refresh();
                    }
                })
                .setNegativeButton(R.string.action_cancel, null)
                .show();
    }

    private void showRenameDialog(final Conversation conversation) {
        final EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setText(conversation.title);
        input.setSelection(input.getText().length());

        int horizontal = Math.round(24 * getResources().getDisplayMetrics().density);
        FrameLayout container = new FrameLayout(this);
        container.setPadding(horizontal, horizontal / 3, horizontal, 0);
        container.addView(input);

        new AlertDialog.Builder(this)
                .setTitle(R.string.dialog_rename_title)
                .setView(container)
                .setPositiveButton(R.string.action_save, new DialogInterface.OnClickListener() {
                    @Override
                    public void onClick(DialogInterface dialog, int which) {
                        String newTitle = input.getText().toString().trim();
                        if (!newTitle.isEmpty()) {
                            db.renameConversation(conversation.id, session.getUserId(), newTitle);
                            refresh();
                        }
                    }
                })
                .setNegativeButton(R.string.action_cancel, null)
                .show();
    }
}
