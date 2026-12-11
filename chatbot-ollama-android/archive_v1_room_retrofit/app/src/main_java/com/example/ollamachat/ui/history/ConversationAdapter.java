package com.example.ollamachat.ui.history;

import android.content.Context;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.DiffUtil;
import androidx.recyclerview.widget.ListAdapter;
import androidx.recyclerview.widget.RecyclerView;

import com.example.ollamachat.data.local.ConversationPreview;
import com.example.ollamachat.databinding.ItemConversationBinding;
import com.example.ollamachat.util.DateFormatter;

import java.util.Objects;

/** Lignes de l'historique : titre, aperçu du dernier message, date, menu ⋮ (renommer / supprimer). */
public class ConversationAdapter extends ListAdapter<ConversationPreview, ConversationAdapter.Holder> {

    public interface Listener {
        void onClick(@NonNull ConversationPreview conversation);

        void onMore(@NonNull View anchor, @NonNull ConversationPreview conversation);
    }

    private static final DiffUtil.ItemCallback<ConversationPreview> DIFF =
            new DiffUtil.ItemCallback<ConversationPreview>() {
                @Override
                public boolean areItemsTheSame(@NonNull ConversationPreview a, @NonNull ConversationPreview b) {
                    return a.id == b.id;
                }

                @Override
                public boolean areContentsTheSame(@NonNull ConversationPreview a, @NonNull ConversationPreview b) {
                    return a.title.equals(b.title)
                            && Objects.equals(a.lastMessage, b.lastMessage)
                            && a.updatedAt == b.updatedAt;
                }
            };

    private final Listener listener;

    public ConversationAdapter(@NonNull Listener listener) {
        super(DIFF);
        this.listener = listener;
    }

    @NonNull
    @Override
    public Holder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        return new Holder(ItemConversationBinding.inflate(LayoutInflater.from(parent.getContext()), parent, false));
    }

    @Override
    public void onBindViewHolder(@NonNull Holder holder, int position) {
        holder.bind(getItem(position), listener);
    }

    static final class Holder extends RecyclerView.ViewHolder {
        private final ItemConversationBinding b;

        Holder(ItemConversationBinding binding) {
            super(binding.getRoot());
            this.b = binding;
        }

        void bind(final ConversationPreview conversation, final Listener listener) {
            Context context = b.getRoot().getContext();
            b.tvTitle.setText(conversation.title);
            // Aperçu sur une ligne : retours à la ligne et espaces multiples ramenés à un seul espace.
            String preview = conversation.lastMessage == null
                    ? "" : conversation.lastMessage.replaceAll("\\s+", " ").trim();
            b.tvPreview.setText(preview);
            b.tvTime.setText(DateFormatter.listLabel(context, conversation.updatedAt));
            b.getRoot().setOnClickListener(v -> listener.onClick(conversation));
            b.btnMore.setOnClickListener(v -> listener.onMore(v, conversation));
        }
    }
}
