package com.example.ollamachat.util;

import static org.junit.Assert.assertEquals;

import com.example.ollamachat.data.remote.ApiException;
import com.example.ollamachat.data.remote.InvalidUrlException;

import org.junit.Test;

import java.io.IOException;
import java.net.ConnectException;
import java.net.SocketTimeoutException;
import java.net.UnknownHostException;
import java.net.UnknownServiceException;

public class ErrorMapperTest {

    @Test
    public void httpCodes() {
        assertEquals(ErrorMapper.Kind.MODEL_NOT_FOUND, ErrorMapper.classify(new ApiException(404, "model not found")));
        assertEquals(ErrorMapper.Kind.UNAUTHORIZED, ErrorMapper.classify(new ApiException(401, "")));
        assertEquals(ErrorMapper.Kind.UNAUTHORIZED, ErrorMapper.classify(new ApiException(403, "")));
        assertEquals(ErrorMapper.Kind.SERVER, ErrorMapper.classify(new ApiException(500, "boom")));
    }

    @Test
    public void networkProblems() {
        assertEquals(ErrorMapper.Kind.TIMEOUT, ErrorMapper.classify(new SocketTimeoutException("timeout")));
        assertEquals(ErrorMapper.Kind.UNREACHABLE, ErrorMapper.classify(new UnknownHostException("host")));
        assertEquals(ErrorMapper.Kind.UNREACHABLE, ErrorMapper.classify(new ConnectException("refused")));
    }

    @Test
    public void invalidUrl() {
        assertEquals(ErrorMapper.Kind.INVALID_URL,
                ErrorMapper.classify(new InvalidUrlException("pas une url", new IllegalArgumentException())));
    }

    @Test
    public void cleartextBlockedByAndroid() {
        UnknownServiceException e = new UnknownServiceException(
                "CLEARTEXT communication to 10.0.2.2 not permitted by network security policy");
        assertEquals(ErrorMapper.Kind.CLEARTEXT_BLOCKED, ErrorMapper.classify(e));
    }

    @Test
    public void causeChainIsFollowed() {
        assertEquals(ErrorMapper.Kind.UNREACHABLE,
                ErrorMapper.classify(new IOException("enveloppe", new ConnectException("refused"))));
    }

    @Test
    public void unknownThings() {
        assertEquals(ErrorMapper.Kind.UNKNOWN, ErrorMapper.classify(new IOException("autre")));
        assertEquals(ErrorMapper.Kind.UNKNOWN, ErrorMapper.classify(null));
        assertEquals(ErrorMapper.Kind.UNKNOWN, ErrorMapper.classify(new UnknownServiceException("autre")));
    }
}
