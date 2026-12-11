package com.example.ollamachat.util;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

import org.junit.Test;

public class UrlNormalizerTest {

    @Test
    public void addsSchemeAndTrailingSlash() {
        assertEquals("http://localhost:11434/", UrlNormalizer.normalize("localhost:11434"));
        assertEquals("http://10.0.2.2:11434/", UrlNormalizer.normalize("http://10.0.2.2:11434"));
        assertEquals("http://192.168.1.20:11434/", UrlNormalizer.normalize("  192.168.1.20:11434  "));
    }

    @Test
    public void collapsesRepeatedSlashesAtTheEnd() {
        assertEquals("http://10.0.2.2:11434/", UrlNormalizer.normalize("http://10.0.2.2:11434///"));
    }

    @Test
    public void keepsHttpsAndPath() {
        assertEquals("https://ollama.exemple.com/", UrlNormalizer.normalize("https://ollama.exemple.com"));
        assertEquals("https://h.exemple.com/ollama/", UrlNormalizer.normalize("https://h.exemple.com/ollama"));
    }

    @Test
    public void rejectsInvalidAddresses() {
        assertNull(UrlNormalizer.normalize(null));
        assertNull(UrlNormalizer.normalize(""));
        assertNull(UrlNormalizer.normalize("   "));
        assertNull(UrlNormalizer.normalize("ftp://exemple.com"));
        assertNull(UrlNormalizer.normalize("http://"));
        assertNull(UrlNormalizer.normalize("pas une adresse"));
    }

    @Test
    public void displayDropsTheTrailingSlash() {
        assertEquals("http://10.0.2.2:11434", UrlNormalizer.display("http://10.0.2.2:11434/"));
        assertEquals("", UrlNormalizer.display(null));
    }
}
