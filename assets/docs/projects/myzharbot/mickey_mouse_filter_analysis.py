"""Frequency and time-domain analysis of the MyzharBot "Mickey-Mouse" CLC filter.

Component values from the Power Distribution v1.0 BOM and schematic (2014).
Inductor data from the Coilcraft PCV-2 datasheet (47 uH, 9.6 A rms, 20 mOhm DCR).
Parasitics marked ASSUMED are typical values, not measurements.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

OUT = "./"

# ---- Components --------------------------------------------------------------
L, DCR = 47e-6, 0.020            # Coilcraft PCV-2-473-10L (datasheet)
CB, ESR_B, ESL_B = 1000e-6, 0.040, 15e-9   # 1000 uF 63 V, ESR/ESL ASSUMED
CS, ESR_S, ESL_S = 0.1e-6, 0.5, 10e-9      # 0.1 uF, ESR/ESL ASSUMED
RS = 0.010                        # battery terminals to board wiring, ASSUMED
VBAT = 14.8                       # 4S LiPo nominal

f = np.logspace(1, 6, 4000)
w = 2 * np.pi * f
s = 1j * w


def par(*z):
    return 1 / sum(1 / x for x in z)


ZcB = ESR_B + s * ESL_B + 1 / (s * CB)
ZcS = ESR_S + s * ESL_S + 1 / (s * CS)
Zcap = par(ZcB, ZcS)             # each side: 1000 uF // 0.1 uF
ZL = DCR + s * L


def H(Rload):
    Z2 = par(Zcap, np.full_like(s, Rload))
    Zb = ZL + Z2
    Z1 = par(Zcap, Zb)
    return Z1 / (RS + Z1) * Z2 / Zb


loads = [(1, VBAT / 1), (5, VBAT / 5), (10, VBAT / 10)]   # (A, Ohm)

# ---- Figures shared style -----------------------------------------------------
C = ["#257de0", "#f47230", "#00b894"]   # validated categorical slots 1-3
TXT, TXT2, GRID = "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#bdbdbd",
    "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "lines.linewidth": 2, "axes.titleweight": "bold",
    "axes.titlesize": 12, "axes.titlelocation": "left", "axes.titlecolor": TXT,
})

stats = {}
f0 = 1 / (2 * np.pi * np.sqrt(L * CB))
Z0 = np.sqrt(L / CB)
stats["f0_Hz"] = f0
stats["Z0_ohm"] = Z0

# ---- 1. Bode -------------------------------------------------------------------
fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 7), sharex=True,
                             gridspec_kw={"height_ratios": [2, 1]})
for (amp, R), col in zip(loads, C):
    h = H(R)
    mag = 20 * np.log10(np.abs(h))
    ph = np.unwrap(np.angle(h)) * 180 / np.pi
    a1.semilogx(f, mag, color=col, label=f"{amp} A load ({R:.2f} Ω)")
    a2.semilogx(f, ph, color=col)
    k = np.argmax(mag)
    stats[f"{amp}A"] = {
        "peak_dB": float(mag[k]), "peak_Hz": float(f[k]),
        "att_10k_dB": float(np.interp(1e4, f, mag)),
        "att_20k_dB": float(np.interp(2e4, f, mag)),
        "att_100k_dB": float(np.interp(1e5, f, mag)),
    }
ideal = -60 * np.log10(np.maximum(f / f0, 1))
a1.semilogx(f, ideal, color=TXT2, lw=1, ls="--", label="Ideal 3rd-order asymptote (−60 dB/decade)")
a1.axvline(f0, color=TXT2, lw=1, ls=":")
a1.text(f0 * 1.08, -100, f"LC corner\n{f0:.0f} Hz", color=TXT2, fontsize=10)
a1.set_ylim(-120, 20)
a1.set_ylabel("Gain V_out / V_bat (dB)")
a1.set_title("Mickey-Mouse filter: frequency response")
a1.legend(loc="lower left", fontsize=10)
a2.set_ylabel("Phase (°)")
a2.set_xlabel("Frequency (Hz)")
a2.set_ylim(-280, 10)
a2.set_yticks([0, -90, -180, -270])
fig.text(0.01, 0.005, "Model: 47 µH / 20 mΩ inductor (datasheet); 1000 µF caps with 40 mΩ ESR, 15 nH ESL and 10 mΩ wiring (assumed typical values).",
         fontsize=8.5, color=TXT2)
fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig(OUT + "mickey-mouse-filter-bode.png", dpi=130)
plt.close(fig)

# ---- 2. Output impedance vs DC-DC input impedance + Nyquist --------------------
Zsrc = par(RS + 0j, Zcap) + ZL          # source side seen through the inductor
Zo = par(Zsrc, Zcap)                    # output impedance (no load)
k = np.argmax(np.abs(Zo))
stats["Zout_peak_ohm"] = float(np.abs(Zo)[k])
stats["Zout_peak_Hz"] = float(f[k])

powers = [20, 60, 148]                   # W, 148 W = 10 A at 14.8 V
fig, (b1, b2) = plt.subplots(1, 2, figsize=(11, 4.8),
                             gridspec_kw={"width_ratios": [1.25, 1]})
b1.loglog(f, np.abs(Zo), color=C[0], label="|Z_out| of the filter")
for P, ls in zip(powers, [":", "-.", "--"]):
    zin = VBAT ** 2 / P
    b1.axhline(zin, color=TXT2, lw=1.2, ls=ls)
    b1.text(12, zin * 1.12, f"|Z_in| DC-DC at {P} W = {zin:.1f} Ω", color=TXT2, fontsize=9)
b1.set_ylim(5e-3, 50)
b1.set_xlabel("Frequency (Hz)")
b1.set_ylabel("Impedance (Ω)")
b1.set_title("Output impedance vs. DC-DC input impedance")
b1.legend(loc="lower right", fontsize=10)

# Middlebrook minor loop gain for a constant-power load: Zin = -V^2/P
P = powers[-1]
T = Zo / (-(VBAT ** 2) / P)
b2.plot(T.real, T.imag, color=C[1], label=f"T = Z_out / Z_in, {P} W load")
b2.plot(T.real, -T.imag, color=C[1], lw=1, ls="--", alpha=0.6)
b2.plot([-1], [0], marker="x", color="#ec4647", ms=10, mew=2.5, ls="none", label="Critical point −1")
th = np.linspace(0, 2 * np.pi, 200)
b2.plot(np.cos(th), np.sin(th), color=GRID, lw=1)
b2.set_xlim(-1.3, 0.5)
b2.set_ylim(-0.9, 0.9)
b2.set_aspect("equal")
b2.set_xlabel("Re(T)")
b2.set_ylabel("Im(T)")
b2.set_title("Nyquist plot of the minor loop gain")
b2.legend(loc="lower left", fontsize=9)
stats["T_max_mag_148W"] = float(np.max(np.abs(T)))
stats["gain_margin_dB_148W"] = float(-20 * np.log10(np.max(np.abs(T))))
fig.text(0.01, 0.005, "A switching regulator draws constant power, so it behaves like a negative resistance −V²/P. Stable if |Z_out| << |Z_in| (Middlebrook).",
         fontsize=8.5, color=TXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT + "mickey-mouse-filter-impedance-nyquist.png", dpi=130)
plt.close(fig)

# ---- 3. Time domain: step and spike --------------------------------------------
def simulate(vs, Rload, t_end, n=6000):
    r = ESR_B

    def rhs(t, x):
        vc1, il, vc3 = x
        v_s = vs(t)
        v1 = (vc1 + r * v_s / RS - r * il) / (1 + r / RS)
        v2 = (vc3 + r * il) / (1 + r / Rload)
        ic1 = (v_s - v1) / RS - il
        ic3 = il - v2 / Rload
        return [ic1 / CB, (v1 - v2 - DCR * il) / L, ic3 / CB]

    v0 = VBAT
    i0 = v0 / (Rload + DCR + RS)
    x0 = [v0 - RS * i0, i0, v0 - (RS + DCR) * i0]
    t = np.linspace(0, t_end, n)
    sol = solve_ivp(rhs, (0, t_end), x0, t_eval=t, max_step=t_end / 4000, rtol=1e-8, atol=1e-10)
    vc3, il = sol.y[2], sol.y[1]
    v2 = (vc3 + ESR_B * il) / (1 + ESR_B / Rload)
    return t, np.array([vs(x) for x in t]), v2


R5 = VBAT / 5
t0 = 0.5e-3
step = lambda t: VBAT - (1.0 if t >= t0 else 0.0)                     # 1 V sag
spike = lambda t: VBAT + (5.0 if t0 <= t < t0 + 20e-6 else 0.0)       # 5 V, 20 us

fig, (c1, c2) = plt.subplots(1, 2, figsize=(11, 4.6), sharey=False)
t, vin, vout = simulate(step, R5, 6e-3)
c1.plot(t * 1e3, vin, color=TXT2, lw=1.2, label="Battery side (unfiltered)")
c1.plot(t * 1e3, vout, color=C[0], label="Filtered output")
c1.set_title("1 V supply sag, 5 A load")
c1.set_xlabel("Time (ms)")
c1.set_ylabel("Voltage (V)")
c1.legend(loc="upper right", fontsize=10)
base = vout[0]
after = vout[t > t0]
stats["step_undershoot_V"] = float((base - 1.0) - after.min() + (vout[0] - VBAT + 0))  # relative to new level
final = vout[-1]
stats["step_overshoot_pct"] = float(100 * (final - after.min()) / (base - final))
c1.set_ylim(VBAT - 1.8, VBAT + 0.6)

t, vin, vout = simulate(spike, R5, 3e-3, n=12000)
c2.plot(t * 1e3, vin, color=TXT2, lw=1.2, label="Battery side: 5 V, 20 µs spike")
c2.plot(t * 1e3, vout, color=C[0], label="Filtered output")
c2.set_title("Motor spike on the supply, 5 A load")
c2.set_xlabel("Time (ms)")
c2.legend(loc="upper right", fontsize=10)
c2.set_ylim(VBAT - 0.5, VBAT + 5.8)
stats["spike_out_peak_mV"] = float(1000 * (vout.max() - vout[0]))
fig.text(0.01, 0.005, "Same model as the frequency response. Motors take power before the filter, so their spikes appear on the battery side.",
         fontsize=8.5, color=TXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT + "mickey-mouse-filter-transient.png", dpi=130)
plt.close(fig)

print(json.dumps(stats, indent=1))
