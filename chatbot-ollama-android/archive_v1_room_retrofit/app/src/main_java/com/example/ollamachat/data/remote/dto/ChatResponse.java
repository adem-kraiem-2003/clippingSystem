package com.example.ollamachat.data.remote.dto;

import com.google.gson.annotations.SerializedName;

/**
 * Une ligne du flux NDJSON de /api/chat. Avec {@code stream:true}, chaque ligne porte un petit morceau de
 * texte ({@code message.content}) ; la dernière a {@code done:true}. Une ligne {@code {"error":"…"}} peut aussi arriver.
 */
public class ChatResponse {

    public String model;

    @SerializedName("created_at")
    public String createdAt;

    public ChatMessage message;
    public boolean done;

    @SerializedName("done_reason")
    public String doneReason;

    @SerializedName("total_duration")
    public Long totalDuration;

    @SerializedName("eval_count")
    public Integer evalCount;

    public String error;
}
