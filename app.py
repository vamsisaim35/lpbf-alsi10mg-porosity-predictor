import joblib
import pandas as pd
import streamlit as st

model = joblib.load("porosity_model.joblib")

st.title("AlSi10Mg porosity predictor")
st.warning("Student demo. Trained on synthetic data. Not for real parts.")

power = st.slider("Laser power (W)", 195, 300, 250)
speed = st.slider("Scan speed (mm/s)", 800, 1000, 900)
layer = st.slider("Layer thickness (um)", 40, 60, 50)
hatch = st.slider("Hatch spacing (um)", 80, 120, 100)
limit = st.number_input("Acceptable porosity limit (%)", 0.05, 5.0, 0.5, 0.05)

if st.button("Predict"):
    energy = 1000000 * power / (speed * layer * hatch)
    new = pd.DataFrame([{
        "laser_power_W": power, "scan_speed_mm_s": speed,
        "layer_thickness_um": layer, "hatch_spacing_um": hatch,
        "energy": energy}])
    porosity = round(float(model.predict(new)[0]), 3)

    st.metric("Predicted porosity", f"{porosity:.3f} %")
    if porosity <= limit:
        st.success(f"Acceptable: {porosity:.3f} % is within the {limit} % limit")
    else:
        st.error(f"Not acceptable: {porosity:.3f} % exceeds the {limit} % limit")
    st.write("Energy density:", round(energy, 1), "J/mm3")
