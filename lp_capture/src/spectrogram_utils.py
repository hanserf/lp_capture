import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import signal
from scipy.io import wavfile


def spectrogram_figure(x, fs, nperseg=1024, overlap=0.75, fmin=50, fmax=None, db_range=60, log_y=True):
    """A spectrogram in Plotly: the waveform on top, power in dB below, one shared time axis."""
    f, t, Sxx = signal.spectrogram(x, fs, window="hann", nperseg=nperseg, noverlap=int(nperseg * overlap))
    keep = (f >= fmin) & (f <= (fmax or fs / 2))
    S_db = 10 * np.log10(Sxx[keep] + 1e-20)             # power in decibels
    top = np.percentile(S_db, 99.9)                     # clip the color range to the top db_range dB

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.25, 0.75], vertical_spacing=0.03)
    fig.add_trace(go.Scatter(x=np.arange(len(x)) / fs, y=x, mode="lines", line_width=0.6), row=1, col=1)
    fig.add_trace(go.Heatmap(x=t, y=f[keep], z=S_db, zmin=top - db_range, zmax=top, colorscale="Magma",
                             colorbar=dict(title="Power (dB)", len=0.75, y=0.375)), row=2, col=1)
    fig.update_yaxes(title_text="Frequency (Hz)", type="log" if log_y else "linear", row=2, col=1)
    fig.update_xaxes(title_text="Time (seconds)", row=2, col=1)
    fig.update_layout(template="simple_white", showlegend=False)
    return fig
