
import streamlit as st
import sympy as sp
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Structural Dynamics Solver")

st.title("Mass-Spring-Damper Solver")
st.write("Laplace Transform - Constant Force")

# Input parameters
m = st.number_input("Mass m (kg)", min_value=0.01, value=1.0)
c = st.number_input("Damping c (N.s/m)", min_value=0.0, value=2.0)
k = st.number_input("Stiffness k (N/m)", min_value=0.01, value=5.0)
P = st.number_input("Force P (N)", value=10.0)

T = st.number_input("Simulation time (s)", min_value=1.0, value=10.0)

if st.button("Calculate"):

    s, t = sp.symbols('s t', positive=True)

    # Laplace domain
    X = P / (s * (m*s**2 + c*s + k))

    # Inverse Laplace transform
    x = sp.inverse_laplace_transform(X, s, t)
    x = sp.simplify(x)

    v = sp.diff(x, t)
    a = sp.diff(v, t)

    st.subheader("1. Laplace Solution")
    st.latex("X(s)=" + sp.latex(X))

    st.subheader("2. Displacement Equation")
    st.latex("x(t)=" + sp.latex(x))

    st.subheader("3. Velocity")
    st.latex("v(t)=" + sp.latex(v))

    st.subheader("4. Acceleration")
    st.latex("a(t)=" + sp.latex(a))

    # Numerical calculations
    time = np.linspace(0, T, 500)

    fx = sp.lambdify(t, x, "numpy")
    fv = sp.lambdify(t, v, "numpy")
    fa = sp.lambdify(t, a, "numpy")

    displacement = np.array(fx(time), dtype=float)
    velocity = np.array(fv(time), dtype=float)
    acceleration = np.array(fa(time), dtype=float)

    # Plot results
    fig, axes = plt.subplots(3, 1, figsize=(9, 10))

    axes[0].plot(time, displacement)
    axes[0].set_title("Displacement x(t)")
    axes[0].set_ylabel("Displacement (m)")
    axes[0].grid()

    axes[1].plot(time, velocity)
    axes[1].set_title("Velocity v(t)")
    axes[1].set_ylabel("Velocity (m/s)")
    axes[1].grid()

    axes[2].plot(time, acceleration)
    axes[2].set_title("Acceleration a(t)")
    axes[2].set_ylabel("Acceleration (m/s²)")
    axes[2].set_xlabel("Time (s)")
    axes[2].grid()

    st.pyplot(fig)

    st.subheader("5. Final Displacement")
    st.success(f"Static displacement = {P/k:.4f} m")