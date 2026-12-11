package com.example.ollamachat.util;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class NameFormatTest {

    @Test
    public void initialOf_takesFirstLetterUppercase() {
        assertEquals("A", NameFormat.initialOf("adem"));
        assertEquals("É", NameFormat.initialOf("  éloïse "));
    }

    @Test
    public void initialOf_emptyName_givesQuestionMark() {
        assertEquals("?", NameFormat.initialOf(""));
        assertEquals("?", NameFormat.initialOf(null));
    }

    @Test
    public void firstNameOf_keepsFirstWord() {
        assertEquals("Adem", NameFormat.firstNameOf("Adem Ben Ali"));
        assertEquals("Adem", NameFormat.firstNameOf("  Adem  "));
        assertEquals("", NameFormat.firstNameOf(null));
    }
}
