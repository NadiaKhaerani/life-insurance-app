import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="FutureShield Life",
    page_icon="🛡️",
    layout="wide"
)

# ==================================================
# PREMIUM SKY BLUE UI
# ==================================================
st.markdown("""
<style>

/* App background */
.stApp{
    background:
    linear-gradient(
        180deg,
        #dff4ff 0%,
        #eef9ff 45%,
        #ffffff 100%
    );
}

/* Main spacing */
.block-container{
    padding-top:2rem;
    padding-bottom:2rem;
}

/* Sidebar */
section[data-testid="stSidebar"]{
    background:
    linear-gradient(
        180deg,
        #87CEFA 0%,
        #d8f1ff 100%
    );
    border-right:
    1px solid #d9eefb;
}

/* Hero Card */
.hero-card{
    background:
    rgba(255,255,255,0.75);
    border-radius:32px;
    padding:35px;
    backdrop-filter: blur(18px);
    box-shadow:
    0 12px 40px
    rgba(0,0,0,0.08);
    border:
    1px solid rgba(255,255,255,0.8);
}

/* Title */
.hero-title{
    font-size:52px;
    font-weight:800;
    color:#0c4d7d;
    margin-bottom:0;
}

/* Subtitle */
.hero-sub{
    color:#5480a4;
    font-size:20px;
    margin-top:6px;
}

/* Metric card */
.metric-card{
    background:
    rgba(255,255,255,0.85);
    border-radius:28px;
    padding:35px;
    text-align:center;
    border:1px solid #dcefff;
    box-shadow:
    0 10px 30px
    rgba(82,145,194,0.15);
}

.metric-title{
    color:#5c7e9e;
    font-size:18px;
    font-weight:600;
}

.metric-value{
    color:#0c4d7d;
    font-size:34px;
    font-weight:800;
}

/* Footer */
.footer{
    text-align:center;
    color:#6f8ca7;
    font-size:14px;
    margin-top:50px;
}

/* Headings */
h1,h2,h3{
    color:#17496f !important;
}

</style>
""", unsafe_allow_html=True)

# ==================================================
# HERO SECTION
# ==================================================
st.markdown("""
<div class="hero-card">

<div class="hero-title">
🛡️ FutureShield Life
</div>

<div class="hero-sub">
Luxury Insurance Pricing Dashboard
</div>

<br>

Educational actuarial pricing model using
mortality assumptions, expected benefit,
reserve calculation, and interest rate sensitivity.

</div>
""", unsafe_allow_html=True)

st.write("")

# ==================================================
# LOAD MORTALITY TABLE
# ==================================================
df = pd.read_excel(
    "Mortality_Rate_Table.xlsx",
    engine="openpyxl"
)

df.columns = df.columns.str.strip()

# ==================================================
# GET QX
# ==================================================
def get_qx(age, gender):

    age = int(age)

    if gender.lower() == "male":
        column = "Male"
    else:
        column = "Female"

    row = df.loc[
        df["Age"] == age,
        column
    ]

    if row.empty:
        return 0.999999

    qx = float(row.values[0])

    qx = min(
        max(qx, 0.000001),
        0.999999
    )

    return qx

# ==================================================
# SURVIVAL FUNCTION
# ==================================================
def tpx(age, gender, t):

    survival = 1.0

    for k in range(int(t)):

        qx = get_qx(
            age + k,
            gender
        )

        survival *= (
            1 - qx
        )

    return survival

# ==================================================
# TERM LIFE
# ==================================================
def expected_benefit_term(
    age,
    gender,
    benefit,
    term,
    interest
):

    v = 1 / (1 + interest)

    epv = 0

    for t in range(term):

        survival = tpx(
            age,
            gender,
            t
        )

        qx = get_qx(
            age + t,
            gender
        )

        epv += (
            (v ** (t + 1))
            * survival
            * qx
        )

    epv *= benefit

    return epv


def premium_term(
    age,
    gender,
    benefit,
    term,
    interest
):

    v = 1 / (
        1 + interest
    )

    epv_benefit = (
        expected_benefit_term(
            age,
            gender,
            benefit,
            term,
            interest
        )
    )

    epv_premium = 0

    for t in range(term):

        survival = tpx(
            age,
            gender,
            t
        )

        epv_premium += (
            (v ** t)
            * survival
        )

    premium = (
        epv_benefit
        / epv_premium
    )

    return premium

