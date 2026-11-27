"""
pipeline_g3.py - Pipeline Lead G3 (UNSW-NB15, held-out: Backdoor)

Encoder, scaler, dan oversampling dibungkus dalam satu Pipeline, sehingga hanya
belajar dari data yang di-fit (train). Saat predict, oversampling tidak dijalankan.
"""
import os

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from imblearn.over_sampling import RandomOverSampler
from imblearn.pipeline import Pipeline

SEED = 42
HELD_OUT = "Backdoor"                     # serangan yang tidak ikut training (simulasi zero-day)
TARGETS = ["label", "attack_cat"]         # jawaban, tidak boleh jadi fitur
CAT_COLS = ["proto", "service", "state"]  # kolom kategorikal -> one-hot
ID_LIKE_COLS = ["stcpb", "dtcpb"]         # nomor acak TCP, hampir unik per baris -> dibuang
STRATEGIES = ("none", "class_weight", "oversample")
DRIVE_FOLDER = "/content/drive/MyDrive/Dataset UNSW Tubes SKC/Dataset setelah Data Cleaning untuk digunakan tahap pra pemrosesan, encoding dan scaling"


def load_data(folder=DRIVE_FOLDER):
    """Membaca CSV hasil cleaning Data Lead."""
    train = pd.read_csv(os.path.join(folder, "training_cleaned_g3.csv"))
    test = pd.read_csv(os.path.join(folder, "testing_cleaned_g3.csv"))
    return train, test


def get_X(df):
    """Fitur input: semua kolom kecuali target dan kolom identitas."""
    return df.drop(columns=TARGETS + ID_LIKE_COLS)


def get_y(df, task):
    """Task A: label (0/1). Task B: attack_cat."""
    if task == "A":
        return df["label"].to_numpy()
    if task == "B":
        return df["attack_cat"].to_numpy()
    raise ValueError("task harus 'A' atau 'B'")


def split_train_val(train, val_size=0.2, seed=SEED):
    """Split stratified dari file train. File test tidak disentuh."""
    return train_test_split(train, test_size=val_size,
                            stratify=train["attack_cat"], random_state=seed)


def build_preprocessor():
    """One-hot untuk kolom kategorikal, StandardScaler untuk kolom numerik."""
    return ColumnTransformer([
        # kategori yang tidak ada di train -> semua kolom one-hot bernilai 0
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT_COLS),
        ("num", StandardScaler(), make_column_selector(dtype_include=np.number)),
    ])


def make_pipeline(model, strategy="none", seed=SEED):
    """preprocessing -> (oversampling) -> model.
    strategy: "none", "class_weight", atau "oversample"."""
    if strategy not in STRATEGIES:
        raise ValueError(f"strategy harus salah satu dari {STRATEGIES}")
    model = clone(model)  # salinan baru, model asli tidak ikut berubah
    if "class_weight" in model.get_params():
        model.set_params(class_weight="balanced" if strategy == "class_weight" else None)
    elif strategy == "class_weight":
        raise ValueError("model ini tidak punya parameter class_weight")
    steps = [("prep", build_preprocessor())]
    if strategy == "oversample":
        steps.append(("oversample", RandomOverSampler(random_state=seed)))  # hanya saat fit
    steps.append(("model", model))
    return Pipeline(steps)


def heldout_mask(test):
    """True untuk baris Backdoor di test."""
    return (test["attack_cat"] == HELD_OUT).to_numpy()


def known_mask(test):
    """True untuk baris test selain Backdoor (dipakai untuk metrik Task B)."""
    return ~heldout_mask(test)


def feature_names(fitted_pipe):
    """Nama fitur setelah preprocessing, misalnya 'cat__proto_tcp', 'num__sbytes'."""
    return fitted_pipe.named_steps["prep"].get_feature_names_out()


def original_feature(name):
    """'cat__proto_tcp' -> 'proto', 'num__sbytes' -> 'sbytes'."""
    kind, rest = name.split("__", 1)
    if kind == "cat":
        for col in CAT_COLS:
            if rest.startswith(col + "_"):
                return col
    return rest


def importance_per_column(fitted_pipe, importances):
    """Menggabungkan importance kolom one-hot kembali ke kolom aslinya."""
    names = feature_names(fitted_pipe)
    s = pd.Series(importances, index=[original_feature(n) for n in names])
    return s.groupby(level=0).sum().sort_values(ascending=False)
