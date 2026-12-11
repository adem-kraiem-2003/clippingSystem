package com.example.ollamachat.data.remote.dto;

import java.util.List;

/** Réponse de GET /api/tags : la liste des modèles installés. */
public class TagsResponse {

    public List<ModelInfo> models;
}
