
import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ============================================================
# FOURIER SERIES AND TRANSFORM - STRUCTURAL ENGINEERING LAB
# Educational application for Civil Engineering students
# ============================================================

st.set_page_config(
    page_title="Fourier Structural Engineering Lab",
    page_icon="📐",
    layout="wide"
)

# ----------------------- DESIGN -----------------------------

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
h1, h2, h3 {
    color: #15345b;
}
div[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #dce3ed;
    padding: 15px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.title("📐 Fourier Analysis in Structural Engineering")
st.caption(
    "An interactive educational laboratory for Fourier Series, "
    "Fourier Transform and Structural Dynamics."
)

st.info(
    "This application demonstrates mathematical concepts and "
    "engineering examples. It is not a certified structural design tool."
)

# ----------------------- FUNCTIONS --------------------------

def square_wave(t, period, amplitude):
    phase = np.mod(t, period)
    return np.where(phase < period / 2, amplitude, 0.0)


def fourier_square(t, period, amplitude, harmonics):
    result = np.ones_like(t) * amplitude / 2

    for n in range(1, harmonics + 1):
        if n % 2 == 1:
            bn = 2 * amplitude / (n * np.pi)
            result += bn * np.sin(2 * np.pi * n * t / period)

    return result


def calculate_fft(signal, sampling_rate):
    signal = np.asarray(signal)
    signal = signal - np.mean(signal)

    n = len(signal)
    fft_values = np.fft.rfft(signal)
    frequencies = np.fft.rfftfreq(n, d=1 / sampling_rate)

    amplitude = 2 * np.abs(fft_values) / n

    if n > 0:
        amplitude[0] = amplitude[0] / 2

    return frequencies, amplitude


def sdof_response(mass, stiffness, damping_ratio,
                  force_amplitude, period, harmonics, time):

    omega_n = np.sqrt(stiffness / mass)
    c = 2 * damping_ratio * mass * omega_n

    displacement = np.ones_like(time) * (
        force_amplitude / (2 * stiffness)
    )

    rows = []

    for n in range(1, harmonics + 1):

        if n % 2 == 0:
            continue

        omega = 2 * np.pi * n / period
        force_n = 2 * force_amplitude / (n * np.pi)

        denominator = np.sqrt(
            (stiffness - mass * omega**2)**2
            + (c * omega)**2
        )

        amplitude = force_n / denominator

        phase = -np.arctan2(
            c * omega,
            stiffness - mass * omega**2
        )

        displacement += amplitude * np.sin(
            omega * time + phase
        )

        rows.append({
            "Harmonic": n,
            "Frequency (rad/s)": omega,
            "Force amplitude (kN)": force_n,
            "Displacement amplitude (m)": amplitude,
            "Frequency ratio": omega / omega_n
        })

    return displacement, omega_n, c, pd.DataFrame(rows)


def make_line_chart(x, y, title, x_title, y_title, name):
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode="lines",
        name=name,
        line=dict(width=2)
    ))

    fig.update_layout(
        title=title,
        xaxis_title=x_title,
        yaxis_title=y_title,
        template="plotly_white",
        height=420
    )

    return fig


