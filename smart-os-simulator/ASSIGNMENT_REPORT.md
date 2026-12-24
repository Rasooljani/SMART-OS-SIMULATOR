# Race Condition Analysis: SMART OS Simulator

**Instructor:** Anbreen Kausar  
**Group Members:**  
1. ______________________________  
2. ______________________________  
3. ______________________________

## 1. Introduction

SMART OS Simulator is a Streamlit application that demonstrates operating-system concepts through interactive modules. Its File Management module lets users create, read, update, rename, and delete files and folders in a shared `storage` directory. Multiple users can open the application in separate browser sessions, and those sessions operate on the same storage directory on the server.

This shared storage creates a possible race condition: two sessions may access or change the same file at nearly the same time. The operating system can switch between these operations, so the final result may depend on their timing rather than on the order users expect.

## 2. Features

- CPU scheduling simulations: FCFS, SJF, Priority, and Round Robin.
- Process creation and lifecycle management.
- Dynamic memory allocation with First Fit, Best Fit, and Worst Fit.
- File and folder creation, reading, writing, renaming, deletion, and download.
- Disk scheduling with FCFS, SSTF, SCAN, and C-SCAN.
- System resource monitoring for CPU, RAM, and disk usage.

The race condition analyzed in this report concerns the File Management module because its storage directory is shared by all application sessions.

## 3. Critical Section

The critical section is the part of a file operation that accesses or changes an item in the shared `storage` directory. Examples include:

- Checking whether a filename exists and then creating it.
- Reading or writing a file's contents.
- Renaming a file or folder.
- Deleting an item.
- Listing items or calculating storage statistics while changes are occurring.

These operations must be coordinated when multiple sessions can access the same storage. In particular, a check followed by a change should be treated as one protected operation.

## 4. How Race Condition Will Occur

Suppose two users create a file named `notes.txt` at approximately the same time:

1. Session A checks whether `notes.txt` exists and finds that it does not.
2. Before Session A creates it, Session B checks the same name and also finds that it does not exist.
3. Both sessions attempt to create the file.

The existence check and creation are separate operations. Without coordination, both sessions may report success, or one may receive an operating-system error instead of the application's expected “already exists” message.

A second example occurs when two sessions update the same file:

1. Both users open the file and see its original contents.
2. Session A saves a change.
3. Session B saves its older copy with a different change.

Session B's save can overwrite Session A's update. This is a lost-update race: one user's work disappears even though both saves appeared to complete.

Similarly, a read or storage-usage calculation can happen while another session is writing or deleting an item, causing a displayed result that does not match a consistent point in time.

## 5. Solution

Use a **mutex lock** to protect access to the shared storage. Before a session performs a storage operation, it acquires the mutex. It releases the mutex after the operation is complete, including when an error occurs. While one session holds the mutex, other sessions must wait before entering the protected section.

For file creation, the existence check and file creation should happen under the same lock. This makes them one coordinated action: the first session creates the file, and the next session sees that it already exists and receives a clear error.

For updates, the lock should cover the complete write operation. If preventing lost updates is required, the application should also ensure that a user's edit is based on the latest saved version before accepting the save; simply serializing writes prevents simultaneous writes but does not, by itself, detect an older copy overwriting a newer one.

The same lock should coordinate rename, delete, and any read or listing operation that must not observe a partially completed change. A **monitor** could provide this protection by encapsulating the storage data and allowing access only through synchronized operations. A **semaphore** could also enforce exclusive access when configured to allow only one session into the critical section at a time. For this application, a mutex is the simplest fit because only one operation should modify the shared storage at a time.

The lock must be shared by all Streamlit sessions that use the same storage. If the application is deployed across multiple worker processes or servers, an in-process mutex is insufficient; the synchronization mechanism must be shared across those workers, for example through an operating-system file lock or a centralized storage service.
