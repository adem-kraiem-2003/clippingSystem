package com.example.ollamachat.data.model;

/**
 * Compte utilisateur local. Le mot de passe n'est JAMAIS stocké en clair : seulement son empreinte PBKDF2
 * ({@code passwordHash}) et le sel aléatoire ({@code salt}), tous deux en Base64.
 */
public class User {

    public long id;
    public String displayName = "";
    /** Toujours en minuscules (voir Validators.normalizeEmail). */
    public String email = "";
    public String passwordHash = "";
    public String salt = "";
    public long createdAt;
}
