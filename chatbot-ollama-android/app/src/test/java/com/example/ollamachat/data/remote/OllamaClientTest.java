package com.example.ollamachat.data.remote;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import com.example.ollamachat.data.model.ChatMessage;

import org.json.JSONArray;
import org.json.JSONObject;
import org.junit.Test;

import java.util.ArrayList;
import java.util.List;

public class OllamaClientTest {

    private static List<ChatMessage> sample() {
        List<ChatMessage> messages = new ArrayList<>();
        messages.add(new ChatMessage("system", "Sois bref."));
        messages.add(new ChatMessage("user", "Bonjour \"Alex\" é\nligne 2"));
        return messages;
    }

    @Test
    public void body_hasTheFieldsOllamaExpects() throws Exception {
        JSONObject body = new JSONObject(OllamaClient.buildChatBody("qwen3.5:4b", sample(), 0.7, Boolean.FALSE));
        assertEquals("qwen3.5:4b", body.getString("model"));
        assertTrue(body.getBoolean("stream"));
        assertFalse("think:false demandé", body.getBoolean("think"));
        assertEquals(0.7, body.getJSONObject("options").getDouble("temperature"), 1e-9);

        JSONArray messages = body.getJSONArray("messages");
        assertEquals(2, messages.length());
        assertEquals("system", messages.getJSONObject(0).getString("role"));
        assertEquals("Sois bref.", messages.getJSONObject(0).getString("content"));
        assertEquals("user", messages.getJSONObject(1).getString("role"));
    }

    @Test
    public void body_escapesQuotesAndNewlinesCorrectly() throws Exception {
        JSONObject body = new JSONObject(OllamaClient.buildChatBody("m", sample(), 0.7, null));
        assertEquals("Bonjour \"Alex\" é\nligne 2",
                body.getJSONArray("messages").getJSONObject(1).getString("content"));
    }

    @Test
    public void body_omitsThinkWhenNull() throws Exception {
        JSONObject body = new JSONObject(OllamaClient.buildChatBody("m", sample(), 0.7, null));
        assertFalse(body.has("think"));
    }

    @Test
    public void body_canAskForThinking() throws Exception {
        JSONObject body = new JSONObject(OllamaClient.buildChatBody("m", sample(), 0.7, Boolean.TRUE));
        assertTrue(body.getBoolean("think"));
    }
}
