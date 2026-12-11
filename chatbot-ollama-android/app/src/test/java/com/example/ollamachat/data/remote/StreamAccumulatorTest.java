package com.example.ollamachat.data.remote;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

/** Les lignes ci-dessous sont celles réellement renvoyées par Ollama 0.40.16 (voir docs/01_cahier_des_charges.md §7). */
public class StreamAccumulatorTest {

    private static String line(String content, String thinking, boolean done) {
        String message = "{\"role\":\"assistant\",\"content\":\"" + content + "\""
                + (thinking == null ? "" : ",\"thinking\":\"" + thinking + "\"") + "}";
        return "{\"model\":\"qwen3.5:4b\",\"created_at\":\"2026-11-20T19:19:35Z\",\"message\":" + message
                + ",\"done\":" + done + "}";
    }

    @Test
    public void plainStream_isAssembledInOrder() {
        StreamAccumulator acc = new StreamAccumulator();
        assertTrue(acc.feed(line("Hello", null, false)));
        assertTrue(acc.feed(line("!", null, false)));
        assertTrue(acc.feed(line(" How", null, false)));
        assertFalse("la ligne finale n'ajoute pas de texte", acc.feed(line("", null, true)));
        assertEquals("Hello! How", acc.content());
        assertEquals("", acc.thinking());
        assertTrue(acc.isDone());
        assertNull(acc.getError());
    }

    @Test
    public void thinkingModel_keepsReasoningApartFromTheAnswer() {
        StreamAccumulator acc = new StreamAccumulator();
        assertTrue(acc.feed(line("", "Thinking", false)));
        assertTrue(acc.feed(line("", " Process", false)));
        assertEquals("pendant la réflexion, la réponse est encore vide", "", acc.content());
        assertTrue(acc.feed(line("Bonjour", null, false)));
        assertEquals("Thinking Process", acc.thinking());
        assertEquals("Bonjour", acc.content());
    }

    @Test
    public void errorLine_isReportedAndEndsTheStream() {
        StreamAccumulator acc = new StreamAccumulator();
        assertFalse(acc.feed("{\"error\":\"model 'x' not found\"}"));
        assertEquals("model 'x' not found", acc.getError());
        assertTrue(acc.isDone());
    }

    @Test
    public void blankAndMalformedLinesAreIgnored() {
        StreamAccumulator acc = new StreamAccumulator();
        assertFalse(acc.feed(null));
        assertFalse(acc.feed(""));
        assertFalse(acc.feed("   "));
        assertFalse(acc.feed("{pas du json"));
        assertFalse(acc.feed("bonjour"));
        assertTrue(acc.feed(line("ok", null, false)));
        assertEquals("ok", acc.content());
        assertFalse(acc.isDone());
    }

    @Test
    public void escapedCharactersAreDecoded() {
        StreamAccumulator acc = new StreamAccumulator();
        acc.feed("{\"message\":{\"role\":\"assistant\",\"content\":\"ligne 1\\nligne \\\"2\\\" é\"},\"done\":false}");
        assertEquals("ligne 1\nligne \"2\" é", acc.content());
    }
}
