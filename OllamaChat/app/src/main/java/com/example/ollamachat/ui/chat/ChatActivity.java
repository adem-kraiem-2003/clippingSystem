package com.example.ollamachat.ui.chat;

import android.content.Intent;
import android.content.res.ColorStateList;
import android.os.Bundle;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.style.ForegroundColorSpan;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.PopupMenu;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.widget.ImageViewCompat;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import androidx.recyclerview.widget.SimpleItemAnimator;

import com.example.ollamachat.R;
import com.example.ollamachat.data.auth.AuthManager;
import com.example.ollamachat.data.local.AppDatabase;
import com.example.ollamachat.data.model.ChatMessage;
import com.example.ollamachat.data.model.Conversation;
import com.example.ollamachat.data.model.User;
import com.example.ollamachat.data.prefs.Settings;
import com.example.ollamachat.data.manager.ChatManager;
import com.example.ollamachat.ui.history.HistoryActivity;
import com.example.ollamachat.ui.settings.SettingsActivity;
import com.example.ollamachat.util.UiKit;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.Formats;

import java.util.ArrayList;
import java.util.List;

/** Écran principal du chat : messages, envoi, arrêt, changement de modèle, historique et paramètres. */
public class ChatActivity extends AppCompatActivity implements ChatManager.Listener {

    public static final String EXTRA_CONVERSATION_ID = "conversation_id";
    private static final int REQUEST_HISTORY = 1;
    private static final String STATE_CONVERSATION_ID = "conversation_id";
    private static final String STATE_MODEL = "model";

    private AppDatabase db;
    private Settings settings;
    private AuthManager session;
    private ChatManager service;

    private MessageAdapter adapter;
    private RecyclerView rvMessages;
    private View layoutEmpty;
    private TextView tvTitle;
    private TextView tvModelName;
    private TextView tvAccount;
    private TextView tvGreeting;
    private EditText etMessage;
    private ImageButton btnSend;

    private long conversationId = -1;
    private String title = "";
    private String model = "";
    private boolean emptyShown = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        session = AuthManager.getInstance(this);
        if (!session.isLoggedIn()) {
            UiKit.restartAtWelcome(this);
            return;
        }
        setContentView(R.layout.activity_chat);
        UiKit.insets(this, findViewById(R.id.header), findViewById(R.id.ll_composer));
        db = AppDatabase.getInstance(this);
        settings = Settings.getInstance(this);
        service = ChatManager.getInstance(this);

        rvMessages = findViewById(R.id.rv_messages);
        layoutEmpty = findViewById(R.id.layout_empty);
        tvTitle = findViewById(R.id.tv_title);
        tvModelName = findViewById(R.id.tv_model_name);
        tvAccount = findViewById(R.id.tv_account);
        tvGreeting = findViewById(R.id.tv_empty_title);
        etMessage = findViewById(R.id.et_message);
        btnSend = findViewById(R.id.btn_send);

        setupList();
        setupHeader();
        setupComposer();
        setupSuggestions();

        if (savedInstanceState != null) {
            conversationId = savedInstanceState.getLong(STATE_CONVERSATION_ID, -1L);
            model = savedInstanceState.getString(STATE_MODEL, "");
        } else {
            conversationId = getIntent().getLongExtra(EXTRA_CONVERSATION_ID, -1L);
        }
        if (conversationId > 0) {
            loadConversationInfo();
        }
        if (model.isEmpty()) {
            model = settings.getDefaultModel();
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        outState.putLong(STATE_CONVERSATION_ID, conversationId);
        outState.putString(STATE_MODEL, model);
    }

    @Override
    protected void onStart() {
        super.onStart();
        if (rvMessages == null) {
            return;
        }
        service.setListener(this);
        if (service.isGenerating() && conversationId <= 0 && service.getGeneratingConversationId() > 0) {
            conversationId = service.getGeneratingConversationId();
            loadConversationInfo();
        }
        bindUser();
        renderAll();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (rvMessages == null) {
            return;
        }
        adapter.setShowThinking(settings.isThinkEnabled());
        if (conversationId > 0 && db.findConversation(conversationId, session.getUserId()) == null) {
            resetToNew();
        }
    }

    @Override
    protected void onStop() {
        super.onStop();
        if (service != null) {
            service.setListener(null);
        }
    }

