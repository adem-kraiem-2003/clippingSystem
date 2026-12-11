package com.example.ollamachat.data.auth;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.security.spec.InvalidKeySpecException;
import java.util.Base64;

import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;

/**
 * Hachage des mots de passe : sel aléatoire de 16 octets + PBKDF2-HMAC-SHA256, clé de 256 bits.
 *
 * <p>120 000 itérations : compromis de TP pour que la connexion reste rapide sur un téléphone modeste.
 * L'OWASP recommande davantage (600 000) ; à signaler dans le rapport. Ce calcul coûte quelques centaines de
 * millisecondes : toujours l'appeler hors du fil principal. Classe pure (testable sur la JVM).</p>
 */
public final class PasswordHasher {

    public static final int ITERATIONS = 120_000;

    private static final String ALGORITHM = "PBKDF2WithHmacSHA256";
    private static final int SALT_BYTES = 16;
    private static final int KEY_BITS = 256;

    /** Empreinte + sel, en Base64, tels que stockés dans la table users. */
    public static final class Hash {
        public final String hash;
        public final String salt;

        Hash(String hash, String salt) {
            this.hash = hash;
            this.salt = salt;
        }
    }

    private PasswordHasher() {
    }

    public static Hash hash(String password) {
        byte[] salt = new byte[SALT_BYTES];
        new SecureRandom().nextBytes(salt);
        byte[] key = derive(password, salt);
        return new Hash(Base64.getEncoder().encodeToString(key), Base64.getEncoder().encodeToString(salt));
    }

    /** Compare en temps constant (MessageDigest.isEqual) pour ne rien révéler par la durée du calcul. */
    public static boolean verify(String password, String saltBase64, String hashBase64) {
        try {
            byte[] salt = Base64.getDecoder().decode(saltBase64);
            byte[] expected = Base64.getDecoder().decode(hashBase64);
            return MessageDigest.isEqual(expected, derive(password, salt));
        } catch (IllegalArgumentException invalidBase64) {
            return false;
        }
    }

    private static byte[] derive(String password, byte[] salt) {
        PBEKeySpec spec = new PBEKeySpec(password.toCharArray(), salt, ITERATIONS, KEY_BITS);
        try {
            return SecretKeyFactory.getInstance(ALGORITHM).generateSecret(spec).getEncoded();
        } catch (NoSuchAlgorithmException | InvalidKeySpecException e) {
            throw new IllegalStateException("PBKDF2 indisponible sur cet appareil", e);
        } finally {
            spec.clearPassword();
        }
    }
}
