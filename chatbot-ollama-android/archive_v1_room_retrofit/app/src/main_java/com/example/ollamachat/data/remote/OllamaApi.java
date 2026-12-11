package com.example.ollamachat.data.remote;

import com.example.ollamachat.data.remote.dto.ChatRequest;
import com.example.ollamachat.data.remote.dto.TagsResponse;
import com.example.ollamachat.data.remote.dto.VersionResponse;

import okhttp3.ResponseBody;
import retrofit2.Call;
import retrofit2.http.Body;
import retrofit2.http.GET;
import retrofit2.http.POST;
import retrofit2.http.Streaming;

/** Les trois points d'accès de l'API Ollama utilisés par l'application. */
public interface OllamaApi {

    /** Test de connexion : {"version":"0.40.16"}. */
    @GET("api/version")
    Call<VersionResponse> version();

    /** Liste des modèles installés. */
    @GET("api/tags")
    Call<TagsResponse> tags();

    /**
     * Chat. {@code @Streaming} : Retrofit ne charge pas toute la réponse en mémoire, on lit le flux ligne
     * par ligne pendant que le modèle écrit.
     */
    @Streaming
    @POST("api/chat")
    Call<ResponseBody> chat(@Body ChatRequest request);
}
