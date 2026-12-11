package com.example.ollamachat.data.local;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;

/** Ligne de l'historique : une conversation + son dernier message (résultat de ConversationDao.observeAll). */
public class ConversationPreview {

    public long id;

    @NonNull
    public String title = "";

    @NonNull
    public String modelName = "";

    public long updatedAt;

    /** Dernier message terminé ou interrompu, {@code null} si la conversation est vide. */
    @Nullable
    public String lastMessage;
}
