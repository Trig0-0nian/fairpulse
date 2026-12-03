<p align="center"><img src="logo.svg" width="160"></p>

# FairPulse: Do heart rate tools fail irregular hearts?

**Live demo:** https://fairpulse-2ugkvizgkng572vdkwbmdj.streamlit.app/
**Video:** _(paste your video link here)_

## The problem, and who has it
Smartwatches and ECG patches estimate heart rate by finding heartbeats automatically. These tools are usually tested on average people. But people with **irregular heart rhythms** (atrial fibrillation, extra beats, ventricular tachycardia) need a correct heart rate the most. We asked: **is heart rate less accurate for irregular hearts?**

## Method
- **Data:** MIT-BIH Arrhythmia Database (PhysioNet): 48 half-hour ECG records, every beat labeled by cardiologists. Lead MLII, 360 Hz.
- **Four beat detectors** from NeuroKit2: `neurokit`, `pantompkins1985`, `hamilton2002`, `elgendi2010`.
- **Heart rate:** beats in each 10-second window × 6. **Error** = |our rate − cardiologists' rate| in beats per minute (bpm).
- **Groups:** a window is *regular* if the rhythm is normal and every beat is normal; otherwise *irregular*.
- **Held-out split:** we picked the method on **dev** records (100–124) only, then tested **once** on unseen **test** records (200–234). Paced records (102, 104, 107, 217) were excluded.
- **Uncertainty:** paired bootstrap over records (1000 resamples, seed 42).

## Evaluation (24 unseen test records: 1107 regular and 3213 irregular windows)
Method chosen on dev: **Pan-Tompkins**.

| Method | Regular error (bpm) | Irregular error (bpm) | Irregular − regular, 95% range |
|---|---|---|---|
| **pantompkins1985 (dev pick)** | **1.26** | **2.75** | **[0.43, 2.94]** |
| neurokit | 0.11 | 2.83 | [0.73, 5.10] |
| hamilton2002 | 0.68 | 1.59 | [0.22, 1.91] |
| elgendi2010 | 8.42 | 16.13 | [−1.54, 17.32] |

**Main finding:** for the three good methods, irregular hearts get clearly bigger heart rate errors (the 95% range is above 0). The worst rhythms were ventricular flutter and ventricular tachycardia, which are the most dangerous ones.

**Honest note:** our dev pick (Pan-Tompkins) was **not** the best method on the test records. NeuroKit and Hamilton did better. We still report Pan-Tompkins, because changing the choice after seeing the test results would make the test unfair.

![Main chart](main_chart.png)

## Who benefits, and who could be harmed
- **Benefits:** people building or choosing heart rate tools can see that "accurate on average" does not mean "accurate for heart patients". The app warns users when the rhythm is irregular.
- **Could be harmed:** people with arrhythmias. A wrong heart rate during a dangerous rhythm could delay care. False alarms could worry healthy users.

## Limitations
- Only 48 records from 47 people, recorded in the 1970s–80s, with one lead. Not representative of all ages, sexes or devices.
- Error is counted per 10-second window, so a beat on a window edge can add a small error.
- During ventricular flutter, the reference labels do not mark normal beats, so the "true" count is close to zero. The very large error there is partly a reference problem.
- The app's irregularity warning (RR variation > 0.15) is a simple rule we have **not** validated.
- Research demo. **Not a medical device.**

## With another month
Validate the warning rule, test on more databases (e.g. other PhysioNet arrhythmia sets, wearable data), and try choosing the detector based on the rhythm.

## How to run
**Online:** open the live demo link above.
**Notebooks (Google Colab, no install):** upload `step3_fair_test.ipynb` to colab.research.google.com and choose Runtime → Run all.
**App locally:**
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Attribution
- MIT-BIH Arrhythmia Database: Moody GB, Mark RG. IEEE Eng Med Biol 2001; Goldberger AL et al., PhysioNet, Circulation 2000.
- Libraries: NeuroKit2 (Makowski et al., 2021), wfdb-python, Streamlit, pandas, matplotlib.

## AI tools used
Claude (Anthropic) helped plan the project, write the code step by step, and draft this README. I ran every experiment and checked the results myself.
