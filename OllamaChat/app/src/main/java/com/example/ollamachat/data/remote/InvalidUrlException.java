package com.example.ollamachat.data.remote;

import java.io.IOException;

/** L'adresse du serveur saisie par l'utilisateur ne peut pas servir d'URL de base à Retrofit. */
public class InvalidUrlException extends IOException {

    public InvalidUrlException(String url, Throwable cause) {
        super("Adresse du serveur invalide : " + url, cause);
    }
}
