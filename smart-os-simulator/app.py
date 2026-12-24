
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime
from pathlib import Path
import pandas as pd
from modules.cpu_scheduling import schedule_cpu
from modules.process_management import ProcessManager
from modules.memory_management import MemoryManager
from modules.file_management import FileManager
from modules.disk_management import schedule_disk
from modules.system_monitor import get_system_info

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="SMART OS SIMULATOR",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "process_manager" not in st.session_state:
    st.session_state.process_manager = ProcessManager()

if "memory_manager" not in st.session_state:
    st.session_state.memory_manager = MemoryManager(2048)

if "file_manager" not in st.session_state:
    st.session_state.file_manager = FileManager(
        Path(__file__).resolve().parent / "storage"
    )

# -------------------------------
# CUSTOM CSS
# -------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: white;
}
[data-testid="stSidebar"] {
    background-color: #172235;
}
.metric-card {
    background: #1d2b40;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #34445c;
}
h1, h2, h3 {
    color: #60a5fa;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("💻 SMART OS")
st.sidebar.caption("Operating System Simulator")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "CPU Scheduling",
        "Process Management",
        "Memory Management",
        "File Management",
        "Disk Management",
        "System Monitoring"
    ]
)

st.sidebar.divider()
st.sidebar.info("Advanced OS Simulation Project")

# -------------------------------
# DASHBOARD
# -------------------------------

if page == "Dashboard":

    st.title("SMART OS SIMULATOR")
    st.subheader("Operating System Management Dashboard")

    st.write(
        "Welcome to the advanced operating system "
        "simulation and monitoring environment."
    )

    info = get_system_info()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("CPU Usage", f"{info['CPU Usage']}%")

    with col2:
        st.metric("RAM Usage", f"{info['RAM Usage']}%")

    with col3:
        st.metric("Disk Usage", f"{info['Disk Usage']}%")

    st.divider()

    st.subheader("System Information")

    st.write("**Operating System:**", info["OS"])
    st.write("**Platform:**", info["Platform"])
    st.write("**Processor:**", info["Processor"])

    st.divider()

    st.subheader("Available OS Modules")

    modules = [
        "CPU Scheduling",
        "Process Management",
        "Memory Management",
        "File Management",
        "Disk Management",
        "System Monitoring"
    ]

    cols = st.columns(3)

    for i, module in enumerate(modules):
        with cols[i % 3]:
            st.info(f"⚙️ {module}")

# -------------------------------
# OTHER MODULE PLACEHOLDERS
# -------------------------------