    private void setupList() {
        adapter = new MessageAdapter(this, new MessageAdapter.Listener() {
            @Override
            public void onRetry(long messageId) {
                if (service.isGenerating() || conversationId <= 0 || model.isEmpty()) {
                    return;
                }
                service.retry(session.getUserId(), conversationId, messageId, model);
                updateSendButton(true);
            }

            @Override
            public void onMessageLongClick(View anchor, final ChatMessage message) {
                PopupMenu popup = new PopupMenu(ChatActivity.this, anchor);
                popup.getMenuInflater().inflate(R.menu.menu_message, popup.getMenu());
                popup.setOnMenuItemClickListener(item -> {
                    if (item.getItemId() == R.id.action_copy_message) {
                        UiKit.copy(ChatActivity.this, "message", message.content);
                        return true;
                    }
                    return false;
                });
                popup.show();
            }

            @Override
            public void onCopyCode(String code) {
                UiKit.copy(ChatActivity.this, "code", code);
            }
        });
        rvMessages.setAdapter(adapter);
        RecyclerView.ItemAnimator animator = rvMessages.getItemAnimator();
        if (animator instanceof SimpleItemAnimator) {
            ((SimpleItemAnimator) animator).setSupportsChangeAnimations(false);
        }
        if (animator != null) {
            animator.setAddDuration(220);
        }
    }

    private void setupHeader() {
        ImageButton btnHistory = findViewById(R.id.btn_history);
        ImageButton btnNewChat = findViewById(R.id.btn_new_chat);
        View chipModel = findViewById(R.id.chip_model);

        btnHistory.setOnClickListener(v ->
                startActivityForResult(new Intent(this, HistoryActivity.class), REQUEST_HISTORY));
        chipModel.setOnClickListener(v -> ModelPickerDialog.show(this, model, name -> {
            model = name;
            updateHeader();
            if (conversationId > 0) {
                db.updateConversationModel(conversationId, session.getUserId(), name);
            }
        }));
        btnNewChat.setOnClickListener(v -> resetToNew());
        tvAccount.setOnClickListener(v -> openSettings());
    }

    private void setupComposer() {
        btnSend.setOnClickListener(v -> {
            if (service.isGenerating()) {
                service.cancel();
            } else {
                send();
            }
        });
    }

    private void setupSuggestions() {
        findViewById(R.id.card_explain).setOnClickListener(v -> prefill(R.string.suggestion_explain));
        findViewById(R.id.card_code).setOnClickListener(v -> prefill(R.string.suggestion_code));
        findViewById(R.id.card_summarize).setOnClickListener(v -> prefill(R.string.suggestion_summarize));
        findViewById(R.id.card_ideas).setOnClickListener(v -> prefill(R.string.suggestion_ideas));
    }

    /** Initiale de l'avatar et « Bonjour, prénom » sur l'accueil. */
    private void bindUser() {
        User user = db.findUserById(session.getUserId());
        String name = user == null ? "" : user.displayName;
        tvAccount.setText(Formats.initialOf(name));

        String firstName = Formats.firstNameOf(name);
        if (firstName.isEmpty()) {
            tvGreeting.setText(R.string.chat_greeting_no_name);
            return;
        }
        String text = getString(R.string.chat_greeting, firstName);
        SpannableString styled = new SpannableString(text);
        int start = text.lastIndexOf(firstName);
        styled.setSpan(new ForegroundColorSpan(ContextCompat.getColor(this, R.color.color_primary)),
                start, start + firstName.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        tvGreeting.setText(styled);
    }

    @Override
    public void onConversationCreated(long id, String newTitle) {
        conversationId = id;
        title = newTitle;
        updateHeader();
    }

    @Override
    public void onMessagesChanged(long id) {
        if (id == conversationId) {
            refreshMessages(true);
        }
    }

    @Override
    public void onFinished(ChatManager.Outcome outcome) {
        updateSendButton(false);
        if (outcome.error != null && outcome.partialKept) {
            Toast.makeText(this, ErrorMapper.of(this, outcome.error), Toast.LENGTH_LONG).show();
        }
        refreshMessages(true);
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != REQUEST_HISTORY || resultCode != RESULT_OK || data == null) {
            return;
        }
        long id = data.getLongExtra(HistoryActivity.EXTRA_CONVERSATION_ID, -1L);
        if (id > 0) {
            openConversation(id);
        } else {
            resetToNew();
        }
    }

    private void openConversation(long id) {
        if (service.isGenerating()) {
            service.cancel();
        }
        conversationId = id;
        loadConversationInfo();
        renderAll();
    }

