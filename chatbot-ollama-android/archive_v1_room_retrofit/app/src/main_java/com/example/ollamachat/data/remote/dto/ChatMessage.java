package com.example.ollamachat.data.remote.dto;

/**
 * Un message de la conversation, tel qu'envoyé à / reçu d'Ollama.
 * {@code thinking} n'existe que dans les réponses des modèles qui réfléchissent (qwen3.5…) ; on ne le renvoie jamais.
 */
public class ChatMessage {

    public String role;
    public String content;
    public String thinking;

    public ChatMessage() {
    }

    public ChatMessage(String role, String content) {
        this.role = role;
        this.content = content;
    }
}