elif page == "CPU Scheduling":
    st.title("⚙️ CPU Scheduling Simulator")
    st.write(
        "Simulate CPU scheduling algorithms and compare "
        "their performance."
    )

    st.divider()

    algorithm = st.selectbox(
        "Select Scheduling Algorithm",
        ["FCFS", "SJF", "Priority", "Round Robin"]
    )

    quantum = 2

    if algorithm == "Round Robin":
        quantum = st.number_input(
            "Time Quantum",
            min_value=1,
            value=2,
            step=1
        )

    st.subheader("Process Input")

    default_data = pd.DataFrame([
        {"PID": "P1", "Arrival": 0, "Burst": 5, "Priority": 2},
        {"PID": "P2", "Arrival": 1, "Burst": 3, "Priority": 1},
        {"PID": "P3", "Arrival": 2, "Burst": 8, "Priority": 3},
        {"PID": "P4", "Arrival": 3, "Burst": 2, "Priority": 2}
    ])

    if "cpu_processes" not in st.session_state:
        st.session_state.cpu_processes = default_data

    edited_data = st.data_editor(
        st.session_state.cpu_processes,
        num_rows="dynamic",
        use_container_width=True,
        key="cpu_process_editor",
        column_config={
            "PID": st.column_config.TextColumn(
                "Process ID", required=True
            ),
            "Arrival": st.column_config.NumberColumn(
                "Arrival Time", min_value=0, step=1
            ),
            "Burst": st.column_config.NumberColumn(
                "Burst Time", min_value=1, step=1
            ),
            "Priority": st.column_config.NumberColumn(
                "Priority", min_value=0, step=1
            )
        }
    )

    st.caption(
        "Lower priority number means higher priority. "
        "Burst time must be greater than zero."
    )

    if st.button("▶ Run CPU Scheduling", type="primary"):

        try:
            data = edited_data.copy()

            if data.empty:
                raise ValueError("Add at least one process.")

            if data.isnull().any().any():
                raise ValueError(
                    "Please fill in all process information."
                )

            processes = data.to_dict("records")

            output = schedule_cpu(
                processes,
                algorithm,
                quantum
            )

            st.session_state.cpu_output = output
            st.session_state.cpu_algorithm = algorithm

        except (ValueError, TypeError, KeyError) as error:
            st.error(str(error))

    if "cpu_output" in st.session_state:

        output = st.session_state.cpu_output

        st.divider()
        st.subheader("Scheduling Results")

        col1, col2 = st.columns(2)

        col1.metric(
            "Average Waiting Time",
            f"{output['average_wt']:.2f}"
        )

        col2.metric(
            "Average Turnaround Time",
            f"{output['average_tat']:.2f}"
        )

        st.subheader("Process Performance Table")

        result_df = pd.DataFrame(output["results"])

        st.dataframe(
            result_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Gantt Chart")

        import plotly.express as px

        chart_df = pd.DataFrame(output["segments"])
        chart_df["Duration"] = chart_df["End"] - chart_df["Start"]

        fig = px.bar(
            chart_df,
            x="Duration",
            base="Start",
            y="Process",
            orientation="h",
            color="Process",
            text="Process",
            hover_data=["Start", "End"],
            title="CPU Execution Timeline"
        )

        fig.update_traces(
            width=0.6,
            textposition="inside"
        )

        fig.update_layout(
            xaxis_title="CPU Time",
            yaxis_title="Process",
            showlegend=False,
            height=350
        )

        fig.update_xaxes(
            tickmode="linear",
            dtick=1
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.success(
            f"Scheduling completed using "
            f"{st.session_state.cpu_algorithm}."
        )

        st.download_button(
            "Download Results CSV",
            data=result_df.to_csv(index=False),
            file_name="cpu_scheduling_results.csv",
            mime="text/csv"
        )

elif page == "Process Management":
    st.title("⚙️ Process Management")
    st.write("Create processes and manage their lifecycle states.")

    manager = st.session_state.process_manager

    st.subheader("➕ Create Process")

    with st.form("create_process_form"):
        process_name = st.text_input("Process Name")
        burst_time = st.number_input(
            "Burst Time",
            min_value=1,
            value=5,
            step=1
        )
        priority = st.number_input(
            "Priority",
            min_value=0,
            value=1,
            step=1
        )
        create_process = st.form_submit_button(
            "Create Process",
            type="primary"
        )

    if create_process:
        try:
            process = manager.create_process(
                process_name,
                int(burst_time),
                int(priority)
            )
            st.success(
                f"Process {process['PID']} created successfully!"
            )
        except ValueError as error:
            st.error(str(error))

    st.divider()

    if "process_feedback" in st.session_state:
        st.success(st.session_state.pop("process_feedback"))

    if manager.processes:
        st.subheader("📋 Process List")
        st.dataframe(
            pd.DataFrame(manager.processes),
            use_container_width=True,
            hide_index=True
        )

    st.divider()
    st.subheader("📊 Process Statistics")

    stats = manager.get_statistics()
    columns = st.columns(5)
    state_colors = {
        "NEW": "🔵",
        "READY": "🟢",
        "RUNNING": "🟣",
        "WAITING": "🟠",
        "TERMINATED": "🔴"
    }

    for column, state in zip(columns, stats):
        column.metric(
            f"{state_colors[state]} {state}",
            stats[state]
        )

    st.divider()
    st.subheader("⚙️ Process Control")

    if manager.processes:
        process_options = {
            f"{process['PID']} - {process['Name']} ({process['State']})":
                process["PID"]
            for process in manager.processes
        }
        selected_label = st.selectbox(
            "Select Process",
            list(process_options.keys()),
            key="selected_process"
        )
        selected_pid = process_options[selected_label]
        selected_process = manager.get_process(selected_pid)

        actions = [
            ("Admit to Ready", manager.admit_process, {"NEW"}),
            ("Run Process", manager.run_process, {"READY"}),
            ("Pause Process", manager.pause_process, {"RUNNING"}),
            ("Resume Process", manager.resume_process, {"WAITING"}),
            ("Complete Process", manager.complete_process, {"RUNNING"}),
            (
                "Terminate Process",
                manager.terminate_process,
                {"NEW", "READY", "RUNNING", "WAITING"}
            )
        ]

        for row_start in range(0, len(actions), 3):
            action_columns = st.columns(3)
            for column, (label, action, allowed_states) in zip(
                action_columns,
                actions[row_start:row_start + 3]
            ):
                with column:
                    if st.button(
                        label,
                        key=f"process_action_{label}",
                        disabled=selected_process["State"] not in allowed_states
                    ):
                        try:
                            action(selected_pid)
                            st.session_state.process_feedback = (
                                f"{label} completed for process "
                                f"{selected_pid}."
                            )
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))
    else:
        st.info("Create a process to enable process controls.")

