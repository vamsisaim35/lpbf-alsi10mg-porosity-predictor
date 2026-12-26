import math

import joblib
import pandas as pd
import streamlit as st

# key: (label, unit, minimum, maximum, example). Ranges match the training data.
FIELDS = {
    "laser_power_W": ("Laser power", "W", 195, 300, 250),
    "scan_speed_mm_s": ("Scan speed", "mm/s", 800, 1000, 900),
    "layer_thickness_um": ("Layer thickness", "µm", 40, 60, 50),
    "hatch_spacing_um": ("Hatch spacing", "µm", 80, 120, 100),
}

# How soon typed values are checked: True means after a short typing pause.
LIVE = True


@st.cache_resource(show_spinner=False)
def load_model():
    return joblib.load("porosity_model.joblib")


def message_slot(parent, key, hint):
    """Show a hint under an input. An error can replace it without moving the page."""
    slot = parent.container(key=f"message-{key}").empty()
    slot.caption(hint)
    return slot


def number_box(column, key):
    """Draw one input and return its text plus the slot for its hint or error."""
    label, unit, low, high, example = FIELDS[key]
    text = column.text_input(
        f"{label} ({unit})", placeholder=f"e.g. {example}", key=key, live=LIVE)
    return text, message_slot(column, key, f"Allowed range: {low} to {high} {unit}")


def to_number(text):
    """Return the typed text as a float, or None if it is not a plain number."""
    try:
        number = float(text)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def find_errors(texts, limit_text):
    """Return {field key: message} for every invalid input."""
    errors = {}
    for key, (label, unit, low, high, _) in FIELDS.items():
        value = to_number(texts[key])
        if not texts[key].strip():
            problem = "is required"
        elif value is None:
            problem = "must be a number"
        elif value < low:
            problem = "is too low"
        elif value > high:
            problem = "is too high"
        else:
            continue
        errors[key] = f"{label} {problem}. Enter a value between {low} and {high} {unit}."

    limit = to_number(limit_text)
    if not limit_text.strip():
        problem = "is required"
    elif limit is None:
        problem = "must be a number"
    elif limit <= 0:
        problem = "is too low"
    else:
        return errors
    errors["limit"] = f"Porosity limit {problem}. Enter a value greater than 0 %, for example 0.5."
    return errors


def show_result(porosity, limit, energy):
    acceptable = porosity <= limit
    status = "good" if acceptable else "bad"
    verdict = "✓ Acceptable" if acceptable else "✕ Not acceptable"
    difference = abs(porosity - limit)
    side = "below" if acceptable else "above"
    scale = 1.25 * max(porosity, limit)
    st.html(f"""
    <div class="result-label">Predicted porosity</div>
    <div class="result-main">
      <span class="result-value">{porosity:.3f} %</span>
      <span class="verdict {status}">{verdict}</span>
    </div>
    <div class="meter" role="img"
         aria-label="Porosity {porosity:.3f} percent, limit {limit:g} percent">
      <div class="meter-fill {status}" style="width: {100 * porosity / scale:.2f}%"></div>
      <div class="meter-limit" style="left: {100 * limit / scale:.2f}%"></div>
    </div>
    <div class="meter-label" style="left: clamp(2.5rem, {100 * limit / scale:.2f}%, 100% - 2.5rem)">
      Limit {limit:g} %</div>
    <div class="result-note">{difference:.3g} percentage points {side} the limit</div>
    <div class="tiles">
      <div><div class="result-label">Porosity limit</div><b>{limit:g}</b> %</div>
      <div><div class="result-label">Energy density</div><b>{energy:.1f}</b> J/mm³</div>
    </div>
    """)


def show_empty_result(message):
    st.html(f'<div class="empty-result"><div class="empty-value">–.––– %</div>{message}</div>')


