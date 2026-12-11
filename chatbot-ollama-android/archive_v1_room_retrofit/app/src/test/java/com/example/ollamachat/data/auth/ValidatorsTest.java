package com.example.ollamachat.data.auth;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class ValidatorsTest {

    @Test
    public void displayName_acceptsTwoToFortyCharacters() {
        assertTrue(Validators.isDisplayNameValid("Al"));
        assertTrue(Validators.isDisplayNameValid("Alex Martin"));
        assertTrue(Validators.isDisplayNameValid(repeat('a', 40)));
        assertTrue("les espaces autour ne comptent pas", Validators.isDisplayNameValid("  Al  "));
    }

    @Test
    public void displayName_rejectsTooShortOrTooLong() {
        assertFalse(Validators.isDisplayNameValid(null));
        assertFalse(Validators.isDisplayNameValid(""));
        assertFalse(Validators.isDisplayNameValid("A"));
        assertFalse(Validators.isDisplayNameValid("   A   "));
        assertFalse(Validators.isDisplayNameValid(repeat('a', 41)));
    }

    @Test
    public void email_acceptsCommonAddresses() {
        assertTrue(Validators.isEmailValid("alex.martin@exemple.com"));
        assertTrue(Validators.isEmailValid("a+tag@sous.domaine.fr"));
        assertTrue(Validators.isEmailValid("a@b.co"));
        assertTrue(Validators.isEmailValid("  alex@exemple.fr  "));
    }

    @Test
    public void email_rejectsMalformedAddresses() {
        assertFalse(Validators.isEmailValid(null));
        assertFalse(Validators.isEmailValid(""));
        assertFalse(Validators.isEmailValid("alex"));
        assertFalse(Validators.isEmailValid("alex@"));
        assertFalse(Validators.isEmailValid("@exemple.com"));
        assertFalse(Validators.isEmailValid("alex@exemple"));
        assertFalse(Validators.isEmailValid("alex @exemple.com"));
        assertFalse(Validators.isEmailValid("alex@exemple.c"));
    }

    @Test
    public void password_needsEightCharactersOneLetterOneDigit() {
        assertTrue(Validators.isPasswordValid("abc12345"));
        assertTrue(Validators.isPasswordValid("Motdepasse1"));
        assertFalse("pas de chiffre", Validators.isPasswordValid("abcdefgh"));
        assertFalse("pas de lettre", Validators.isPasswordValid("12345678"));
        assertFalse("7 caractères", Validators.isPasswordValid("abc1234"));
        assertFalse(Validators.isPasswordValid(""));
        assertFalse(Validators.isPasswordValid(null));
    }

    @Test
    public void normalizeEmail_trimsAndLowercases() {
        assertEquals("alex@ex.fr", Validators.normalizeEmail("  Alex@Ex.FR "));
        assertEquals("", Validators.normalizeEmail(null));
    }

    private static String repeat(char c, int times) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < times; i++) {
            sb.append(c);
        }
        return sb.toString();
    }
}
