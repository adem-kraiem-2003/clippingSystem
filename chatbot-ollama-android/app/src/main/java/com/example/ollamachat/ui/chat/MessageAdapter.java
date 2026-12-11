package com.example.ollamachat.ui.chat;

import android.animation.Animator;
import android.animation.AnimatorInflater;
import android.content.Context;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.core.content.ContextCompat;
import androidx.recyclerview.widget.RecyclerView;

import com.example.ollamachat.R;
import com.example.ollamachat.data.model.ChatMessage;
import com.example.ollamachat.util.DateFormatter;
import com.example.ollamachat.util.MarkdownSplitter;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Liste des messages du chat : séparateurs de jour, bulles utilisateur / assistant, bulle d'erreur,
 * indicateur « l'assistant écrit… ». Le texte de l'assistant est affiché en texte brut ; les blocs de code
 * (```) ont leur propre vue avec le bouton Copier.
 */
public class MessageAdapter extends RecyclerView.Adapter<RecyclerView.ViewHolder> {

    public interface Listener {
        /** Bouton « Réessayer » d'une bulle d'erreur. */
        void onRetry(long messageId);

        /** Appui long sur une bulle (menu « Copier le message »). */
        void onMessageLongClick(View anchor, ChatMessage message);

        /** Bouton « Copier » d'un bloc de code. */
        void onCopyCode(String code);
    }

    private static final int TYPE_DATE = 0;
    private static final int TYPE_USER = 1;
    private static final int TYPE_ASSISTANT = 2;
    private static final int TYPE_ERROR = 3;
    private static final int TYPE_TYPING = 4;

    /** Un élément affiché : séparateur de jour ou message. */
    private static final class Item {
        final int type;
        final long id;
        final ChatMessage message;
        final String label;
        /** Dernier message de la liste (le bouton Réessayer n'a de sens que sur celui-là). */
        final boolean last;

        Item(int type, long id, ChatMessage message, String label, boolean last) {
            this.type = type;
            this.id = id;
            this.message = message;
            this.label = label;
            this.last = last;
        }
    }

    /** Vues d'un bloc de code, gardées dans le tag de la vue pour ne pas les rechercher à chaque mise à jour. */
    private static final class CodeViews {
        final TextView language;
        final TextView code;
        final View copyButton;

        CodeViews(View root) {
            language = root.findViewById(R.id.tv_code_language);
            code = root.findViewById(R.id.tv_code);
            copyButton = root.findViewById(R.id.btn_copy_code);
        }
    }

    private final Context context;
    private final Listener listener;
    private final List<Item> items = new ArrayList<>();
    private final Set<Long> expandedThinking = new HashSet<>();
    private List<ChatMessage> lastMessages = new ArrayList<>();
    private boolean showThinking;

    public MessageAdapter(Context context, Listener listener) {
        this.context = context;
        this.listener = listener;
    }

    /** Affiche (ou non) la « réflexion » des modèles qui réfléchissent. */
    public void setShowThinking(boolean show) {
        if (showThinking == show) {
            return;
        }
        showThinking = show;
        setMessages(lastMessages);
        notifyDataSetChanged();
    }

    /**
     * Remplace la liste affichée. Pendant le streaming seul le dernier message change : on ne rafraîchit alors
     * que celui-là (sinon toute la liste).
     */
    public void setMessages(List<ChatMessage> messages) {
        setMessages(messages, false);
    }

    /**
     * @param animateAdditions {@code true} pendant une conversation : les lignes ajoutées à la fin (nouveau
     *                         message, réponse qui commence) sont signalées avec {@code notifyItemRangeInserted},
     *                         et la RecyclerView les fait apparaître en fondu (son ItemAnimator) pendant que les
     *                         anciennes remontent. {@code false} à l'ouverture d'une conversation : tout s'affiche
     *                         d'un coup ({@code notifyDataSetChanged}).
     */
    public void setMessages(List<ChatMessage> messages, boolean animateAdditions) {
        lastMessages = messages;
        List<Item> old = new ArrayList<>(items);
        List<Item> fresh = buildItems(messages);
        items.clear();
        items.addAll(fresh);

        if (fresh.size() == old.size() && sameRows(old, fresh, fresh.size())) {
            // Mêmes lignes : pendant le streaming seul le texte (ou le type : « écrit… » → bulle) change.
            for (int i = 0; i < fresh.size(); i++) {
                if (old.get(i).type != fresh.get(i).type || i == fresh.size() - 1) {
                    notifyItemChanged(i);
                }
            }
        } else if (animateAdditions && fresh.size() > old.size() && sameRows(old, fresh, old.size())) {
            // Lignes ajoutées à la fin : l'ancienne dernière ligne n'est plus « la dernière ».
            if (!old.isEmpty()) {
                notifyItemChanged(old.size() - 1);
            }
            notifyItemRangeInserted(old.size(), fresh.size() - old.size());
        } else {
            notifyDataSetChanged();
        }
    }

    /** Les {@code count} premières lignes sont-elles les mêmes (même identifiant) dans les deux listes ? */
    private static boolean sameRows(List<Item> a, List<Item> b, int count) {
        for (int i = 0; i < count; i++) {
            if (a.get(i).id != b.get(i).id) {
                return false;
            }
        }
        return true;
    }

    private List<Item> buildItems(List<ChatMessage> messages) {
        List<Item> result = new ArrayList<>();
        long currentDay = -1;
        for (int i = 0; i < messages.size(); i++) {
            ChatMessage m = messages.get(i);
            if (ChatMessage.ROLE_SYSTEM.equals(m.role)) {
                continue;
            }
            long day = DateFormatter.startOfDay(m.createdAt);
            if (day != currentDay) {
                result.add(new Item(TYPE_DATE, -day, null, DateFormatter.dayLabel(context, m.createdAt), false));
                currentDay = day;
            }
            result.add(new Item(typeOf(m), m.id, m, null, i == messages.size() - 1));
        }
        return result;
    }

    private int typeOf(ChatMessage m) {
        if (ChatMessage.ROLE_USER.equals(m.role)) {
            return TYPE_USER;
        }
        if (ChatMessage.STATUS_ERROR.equals(m.status)) {
            return TYPE_ERROR;
        }
        boolean visibleThinking = showThinking && m.thinking != null && !m.thinking.isEmpty();
        boolean waiting = ChatMessage.STATUS_STREAMING.equals(m.status) && m.content.isEmpty() && !visibleThinking;
        return waiting ? TYPE_TYPING : TYPE_ASSISTANT;
    }

    @Override
    public int getItemCount() {
        return items.size();
    }

    @Override
    public int getItemViewType(int position) {
        return items.get(position).type;
    }

    @Override
    public RecyclerView.ViewHolder onCreateViewHolder(ViewGroup parent, int viewType) {
        LayoutInflater inflater = LayoutInflater.from(parent.getContext());
        switch (viewType) {
            case TYPE_DATE:
                return new DateHolder(inflater.inflate(R.layout.item_date_separator, parent, false));
            case TYPE_USER:
                return new UserHolder(inflater.inflate(R.layout.item_message_user, parent, false));
            case TYPE_ERROR:
                return new ErrorHolder(inflater.inflate(R.layout.item_message_error, parent, false));
            case TYPE_TYPING:
                return new TypingHolder(inflater.inflate(R.layout.item_message_typing, parent, false));
            default:
                return new AssistantHolder(inflater.inflate(R.layout.item_message_assistant, parent, false));
        }
    }

    @Override
    public void onBindViewHolder(RecyclerView.ViewHolder holder, int position) {
        ((BaseHolder) holder).bind(items.get(position));
    }

    @Override
    public void onViewAttachedToWindow(RecyclerView.ViewHolder holder) {
        super.onViewAttachedToWindow(holder);
        if (holder instanceof TypingHolder) {
            ((TypingHolder) holder).startAnimation();
        }
    }

    @Override
    public void onViewDetachedFromWindow(RecyclerView.ViewHolder holder) {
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
        BaseHolder(View root) {
            super(root);
        }

        abstract void bind(Item item);
    }

    private final class DateHolder extends BaseHolder {
        private final TextView date;

        DateHolder(View root) {
            super(root);
            date = root.findViewById(R.id.tv_date);
        }

        @Override
        void bind(Item item) {
            date.setText(item.label);
        }
    }

    private final class UserHolder extends BaseHolder {
        private final TextView message;
        private final TextView time;

        UserHolder(View root) {
            super(root);
            message = root.findViewById(R.id.tv_message);
            time = root.findViewById(R.id.tv_time);
        }

        @Override
        void bind(Item item) {
            final ChatMessage m = item.message;
            message.setText(m.content);
            time.setText(DateFormatter.time(m.createdAt));
            View.OnLongClickListener longClick = new View.OnLongClickListener() {
                @Override
                public boolean onLongClick(View v) {
                    listener.onMessageLongClick(message, m);
                    return true;
                }
            };
            message.setOnLongClickListener(longClick);
            itemView.setOnLongClickListener(longClick);
        }
    }

    private final class ErrorHolder extends BaseHolder {
        private final TextView errorMessage;
        private final TextView time;
        private final View retryButton;

        ErrorHolder(View root) {
            super(root);
            errorMessage = root.findViewById(R.id.tv_error_message);
            time = root.findViewById(R.id.tv_time);
            retryButton = root.findViewById(R.id.btn_retry);
        }

        @Override
        void bind(Item item) {
            final ChatMessage m = item.message;
            errorMessage.setText(m.content);
            time.setText(DateFormatter.time(m.createdAt));
            retryButton.setVisibility(item.last ? View.VISIBLE : View.GONE);
            retryButton.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    listener.onRetry(m.id);
                }
            });
        }
    }

    private final class TypingHolder extends BaseHolder {
        private final View[] dots = new View[3];
        private final List<Animator> animators = new ArrayList<>();

        TypingHolder(View root) {
            super(root);
            dots[0] = root.findViewById(R.id.dot_1);
            dots[1] = root.findViewById(R.id.dot_2);
            dots[2] = root.findViewById(R.id.dot_3);
        }

        @Override
        void bind(Item item) {
            // Rien à remplir : seule l'animation compte (démarrée quand la vue est attachée à l'écran).
        }

        void startAnimation() {
            stopAnimation();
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
            for (View dot : dots) {
                dot.setAlpha(1f);
            }
        }
    }

    private final class AssistantHolder extends BaseHolder {
        private final LinearLayout bubble;
        private final View thinkingBox;
        private final View thinkingHeader;
        private final TextView thinkingText;
        private final TextView message;
        private final TextView time;
        /** Vues ajoutées sous tv_message : segments de texte suivants et blocs de code. */
        private final List<View> dynamicViews = new ArrayList<>();

        AssistantHolder(View root) {
            super(root);
            bubble = root.findViewById(R.id.ll_bubble);
            thinkingBox = root.findViewById(R.id.ll_thinking);
            thinkingHeader = root.findViewById(R.id.ll_thinking_header);
            thinkingText = root.findViewById(R.id.tv_thinking);
            message = root.findViewById(R.id.tv_message);
            time = root.findViewById(R.id.tv_time);
        }

        @Override
        void bind(Item item) {
            final ChatMessage m = item.message;
            bindThinking(m);
            renderContent(m.content);
            time.setText(DateFormatter.time(m.createdAt));
            time.setVisibility(ChatMessage.STATUS_STREAMING.equals(m.status) ? View.GONE : View.VISIBLE);

            View.OnLongClickListener longClick = new View.OnLongClickListener() {
                @Override
                public boolean onLongClick(View v) {
                    listener.onMessageLongClick(bubble, m);
                    return true;
                }
            };
            bubble.setOnLongClickListener(longClick);
            itemView.setOnLongClickListener(longClick);
        }

        private void bindThinking(final ChatMessage m) {
            boolean visible = showThinking && m.thinking != null && !m.thinking.isEmpty();
            thinkingBox.setVisibility(visible ? View.VISIBLE : View.GONE);
            if (!visible) {
                return;
            }
            thinkingText.setText(m.thinking);
            boolean thinkingOnly = ChatMessage.STATUS_STREAMING.equals(m.status) && m.content.isEmpty();
            boolean expanded = thinkingOnly || expandedThinking.contains(m.id);
            thinkingText.setVisibility(expanded ? View.VISIBLE : View.GONE);
            thinkingHeader.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (!expandedThinking.remove(m.id)) {
                        expandedThinking.add(m.id);
                    }
                    int position = getAdapterPosition();
                    if (position != RecyclerView.NO_POSITION) {
                        notifyItemChanged(position);
                    }
                }
            });
        }

        private void renderContent(String content) {
            List<MarkdownSplitter.Segment> segments = MarkdownSplitter.split(content);

            // Le premier segment, s'il est du texte, va dans tv_message ; le reste dans des vues ajoutées.
            int first = 0;
            if (!segments.isEmpty() && !segments.get(0).code) {
                message.setVisibility(View.VISIBLE);
                message.setText(segments.get(0).text);
                first = 1;
            } else {
                message.setText("");
                message.setVisibility(View.GONE);
            }

            int count = segments.size() - first;
            boolean sameShape = count == dynamicViews.size();
            for (int i = 0; sameShape && i < count; i++) {
                sameShape = isCodeView(dynamicViews.get(i)) == segments.get(first + i).code;
            }
            if (!sameShape) {
                for (View v : dynamicViews) {
                    bubble.removeView(v);
                }
                dynamicViews.clear();
                for (int i = 0; i < count; i++) {
                    View v = segments.get(first + i).code ? createCodeView() : createTextView();
                    bubble.addView(v);
                    dynamicViews.add(v);
                }
            }
            // Même forme qu'avant : on ne met à jour que les textes (pas de recréation à chaque morceau reçu).
            for (int i = 0; i < count; i++) {
                updateView(dynamicViews.get(i), segments.get(first + i));
            }
        }

        private boolean isCodeView(View v) {
            return v.getTag() instanceof CodeViews;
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
            View root = LayoutInflater.from(context).inflate(R.layout.view_code_block, bubble, false);
            root.setTag(new CodeViews(root));
            return root;
        }

        private void updateView(View view, final MarkdownSplitter.Segment segment) {
            if (view.getTag() instanceof CodeViews) {
                CodeViews code = (CodeViews) view.getTag();
                code.language.setText(segment.language.isEmpty()
                        ? context.getString(R.string.code_label_default) : segment.language);
                code.code.setText(segment.text);
                code.copyButton.setOnClickListener(new View.OnClickListener() {
                    @Override
                    public void onClick(View v) {
                        listener.onCopyCode(segment.text);
                    }
                });
            } else {
                ((TextView) view).setText(segment.text);
            }
        }
    }
}
