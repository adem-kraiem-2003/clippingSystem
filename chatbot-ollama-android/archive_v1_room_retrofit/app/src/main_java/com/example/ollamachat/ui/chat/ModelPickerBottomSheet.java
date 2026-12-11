package com.example.ollamachat.ui.chat;

import android.content.Intent;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.lifecycle.ViewModelProvider;
import androidx.recyclerview.widget.RecyclerView;

import com.example.ollamachat.R;
import com.example.ollamachat.data.prefs.SettingsStore;
import com.example.ollamachat.data.remote.dto.ModelInfo;
import com.example.ollamachat.data.repository.ModelRepository;
import com.example.ollamachat.databinding.BottomSheetModelPickerBinding;
import com.example.ollamachat.databinding.ItemModelBinding;
import com.example.ollamachat.ui.settings.SettingsActivity;
import com.example.ollamachat.util.ErrorMapper;
import com.example.ollamachat.util.ErrorMessages;
import com.example.ollamachat.util.ModelFormat;
import com.example.ollamachat.util.UrlNormalizer;
import com.google.android.material.bottomsheet.BottomSheetDialogFragment;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * S5 Sélecteur de modèle : liste des modèles installés sur le serveur. Le choix est transmis au ChatViewModel
 * de l'activité (partagé avec cette feuille).
 */
public class ModelPickerBottomSheet extends BottomSheetDialogFragment {

    private BottomSheetModelPickerBinding binding;
    private ChatViewModel chatViewModel;
    private ModelRepository modelRepository;
    private ModelAdapter adapter;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container,
                             @Nullable Bundle savedInstanceState) {
        binding = BottomSheetModelPickerBinding.inflate(inflater, container, false);
        return binding.getRoot();
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);
        chatViewModel = new ViewModelProvider(requireActivity()).get(ChatViewModel.class);
        modelRepository = new ModelRepository(requireContext());

        adapter = new ModelAdapter();
        binding.rvModels.setAdapter(adapter);
        binding.btnRefresh.setOnClickListener(v -> load());
        binding.btnManageSettings.setOnClickListener(v -> {
            startActivity(new Intent(requireContext(), SettingsActivity.class));
            dismiss();
        });
        load();
    }

    @Override
    public void onDestroyView() {
        super.onDestroyView();
        binding = null; // un appel réseau qui se termine après coup ne doit plus toucher aux vues
    }

    private void load() {
        binding.progressModels.setVisibility(View.VISIBLE);
        binding.tvModelsError.setVisibility(View.GONE);
        binding.rvModels.setVisibility(View.GONE);
        modelRepository.fetchModels(result -> {
            if (binding == null || !isAdded()) {
                return;
            }
            binding.progressModels.setVisibility(View.GONE);
            if (result.isSuccess() && result.data != null) {
                showModels(result.data);
            } else {
                ErrorMapper.Kind kind = result.error != null ? result.error : ErrorMapper.Kind.UNKNOWN;
                binding.tvModelsError.setText(ErrorMessages.forServerTest(requireContext(), kind));
                binding.tvModelsError.setVisibility(View.VISIBLE);
            }
        });
    }

    private void showModels(List<ModelInfo> models) {
        String url = UrlNormalizer.display(SettingsStore.getInstance(requireContext()).getServerUrl());
        String count = getResources().getQuantityString(R.plurals.models_count, models.size(), models.size());
        binding.tvSheetSubtitle.setText(getString(R.string.model_picker_subtitle, count, url));

        if (models.isEmpty()) {
            binding.tvModelsError.setText(R.string.error_no_models);
            binding.tvModelsError.setVisibility(View.VISIBLE);
            return;
        }
        adapter.setModels(models, chatViewModel.getModel().getValue());
        binding.rvModels.setVisibility(View.VISIBLE);
    }

    // ---------------------------------------------------------------------- liste

    private final class ModelAdapter extends RecyclerView.Adapter<ModelHolder> {

        private final List<ModelInfo> items = new ArrayList<>();
        private String selected = "";

        void setModels(List<ModelInfo> models, @Nullable String selectedName) {
            items.clear();
            items.addAll(models);
            selected = selectedName == null ? "" : selectedName;
            notifyDataSetChanged();
        }

        @NonNull
        @Override
        public ModelHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            return new ModelHolder(ItemModelBinding.inflate(LayoutInflater.from(parent.getContext()), parent, false));
        }

        @Override
        public void onBindViewHolder(@NonNull ModelHolder holder, int position) {
            ModelInfo model = items.get(position);
            holder.bind(model, model.name != null && model.name.equals(selected));
        }

        @Override
        public int getItemCount() {
            return items.size();
        }
    }

    private final class ModelHolder extends RecyclerView.ViewHolder {
        private final ItemModelBinding b;

        ModelHolder(ItemModelBinding binding) {
            super(binding.getRoot());
            this.b = binding;
        }

        void bind(ModelInfo model, boolean isSelected) {
            final String name = model.name == null ? "" : model.name;
            b.tvModelName.setText(name);
            b.tvBadgeThinking.setVisibility(model.supportsThinking() ? View.VISIBLE : View.GONE);
            b.tvModelMeta.setText(ModelFormat.meta(model, Locale.getDefault(), getString(R.string.unit_gigabyte)));
            b.cardModel.setChecked(isSelected);
            b.rbModel.setChecked(isSelected);
            b.cardModel.setOnClickListener(v -> {
                chatViewModel.setModel(name);
                dismiss();
            });
        }
    }
}
