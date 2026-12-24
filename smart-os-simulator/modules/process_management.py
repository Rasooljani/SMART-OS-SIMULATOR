
class ProcessManager:

    def __init__(self):
        self.processes = []
        self.next_pid = 1001

    def create_process(self, name, burst_time, priority):
        if not name.strip():
            raise ValueError("Process name cannot be empty.")

        if burst_time <= 0:
            raise ValueError("Burst time must be greater than zero.")

        if priority < 0:
            raise ValueError("Priority cannot be negative.")

        process = {
            "PID": self.next_pid,
            "Name": name.strip(),
            "Burst Time": burst_time,
            "Priority": priority,
            "State": "NEW"
        }

        self.next_pid += 1
        self.processes.append(process)

        return process

    def get_process(self, pid):
        for process in self.processes:
            if process["PID"] == pid:
                return process

        raise ValueError("Process not found.")

    def admit_process(self, pid):
        process = self.get_process(pid)

        if process["State"] != "NEW":
            raise ValueError("Only NEW processes can be admitted.")

        process["State"] = "READY"

    def run_process(self, pid):
        process = self.get_process(pid)

        if process["State"] != "READY":
            raise ValueError("Only READY processes can run.")

        running = any(
            p["State"] == "RUNNING"
            for p in self.processes
        )

        if running:
            raise ValueError("Another process is already RUNNING.")

        process["State"] = "RUNNING"

    def pause_process(self, pid):
        process = self.get_process(pid)

        if process["State"] != "RUNNING":
            raise ValueError("Only RUNNING processes can wait.")

        process["State"] = "WAITING"

    def resume_process(self, pid):
        process = self.get_process(pid)

        if process["State"] != "WAITING":
            raise ValueError("Only WAITING processes can resume.")

        process["State"] = "READY"

    def terminate_process(self, pid):
        process = self.get_process(pid)

        if process["State"] == "TERMINATED":
            raise ValueError("Process is already terminated.")

        process["State"] = "TERMINATED"

    def complete_process(self, pid):
        process = self.get_process(pid)

        if process["State"] != "RUNNING":
            raise ValueError("Only RUNNING processes can complete.")

        process["State"] = "TERMINATED"

    def get_statistics(self):
        states = [
            "NEW",
            "READY",
            "RUNNING",
            "WAITING",
            "TERMINATED"
        ]

        return {
            state: sum(
                1 for p in self.processes
                if p["State"] == state
            )
            for state in states
        }
