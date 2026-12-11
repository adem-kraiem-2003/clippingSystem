package com.example.ollamachat.data.remote;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class ApiExceptionTest {

    @Test
    public void errorFieldIsExtractedFromJson() {
        assertEquals("model 'x' not found", ApiException.parseErrorBody("{\"error\":\"model 'x' not found\"}"));
    }

    @Test
    public void nonJsonBodyIsKeptAsIs() {
        assertEquals("Bad Gateway", ApiException.parseErrorBody("Bad Gateway"));
    }

    @Test
    public void emptyOrNullBody() {
        assertEquals("", ApiException.parseErrorBody(""));
        assertEquals("", ApiException.parseErrorBody("   "));
        assertEquals("", ApiException.parseErrorBody(null));
    }

    @Test
    public void exposesCodeAndMessage() {
        ApiException e = new ApiException(404, "model 'x' not found");
        assertEquals(404, e.getHttpCode());
        assertEquals("model 'x' not found", e.getServerMessage());
    }
}