# ==================================================
# RESERVE TERM
# ==================================================
def reserve_term(
    age,
    gender,
    benefit,
    term,
    interest
):

    premium = premium_term(
        age,
        gender,
        benefit,
        term,
        interest
    )

    v = 1 / (
        1 + interest
    )

    reserves = []

    for t in range(term + 1):

        if t == 0:
            reserves.append(
                (t, 0)
            )
            continue

        future_benefit = 0
        future_premium = 0

        remaining_term = (
            term - t
        )

        for k in range(
            remaining_term
        ):

            survival = tpx(
                age + t,
                gender,
                k
            )

            qx = get_qx(
                age + t + k,
                gender
            )

            future_benefit += (
                (v ** (k + 1))
                * survival
                * qx
            )

            future_premium += (
                (v ** k)
                * survival
            )

        future_benefit *= (
            benefit
        )

        future_premium *= (
            premium
        )

        reserve = (
            future_benefit
            - future_premium
        )

        reserves.append(
            (t, reserve)
        )

    return reserves


# ==================================================
# WHOLE LIFE
# ==================================================
def expected_benefit_whole(
    age,
    gender,
    benefit,
    interest
):

    v = 1 / (
        1 + interest
    )

    epv = 0

    terminal_age = int(
        df["Age"].max()
    )

    remaining_term = (
        terminal_age
        - age
    )

    for t in range(
        remaining_term
    ):

        survival = tpx(
            age,
            gender,
            t
        )

        qx = get_qx(
            age + t,
            gender
        )

        epv += (
            (v ** (t + 1))
            * survival
            * qx
        )

    epv *= benefit

    return epv


def premium_whole(
    age,
    gender,
    benefit,
    interest
):

    v = 1 / (
        1 + interest
    )

    epv_benefit = (
        expected_benefit_whole(
            age,
            gender,
            benefit,
            interest
        )
    )

    terminal_age = int(
        df["Age"].max()
    )

    remaining_term = (
        terminal_age
        - age
    )

    epv_premium = 0

    for t in range(
        remaining_term
    ):

        survival = tpx(
            age,
            gender,
            t
        )

        epv_premium += (
            (v ** t)
            * survival
        )

    premium = (
        epv_benefit
        / epv_premium
    )

    return premium


# ==================================================
# ENDOWMENT
# ==================================================
def expected_benefit_endowment(
    age,
    gender,
    benefit,
    term,
    interest
):

    v = 1 / (
        1 + interest
    )

    death_epv = 0

    for t in range(term):

        survival = tpx(
            age,
            gender,
            t
        )

        qx = get_qx(
            age + t,
            gender
        )

        death_epv += (
            (v ** (t + 1))
            * survival
            * qx
        )

    death_epv *= benefit

    survival_prob = tpx(
        age,
        gender,
        term
    )

    survival_epv = (
        0.70
        * benefit
        * (v ** term)
        * survival_prob
    )

    total_epv = (
        death_epv
        + survival_epv
    )

    return total_epv


def premium_endowment(
    age,
    gender,
    benefit,
    term,
    interest
):

    v = 1 / (
        1 + interest
    )

    epv_benefit = (
        expected_benefit_endowment(
            age,
            gender,
            benefit,
            term,
            interest
        )
    )

    epv_premium = 0

    for t in range(term):

        survival = tpx(
            age,
            gender,
            t
        )

        epv_premium += (
            (v ** t)
            * survival
        )

    premium = (
        epv_benefit
        / epv_premium
    )

    return premium

# ==================================================
# SIDEBAR INPUTS
# ==================================================
st.sidebar.title(
    "Policy Inputs"
)

product = st.sidebar.selectbox(
    "Select Product",
    [
        "SecureTerm",
        "ForeverLife",
        "EduFuture Plan"
    ]
)

age = st.sidebar.selectbox(
    "Age",
    list(range(0,111)),
    index=35
)

gender = st.sidebar.selectbox(
    "Gender",
    [
        "Male",
        "Female"
    ]
)

interest_input = (
    st.sidebar.number_input(
        "Interest Rate (%)",
        value=6.0,
        step=0.01
    )
)

# user types 5.25 → 5.25%
interest = (
    interest_input / 100
)

benefit = st.sidebar.number_input(
    "Benefit",
    min_value=100000,
    max_value=1000000000,
    value=500000000,
    step=100000
)

payment = st.sidebar.selectbox(
    "Payment Frequency",
    [
        "Annual",
        "Semi-Annual",
        "Quarterly",
        "Monthly"
    ]
)

term = None

if product == "SecureTerm":

    term = st.sidebar.number_input(
        "Term (max 20)",
        min_value=1,
        max_value=20,
        value=20
    )

elif product == "EduFuture Plan":

    term = st.sidebar.number_input(
        "Term (max 20)",
        min_value=1,
        max_value=20,
        value=20
    )

