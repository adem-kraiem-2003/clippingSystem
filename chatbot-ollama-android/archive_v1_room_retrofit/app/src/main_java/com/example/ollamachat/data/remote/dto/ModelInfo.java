package com.example.ollamachat.data.remote.dto;

import com.google.gson.annotations.SerializedName;

import java.util.List;

/** Un modèle installé sur le serveur (élément de /api/tags). */
public class ModelInfo {

    public String name;
    public String model;
    public long size;

    @SerializedName("modified_at")
    public String modifiedAt;

    public ModelDetails details;

    /** Ex. ["completion", "vision", "tools", "thinking"] (présent selon la version d'Ollama). */
    public List<String> capabilities;

    public boolean supportsThinking() {
        return capabilities != null && capabilities.contains("thinking");
    }
}
