import streamlit as st
import time

st.set_page_config(
    page_title="Streamlit Features Demo",
    page_icon=":sparkles:",
    layout="wide"
)

st.title("Streamlit Features Demo")
st.subheader("Explore the various features of Streamlit in this demo.") 
st.write("This demo showcases different Streamlit components and functionalities.")

sidebar = st.sidebar

with sidebar:
    st.header("Sidebar")
    st.write("This is the sidebar where you can add widgets and controls.")

    user_name = st.text_input("Enter your name:")
    options = st.radio("Choose an option:", ["A", "B", "C"])
    select = st.selectbox("Select a value:", ["Value 1", "Value 2", "Value 3"])
    range = st.slider("Select a range:", 0, 100, (25, 75))

st.success(f"welcome, **{user_name}**! You have successfully logged in. selected range is {range} and selected option is {options} and selected value is {select}.")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Column 1")
    note = st.text_area("Enter some text here:", height=50, placeholder="Type something...")
    show_metrics = st.checkbox("Show metrics")
    if st.button("Submit", type="primary"):
        if note.strip() == "":
            st.warning("Please enter some text before submitting.")
        else:
            with st.spinner("Processing..."):
                time.sleep(2)  # Simulate a delay for processing
            st.info(f"The number of letters in your note is: {len(note)}")
with col2:
    st.markdown("### Column 2")
    if show_metrics:
        m1, m2, m3 = st.columns(3)
        m1.metric(label="Metric 1", value=42, delta=5)
        m2.metric(label="Metric 2", value=3.14, delta=-0.1)
        m3.metric(label="Metric 3", value=100, delta=10)
    else:
        st.caption("Metrics are hidden. Check the box in Column 1 to show metrics.")



st.divider()

st.markdown("### session state demo")

if "counter" not in st.session_state:
    st.session_state.counter = 0

c_btn1, c_btn2 = st.columns(2)

with c_btn1:
    if st.button("Increment Counter"):
        st.session_state.counter += 1
with c_btn2:
    st.write(f"Counter Value: {st.session_state.counter}")

import numpy as np
import pandas as pd

df = pd.DataFrame({ 
    "Day": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
    "Sales": [100, 150, 200, 250, 300],
    
})

st.divider()


st.line_chart(df, x="Day", y="Sales", use_container_width=True)

st.area_chart(df, x="Day", y="Sales", use_container_width=True)

st.scatter_chart(df, x="Day", y="Sales", use_container_width=True)

st.bar_chart(df, x="Day", y="Sales", use_container_width=True)