elif product == "ForeverLife":

    st.sidebar.info(
        "Whole Life Insurance"
    )

calculate = (
    st.sidebar.button(
        "Calculate Premium"
    )
)

# ==================================================
# CALCULATE
# ==================================================
if calculate:

    if product == "SecureTerm":

        annual_premium = premium_term(
            age,
            gender,
            benefit,
            term,
            interest
        )

        epv = (
            expected_benefit_term(
                age,
                gender,
                benefit,
                term,
                interest
            )
        )

        reserve = reserve_term(
            age,
            gender,
            benefit,
            term,
            interest
        )

    elif product == "EduFuture Plan":

        annual_premium = (
            premium_endowment(
                age,
                gender,
                benefit,
                term,
                interest
            )
        )

        epv = (
            expected_benefit_endowment(
                age,
                gender,
                benefit,
                term,
                interest
            )
        )

        # tetap sama seperti sebelumnya
        reserve = reserve_term(
            age,
            gender,
            benefit,
            term,
            interest
        )

    else:

        annual_premium = (
            premium_whole(
                age,
                gender,
                benefit,
                interest
            )
        )

        epv = (
            expected_benefit_whole(
                age,
                gender,
                benefit,
                interest
            )
        )

        reserve = reserve_term(
            age,
            gender,
            benefit,
            20,
            interest
        )

    # payment frequency
    if payment == "Monthly":

        premium = (
            annual_premium / 12
        )

    elif payment == "Quarterly":

        premium = (
            annual_premium / 4
        )

    elif payment == "Semi-Annual":

        premium = (
            annual_premium / 2
        )

    else:

        premium = annual_premium

    # ==================================================
    # METRIC CARDS
    # ==================================================
    col1, col2 = st.columns(2)

    with col1:

        st.markdown(f"""
        <div class="metric-card">

        <div class="metric-title">
        Premium ({payment})
        </div>

        <div class="metric-value">
        Rp {premium:,.2f}
        </div>

        </div>
        """,
        unsafe_allow_html=True)

    with col2:

        st.markdown(f"""
        <div class="metric-card">

        <div class="metric-title">
        Expected Benefit
        </div>

        <div class="metric-value">
        Rp {epv:,.2f}
        </div>

        </div>
        """,
        unsafe_allow_html=True)

    # ==================================================
    # RESERVE TABLE
    # ==================================================
    reserve_df = pd.DataFrame(
        reserve,
        columns=[
            "Year",
            "Reserve"
        ]
    )

    st.write("")

    st.subheader(
        "📈 Premium Reserve Projection"
    )

    fig, ax = plt.subplots(
        figsize=(14,6)
    )

    ax.plot(
        reserve_df["Year"],
        reserve_df["Reserve"] / 1_000_000,
        linewidth=4,
        marker="o"
    )

    ax.fill_between(
        reserve_df["Year"],
        reserve_df["Reserve"] / 1_000_000,
        alpha=0.15
    )

    ax.grid(
        alpha=0.20,
        linestyle="--"
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.set_title(
        "FutureShield Reserve Growth",
        fontsize=18,
        fontweight="bold"
    )

    ax.set_xlabel(
        "Policy Year",
        fontsize=12
    )

    ax.set_ylabel(
        "Reserve (IDR Millions)",
        fontsize=12
    )

    # angka biasa tanpa M
    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda x, p:
            f"{x:.0f}"
        )
    )

    ax.set_xticks(
        reserve_df["Year"]
    )

    st.pyplot(fig)

    # ==================================================
    # RESERVE TABLE
    # ==================================================
    reserve_display = (
        reserve_df.copy()
    )

    reserve_display[
        "Reserve"
    ] = reserve_display[
        "Reserve"
    ].apply(
        lambda x:
        f"Rp {x:,.2f}"
    )

    st.subheader(
        "📋 Reserve Table"
    )

    st.dataframe(
        reserve_display,
        use_container_width=True
    )

# ==================================================
# MORTALITY TABLE
# ==================================================
with st.expander(
    "📑 Mortality Table"
):

    mortality_display = (
        df.copy()
    )

    for col in mortality_display.columns:

        if col != "Age":

            mortality_display[
                col
            ] = (
                mortality_display[
                    col
                ].apply(
                    lambda x:
                    f"{x:.5f}"
                    if isinstance(
                        x,
                        (float,int)
                    )
                    else x
                )
            )

    st.dataframe(
        mortality_display,
        use_container_width=True,
        height=450
    )

# ==================================================
# FOOTER
# ==================================================
st.markdown("""
<div class="footer">

FutureShield Life © 2026 <br>
Premium Educational Actuarial Model

</div>
""", unsafe_allow_html=True)