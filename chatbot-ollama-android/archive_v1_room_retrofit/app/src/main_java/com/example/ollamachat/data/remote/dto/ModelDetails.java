package com.example.ollamachat.data.remote.dto;

import com.google.gson.annotations.SerializedName;

/** Bloc « details » d'un modèle dans /api/tags. */
public class ModelDetails {

    @SerializedName("parameter_size")
    public String parameterSize;

    @SerializedName("quantization_level")
    public String quantizationLevel;

    public String family;
}
