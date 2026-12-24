
from pathlib import Path


class FileManager:

    def __init__(self, storage_path="storage"):
        self.root = Path(storage_path).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def get_path(self, name):
        if not name or not name.strip():
            raise ValueError("Please enter a file or folder name.")

        path = (self.root / name).resolve()

        # Prevent access outside the simulator storage folder
        try:
            path.relative_to(self.root)
        except ValueError:
            raise ValueError("Access outside storage is not allowed.")

        if path == self.root:
            raise ValueError("The storage root cannot be modified.")

        return path

    def create_file(self, name):
        path = self.get_path(name)

        if path.exists():
            raise ValueError("File or folder already exists.")

        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()

        return True

    def write_file(self, name, content):
        path = self.get_path(name)

        if path.is_dir():
            raise ValueError("Selected path is a folder.")

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

        return True

    def read_file(self, name):
        path = self.get_path(name)

        if not path.is_file():
            raise ValueError("File does not exist.")

        return path.read_text(encoding="utf-8")

    def create_folder(self, name):
        path = self.get_path(name)

        if path.exists():
            raise ValueError("File or folder already exists.")

        path.mkdir(parents=True)

        return True

    def rename_item(self, old_name, new_name):
        old_path = self.get_path(old_name)
        new_path = self.get_path(new_name)

        if not old_path.exists():
            raise ValueError("Original item does not exist.")

        if new_path.exists():
            raise ValueError("New name already exists.")

        if old_path.is_dir():
            try:
                new_path.relative_to(old_path)
            except ValueError:
                pass
            else:
                raise ValueError("A folder cannot be moved inside itself.")

        new_path.parent.mkdir(parents=True, exist_ok=True)
        old_path.rename(new_path)

        return True

    def delete_item(self, name):
        path = self.get_path(name)

        if not path.exists():
            raise ValueError("Item does not exist.")

        if path.is_dir():
            if any(path.iterdir()):
                raise ValueError(
                    "Folder is not empty. Delete its contents first."
                )
            path.rmdir()
        else:
            path.unlink()

        return True

    def list_items(self):
        items = []

        for path in sorted(
            self.root.rglob("*"),
            key=lambda p: str(p).lower()
        ):
            if path.is_symlink():
                continue

            relative = path.relative_to(self.root)

            items.append({
                "Name": str(relative),
                "Type": "Folder" if path.is_dir() else "File",
                "Size (Bytes)": (
                    path.stat().st_size if path.is_file() else 0
                )
            })

        return items

    def get_storage_stats(self):
        items = self.list_items()

        files = sum(1 for item in items if item["Type"] == "File")
        folders = sum(1 for item in items if item["Type"] == "Folder")

        total_size = sum(
            item["Size (Bytes)"]
            for item in items
        )

        return {
            "Files": files,
            "Folders": folders,
            "Storage Used": total_size
        }
