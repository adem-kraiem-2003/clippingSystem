package com.example.ollamachat.data.model;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.List;

/** Un modèle installé sur le serveur Ollama (élément de la réponse de GET /api/tags). */
public class ModelInfo {

    public String name = "";
    public long size;
    /** Ex. « 4.2B » (vide si le serveur ne l'indique pas). */
    public String parameterSize = "";
    /** Ex. « Q4_K_M ». */
    public String quantization = "";
    /** Ex. ["completion", "vision", "tools", "thinking"] (selon la version d'Ollama). */
    public List<String> capabilities = new ArrayList<>();

    public boolean supportsThinking() {
        return capabilities.contains("thinking");
    }

    /** Construit un modèle à partir d'un élément du tableau « models » de /api/tags. */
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
