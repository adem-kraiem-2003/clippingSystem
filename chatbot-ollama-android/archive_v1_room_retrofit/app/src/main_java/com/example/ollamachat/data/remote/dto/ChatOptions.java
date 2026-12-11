package com.example.ollamachat.data.remote.dto;

/** Réglages de génération envoyés dans « options » (seule la température est exposée dans l'application). */
public class ChatOptions {

    public Double temperature;

    public ChatOptions() {
    }

    public ChatOptions(Double temperature) {
        this.temperature = temperature;
    }
}
