package com.example.ollamachat.ui.chat;

import android.animation.Animator;
import android.animation.AnimatorInflater;
import android.content.Context;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.core.content.ContextCompat;
import androidx.recyclerview.widget.DiffUtil;
import androidx.recyclerview.widget.ListAdapter;
import androidx.recyclerview.widget.RecyclerView;

import com.example.ollamachat.R;
import com.example.ollamachat.data.local.entity.MessageEntity;
import com.example.ollamachat.databinding.ItemDateSeparatorBinding;
import com.example.ollamachat.databinding.ItemMessageAssistantBinding;
import com.example.ollamachat.databinding.ItemMessageErrorBinding;
import com.example.ollamachat.databinding.ItemMessageTypingBinding;
import com.example.ollamachat.databinding.ItemMessageUserBinding;
import com.example.ollamachat.databinding.ViewCodeBlockBinding;
import com.example.ollamachat.util.DateFormatter;
import com.example.ollamachat.util.MarkdownSplitter;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;

import io.noties.markwon.Markwon;

/**
 * Liste des messages du chat : séparateurs de jour, bulles utilisateur / assistant, bulle d'erreur,
 * indicateur « l'assistant écrit… ». Les réponses de l'assistant sont rendues en Markdown (Markwon) ;
 * les blocs de code (```) ont leur propre vue avec le bouton Copier.
 */
public class MessageAdapter extends ListAdapter<MessageAdapter.ChatItem, RecyclerView.ViewHolder> {

    public interface Listener {
        /** Bouton « Réessayer » d'une bulle d'erreur. */
        void onRetry(long messageId);

        /** Appui long sur une bulle (menu « Copier le message »). */
        void onMessageLongClick(@NonNull View anchor, @NonNull MessageEntity message);

        /** Bouton « Copier » d'un bloc de code. */
        void onCopyCode(@NonNull String code);
    }

    private static final int TYPE_DATE = 0;
    private static final int TYPE_USER = 1;
    private static final int TYPE_ASSISTANT = 2;
    private static final int TYPE_ERROR = 3;
    private static final int TYPE_TYPING = 4;

    /** Un élément affiché : séparateur de jour ou message. */
    public static final class ChatItem {
        final int type;
        final long id;
        @Nullable
        final MessageEntity message;
        @Nullable
        final String label;
        /** Dernier message de la liste (le bouton Réessayer n'a de sens que sur celui-là). */
        final boolean last;

        private ChatItem(int type, long id, @Nullable MessageEntity message, @Nullable String label, boolean last) {
            this.type = type;
            this.id = id;
            this.message = message;
            this.label = label;
            this.last = last;
        }
    }

    private static final DiffUtil.ItemCallback<ChatItem> DIFF = new DiffUtil.ItemCallback<ChatItem>() {
        @Override
        public boolean areItemsTheSame(@NonNull ChatItem a, @NonNull ChatItem b) {
            return a.type == b.type && a.id == b.id;
        }

        @Override
        public boolean areContentsTheSame(@NonNull ChatItem a, @NonNull ChatItem b) {
            if (a.type == TYPE_DATE) {
                return Objects.equals(a.label, b.label);
            }
            MessageEntity x = a.message;
            MessageEntity y = b.message;
            if (x == null || y == null) {
                return x == y;
            }
            return a.last == b.last
                    && x.content.equals(y.content)
                    && Objects.equals(x.thinking, y.thinking)
                    && x.status.equals(y.status)
                    && x.createdAt == y.createdAt;
        }
    };

    private final Context context;
    private final Listener listener;
    private final Markwon markwon;
    private final Set<Long> expandedThinking = new HashSet<>();
    private boolean showThinking;
    private List<MessageEntity> lastMessages = Collections.emptyList();

    public MessageAdapter(@NonNull Context context, @NonNull Listener listener) {
        super(DIFF);
        this.context = context;
        this.listener = listener;
        this.markwon = Markwon.create(context);
    }

    /** Affiche (ou non) la « réflexion » des modèles qui réfléchissent. */
    public void setShowThinking(boolean show) {
        if (showThinking == show) {
            return;
        }
        showThinking = show;
        submitMessages(lastMessages, null);
    }

    /** Construit la liste affichée (avec les séparateurs de jour) à partir des messages de la base. */
    public void submitMessages(@NonNull List<MessageEntity> messages, @Nullable Runnable onCommitted) {
        lastMessages = messages;
        List<ChatItem> items = new ArrayList<>();
        long currentDay = -1;
        for (int i = 0; i < messages.size(); i++) {
            MessageEntity m = messages.get(i);
            if (MessageEntity.ROLE_SYSTEM.equals(m.role)) {
                continue;
            }
            long day = DateFormatter.startOfDay(m.createdAt);
            if (day != currentDay) {
                items.add(new ChatItem(TYPE_DATE, -day, null, DateFormatter.dayLabel(context, m.createdAt), false));
                currentDay = day;
            }
            items.add(new ChatItem(typeOf(m), m.id, m, null, i == messages.size() - 1));
        }
        submitList(items, onCommitted);
    }

