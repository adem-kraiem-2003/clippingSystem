package com.example.ollamachat.util;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class TitleHelperTest {

    @Test
    public void shortMessageIsKept() {
        assertEquals("Bonjour", TitleHelper.fromMessage("Bonjour"));
    }

    @Test
    public void longMessageIsCutAtFortyCharactersWithEllipsis() {
        String text = "Explique-moi la différence entre une Activity et un Fragment.";
        String title = TitleHelper.fromMessage(text);
        assertTrue(title.endsWith("…"));
        assertTrue(title.length() <= 41);
        assertEquals("Explique-moi la différence entre une Act…", title);
    }

    @Test
    public void whitespaceIsCollapsed() {
        assertEquals("a b", TitleHelper.fromMessage("  a \n\n  b  "));
    }

    @Test
    public void nullGivesEmptyTitle() {
        assertEquals("", TitleHelper.fromMessage(null));
    }
}
