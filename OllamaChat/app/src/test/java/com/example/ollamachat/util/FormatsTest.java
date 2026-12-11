package com.example.ollamachat.util;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import com.example.ollamachat.data.model.ModelInfo;

import org.junit.Test;

import java.util.Locale;

public class FormatsTest {

    @Test
    public void addsSchemeAndTrailingSlash() {
        assertEquals("http://localhost:11434/", Formats.normalizeUrl("localhost:11434"));
        assertEquals("http://10.0.2.2:11434/", Formats.normalizeUrl("http://10.0.2.2:11434"));
        assertEquals("http://192.168.1.20:11434/", Formats.normalizeUrl("  192.168.1.20:11434  "));
    }

    @Test
    public void collapsesRepeatedSlashesAtTheEnd() {
        assertEquals("http://10.0.2.2:11434/", Formats.normalizeUrl("http://10.0.2.2:11434///"));
    }

    @Test
    public void keepsHttpsAndPath() {
        assertEquals("https://ollama.exemple.com/", Formats.normalizeUrl("https://ollama.exemple.com"));
        assertEquals("https://h.exemple.com/ollama/", Formats.normalizeUrl("https://h.exemple.com/ollama"));
    }

    @Test
    public void rejectsInvalidAddresses() {
        assertNull(Formats.normalizeUrl(null));
        assertNull(Formats.normalizeUrl(""));
        assertNull(Formats.normalizeUrl("   "));
        assertNull(Formats.normalizeUrl("ftp://exemple.com"));
        assertNull(Formats.normalizeUrl("http://"));
        assertNull(Formats.normalizeUrl("pas une adresse"));
    }

    @Test
    public void displayDropsTheTrailingSlash() {
        assertEquals("http://10.0.2.2:11434", Formats.displayUrl("http://10.0.2.2:11434/"));
        assertEquals("", Formats.displayUrl(null));
    }

    @Test
    public void parameterSize_usesTheLocaleDecimalSeparator() {
        assertEquals("4,2 B", Formats.parameterSize("4.2B", Locale.FRANCE));
        assertEquals("4.2 B", Formats.parameterSize("4.2B", Locale.US));
        assertEquals("7 B", Formats.parameterSize("7B", Locale.FRANCE));
    }

    @Test
    public void parameterSize_unusualValues() {
        assertEquals("", Formats.parameterSize("", Locale.FRANCE));
        assertEquals("", Formats.parameterSize(null, Locale.FRANCE));
        assertEquals("inconnu", Formats.parameterSize("inconnu", Locale.FRANCE));
    }

    @Test
    public void meta_matchesTheMockupLine() {
        ModelInfo m = new ModelInfo();
        m.name = "qwen3.5:4b";
        m.size = 3324173934L;
        m.parameterSize = "4.2B";
        m.quantization = "Q4_K_M";
        assertEquals("4,2 B · Q4_K_M · 3,3 Go", Formats.modelMeta(m, Locale.FRANCE, "Go"));
    }

    @Test
    public void meta_skipsMissingParts() {
        ModelInfo m = new ModelInfo();
        m.name = "x";
        m.size = 4683087561L;
        assertEquals("4,7 Go", Formats.modelMeta(m, Locale.FRANCE, "Go"));
    }

    @Test
    public void initialOf_takesFirstLetterUppercase() {
        assertEquals("A", Formats.initialOf("adem"));
        assertEquals("É", Formats.initialOf("  éloïse "));
    }

    @Test
    public void initialOf_emptyName_givesQuestionMark() {
        assertEquals("?", Formats.initialOf(""));
        assertEquals("?", Formats.initialOf(null));
    }

    @Test
    public void firstNameOf_keepsFirstWord() {
        assertEquals("Adem", Formats.firstNameOf("Adem Ben Ali"));
        assertEquals("Adem", Formats.firstNameOf("  Adem  "));
        assertEquals("", Formats.firstNameOf(null));
    }

    @Test
    public void shortMessageIsKept() {
        assertEquals("Bonjour", Formats.titleFrom("Bonjour"));
    }

    @Test
    public void longMessageIsCutAtFortyCharactersWithEllipsis() {
        String text = "Explique-moi la différence entre une Activity et un Fragment.";
        String title = Formats.titleFrom(text);
        assertTrue(title.endsWith("…"));
        assertTrue(title.length() <= 41);
        assertEquals("Explique-moi la différence entre une Act…", title);
    }

    @Test
    public void whitespaceIsCollapsed() {
        assertEquals("a b", Formats.titleFrom("  a \n\n  b  "));
    }

    @Test
    public void nullGivesEmptyTitle() {
        assertEquals("", Formats.titleFrom(null));
    }
}