    private int typeOf(MessageEntity m) {
        if (MessageEntity.ROLE_USER.equals(m.role)) {
            return TYPE_USER;
        }
        if (MessageEntity.STATUS_ERROR.equals(m.status)) {
            return TYPE_ERROR;
        }
        boolean hasVisibleThinking = showThinking && m.thinking != null && !m.thinking.isEmpty();
        boolean waiting = MessageEntity.STATUS_STREAMING.equals(m.status) && m.content.isEmpty()
                && !hasVisibleThinking;
        return waiting ? TYPE_TYPING : TYPE_ASSISTANT;
    }

    @Override
    public int getItemViewType(int position) {
        return getItem(position).type;
    }

    @NonNull
    @Override
    public RecyclerView.ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        LayoutInflater inflater = LayoutInflater.from(parent.getContext());
        switch (viewType) {
            case TYPE_DATE:
                return new DateHolder(ItemDateSeparatorBinding.inflate(inflater, parent, false));
            case TYPE_USER:
                return new UserHolder(ItemMessageUserBinding.inflate(inflater, parent, false));
            case TYPE_ERROR:
                return new ErrorHolder(ItemMessageErrorBinding.inflate(inflater, parent, false));
            case TYPE_TYPING:
                return new TypingHolder(ItemMessageTypingBinding.inflate(inflater, parent, false));
            default:
                return new AssistantHolder(ItemMessageAssistantBinding.inflate(inflater, parent, false));
        }
    }

    @Override
    public void onBindViewHolder(@NonNull RecyclerView.ViewHolder holder, int position) {
        ((BaseHolder) holder).bind(getItem(position));
    }

    @Override
    public void onViewAttachedToWindow(@NonNull RecyclerView.ViewHolder holder) {
        super.onViewAttachedToWindow(holder);
        if (holder instanceof TypingHolder) {
            ((TypingHolder) holder).startAnimation();
        }
    }

    @Override
    public void onViewDetachedFromWindow(@NonNull RecyclerView.ViewHolder holder) {
        super.onViewDetachedFromWindow(holder);
        if (holder instanceof TypingHolder) {
            ((TypingHolder) holder).stopAnimation();
        }
    }

    private int dp(int value) {
        return Math.round(value * context.getResources().getDisplayMetrics().density);
    }

    // ====================================================================== holders

    private abstract class BaseHolder extends RecyclerView.ViewHolder {
        BaseHolder(@NonNull View root) {
            super(root);
        }

        abstract void bind(@NonNull ChatItem item);
    }

    private final class DateHolder extends BaseHolder {
        private final ItemDateSeparatorBinding b;

        DateHolder(ItemDateSeparatorBinding binding) {
            super(binding.getRoot());
            this.b = binding;
        }

        @Override
        void bind(@NonNull ChatItem item) {
            b.tvDate.setText(item.label);
        }
    }

    private final class UserHolder extends BaseHolder {
        private final ItemMessageUserBinding b;

        UserHolder(ItemMessageUserBinding binding) {
            super(binding.getRoot());
            this.b = binding;
        }

        @Override
        void bind(@NonNull ChatItem item) {
            final MessageEntity m = Objects.requireNonNull(item.message);
            b.tvMessage.setText(m.content);
            b.tvTime.setText(DateFormatter.time(m.createdAt));
            View.OnLongClickListener longClick = v -> {
                listener.onMessageLongClick(b.tvMessage, m);
                return true;
            };
            b.tvMessage.setOnLongClickListener(longClick);
            b.getRoot().setOnLongClickListener(longClick);
        }
    }

    private final class ErrorHolder extends BaseHolder {
        private final ItemMessageErrorBinding b;

        ErrorHolder(ItemMessageErrorBinding binding) {
            super(binding.getRoot());
            this.b = binding;
        }

        @Override
        void bind(@NonNull ChatItem item) {
            final MessageEntity m = Objects.requireNonNull(item.message);
            b.tvErrorMessage.setText(m.content);
            b.tvTime.setText(DateFormatter.time(m.createdAt));
            b.btnRetry.setVisibility(item.last ? View.VISIBLE : View.GONE);
            b.btnRetry.setOnClickListener(v -> listener.onRetry(m.id));
        }
    }

    private final class TypingHolder extends BaseHolder {
        private final ItemMessageTypingBinding b;
        private final List<Animator> animators = new ArrayList<>();

        TypingHolder(ItemMessageTypingBinding binding) {
            super(binding.getRoot());
            this.b = binding;
        }

        @Override
        void bind(@NonNull ChatItem item) {
            // Rien à remplir : seule l'animation compte (démarrée quand la vue est attachée à l'écran).
        }

        void startAnimation() {
            stopAnimation();
            View[] dots = {b.dot1, b.dot2, b.dot3};
            for (int i = 0; i < dots.length; i++) {
                Animator animator = AnimatorInflater.loadAnimator(context, R.animator.dot_pulse);
                animator.setTarget(dots[i]);
                animator.setStartDelay(i * 150L);
                animator.start();
                animators.add(animator);
            }
        }

        void stopAnimation() {
            for (Animator animator : animators) {
                animator.cancel();
            }
            animators.clear();
            b.dot1.setAlpha(1f);
            b.dot2.setAlpha(1f);
            b.dot3.setAlpha(1f);
        }
    }

    private final class AssistantHolder extends BaseHolder {
        private final ItemMessageAssistantBinding b;
        /** Vues ajoutées sous tv_message : segments de texte suivants et blocs de code. */
        private final List<View> dynamicViews = new ArrayList<>();

        AssistantHolder(ItemMessageAssistantBinding binding) {
            super(binding.getRoot());
            this.b = binding;
        }

        @Override
        void bind(@NonNull ChatItem item) {
            final MessageEntity m = Objects.requireNonNull(item.message);
            bindThinking(m);
            renderContent(m.content);
            b.tvTime.setText(DateFormatter.time(m.createdAt));
            b.tvTime.setVisibility(MessageEntity.STATUS_STREAMING.equals(m.status) ? View.GONE : View.VISIBLE);

            View.OnLongClickListener longClick = v -> {
                listener.onMessageLongClick(b.llBubble, m);
                return true;
            };
            b.llBubble.setOnLongClickListener(longClick);
            b.getRoot().setOnLongClickListener(longClick);
        }

        private void bindThinking(MessageEntity m) {
            boolean visible = showThinking && m.thinking != null && !m.thinking.isEmpty();
            b.llThinking.setVisibility(visible ? View.VISIBLE : View.GONE);
            if (!visible) {
                return;
            }
            b.tvThinking.setText(m.thinking);
            boolean thinkingOnly = MessageEntity.STATUS_STREAMING.equals(m.status) && m.content.isEmpty();
            boolean expanded = thinkingOnly || expandedThinking.contains(m.id);
            b.tvThinking.setVisibility(expanded ? View.VISIBLE : View.GONE);
            b.llThinkingHeader.setOnClickListener(v -> {
                if (!expandedThinking.remove(m.id)) {
                    expandedThinking.add(m.id);
                }
                int position = getBindingAdapterPosition();
                if (position != RecyclerView.NO_POSITION) {
                    notifyItemChanged(position);
                }
            });
        }

        private void renderContent(String content) {
            List<MarkdownSplitter.Segment> segments = MarkdownSplitter.split(content);

            // Le premier segment, s'il est du texte, va dans tv_message ; le reste dans des vues ajoutées.
            int first = 0;
            if (!segments.isEmpty() && !segments.get(0).code) {
                b.tvMessage.setVisibility(View.VISIBLE);
                markwon.setMarkdown(b.tvMessage, segments.get(0).text);
                first = 1;
            } else {
                b.tvMessage.setText("");
                b.tvMessage.setVisibility(View.GONE);
            }

            int count = segments.size() - first;
            boolean sameShape = count == dynamicViews.size();
            for (int i = 0; sameShape && i < count; i++) {
                sameShape = isCodeView(dynamicViews.get(i)) == segments.get(first + i).code;
            }
            if (!sameShape) {
                for (View v : dynamicViews) {
                    b.llBubble.removeView(v);
                }
                dynamicViews.clear();
                for (int i = 0; i < count; i++) {
                    View v = segments.get(first + i).code ? createCodeView() : createTextView();
                    b.llBubble.addView(v);
                    dynamicViews.add(v);
                }
            }
            // Même forme qu'avant : on ne met à jour que les textes (pas de recréation à chaque jeton).
            for (int i = 0; i < count; i++) {
                updateView(dynamicViews.get(i), segments.get(first + i));
            }
        }

        private boolean isCodeView(View v) {
            return v.getTag() instanceof ViewCodeBlockBinding;
        }

        private View createTextView() {
            TextView tv = new TextView(context);
            tv.setTextAppearance(R.style.TextAppearance_OC_BodyLg);
            tv.setTextColor(ContextCompat.getColor(context, R.color.color_on_bubble_assistant));
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
            lp.topMargin = dp(8);
            tv.setLayoutParams(lp);
            return tv;
        }

        private View createCodeView() {
            ViewCodeBlockBinding code = ViewCodeBlockBinding.inflate(LayoutInflater.from(context), b.llBubble, false);
            code.getRoot().setTag(code);
            return code.getRoot();
        }

        private void updateView(View view, MarkdownSplitter.Segment segment) {
            if (view.getTag() instanceof ViewCodeBlockBinding) {
                ViewCodeBlockBinding code = (ViewCodeBlockBinding) view.getTag();
                code.tvCodeLanguage.setText(segment.language.isEmpty()
                        ? context.getString(R.string.code_label_default) : segment.language);
                code.tvCode.setText(segment.text);
                code.btnCopyCode.setOnClickListener(v -> listener.onCopyCode(segment.text));
            } else {
                markwon.setMarkdown((TextView) view, segment.text);
            }
        }
    }
}