# ----------------------- SIDEBAR ----------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a laboratory:",
    [
        "Overview",
        "Fourier Series",
        "Fourier Transform",
        "FFT Signal Analyzer",
        "Structural Dynamics",
        "Civil Engineering Applications"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Fourier Structural Engineering Lab")


# ============================================================
# PAGE 1 - OVERVIEW
# ============================================================

if page == "Overview":

    st.header("1. Introduction")

    st.markdown("""
    Fourier analysis is a mathematical method used to represent
    complicated signals as combinations of simple sinusoidal waves.

    In Civil Engineering, it is especially useful for studying:

    - Earthquake ground motion.
    - Dynamic response of buildings.
    - Bridge vibrations.
    - Wind and wave loading.
    - Structural health monitoring.
    """)

    col1, col2, col3 = st.columns(3)

    col1.metric("Main Topic", "Fourier Series")
    col2.metric("Signal Analysis", "FFT")
    col3.metric("Engineering Model", "SDOF")

    st.subheader("The central idea")

    st.latex(
        r"f(t)=\\frac{a_0}{2}+"
        r"\\sum_{n=1}^{\\infty}"
        r"[a_n\\cos(n\\omega_0t)+b_n\\sin(n\\omega_0t)]"
    )

    st.markdown("""
    A periodic function can be decomposed into a fundamental
    frequency and its harmonics.

    The Fourier Transform extends this idea to non-periodic
    signals and represents them in the frequency domain.
    """)

    st.subheader("Learning objectives")

    st.write("""
    1. Understand Fourier Series and its coefficients.
    2. Visualize harmonic decomposition.
    3. Understand the Fourier Transform.
    4. Analyze signals using FFT.
    5. Study the dynamic response of an SDOF structure.
    6. Connect mathematical theory to civil engineering.
    """)


# ============================================================
# PAGE 2 - FOURIER SERIES
# ============================================================

elif page == "Fourier Series":

    st.header("2. Fourier Series Analysis")

    st.markdown("""
    Fourier Series represents a periodic signal using sine and
    cosine functions.
    """)

    st.latex(
        r"f(t)=\\frac{a_0}{2}+"
        r"\\sum_{n=1}^{\\infty}"
        r"[a_n\\cos(n\\omega_0t)+b_n\\sin(n\\omega_0t)]"
    )

    st.subheader("Interactive square-wave analysis")

    col1, col2 = st.columns(2)

    with col1:
        amplitude = st.slider(
            "Load amplitude",
            1.0, 100.0, 20.0
        )

    with col2:
        period = st.slider(
            "Period (seconds)",
            0.5, 10.0, 3.14
        )

    harmonics = st.slider(
        "Number of harmonics",
        1,  fifty if False else  fifty if False else  fifty if False else  fifty if False else  fifty if False else 50,
        5
    )

    t = np.linspace(0, 3 * period, 2000)

    original = square_wave(t, period, amplitude)

    approximation = fourier_square(
        t, period, amplitude, harmonics
    )

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=t,
        y=original,
        name="Original square wave",
        line=dict(width=2, dash="dash")
    ))

    fig.add_trace(go.Scatter(
        x=t,
        y=approximation,
        name="Fourier approximation",
        line=dict(width=2)
    ))

    fig.update_layout(
        title="Fourier Series Approximation",
        xaxis_title="Time (s)",
        yaxis_title="Force",
        template="plotly_white",
        height=450
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Harmonic coefficients")

    rows = []

    for n in range(1, harmonics + 1):
        bn = (
            2 * amplitude / (n * np.pi)
            if n % 2 == 1 else 0
        )

        rows.append({
            "Harmonic": n,
            "Frequency (Hz)": n / period,
            "a_n": 0,
            "b_n": bn
        })

    st.dataframe(
        pd.DataFrame(rows),
        use_container_width=True
    )

    st.markdown("""
    **Engineering interpretation**

    Increasing the number of harmonics improves the approximation
    of the original square wave.

    Near discontinuities, oscillations may appear. This is related
    to the Gibbs phenomenon.
    """)


# ============================================================
# PAGE 3 - FOURIER TRANSFORM
# ============================================================

elif page == "Fourier Transform":

    st.header("3. Fourier Transform")

    st.markdown("""
    The Fourier Transform converts a time-domain signal into
    its frequency-domain representation.
    """)

    st.latex(
        r"F(\\omega)=\\int_{-\\infty}^{\\infty}"
        r"f(t)e^{-i\\omega t}\\,dt"
    )

    st.subheader("Rectangular pulse")

    col1, col2 = st.columns(2)

    with col1:
        pulse_amplitude = st.slider(
            "Pulse amplitude",
            1.0, 50.0, 20.0
        )

    with col2:
        pulse_width = st.slider(
            "Pulse duration (s)",
            0.1, 2.0, 0.5
        )

    t = np.linspace(-3, 3, 3000)
    dt = t[1] - t[0]

    signal = np.where(
        np.abs(t) <= pulse_width / 2,
        pulse_amplitude,
        0
    )

    spectrum = np.fft.fft(signal)
    frequencies = np.fft.fftfreq(len(signal), dt)

    positive = frequencies >= 0

    fig = make_subplots(
        rows=2,
        cols=1,
        subplot_titles=(
            "Time Domain",
            "Frequency Domain"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=t,
            y=signal,
            name="Pulse"
        ),
        row=1,
        col=1
    )

    fig.add_trace(
        go.Scatter(
            x=frequencies[positive],
            y=np.abs(spectrum[positive]) * dt,
            name="Spectrum"
        ),
        row=2,
        col=1
    )

    fig.update_layout(
        height=650,
        template="plotly_white"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    **Engineering applications**

    - Analysis of earthquake records.
    - Identification of dominant vibration frequencies.
    - Study of transient structural loads.
    - Signal processing in structural monitoring.
    """)


# ============================================================
# PAGE 4 - FFT SIGNAL ANALYZER
# ============================================================

elif page == "FFT Signal Analyzer":

    st.header("4. FFT Signal Analyzer")

    st.markdown("""
    Upload a CSV file containing a measured signal.
    The application will calculate its frequency spectrum.
    """)

    uploaded_file = st.file_uploader(
        "Upload CSV file",
        type=["csv"]
    )

    if uploaded_file is not None:

        data = pd.read_csv(uploaded_file)

        st.subheader("Uploaded data")
        st.dataframe(data.head(), use_container_width=True)

        numeric_columns = data.select_dtypes(
            include=np.number
        ).columns.tolist()

        if numeric_columns:

            selected_column = st.selectbox(
                "Select signal column",
                numeric_columns
            )

            sampling_rate = st.number_input(
                "Sampling frequency (Hz)",
                min_value=1.0,
                value=100.0
            )

            signal = data[selected_column].dropna().values

            if len(signal) >= 2:

                frequencies, amplitudes = calculate_fft(
                    signal,
                    sampling_rate
                )

                fig = make_line_chart(
                    frequencies,
                    amplitudes,
                    "Frequency Spectrum",
                    "Frequency (Hz)",
                    "Amplitude",
                    "FFT"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.metric(
                    "Nyquist Frequency",
                    f"{sampling_rate / 2:.2f} Hz"
                )

                st.metric(
                    "Number of Samples",
                    len(signal)
                )

                st.markdown("""
                **Nyquist criterion**

                The sampling frequency must be at least twice
                the highest frequency of interest to avoid
                aliasing under ideal sampling conditions.
                """)

            else:
                st.warning("The selected signal needs at least 2 samples.")

        else:
            st.error("No numeric columns were found in this CSV file.")

    else:

        st.info("Upload a CSV file to start signal analysis.")

        st.markdown("""
        Your CSV file should contain a numerical column such as:

        | Time | Acceleration |
        |---|---|
        | 0.00 | 0.12 |
        | 0.01 | 0.18 |
        | 0.02 | -0.05 |
        """)


# ============================================================
# PAGE 5 - STRUCTURAL DYNAMICS
# ============================================================

elif page == "Structural Dynamics":

    st.header("5. Structural Dynamics - SDOF System")

    st.markdown("""
    A Single Degree of Freedom (SDOF) system is a simplified
    structural model consisting of mass, stiffness and damping.
    """)

    st.latex(
        r"m\\ddot{u}+c\\dot{u}+ku=p(t)"
    )

    st.subheader("System parameters")

    col1, col2, col3 = st.columns(3)

    with col1:
        mass = st.number_input(
            "Mass (tonnes)",
            min_value=0.1,
            value=2.0
        )

    with col2:
        stiffness = st.number_input(
            "Stiffness (kN/m)",
            min_value=1.0,
            value=200.0
        )

    with col3:
        damping_ratio = st.number_input(
            "Damping ratio",
            min_value=0.0,
            max_value=0.99,
            value=0.05
        )

    col4, col5 = st.columns(2)

    with col4:
        force = st.number_input(
            "Force amplitude (kN)",
            min_value=0.1,
            value=20.0
        )

    with col5:
        period = st.number_input(
            "Load period (s)",
            min_value=0.1,
            value=float(np.pi)
        )

    harmonics = st.slider(
        "Number of harmonics",
        1, 51, 15
    )

    duration = 3 * period

    time = np.linspace(
        0,
        duration,
        3000
    )

    displacement, omega_n, damping, table = sdof_response(
        mass,
        stiffness,
        damping_ratio,
        force,
        period,
        harmonics,
        time
    )

    natural_frequency_hz = omega_n / (2 * np.pi)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Natural Frequency",
        f"{omega_n:.3f} rad/s"
    )

    col2.metric(
        "Natural Frequency",
        f"{natural_frequency_hz:.3f} Hz"
    )

    col3.metric(
        "Damping Coefficient",
        f"{damping:.3f} kN.s/m"
    )

    st.subheader("Applied periodic force")

    applied_force = square_wave(
        time,
        period,
        force
    )

    fig = make_line_chart(
        time,
        applied_force,
        "Periodic Rectangular Load",
        "Time (s)",
        "Force (kN)",
        "Applied force"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Steady-state displacement response")

    fig = make_line_chart(
        time,
        displacement,
        "Structural Displacement Response",
        "Time (s)",
        "Displacement (m)",
        "Displacement"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.metric(
        "Maximum Absolute Displacement",
        f"{np.max(np.abs(displacement)) * 1000:.3f} mm"
    )

    st.subheader("Harmonic contribution table")

    if not table.empty:
        st.dataframe(
            table,
            use_container_width=True
        )

        st.download_button(
            "Download harmonic results",
            data=table.to_csv(index=False),
            file_name="harmonic_results.csv",
            mime="text/csv"
        )

    st.markdown("""
    **Important interpretation**

    The natural circular frequency is:

    \\[
    \\omega_n=\\sqrt{\\frac{k}{m}}
    \\]

    When a harmonic excitation frequency approaches the
    natural frequency, resonance may occur.

    Damping reduces the amplitude of the dynamic response.

    This calculation represents the steady-state response
    to the periodic rectangular load. It does not include
    the initial transient response.
    """)


# ============================================================
# PAGE 6 - CIVIL ENGINEERING APPLICATIONS
# ============================================================

elif page == "Civil Engineering Applications":

    st.header("6. Applications in Civil Engineering")

    st.subheader("1. Earthquake Engineering")

    st.write("""
    Fourier analysis is used to study earthquake acceleration
    records and identify their dominant frequency components.

    These frequencies help engineers understand how structures
    may respond to ground motion.
    """)

    st.subheader("2. Bridge Vibrations")

    st.write("""
    Bridges are subjected to dynamic loads caused by vehicles,
    wind and pedestrian movement.

    Frequency analysis helps identify natural frequencies
    and possible resonance problems.
    """)

    st.subheader("3. Structural Health Monitoring")

    st.write("""
    Sensors installed on buildings and bridges can record
    acceleration and vibration signals.

    FFT analysis can help detect changes in structural
    dynamic characteristics.
    """)

    st.subheader("4. Wind and Wave Loading")

    st.write("""
    Wind and ocean waves can generate time-varying forces.

    Frequency-domain analysis helps engineers study
    the dynamic response of structures.
    """)

    st.subheader("5. Non-Destructive Testing")

    st.write("""
    Frequency and vibration measurements can be used
    to investigate material and structural properties
    without damaging the structure.
    """)

    st.subheader("6. Summary")

    st.success("""
    Fourier methods provide an important connection between
    mathematical signal analysis and practical structural
    engineering problems.
    """)


# ----------------------- FOOTER -----------------------------

st.markdown("---")

st.markdown("""
<div style="text-align:center; color:gray;">
Fourier Structural Engineering Lab<br>
Educational project - Civil Engineering
</div>
""", unsafe_allow_html=True)
