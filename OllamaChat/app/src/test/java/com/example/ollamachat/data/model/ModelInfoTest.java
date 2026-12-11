package com.example.ollamachat.data.model;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.json.JSONObject;
import org.junit.Test;

/** Les JSON ci-dessous sont des extraits réels de GET /api/tags (Ollama 0.40.16, machine de développement). */
public class ModelInfoTest {

    private static final String QWEN35 = "{\"name\":\"qwen3.5:4b\",\"model\":\"qwen3.5:4b\","
            + "\"modified_at\":\"2026-10-23T14:35:37.6671131+01:00\",\"size\":3324173934,"
            + "\"details\":{\"parent_model\":\"model.gguf\",\"format\":\"gguf\",\"family\":\"qwen35\","
            + "\"parameter_size\":\"4.2B\",\"quantization_level\":\"Q4_K_M\"},"
            + "\"capabilities\":[\"completion\",\"vision\",\"tools\",\"thinking\"]}";

    @Test
    public void parsesARealThinkingModel() throws Exception {
        ModelInfo m = ModelInfo.fromJson(new JSONObject(QWEN35));
        assertEquals("qwen3.5:4b", m.name);
        assertEquals(3324173934L, m.size);
        assertEquals("4.2B", m.parameterSize);
        assertEquals("Q4_K_M", m.quantization);
        assertTrue(m.supportsThinking());
    }

    @Test
    public void missingDetailsAndCapabilitiesAreTolerated() throws Exception {
        ModelInfo m = ModelInfo.fromJson(new JSONObject("{\"name\":\"qwen2.5-coder:7b\",\"size\":4683087561}"));
        assertEquals("qwen2.5-coder:7b", m.name);
        assertEquals("", m.parameterSize);
        assertEquals("", m.quantization);
        assertFalse(m.supportsThinking());
    }
}