elif page == "Memory Management":
    st.title("🧠 Memory Management Simulator")
    st.write(
        "Simulate dynamic memory allocation using "
        "First Fit, Best Fit and Worst Fit algorithms."
    )

    manager = st.session_state.memory_manager

    st.divider()
    st.subheader("Memory Configuration")

    col1, col2 = st.columns([2, 1])
    with col1:
        st.metric("Total RAM", f"{manager.total_memory} KB")
    with col2:
        if st.button("Reset Memory"):
            st.session_state.memory_manager = MemoryManager(2048)
            st.rerun()

    st.divider()
    st.subheader("Allocate Memory")

    with st.form("memory_allocation_form"):
        process_id = st.text_input("Process ID")
        memory_size = st.number_input(
            "Memory Size (KB)",
            min_value=1,
            max_value=manager.total_memory,
            value=min(256, manager.total_memory),
            step=1
        )
        allocation_algorithm = st.selectbox(
            "Allocation Algorithm",
            ["First Fit", "Best Fit", "Worst Fit"]
        )
        allocate_memory = st.form_submit_button(
            "Allocate",
            type="primary"
        )

    if allocate_memory:
        try:
            allocation = manager.allocate(
                process_id.strip(),
                int(memory_size),
                allocation_algorithm
            )
            st.success(
                f"Allocated {allocation['Size']} KB to "
                f"{allocation['Process']} at address "
                f"{allocation['Start']} KB."
            )
        except ValueError as error:
            st.error(str(error))

    allocated_blocks = [
        block for block in manager.blocks
        if block["Process"] != "FREE"
    ]
    if allocated_blocks:
        st.subheader("Release Memory")
        allocated_processes = [
            block["Process"] for block in allocated_blocks
        ]
        process_to_release = st.selectbox(
            "Select process to deallocate",
            allocated_processes,
            key="memory_process_to_release"
        )
        if st.button("Deallocate"):
            try:
                manager.deallocate(process_to_release)
                st.success(
                    f"Memory allocated to {process_to_release} was released."
                )
                st.rerun()
            except ValueError as error:
                st.error(str(error))

    st.divider()
    st.subheader("Memory Statistics")

    stats = manager.get_statistics()
    stats_columns = st.columns(3)
    stats_columns[0].metric("Used Memory", f"{stats['Used Memory']} KB")
    stats_columns[1].metric("Free Memory", f"{stats['Free Memory']} KB")
    stats_columns[2].metric(
        "Utilization", f"{stats['Utilization']:.1f}%"
    )
    stats_columns = st.columns(2)
    stats_columns[0].metric(
        "Largest Free Block", f"{stats['Largest Free Block']} KB"
    )
    stats_columns[1].metric(
        "External Fragmentation",
        f"{stats['External Fragmentation']} KB"
    )

    st.divider()
    st.subheader("Memory Map")

    fig = go.Figure()
    for block in manager.blocks:
        is_free = block["Process"] == "FREE"
        fig.add_trace(go.Bar(
            x=[block["Size"]],
            y=["RAM"],
            base=[block["Start"]],
            orientation="h",
            name=block["Process"],
            marker_color="#22C55E" if is_free else "#3B82F6",
            text=[f"{block['Process']}<br>{block['Size']} KB"],
            textposition="inside",
            hovertemplate=(
                "Process: " + block["Process"] +
                "<br>Start: " + str(block["Start"]) +
                " KB<br>Size: " + str(block["Size"]) +
                " KB<extra></extra>"
            )
        ))

    fig.update_layout(
        title="RAM Memory Map",
        xaxis_title="Memory Address (KB)",
        yaxis_title="",
        barmode="overlay",
        height=250,
        xaxis=dict(range=[0, manager.total_memory]),
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Memory Blocks")
    st.dataframe(
        pd.DataFrame(manager.blocks),
        use_container_width=True,
        hide_index=True
    )

elif page == "File Management":
    st.title("📁 File Management System")
    st.write(
        "Manage files and folders inside the SMART OS storage."
    )

    manager = st.session_state.file_manager
    items = manager.list_items()

    st.divider()
    stats = manager.get_storage_stats()
    st.subheader("Storage Statistics")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Files", stats["Files"])
    c2.metric("Total Folders", stats["Folders"])
    c3.metric(
        "Storage Used",
        f"{stats['Storage Used'] / 1024:.2f} KB"
    )

    if "file_feedback" in st.session_state:
        st.success(st.session_state.pop("file_feedback"))

    st.divider()
    st.subheader("File Operations")
    create_tab, read_write_tab, rename_tab, delete_tab, browse_tab = st.tabs([
        "Create",
        "Read / Write",
        "Rename",
        "Delete",
        "Folders / Browse"
    ])

    with create_tab:
        st.write("Create a new file. Use `/` to place it in a subfolder.")
        with st.form("create_file_form"):
            new_file_name = st.text_input("File name")
            create_file = st.form_submit_button(
                "Create File",
                type="primary"
            )

        if create_file:
            try:
                manager.create_file(new_file_name)
                st.session_state.file_feedback = (
                    f"Created {new_file_name}."
                )
                st.rerun()
            except (ValueError, OSError) as error:
                st.error(str(error))

    with read_write_tab:
        files = [
            item["Name"] for item in items
            if item["Type"] == "File"
        ]
        if files:
            selected_file = st.selectbox(
                "Select a file",
                files,
                key=f"file_to_read_{tuple(files)!r}"
            )
            try:
                file_content = manager.read_file(selected_file)
            except (ValueError, OSError, UnicodeError) as error:
                st.error(str(error))
            else:
                with st.form("write_file_form"):
                    edited_content = st.text_area(
                        "File contents",
                        value=file_content,
                        height=250,
                        key=f"file_editor_{selected_file}"
                    )
                    save_file = st.form_submit_button(
                        "Save Changes",
                        type="primary"
                    )

                if save_file:
                    try:
                        manager.write_file(
                            selected_file,
                            edited_content
                        )
                        st.session_state.file_feedback = (
                            f"Updated {selected_file}."
                        )
                        st.rerun()
                    except (ValueError, OSError, UnicodeError) as error:
                        st.error(str(error))

                st.download_button(
                    "Download File",
                    data=file_content,
                    file_name=Path(selected_file).name,
                    mime="text/plain",
                    key=f"download_{selected_file}"
                )
        else:
            st.info("Create a file first to read or update its contents.")

    with rename_tab:
        if items:
            item_names = [item["Name"] for item in items]
            with st.form("rename_item_form"):
                item_to_rename = st.selectbox(
                    "Select a file or folder",
                    item_names,
                    key=f"item_to_rename_{tuple(item_names)!r}"
                )
                renamed_item = st.text_input("New name or path")
                rename_item = st.form_submit_button(
                    "Rename",
                    type="primary"
                )

            if rename_item:
                try:
                    manager.rename_item(item_to_rename, renamed_item)
                    st.session_state.file_feedback = (
                        f"Renamed {item_to_rename} to {renamed_item}."
                    )
                    st.rerun()
                except (ValueError, OSError) as error:
                    st.error(str(error))
        else:
            st.info("There are no files or folders to rename.")

    with delete_tab:
        if items:
            with st.form("delete_item_form"):
                item_to_delete = st.selectbox(
                    "Select a file or empty folder",
                    [item["Name"] for item in items],
                    key=(
                        "item_to_delete_"
                        f"{tuple(item['Name'] for item in items)!r}"
                    )
                )
                delete_item = st.form_submit_button(
                    "Delete",
                    type="primary"
                )

            if delete_item:
                try:
                    manager.delete_item(item_to_delete)
                    st.session_state.file_feedback = (
                        f"Deleted {item_to_delete}."
                    )
                    st.rerun()
                except (ValueError, OSError) as error:
                    st.error(str(error))
        else:
            st.info("There are no files or folders to delete.")

    with browse_tab:
        st.write("Create folders and browse storage contents.")
        with st.form("create_folder_form"):
            new_folder_name = st.text_input("Folder name or path")
            create_folder = st.form_submit_button(
                "Create Folder",
                type="primary"
            )

        if create_folder:
            try:
                manager.create_folder(new_folder_name)
                st.session_state.file_feedback = (
                    f"Created folder {new_folder_name}."
                )
                st.rerun()
            except (ValueError, OSError) as error:
                st.error(str(error))

        st.subheader("Storage Contents")
        current_items = manager.list_items()
        if current_items:
            st.dataframe(
                pd.DataFrame(current_items),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Storage is empty.")

elif page == "Disk Management":
    st.title("💽 Disk Management")
    st.write(
        "Simulate disk scheduling algorithms and calculate "
        "total head movement."
    )

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        disk_size = st.number_input(
            "Total Disk Cylinders",
            min_value=1,
            max_value=10000,
            value=200,
            step=1
        )
        initial_head = st.number_input(
            "Initial Head Position",
            min_value=0,
            max_value=int(disk_size) - 1,
            value=min(53, int(disk_size) - 1),
            step=1
        )
    with col2:
        algorithm = st.selectbox(
            "Select Disk Scheduling Algorithm",
            ["FCFS", "SSTF", "SCAN", "C-SCAN"]
        )
        direction = st.selectbox(
            "Initial Direction",
            ["right", "left"],
            help="Used by SCAN and C-SCAN."
        )

    request_queue = st.text_input(
        "Request Queue (comma-separated cylinder numbers)",
        value="98, 183, 37, 122, 14, 124, 65, 67"
    )

    if st.button("▶ Run Disk Scheduling", type="primary"):
        st.session_state.pop("disk_output", None)
        try:
            if request_queue.strip():
                request_parts = request_queue.split(",")
                if any(not part.strip() for part in request_parts):
                    raise ValueError(
                        "Enter requests as comma-separated cylinder numbers."
                    )
                requests = [int(part.strip()) for part in request_parts]
            else:
                requests = []

            output = schedule_disk(
                requests,
                int(initial_head),
                int(disk_size),
                algorithm,
                direction
            )
            st.session_state.disk_output = output
            st.session_state.disk_result_size = int(disk_size)
        except ValueError as error:
            st.error(str(error))

    if "disk_output" in st.session_state:
        output = st.session_state.disk_output

        st.divider()
        st.subheader("Scheduling Results")
        st.metric(
            "Total Head Movement",
            f"{output['total_movement']} cylinders"
        )
        st.write(
            "**Request service order:**",
            " → ".join(str(request) for request in output["service_order"])
        )

        st.subheader("Disk Head Movement")
        movement_fig = go.Figure()
        movement_fig.add_trace(go.Scatter(
            x=list(range(len(output["path"]))),
            y=output["path"],
            mode="lines+markers",
            name="Head position",
            hovertemplate=(
                "Step: %{x}<br>Cylinder: %{y}<extra></extra>"
            )
        ))
        movement_fig.update_layout(
            title=f"{output['algorithm']} Disk Scheduling",
            xaxis_title="Movement Step",
            yaxis_title="Cylinder",
            yaxis=dict(
                range=[0, st.session_state.disk_result_size - 1]
            ),
            height=400
        )
        st.plotly_chart(movement_fig, use_container_width=True)

        st.subheader("Step-by-step Movement")
        movement_df = pd.DataFrame(output["movement_table"])
        st.dataframe(
            movement_df,
            use_container_width=True,
            hide_index=True
        )
        st.download_button(
            "Download Movement Report CSV",
            data=movement_df.to_csv(index=False),
            file_name=f"{output['algorithm'].lower()}_disk_movement.csv",
            mime="text/csv"
        )

elif page == "System Monitoring":
    st.title("📊 System Monitoring")
    st.write(
        "Monitor the current computer's CPU, memory, and disk usage."
    )
    st.divider()

    if st.button("🔄 Refresh System Information", type="primary"):
        st.rerun()

    info = get_system_info()
    st.caption(f"Last updated: {info['Last Updated']}")

    st.subheader("Resource Usage")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("CPU Usage", f"{info['CPU Usage']}%")
        st.progress(min(100, int(info["CPU Usage"])))
        st.caption(
            f"{info['Logical Cores']} logical / "
            f"{info['Physical Cores']} physical cores"
        )
    with col2:
        st.metric("RAM Usage", f"{info['RAM Usage']}%")
        st.progress(min(100, int(info["RAM Usage"])))
        st.caption(
            f"{info['Used RAM']} GB used / "
            f"{info['Total RAM']} GB total"
        )
    with col3:
        st.metric("Disk Usage", f"{info['Disk Usage']}%")
        st.progress(min(100, int(info["Disk Usage"])))
        st.caption(
            f"{info['Used Disk']} GB used / "
            f"{info['Total Disk']} GB total"
        )

    resource_fig = go.Figure(go.Bar(
        x=[
            info["CPU Usage"],
            info["RAM Usage"],
            info["Disk Usage"]
        ],
        y=["CPU", "RAM", "Disk"],
        orientation="h",
        marker_color=["#60A5FA", "#A78BFA", "#34D399"],
        text=[
            f"{info['CPU Usage']}%",
            f"{info['RAM Usage']}%",
            f"{info['Disk Usage']}%"
        ],
        textposition="auto"
    ))
    resource_fig.update_layout(
        title="System Resource Utilization",
        xaxis_title="Usage (%)",
        xaxis=dict(range=[0, 100]),
        yaxis_title="",
        height=300,
        showlegend=False
    )
    st.plotly_chart(resource_fig, use_container_width=True)

    st.divider()
    st.subheader("System Information")
    st.write("**Operating System:**", info["OS"])
    st.write("**OS Version:**", info["OS Version"])
    st.write("**Platform:**", info["Platform"])
    st.write("**Processor:**", info["Processor"])
    st.write("**CPU Frequency:**", f"{info['CPU Frequency']} MHz")

st.sidebar.divider()
st.sidebar.caption(
    f"Last opened: {datetime.now().strftime('%d-%m-%Y %H:%M')}"
)
