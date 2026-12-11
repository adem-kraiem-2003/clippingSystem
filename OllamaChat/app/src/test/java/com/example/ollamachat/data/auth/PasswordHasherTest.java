package com.example.ollamachat.data.auth;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotEquals;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class PasswordHasherTest {

    @Test
    public void hash_neverContainsThePassword() {
        PasswordHasher.Hash h = PasswordHasher.hash("Motdepasse1");
        assertFalse(h.hash.contains("Motdepasse1"));
        assertFalse(h.salt.contains("Motdepasse1"));
    }

    @Test
    public void hash_hasExpectedBase64Lengths() {
        PasswordHasher.Hash h = PasswordHasher.hash("Motdepasse1");
        assertEquals("32 octets en Base64", 44, h.hash.length());
        assertEquals("16 octets en Base64", 24, h.salt.length());
    }

    @Test
    public void verify_acceptsTheRightPasswordOnly() {
        PasswordHasher.Hash h = PasswordHasher.hash("Motdepasse1");
        assertTrue(PasswordHasher.verify("Motdepasse1", h.salt, h.hash));
        assertFalse(PasswordHasher.verify("Motdepasse2", h.salt, h.hash));
        assertFalse(PasswordHasher.verify("motdepasse1", h.salt, h.hash));
        assertFalse(PasswordHasher.verify("", h.salt, h.hash));
    }

    @Test
    public void sameShortcut_samePasswordGivesDifferentHashesThanksToSalt() {
        PasswordHasher.Hash a = PasswordHasher.hash("Motdepasse1");
        PasswordHasher.Hash b = PasswordHasher.hash("Motdepasse1");
        assertNotEquals(a.salt, b.salt);
        assertNotEquals(a.hash, b.hash);
    }

    @Test
    public void verify_returnsFalseOnCorruptedStoredValues() {
        assertFalse(PasswordHasher.verify("Motdepasse1", "%%%pas-du-base64%%%", "xyz"));
    }
}