    private void resetToNew() {
        if (service.isGenerating()) {
            service.cancel();
        }
        conversationId = -1;
        title = "";
        model = settings.getDefaultModel();
        renderAll();
    }

    private void loadConversationInfo() {
        Conversation conversation = db.findConversation(conversationId, session.getUserId());
        if (conversation == null) {
            conversationId = -1;
            title = "";
            model = settings.getDefaultModel();
            return;
        }
        title = conversation.title;
        model = conversation.modelName.isEmpty() ? settings.getDefaultModel() : conversation.modelName;
    }

    private void send() {
        String text = etMessage.getText() == null ? "" : etMessage.getText().toString().trim();
        if (text.isEmpty()) {
            return;
        }
        if (model.isEmpty()) {
            Toast.makeText(this, R.string.chat_error_no_model, Toast.LENGTH_LONG).show();
            return;
        }
        etMessage.setText("");
        service.sendMessage(session.getUserId(), conversationId, text, model);
        updateSendButton(service.isGenerating());
    }

    private void prefill(int suggestion) {
        String text = getString(suggestion) + " ";
        etMessage.setText(text);
        etMessage.setSelection(text.length());
        etMessage.requestFocus();
        InputMethodManager imm = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
        if (imm != null) {
            imm.showSoftInput(etMessage, InputMethodManager.SHOW_IMPLICIT);
        }
    }

    private void openSettings() {
        startActivity(new Intent(this, SettingsActivity.class));
    }

    private void renderAll() {
        updateHeader();
        updateSendButton(service.isGenerating());
        refreshMessages(false);
    }

    private void updateHeader() {
        tvTitle.setText(title.isEmpty() ? getString(R.string.chat_title_default) : title);
        tvModelName.setText(model.isEmpty() ? getString(R.string.chat_model_none) : model);
    }

    private void refreshMessages(boolean animate) {
        List<ChatMessage> messages = conversationId > 0
                ? db.getMessages(conversationId) : new ArrayList<ChatMessage>();
        boolean empty = messages.isEmpty();
        if (empty != emptyShown) {
            emptyShown = empty;
            if (empty) {
                layoutEmpty.animate().cancel();
                layoutEmpty.setAlpha(1f);
                layoutEmpty.setVisibility(View.VISIBLE);
                playEmptyIntro();
            } else {
                UiKit.fadeOutAndHide(layoutEmpty);
            }
        }
        rvMessages.setVisibility(empty ? View.GONE : View.VISIBLE);

        boolean wasAtBottom = !rvMessages.canScrollVertically(1);
        int countBefore = adapter.getItemCount();
        adapter.setMessages(messages, animate);
        int count = adapter.getItemCount();
        if (count > 0 && (wasAtBottom || count > countBefore)) {
            scrollToBottom();
        }
    }

    /** Apparition de l'accueil en cascade : icône, halo, salutation, question et cartes. */
    private void playEmptyIntro() {
        UiKit.popIn(findViewById(R.id.iv_empty_icon), 0);
        UiKit.ripple(findViewById(R.id.v_empty_halo), 220);
        UiKit.stagger(80,
                tvGreeting,
                findViewById(R.id.tv_empty_subtitle),
                findViewById(R.id.card_explain),
                findViewById(R.id.card_code),
                findViewById(R.id.card_summarize),
                findViewById(R.id.card_ideas));
    }

    /** Bouton Envoyer ↔ Arrêter pendant qu'une réponse s'écrit. */
    private void updateSendButton(boolean generating) {
        btnSend.setBackgroundResource(generating ? R.drawable.bg_stop_button : R.drawable.bg_send_button);
        btnSend.setImageResource(generating ? R.drawable.ic_stop : R.drawable.ic_arrow_upward);
        int iconColor = ContextCompat.getColor(this,
                generating ? R.color.color_on_stop_button : R.color.color_on_primary);
        ImageViewCompat.setImageTintList(btnSend, ColorStateList.valueOf(iconColor));
        btnSend.setContentDescription(getString(generating ? R.string.cd_stop : R.string.cd_send));
    }

    private void scrollToBottom() {
        int last = adapter.getItemCount() - 1;
        RecyclerView.LayoutManager manager = rvMessages.getLayoutManager();
        if (last >= 0 && manager instanceof LinearLayoutManager) {
            ((LinearLayoutManager) manager).scrollToPositionWithOffset(last, 0);
        }
    }
}
