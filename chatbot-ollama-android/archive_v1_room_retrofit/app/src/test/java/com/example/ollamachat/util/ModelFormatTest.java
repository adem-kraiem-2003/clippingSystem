package com.example.ollamachat.util;

import static org.junit.Assert.assertEquals;

import com.example.ollamachat.data.remote.dto.ModelDetails;
import com.example.ollamachat.data.remote.dto.ModelInfo;

import org.junit.Test;

import java.util.Locale;

public class ModelFormatTest {

    @Test
    public void parameterSize_usesTheLocaleDecimalSeparator() {
        assertEquals("4,2 B", ModelFormat.formatParameterSize("4.2B", Locale.FRANCE));
        assertEquals("4.2 B", ModelFormat.formatParameterSize("4.2B", Locale.US));
        assertEquals("7 B", ModelFormat.formatParameterSize("7B", Locale.FRANCE));
    }

    @Test
    public void parameterSize_unusualValues() {
        assertEquals("", ModelFormat.formatParameterSize("", Locale.FRANCE));
        assertEquals("", ModelFormat.formatParameterSize(null, Locale.FRANCE));
        assertEquals("inconnu", ModelFormat.formatParameterSize("inconnu", Locale.FRANCE));
    }

    @Test
    public void meta_matchesTheMockupLine() {
        // Données réelles de /api/tags pour qwen3.5:4b sur la machine de développement.
        ModelInfo m = new ModelInfo();
        m.name = "qwen3.5:4b";
        m.size = 3324173934L;
        m.details = new ModelDetails();
        m.details.parameterSize = "4.2B";
        m.details.quantizationLevel = "Q4_K_M";
        assertEquals("4,2 B · Q4_K_M · 3,3 Go", ModelFormat.meta(m, Locale.FRANCE, "Go"));
    }

    @Test
    public void meta_skipsMissingParts() {
        ModelInfo m = new ModelInfo();
        m.name = "x";
        m.size = 4683087561L;
        assertEquals("4,7 Go", ModelFormat.meta(m, Locale.FRANCE, "Go"));
    }
}
