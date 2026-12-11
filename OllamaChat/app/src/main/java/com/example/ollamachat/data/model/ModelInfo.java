package com.example.ollamachat.data.model;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.List;

/** Un modèle installé sur le serveur Ollama (élément de GET /api/tags). */
public class ModelInfo {

    public String name = "";
    public long size;
    public String parameterSize = "";
    public String quantization = "";
    public List<String> capabilities = new ArrayList<>();

    public boolean supportsThinking() {
        return capabilities.contains("thinking");
    }

    public static ModelInfo fromJson(JSONObject json) {
        ModelInfo m = new ModelInfo();
        m.name = json.optString("name", "");
        m.size = json.optLong("size", 0L);
        JSONObject details = json.optJSONObject("details");
        if (details != null) {
            m.parameterSize = text(details, "parameter_size");
            m.quantization = text(details, "quantization_level");
        }
        JSONArray caps = json.optJSONArray("capabilities");
        if (caps != null) {
            for (int i = 0; i < caps.length(); i++) {
                m.capabilities.add(caps.optString(i, ""));
            }
        }
        return m;
    }

    private static String text(JSONObject o, String key) {
        return o.isNull(key) ? "" : o.optString(key, "");
    }
}
