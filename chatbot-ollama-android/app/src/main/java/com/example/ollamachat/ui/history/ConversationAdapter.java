package com.example.ollamachat.ui.history;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.recyclerview.widget.RecyclerView;

import com.example.ollamachat.R;
import com.example.ollamachat.data.model.Conversation;
import com.example.ollamachat.util.DateFormatter;

import java.util.ArrayList;
import java.util.List;

/** Lignes de l'historique : titre, aperçu du dernier message, date, menu ⋮ (renommer / supprimer). */
public class ConversationAdapter extends RecyclerView.Adapter<ConversationAdapter.Holder> {

    public interface Listener {
        void onClick(Conversation conversation);

        void onMore(View anchor, Conversation conversation);
    }

    private final Listener listener;
    private final List<Conversation> items = new ArrayList<>();

    public ConversationAdapter(Listener listener) {
        this.listener = listener;
    }

    public void setItems(List<Conversation> conversations) {
        items.clear();
        items.addAll(conversations);
        notifyDataSetChanged();
    }

    @Override
    public Holder onCreateViewHolder(ViewGroup parent, int viewType) {
        View row = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_conversation, parent, false);
        return new Holder(row);
    }

    @Override
    public void onBindViewHolder(Holder holder, int position) {
        final Conversation conversation = items.get(position);
        holder.title.setText(conversation.title);
        // Aperçu sur une ligne : retours à la ligne et espaces multiples ramenés à un seul espace.
        String preview = conversation.lastMessage == null
                ? "" : conversation.lastMessage.replaceAll("\\s+", " ").trim();
        holder.preview.setText(preview);
        holder.time.setText(DateFormatter.listLabel(holder.itemView.getContext(), conversation.updatedAt));
        holder.itemView.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                listener.onClick(conversation);
            }
        });
        holder.more.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                listener.onMore(v, conversation);
            }
        });
    }

    @Override
    public int getItemCount() {
        return items.size();
    }

    static final class Holder extends RecyclerView.ViewHolder {
        final TextView title;
        final TextView preview;
        final TextView time;
        final View more;

        Holder(View root) {
            super(root);
            title = root.findViewById(R.id.tv_title);
            preview = root.findViewById(R.id.tv_preview);
            time = root.findViewById(R.id.tv_time);
            more = root.findViewById(R.id.btn_more);
        }
    }
}
