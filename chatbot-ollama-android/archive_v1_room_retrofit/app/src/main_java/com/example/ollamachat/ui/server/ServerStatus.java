package com.example.ollamachat.ui.server;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;

import com.example.ollamachat.util.ErrorMapper;

/** État du test du serveur, partagé par l'écran S1 (configuration) et l'écran S4 (paramètres). */
public final class ServerStatus {

    public enum State {IDLE, TESTING, OK, ERROR}

    @NonNull
    public final State state;
    /** Version d'Ollama (état OK). */
    @NonNull
    public final String version;
    /** Nombre de modèles installés (état OK). */
    public final int modelCount;
    /** Cause de l'échec (état ERROR). */
    @Nullable
    public final ErrorMapper.Kind error;

    private ServerStatus(@NonNull State state, @NonNull String version, int modelCount,
                         @Nullable ErrorMapper.Kind error) {
        this.state = state;
        this.version = version;
        this.modelCount = modelCount;
        this.error = error;
    }

    public static ServerStatus idle() {
        return new ServerStatus(State.IDLE, "", 0, null);
    }

    public static ServerStatus testing() {
        return new ServerStatus(State.TESTING, "", 0, null);
    }

    public static ServerStatus ok(@NonNull String version, int modelCount) {
        return new ServerStatus(State.OK, version, modelCount, null);
    }

    public static ServerStatus error(@NonNull ErrorMapper.Kind kind) {
        return new ServerStatus(State.ERROR, "", 0, kind);
    }
}
