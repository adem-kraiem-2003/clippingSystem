package com.example.ollamachat.util;

import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.os.Build;
import android.widget.Toast;

import androidx.annotation.NonNull;

import com.example.ollamachat.R;

/** Copie un message ou un bloc de code dans le presse-papiers. */
public final class ClipboardHelper {

    private ClipboardHelper() {
    }

    public static void copy(@NonNull Context context, @NonNull String label, @NonNull String text) {
        ClipboardManager manager = (ClipboardManager) context.getSystemService(Context.CLIPBOARD_SERVICE);
        if (manager == null) {
            return;
        }
        manager.setPrimaryClip(ClipData.newPlainText(label, text));
        // Depuis Android 13 le système affiche lui-même une confirmation.
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) {
            Toast.makeText(context, R.string.toast_copied, Toast.LENGTH_SHORT).show();
        }
    }
}
