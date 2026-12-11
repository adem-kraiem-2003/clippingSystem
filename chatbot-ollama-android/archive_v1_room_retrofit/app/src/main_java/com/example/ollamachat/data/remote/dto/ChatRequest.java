package com.example.ollamachat.data.remote.dto;

import java.util.List;

/**
 * Corps de POST /api/chat. Gson n'écrit pas les champs {@code null} : {@code think} n'est donc envoyé
 * que s'il est défini (false = pas de réflexion ; true = réflexion, seulement pour un modèle qui la gère).
 */
public class ChatRequest {

    public String model;
    public List<ChatMessage> messages;
    public boolean stream = true;
    public Boolean think;
    public ChatOptions options;
}
