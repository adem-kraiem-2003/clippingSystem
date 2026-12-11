package com.example.ollamachat.data.repository;

import com.example.ollamachat.data.local.entity.MessageEntity;
import com.example.ollamachat.data.remote.dto.ChatMessage;

import java.util.ArrayList;
import java.util.List;

/**
 * Construit la liste de messages envoyée à /api/chat. L'API est SANS ÉTAT : il faut renvoyer l'historique
 * à chaque requête (RF-10). On garde les {@code maxMessages} derniers messages utiles, précédés du prompt système.
 */
public final class ChatContextBuilder {

    private ChatContextBuilder() {
    }

    public static List<ChatMessage> build(String systemPrompt, List<MessageEntity> history, int maxMessages) {
        List<ChatMessage> out = new ArrayList<>();
        if (systemPrompt != null && !systemPrompt.trim().isEmpty()) {
            out.add(new ChatMessage(MessageEntity.ROLE_SYSTEM, systemPrompt.trim()));
        }
        List<MessageEntity> usable = new ArrayList<>();
        for (MessageEntity m : history) {
            boolean skip = MessageEntity.ROLE_SYSTEM.equals(m.role)
                    || MessageEntity.STATUS_ERROR.equals(m.status)
                    || MessageEntity.STATUS_STREAMING.equals(m.status)
                    || m.content.trim().isEmpty();
            if (!skip) {
                usable.add(m);
            }
        }
        int from = Math.max(0, usable.size() - maxMessages);
        for (int i = from; i < usable.size(); i++) {
            MessageEntity m = usable.get(i);
            out.add(new ChatMessage(m.role, m.content)); // la « réflexion » n'est jamais renvoyée
        }
        return out;
    }
}
