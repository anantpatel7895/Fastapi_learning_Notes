# 🐚 Anatomy of a Terminal Command

When you type a command (like `ls` or `mkdir`) and hit **Enter**, the system performs a high-speed "relay race" between the **Shell**, the **Kernel**, and the **Hardware**.

---

## 1. Input & Parsing (The Shell)
The **Shell** (Bash, Zsh, or PowerShell) is a program that acts as a translator between you and the operating system.

*   **Tokenization:** It breaks your input into pieces. If you type `cp file.txt backup/`, it identifies `cp` as the command and the rest as arguments.

*   **Expansion:** It checks for symbols. For example, `*` is expanded to a list of files, and `~` is expanded to your home directory path.

## 2. The Search (The `$PATH`)
The Shell needs to find the actual executable file for the command.

*   **The PATH:** It looks through a list of folders stored in a system env-variable called the [PATH](https://opensource.com).
*   **Discovery:** If you type `ls`, the shell finds the binary file at `/bin/ls`. 
*   **Error:** If it’s not in the PATH, you see: `command not found`.

## 3. The System Call (`fork` and `exec`)
A regular program cannot just "start" itself; only the **Kernel** can manage processes.

*   **Fork:** The Shell makes a [fork() system call](https://man7.org), asking the Kernel to create a "child" process (a clone of the shell).
*   **Exec:** The child process then calls [execve()](https://man7.org), which replaces the shell's code with the command's code (e.g., the code for `ls`).

## 4. Kernel Intervention & Scheduling
The Kernel takes control of the new process:
*   **Memory Allocation:** It carves out a private space in RAM for the process.
*   **Scheduling:** The Kernel Scheduler assigns the process's **Threads** to an available **CPU Core**.
*   **Security:** The Kernel checks if you have the [permissions](https://www.redhat.com) to perform that action (like reading a specific folder).

## 5. Hardware Access (Drivers)
If the command needs to interact with physical hardware:
*   The process sends a request to the Kernel.
*   The Kernel uses a **Device Driver** to talk to the SSD, Wi-Fi card, or Keyboard.
*   The data is passed back from the hardware, through the Kernel, to the process.

## 6. Output & Cleanup
*   **stdout:** The process sends its results to the "Standard Output" stream. The Shell captures this and displays it on your screen.
*   **Exit Status:** When finished, the process returns an [Exit Code](https://tldp.org) (0 = success, 1+ = error) to the Kernel.
*   **Cleanup:** The Kernel wipes the RAM used by the process, and the Shell shows the prompt again.

---

### 🔍 Real-Time Observation
You can see every **System Call** your command makes to the Kernel by using these tools:
*   **Linux:** `strace ls`
*   **macOS:** `dtruss ls`
*   **Windows:** Use [Process Monitor](https://learn.microsoft.com) from Sysinternals.
