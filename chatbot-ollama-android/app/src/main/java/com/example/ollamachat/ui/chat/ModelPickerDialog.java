package com.example.ollamachat.ui.chat;

import android.app.Activity;
import android.content.Intent;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.example.ollamachat.R;
import com.example.ollamachat.data.model.ModelInfo;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.repository.ModelRepository;
import com.example.ollamachat.ui.settings.SettingsActivity;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.ErrorMessages;
import com.example.ollamachat.util.ModelFormat;
import com.example.ollamachat.util.Result;
import com.example.ollamachat.util.ResultCallback;
import com.example.ollamachat.util.UrlNormalizer;
import com.google.android.material.bottomsheet.BottomSheetDialog;
import com.google.android.material.card.MaterialCardView;
import com.google.android.material.radiobutton.MaterialRadioButton;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * S5 Sélecteur de modèle : feuille qui monte du bas de l'écran avec la liste des modèles installés sur le
 * serveur. {@link BottomSheetDialog} (Material) est une simple boîte de dialogue : pas besoin de Fragment.
 */
public final class ModelPickerDialog {

    public interface Listener {
        void onModelSelected(String modelName);
    }

    private final Activity activity;
    private final Listener listener;
    private final String selected;
    private final BottomSheetDialog dialog;
    private final ModelRepository repository;
    private final View progress;
    private final TextView subtitle;
    private final TextView error;
    private final RecyclerView list;
    private final ModelAdapter adapter = new ModelAdapter();

    /** Ouvre la feuille ; {@code selectedModel} est le modèle actuellement choisi (coché dans la liste). */
    public static void show(Activity activity, String selectedModel, Listener listener) {
        new ModelPickerDialog(activity, selectedModel, listener);
    }

    private ModelPickerDialog(final Activity activity, String selectedModel, Listener listener) {
        this.activity = activity;
        this.selected = selectedModel == null ? "" : selectedModel;
        this.listener = listener;
        this.repository = new ModelRepository(activity);

        dialog = new BottomSheetDialog(activity);
        View content = LayoutInflater.from(activity).inflate(R.layout.bottom_sheet_model_picker, null);
        dialog.setContentView(content);

        progress = content.findViewById(R.id.progress_models);
        subtitle = content.findViewById(R.id.tv_sheet_subtitle);
        error = content.findViewById(R.id.tv_models_error);
        list = content.findViewById(R.id.rv_models);
        View refresh = content.findViewById(R.id.btn_refresh);
        View manage = content.findViewById(R.id.btn_manage_settings);

        list.setLayoutManager(new LinearLayoutManager(activity));
        list.setAdapter(adapter);
        refresh.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                load();
            }
        });
        manage.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                activity.startActivity(new Intent(activity, SettingsActivity.class));
                dialog.dismiss();
            }
        });

        dialog.show();
        load();
    }

    private void load() {
        progress.setVisibility(View.VISIBLE);
        error.setVisibility(View.GONE);
        list.setVisibility(View.GONE);
        repository.fetchModels(new ResultCallback<Result<List<ModelInfo>>>() {
            @Override
            public void onResult(Result<List<ModelInfo>> result) {
                if (!dialog.isShowing()) {
                    return; // fermée pendant l'appel réseau
                }
                progress.setVisibility(View.GONE);
                if (result.isSuccess() && result.data != null) {
                    showModels(result.data);
                } else {
                    ErrorMapper.Kind kind = result.error != null ? result.error : ErrorMapper.Kind.UNKNOWN;
                    error.setText(ErrorMessages.forServerTest(activity, kind));
                    error.setVisibility(View.VISIBLE);
                }
            }
        });
    }

    private void showModels(List<ModelInfo> models) {
        String url = UrlNormalizer.display(SettingsStore.getInstance(activity).getServerUrl());
        String count = activity.getResources().getQuantityString(R.plurals.models_count, models.size(), models.size());
        subtitle.setText(activity.getString(R.string.model_picker_subtitle, count, url));

        if (models.isEmpty()) {
            error.setText(R.string.error_no_models);
            error.setVisibility(View.VISIBLE);
            return;
        }
        adapter.setModels(models);
        list.setVisibility(View.VISIBLE);
    }

    // ---------------------------------------------------------------------- liste

    private static final class ModelHolder extends RecyclerView.ViewHolder {
        final MaterialCardView card;
        final TextView name;
        final View thinkingBadge;
        final TextView meta;
        final MaterialRadioButton radio;

        ModelHolder(View root) {
            super(root);
            card = root.findViewById(R.id.card_model);
            name = root.findViewById(R.id.tv_model_name);
            thinkingBadge = root.findViewById(R.id.tv_badge_thinking);
            meta = root.findViewById(R.id.tv_model_meta);
            radio = root.findViewById(R.id.rb_model);
        }
    }

    private final class ModelAdapter extends RecyclerView.Adapter<ModelHolder> {

        private final List<ModelInfo> items = new ArrayList<>();

        void setModels(List<ModelInfo> models) {
            items.clear();
            items.addAll(models);
            notifyDataSetChanged();
        }

        @Override
        public ModelHolder onCreateViewHolder(ViewGroup parent, int viewType) {
            return new ModelHolder(LayoutInflater.from(parent.getContext())
                    .inflate(R.layout.item_model, parent, false));
        }

        @Override
        public void onBindViewHolder(ModelHolder holder, int position) {
            final ModelInfo model = items.get(position);
            boolean isSelected = model.name.equals(selected);
            holder.name.setText(model.name);
            holder.thinkingBadge.setVisibility(model.supportsThinking() ? View.VISIBLE : View.GONE);
            holder.meta.setText(ModelFormat.meta(model, Locale.getDefault(),
                    activity.getString(R.string.unit_gigabyte)));
            holder.card.setChecked(isSelected);
            holder.radio.setChecked(isSelected);
            holder.card.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    listener.onModelSelected(model.name);
                    dialog.dismiss();
                }
            });
        }

        @Override
        public int getItemCount() {
            return items.size();
        }
    }
}
