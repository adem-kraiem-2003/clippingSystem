package com.example.ollamachat.util;

import android.text.Editable;
import android.text.TextWatcher;

/** TextWatcher qui n'implémente que ce qui sert ici : être prévenu quand le texte a changé. */
public abstract class SimpleTextWatcher implements TextWatcher {

    @Override
    public void beforeTextChanged(CharSequence s, int start, int count, int after) {
        // inutilisé
    }

    @Override
    public void onTextChanged(CharSequence s, int start, int before, int count) {
        // inutilisé
    }

    @Override
    public void afterTextChanged(Editable s) {
        onChanged(s == null ? "" : s.toString());
    }

    protected abstract void onChanged(String text);
}
