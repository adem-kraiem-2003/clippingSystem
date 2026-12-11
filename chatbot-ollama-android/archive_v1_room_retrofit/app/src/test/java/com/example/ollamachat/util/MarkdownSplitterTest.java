package com.example.ollamachat.util;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

import java.util.List;

public class MarkdownSplitterTest {

    @Test
    public void emptyInput_givesNoSegment() {
        assertTrue(MarkdownSplitter.split(null).isEmpty());
        assertTrue(MarkdownSplitter.split("").isEmpty());
    }

    @Test
    public void plainText_isOneTextSegment() {
        List<MarkdownSplitter.Segment> s = MarkdownSplitter.split("Bonjour,\nvoici une **réponse**.");
        assertEquals(1, s.size());
        assertFalse(s.get(0).code);
        assertEquals("Bonjour,\nvoici une **réponse**.", s.get(0).text);
    }

    @Test
    public void textCodeText_isThreeSegments() {
        String md = "Voici :\n```java\nint a = 1;\nint b = 2;\n```\nFin.";
        List<MarkdownSplitter.Segment> s = MarkdownSplitter.split(md);
        assertEquals(3, s.size());
        assertFalse(s.get(0).code);
        assertEquals("Voici :", s.get(0).text);
        assertTrue(s.get(1).code);
        assertEquals("java", s.get(1).language);
        assertEquals("int a = 1;\nint b = 2;", s.get(1).text);
        assertFalse(s.get(2).code);
        assertEquals("Fin.", s.get(2).text);
    }

    @Test
    public void unterminatedFence_whileStreaming_isCodeUntilTheEnd() {
        List<MarkdownSplitter.Segment> s = MarkdownSplitter.split("Voici\n```java\nint a");
        assertEquals(2, s.size());
        assertTrue(s.get(1).code);
        assertEquals("int a", s.get(1).text);
    }

    @Test
    public void fenceWithoutLanguage_hasEmptyLanguage() {
        List<MarkdownSplitter.Segment> s = MarkdownSplitter.split("```\nx = 1\n```");
        assertEquals(1, s.size());
        assertTrue(s.get(0).code);
        assertEquals("", s.get(0).language);
        assertEquals("x = 1", s.get(0).text);
    }

    @Test
    public void twoCodeBlocksInARow() {
        List<MarkdownSplitter.Segment> s = MarkdownSplitter.split("```a\n1\n```\n```b\n2\n```");
        assertEquals(2, s.size());
        assertEquals("a", s.get(0).language);
        assertEquals("b", s.get(1).language);
    }

    @Test
    public void blankLinesAroundTextAreRemoved() {
        List<MarkdownSplitter.Segment> s = MarkdownSplitter.split("\n\nBonjour\n\n");
        assertEquals(1, s.size());
        assertEquals("Bonjour", s.get(0).text);
    }

    @Test
    public void windowsLineEndingsAreSupported() {
        List<MarkdownSplitter.Segment> s = MarkdownSplitter.split("A\r\n```java\r\nint a;\r\n```\r\nB");
        assertEquals(3, s.size());
        assertEquals("int a;", s.get(1).text);
    }

    @Test
    public void codeIndentationIsKept() {
        List<MarkdownSplitter.Segment> s = MarkdownSplitter.split("```java\nif (x) {\n    run();\n}\n```");
        assertEquals("if (x) {\n    run();\n}", s.get(0).text);
    }
}
