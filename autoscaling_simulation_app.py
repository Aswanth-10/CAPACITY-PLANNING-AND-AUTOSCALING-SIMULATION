import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import random

# -------------------------------
# STREAMLIT PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Cloud Autoscaling Simulation", layout="wide")

st.title("☁️ Cloud Capacity Planning & Autoscaling Simulation")
st.markdown("""
This dashboard simulates **capacity planning** and **autoscaling** in a cloud environment.  
You can tweak parameters below and watch how the system reacts to workload changes!
""")

# -------------------------------
# SIDEBAR CONFIGURATION
# -------------------------------
st.sidebar.header("⚙️ Simulation Parameters")

time_steps = st.sidebar.slider("Simulation Duration (time steps)", 20, 200, 60)
max_capacity_per_instance = st.sidebar.slider("Capacity per Instance (req/sec)", 20, 200, 50)
cpu_threshold_high = st.sidebar.slider("Scale Up Threshold (%)", 50, 90, 70)
cpu_threshold_low = st.sidebar.slider("Scale Down Threshold (%)", 10, 50, 30)
min_instances = st.sidebar.slider("Minimum Instances", 1, 5, 1)
max_instances = st.sidebar.slider("Maximum Instances", 5, 20, 10)
instance_cost = st.sidebar.number_input("Cost per Instance per Step ($)", 0.1, 5.0, 0.5)
workload_pattern = st.sidebar.selectbox("Workload Pattern", ["Random", "Wave", "Spike"])

st.sidebar.markdown("---")
st.sidebar.info("Adjust these values and rerun to observe autoscaling behavior dynamically.")

# -------------------------------
# STEP 1: WORKLOAD GENERATION
# -------------------------------
def generate_workload(pattern, steps):
    if pattern == "Random":
        return [random.randint(10, 400) for _ in range(steps)]
    elif pattern == "Wave":
        return [200 + 150 * np.sin(i / 5) + random.randint(-30, 30) for i in range(steps)]
    elif pattern == "Spike":
        workload = []
        for i in range(steps):
            if i % 20 < 5:
                workload.append(random.randint(300, 400))
            else:
                workload.append(random.randint(50, 150))
        return workload

workload = generate_workload(workload_pattern, time_steps)

# -------------------------------
# STEP 2: SIMULATION LOGIC
# -------------------------------
instances = [min_instances]
cpu_usage = []
predicted_workload = []
total_cost = 0
actions = []

for t in range(time_steps):
    current_instances = instances[-1]
    current_load = workload[t]

    # Simple moving average prediction
    if t >= 3:
        prediction = int(np.mean(workload[t-3:t]))
    else:
        prediction = current_load
    predicted_workload.append(prediction)

    # CPU utilization
    capacity = current_instances * max_capacity_per_instance
    utilization = min(100, (current_load / capacity) * 100)
    cpu_usage.append(utilization)

    # Autoscaling rules
    if utilization > cpu_threshold_high and current_instances < max_instances:
        current_instances += 1
        action = "Scale Up"
    elif utilization < cpu_threshold_low and current_instances > min_instances:
        current_instances -= 1
        action = "Scale Down"
    else:
        action = "Stable"

    instances.append(current_instances)
    actions.append(action)
    total_cost += current_instances * instance_cost

# -------------------------------
# STEP 3: DATA PREPARATION
# -------------------------------
df = pd.DataFrame({
    "Time": list(range(time_steps)),
    "Workload": workload,
    "Predicted": predicted_workload,
    "CPU_Usage(%)": cpu_usage,
    "Instances": instances[:-1],
    "Action": actions
})

# -------------------------------
# STEP 4: VISUALIZATION
# -------------------------------
st.subheader("📊 Simulation Results")

# Plot workload and prediction
fig1 = go.Figure()
fig1.add_trace(go.Scatter(x=df["Time"], y=df["Workload"], mode='lines', name='Actual Workload', line=dict(color='blue')))
fig1.add_trace(go.Scatter(x=df["Time"], y=df["Predicted"], mode='lines', name='Predicted Load', line=dict(color='orange', dash='dash')))
fig1.update_layout(title="Workload vs Predicted Load", xaxis_title="Time", yaxis_title="Requests/sec")
st.plotly_chart(fig1, use_container_width=True)

# Plot CPU Utilization
fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=df["Time"], y=df["CPU_Usage(%)"], mode='lines', name='CPU Usage (%)', line=dict(color='green')))
fig2.add_hline(y=cpu_threshold_high, line_dash="dash", line_color="red", annotation_text="High Threshold")
fig2.add_hline(y=cpu_threshold_low, line_dash="dash", line_color="orange", annotation_text="Low Threshold")
fig2.update_layout(title="CPU Utilization Over Time", xaxis_title="Time", yaxis_title="CPU Usage (%)")
st.plotly_chart(fig2, use_container_width=True)

# Plot Instances
fig3 = go.Figure()
fig3.add_trace(go.Scatter(x=df["Time"], y=df["Instances"], mode='lines+markers', name='Instances', line=dict(color='purple')))
fig3.update_layout(title="Autoscaling Instance Count", xaxis_title="Time", yaxis_title="Instances")
st.plotly_chart(fig3, use_container_width=True)

# -------------------------------
# STEP 5: SUMMARY & INSIGHTS
# -------------------------------
st.subheader("📋 Summary Metrics")

col1, col2, col3 = st.columns(3)
col1.metric("Total Simulation Time", f"{time_steps} steps")
col2.metric("Total Cost", f"${total_cost:.2f}")
col3.metric("Average CPU Utilization", f"{np.mean(cpu_usage):.1f}%")

st.markdown("### 🧾 Autoscaling Actions Log")
st.dataframe(df[["Time", "Workload", "CPU_Usage(%)", "Instances", "Action"]].tail(15), use_container_width=True)

st.markdown("---")
st.success("✅ Simulation complete! You can tweak the parameters in the sidebar to explore different autoscaling behaviors.")