# Hide Streamlit's top bar (it covers the title) and fit the page on one screen.
# Colors are set here so the page looks the same in light and dark mode.
STYLE = """
<style>
[data-testid="stApp"] {background: #F5F7FA; color: #1B2733; color-scheme: light;}
[data-testid="stApp"] h3, [data-testid="stWidgetLabel"] p {color: #1B2733;}
[data-testid="stTextInputRootElement"], [data-testid="stTextInputRootElement"] * {background: #FFFFFF;}
[data-testid="stTextInputRootElement"] {border-color: #C9D1D9 !important;}
[data-testid="stTextInputRootElement"]:focus-within {border-color: #1F4E79 !important;}
[data-testid="stTextInputRootElement"] input {color: #1B2733; caret-color: #1B2733; -webkit-text-fill-color: #1B2733;}
[data-testid="stTextInputRootElement"] input::placeholder {color: #6B7785; -webkit-text-fill-color: #6B7785;}
[data-testid="stBaseButton-primary"] {background: #1F4E79 !important; border-color: #1F4E79 !important; color: #FFFFFF !important;}
[data-testid="stBaseButton-primary"]:hover {background: #12283E !important; border-color: #12283E !important;}
[data-testid="stBaseButton-primary"]:focus-visible {box-shadow: 0 0 0 3px rgba(31, 78, 121, 0.5) !important;}
[data-testid="stHeader"], [data-testid="InputInstructions"] {display: none;}
[data-testid="stMainBlockContainer"] {max-width: 1200px; padding-top: 1.25rem; padding-bottom: 1rem;}
.st-key-banner, .st-key-parameters, .st-key-result {border-radius: 0.75rem;}
.st-key-banner {gap: 0.25rem; padding: 1rem 1.5rem;
  background: linear-gradient(100deg, #12304D, #1F5F99);}
.st-key-banner h1, .st-key-banner p {color: #FFFFFF; padding: 0; margin: 0;}
.st-key-banner h1 {font-size: 1.75rem;}
.st-key-banner [data-testid="stMarkdownContainer"] {margin-bottom: 0;}
.st-key-parameters, .st-key-result {background: #FFFFFF; padding: 1.25rem 1.5rem;
  border-color: #DCE3EA; box-shadow: 0 2px 10px rgba(18, 48, 77, 0.07);}
.st-key-parameters, .st-key-parameters [data-testid="stVerticalBlock"] {gap: 0.4rem;}
[data-testid="stMain"] h3 {font-size: 1.15rem; padding: 0 0 0.9rem;}
[class*="st-key-message-"] {min-height: 2.75rem;}
[class*="st-key-message-"] p {font-size: 0.85rem; line-height: 1.35;}
[class*="st-key-message-"] .stMarkdownColoredText {color: #A12B2B !important;}
.st-key-message-limit {min-height: 1.9rem;}
[class*="st-key-message-"] [data-testid="stCaptionContainer"], [class*="st-key-message-"] [data-testid="stCaptionContainer"] p {color: #52606D; opacity: 1;}

.result-label {font-size: 0.875rem; color: #52606D;}
.result-main {display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem 1rem; margin-top: 0.25rem;}
.result-value {font-size: 3rem; font-weight: 700; line-height: 1.2; color: #12304D;}
.verdict {padding: 0.35rem 0.85rem; border-radius: 1rem; font-weight: 600; white-space: nowrap;}
.verdict.good {background: #E3F4E8; color: #14603A;}
.verdict.bad {background: #FCE8E8; color: #9B1C1C;}
.meter {position: relative; height: 0.75rem; margin-top: 1.75rem; border-radius: 4px; background: #E6EBF0;}
.meter-fill {height: 100%; border-radius: 0 4px 4px 0;}
.meter-fill.good {background: #1E8E50;}
.meter-fill.bad {background: #C93535;}
.meter-limit {position: absolute; top: -0.35rem; bottom: -0.35rem; width: 2px; background: #1B2733;
  box-shadow: 0 0 0 2px #FFFFFF;}
.meter-label {position: relative; width: max-content; transform: translateX(-50%);
  margin-top: 0.5rem; font-size: 0.85rem; font-weight: 600;}
.result-note {margin-top: 0.75rem; color: #52606D;}
.tiles {display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; margin-top: 1.5rem;}
.tiles > div {padding: 0.85rem 1rem; border-radius: 0.5rem; background: #F3F6F9;}
.tiles b {font-size: 1.5rem;}
.empty-result {padding: 6rem 1rem 0; text-align: center; color: #52606D;}
.empty-value {margin-bottom: 0.75rem; font-size: 3rem; font-weight: 700; color: #C5CFD9;}
</style>
"""

st.set_page_config(page_title="AlSi10Mg Porosity Predictor", layout="wide")
st.html(STYLE)

with st.container(key="banner", gap="small"):
    st.title("AlSi10Mg Porosity Predictor", anchor=False)
    st.markdown("Laser powder bed fusion (L-PBF): estimate part porosity from process parameters")

form_side, result_side = st.columns([3, 2])

with form_side.container(border=True, key="parameters"):
    st.subheader("Process parameters", anchor=False)
    texts, slots = {}, {}
    keys = list(FIELDS)
    for row_keys in (keys[:2], keys[2:]):
        for column, key in zip(st.columns(2), row_keys):
            texts[key], slots[key] = number_box(column, key)
    st.subheader("Acceptance criterion", anchor=False)
    limit_text = st.text_input("Maximum acceptable porosity (%)", value="0.5", key="limit", live=LIVE)
    slots["limit"] = message_slot(st, "limit", "Must be greater than 0 %")
    if st.button("Predict porosity", type="primary", width="stretch"):
        st.session_state.checked = True
        st.session_state.predicted_inputs = (texts, limit_text)

# After the first click, errors update while typing. The result needs a new click:
# any change to the inputs clears it.
checked = st.session_state.get("checked", False)
if st.session_state.get("predicted_inputs") != (texts, limit_text):
    st.session_state.predicted_inputs = None
show_prediction = st.session_state.predicted_inputs is not None

errors = find_errors(texts, limit_text) if checked else {}
for key, message in errors.items():
    slots[key].markdown(f":red[:material/error: {message}]")

with result_side.container(border=True, key="result", height="stretch"):
    st.subheader("Result", anchor=False)
    if show_prediction and not errors:
        values = {key: to_number(text) for key, text in texts.items()}
        limit = to_number(limit_text)
        energy = 1_000_000 * values["laser_power_W"] / (
            values["scan_speed_mm_s"] * values["layer_thickness_um"] * values["hatch_spacing_um"])
        row = pd.DataFrame([{**values, "energy": energy}])
        porosity = round(float(load_model().predict(row)[0]), 3)
        show_result(porosity, limit, energy)
    elif errors:
        show_empty_result("Correct the values marked in red, then select <b>Predict porosity</b>.")
    else:
        show_empty_result("Enter the process parameters and select <b>Predict porosity</b>.")


# Load the model while the user is typing, so the first prediction is quick.
load_model()