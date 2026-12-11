package com.example.ollamachat.data.auth;

import java.util.Locale;
import java.util.regex.Pattern;

/**
 * Règles de validation des formulaires d'inscription et de connexion (cahier des charges §5.5).
 * Classe pure, sans dépendance Android : testable sur la JVM.
 */
public final class Validators {

    public static final int NAME_MIN = 2;
    public static final int NAME_MAX = 40;
    public static final int PASSWORD_MIN = 8;

    private static final Pattern EMAIL = Pattern.compile(
            "^[A-Za-z0-9._%+\\-]+@[A-Za-z0-9\\-]+(\\.[A-Za-z0-9\\-]+)*\\.[A-Za-z]{2,}$");

    private Validators() {
    }

    /** 2 à 40 caractères après suppression des espaces autour. */
    public static boolean isDisplayNameValid(String name) {
        if (name == null) {
            return false;
        }
        int length = name.trim().length();
        return length >= NAME_MIN && length <= NAME_MAX;
    }

    public static boolean isEmailValid(String email) {
        return email != null && EMAIL.matcher(email.trim()).matches();
    }

    /** 8 caractères minimum, au moins une lettre et un chiffre. */
    public static boolean isPasswordValid(String password) {
        if (password == null || password.length() < PASSWORD_MIN) {
            return false;
        }
        boolean letter = false;
        boolean digit = false;
        for (int i = 0; i < password.length(); i++) {
            char c = password.charAt(i);
            if (Character.isLetter(c)) {
                letter = true;
            } else if (Character.isDigit(c)) {
                digit = true;
            }
        }
        return letter && digit;
    }

    /** E-mail comparé et stocké en minuscules, sans espaces autour (unicité insensible à la casse). */
    public static String normalizeEmail(String email) {
        return email == null ? "" : email.trim().toLowerCase(Locale.ROOT);
    }
}
