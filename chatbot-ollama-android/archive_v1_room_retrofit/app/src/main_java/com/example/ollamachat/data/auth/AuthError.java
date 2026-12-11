package com.example.ollamachat.data.auth;

public enum AuthError {
    /** Inscription : cette adresse e-mail a déjà un compte. */
    EMAIL_TAKEN,
    /** Connexion : e-mail inconnu OU mot de passe faux (volontairement indiscernables). */
    INVALID_CREDENTIALS,
    UNKNOWN
}
