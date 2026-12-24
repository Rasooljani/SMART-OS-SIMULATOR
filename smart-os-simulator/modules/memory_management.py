
class MemoryManager:

    def __init__(self, total_memory=2048):
        if total_memory <= 0:
            raise ValueError("Memory must be greater than zero.")

        self.total_memory = total_memory
        self.blocks = [
            {
                "Start": 0,
                "Size": total_memory,
                "Process": "FREE"
            }
        ]

    def allocate(self, pid, size, algorithm):

        if size <= 0:
            raise ValueError("Memory size must be positive.")

        if any(b["Process"] == pid for b in self.blocks):
            raise ValueError("Process already has allocated memory.")

        free_blocks = [
            (i, block)
            for i, block in enumerate(self.blocks)
            if block["Process"] == "FREE"
            and block["Size"] >= size
        ]

        if not free_blocks:
            raise ValueError("Not enough contiguous free memory.")

        if algorithm == "First Fit":
            index, selected = free_blocks[0]

        elif algorithm == "Best Fit":
            index, selected = min(
                free_blocks,
                key=lambda item: item[1]["Size"]
            )

        elif algorithm == "Worst Fit":
            index, selected = max(
                free_blocks,
                key=lambda item: item[1]["Size"]
            )

        else:
            raise ValueError("Invalid allocation algorithm.")

        allocated = {
            "Start": selected["Start"],
            "Size": size,
            "Process": pid
        }

        remaining = selected["Size"] - size

        replacement = [allocated]

        if remaining > 0:
            replacement.append({
                "Start": selected["Start"] + size,
                "Size": remaining,
                "Process": "FREE"
            })

        self.blocks[index:index + 1] = replacement

        return allocated

    def deallocate(self, pid):

        for block in self.blocks:
            if block["Process"] == pid:
                block["Process"] = "FREE"
                self.merge_free_blocks()
                return True

        raise ValueError("Process allocation not found.")

    def merge_free_blocks(self):

        merged = []

        for block in self.blocks:

            if (
                merged
                and merged[-1]["Process"] == "FREE"
                and block["Process"] == "FREE"
            ):
                merged[-1]["Size"] += block["Size"]

            else:
                merged.append(block.copy())

        self.blocks = merged

    def get_statistics(self):

        used = sum(
            b["Size"] for b in self.blocks
            if b["Process"] != "FREE"
        )

        free = self.total_memory - used

        free_blocks = [
            b["Size"] for b in self.blocks
            if b["Process"] == "FREE"
        ]

        largest_free = max(free_blocks, default=0)

        external_fragmentation = free - largest_free

        return {
            "Total Memory": self.total_memory,
            "Used Memory": used,
            "Free Memory": free,
            "Largest Free Block": largest_free,
            "External Fragmentation": external_fragmentation,
            "Utilization": (used / self.total_memory) * 100
        }
