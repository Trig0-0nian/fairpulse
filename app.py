# Heart rate app: finds heartbeats in an ECG and warns when the heart rate may be less reliable.
import numpy as np
import pandas as pd
import streamlit as st
import wfdb
import neurokit2 as nk
import matplotlib.pyplot as plt

st.set_page_config(page_title="FairPulse", page_icon="❤️", layout="wide")

# Records the model never saw while we chose settings (our held-out test set)
TEST_RECORDS = ["200","201","202","203","205","207","208","209","210","212","213","214",
                "215","219","220","221","222","223","228","230","231","232","233","234","100"]

@st.cache_data(show_spinner="Downloading ECG from PhysioNet...")
def load_record(rec):
    r = wfdb.rdrecord(rec, pn_dir="mitdb")                     # download one MIT-BIH record
    ch = r.sig_name.index("MLII") if "MLII" in r.sig_name else 0
    return r.p_signal[:, ch], r.fs

def snap_to_peak(signal, peaks, fs, radius_s=0.1):
    # Pan-Tompkins finds the beat a little early or late. For the picture only,
    # move each dot to the tallest point (up or down) within 0.1 s. The beat count does not change.
    r = int(radius_s * fs)
    centered = signal - np.median(signal)
    fixed = []
    for p in peaks:
        lo, hi = max(0, p - r), min(len(signal), p + r)
        fixed.append(lo + int(np.argmax(np.abs(centered[lo:hi]))))
    return np.array(fixed, dtype=int)

def irregularity(peaks, fs):
    rr = np.diff(peaks) / fs                                    # time between beats, in seconds
    if len(rr) < 3:
        return np.nan
    return float(np.std(rr) / np.mean(rr))                      # 0 = perfectly steady, bigger = more irregular

st.title("❤️ FairPulse")
st.caption("Heart rate from ECG, with an honest warning when the heart is irregular. Research demo, not a medical device.")

left, right = st.columns([1, 3])
with left:
    source = st.radio("ECG source", ["MIT-BIH record", "Upload CSV"])
    if source == "MIT-BIH record":
        rec = st.selectbox("Record", TEST_RECORDS)
        signal, fs = load_record(rec)
    else:
        f = st.file_uploader("CSV with one column of ECG values", type="csv")
        fs = st.number_input("Sampling rate (Hz)", value=360)
        if f is None:
            st.stop()
        signal = pd.read_csv(f).iloc[:, 0].to_numpy()
    minutes = len(signal) / fs / 60
    start_min = st.slider("Start (minutes)", 0.0, max(0.0, minutes - 0.2), 0.0, 0.5)
    seconds = st.select_slider("Window (seconds)", [10, 20, 30, 60], value=10)

a = int(start_min * 60 * fs)
b = min(len(signal), a + int(seconds * fs))
piece = signal[a:b]

clean = nk.ecg_clean(piece, sampling_rate=fs)
_, info = nk.ecg_peaks(clean, sampling_rate=fs, method="pantompkins1985")   # best method on our dev records (chosen before the test)
peaks = np.array(info["ECG_R_Peaks"])
peaks = snap_to_peak(clean, peaks, fs)                                   # put dots exactly on the spikes
bpm = len(peaks) * 60 / seconds
irr = irregularity(peaks, fs)

with right:
    c1, c2, c3 = st.columns(3)
    c1.metric("Heart rate", f"{bpm:.0f} bpm")
    c2.metric("Beats found", len(peaks))
    c3.metric("Irregularity (RR variation)", "n/a" if np.isnan(irr) else f"{irr:.2f}")
    if not np.isnan(irr) and irr > 0.15:
        st.warning("⚠️ Irregular rhythm. In our test on unseen records, heart rate tools made "
                   "bigger errors on irregular hearts. Treat this number with care.")
    else:
        st.success("✅ Steady rhythm. Heart rate tools were most accurate on rhythms like this.")

    fig, ax = plt.subplots(figsize=(12, 3.2))
    t = np.arange(len(piece)) / fs
    ax.plot(t, clean, lw=0.8, color="#2e86ab")
    ax.plot(peaks / fs, clean[peaks], "o", color="#d1495b", ms=5, label="beat found")
    ax.set_xlabel("Time (s)"); ax.set_ylabel("mV"); ax.legend(loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig)

st.divider()
st.subheader("What we found (held-out test, 24 unseen records)")
try:
    res = pd.read_csv("test_results.csv")
    methods = ["neurokit", "pantompkins1985", "hamilton2002", "elgendi2010"]
    st.bar_chart(res.groupby("group")[methods].mean().T)
    st.caption("Mean heart rate error in beats per minute, per 10-second window.")
except FileNotFoundError:
    st.info("Add test_results.csv from Step 3 next to app.py to show the results here.")
