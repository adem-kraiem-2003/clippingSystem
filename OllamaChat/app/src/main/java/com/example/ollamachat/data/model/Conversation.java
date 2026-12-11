package com.example.ollamachat.data.model;

/**
 * Une conversation appartient à UN compte ({@code userId}). Le champ {@code lastMessage} n'est rempli que par la
 * liste de l'historique (aperçu du dernier message).
 */
public class Conversation {

    public long id;
    public long userId;
    public String title = "";
    /** Modèle utilisé pour cette conversation (modifiable depuis la puce du chat). */
    public String modelName = "";
    public long createdAt;
    public long updatedAt;
    /** Dernier message terminé ou interrompu, {@code null} pour une conversation vide. */
    public String lastMessage;
}
