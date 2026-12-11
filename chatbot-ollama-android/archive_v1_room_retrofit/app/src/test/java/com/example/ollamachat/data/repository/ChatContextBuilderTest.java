package com.example.ollamachat.data.repository;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

import com.example.ollamachat.data.local.entity.MessageEntity;
import com.example.ollamachat.data.remote.dto.ChatMessage;

import org.junit.Test;

import java.util.ArrayList;
import java.util.List;

public class ChatContextBuilderTest {

    private static MessageEntity msg(String role, String content, String status) {
        return MessageEntity.create(1L, role, content, status);
    }

    @Test
    public void systemPromptComesFirst() {
        List<MessageEntity> history = new ArrayList<>();
        history.add(msg("user", "Bonjour", MessageEntity.STATUS_COMPLETE));
        List<ChatMessage> out = ChatContextBuilder.build("  Sois bref.  ", history, 20);
        assertEquals(2, out.size());
        assertEquals("system", out.get(0).role);
        assertEquals("Sois bref.", out.get(0).content);
        assertEquals("user", out.get(1).role);
    }

    @Test
    public void emptySystemPromptIsNotSent() {
        List<MessageEntity> history = new ArrayList<>();
        history.add(msg("user", "Bonjour", MessageEntity.STATUS_COMPLETE));
        assertEquals(1, ChatContextBuilder.build("", history, 20).size());
        assertEquals(1, ChatContextBuilder.build(null, history, 20).size());
    }

    @Test
    public void errorsStreamingAndEmptyMessagesAreSkipped() {
        List<MessageEntity> history = new ArrayList<>();
        history.add(msg("user", "Q1", MessageEntity.STATUS_COMPLETE));
        history.add(msg("assistant", "Serveur injoignable", MessageEntity.STATUS_ERROR));
        history.add(msg("user", "Q2", MessageEntity.STATUS_COMPLETE));
        history.add(msg("assistant", "", MessageEntity.STATUS_STREAMING));
        List<ChatMessage> out = ChatContextBuilder.build(null, history, 20);
        assertEquals(2, out.size());
        assertEquals("Q1", out.get(0).content);
        assertEquals("Q2", out.get(1).content);
    }

    @Test
    public void stoppedAnswersAreKept() {
        List<MessageEntity> history = new ArrayList<>();
        history.add(msg("user", "Q", MessageEntity.STATUS_COMPLETE));
        history.add(msg("assistant", "Début de réponse", MessageEntity.STATUS_STOPPED));
        assertEquals(2, ChatContextBuilder.build(null, history, 20).size());
    }

    @Test
    public void onlyTheLastMessagesAreKept() {
        List<MessageEntity> history = new ArrayList<>();
        for (int i = 1; i <= 5; i++) {
            history.add(msg("user", "Q" + i, MessageEntity.STATUS_COMPLETE));
        }
        List<ChatMessage> out = ChatContextBuilder.build("système", history, 2);
        assertEquals(3, out.size());
        assertEquals("système", out.get(0).content);
        assertEquals("Q4", out.get(1).content);
        assertEquals("Q5", out.get(2).content);
    }

    @Test
    public void reasoningIsNeverSentBack() {
        MessageEntity answer = msg("assistant", "Réponse", MessageEntity.STATUS_COMPLETE);
        answer.thinking = "longue réflexion";
        List<MessageEntity> history = new ArrayList<>();
        history.add(answer);
        assertNull(ChatContextBuilder.build(null, history, 20).get(0).thinking);
    }
}
