# Python Command-Line Shell

A simple command-line shell built from scratch using Python. This project explores how command-line interpreters work by implementing a REPL, command parsing, built-in commands, external program execution, process management, file I/O, and pipes.

## Overview

The goal of this project is to develop a functional command-line shell that interacts with the operating system and executes commands entered by the user.

The shell follows the traditional REPL (Read-Eval-Print Loop) architecture:

1. **Read:** Display a prompt and receive user input.
2. **Evaluate:** Parse the command and determine how it should execute.
3. **Execute:** Run built-in commands or external programs.
4. **Print:** Display command output or error messages.
5. **Loop:** Return to the prompt and wait for another command.

## Features

### Shell Fundamentals
- Interactive `$` command prompt.
- Continuous REPL execution.
- Command parsing using `shlex`.
- Invalid command detection.
- Command argument handling.
- Quoted string support.

### Built-in Commands

| Command | Description |
|---|---|
| `exit` | Exit the shell. |
| `echo` | Display text in the terminal. |
| `type` | Identify built-in commands and external executables. |
| `pwd` | Display the current working directory. |
| `cd` | Change the current working directory. |
| `env` | Display environment variables. |
| `export` | Set environment variables. |
| `unset` | Remove environment variables. |

### External Command Execution
- Search for executables using the system `PATH`.
- Execute external programs using `os.execv()`.
- Create child processes using `os.fork()`.
- Manage processes using `os.waitpid()`.

### File I/O and Redirection
- Input redirection (`<`).
- Output redirection (`>`).
- Append redirection (`>>`).
- File descriptor management using `os.dup2()`.

### Pipes and Process Management
- Execute multiple commands through pipelines.
- Connect processes using `os.pipe()`.
- Manage process input and output.
- Basic interrupt handling using Python's `signal` module.

## Technologies

- **Language:** Python 3
- **Operating System:** macOS / Linux
- **Standard Libraries:**
  - `os` — Operating system interaction and process management.
  - `sys` — Standard input, output, and program termination.
  - `shlex` — Command-line parsing and tokenization.
  - `signal` — Process signal handling.

No third-party Python packages are required.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/python-shell.git
```

### 2. Navigate to the project directory

```bash
cd python-shell
```

### 3. Run the shell

```bash
python3 main.py
```

## Usage

Once the shell starts, you can enter commands directly into the terminal.

### Built-in Commands

```bash
$ echo Hello World
Hello World

$ pwd
/Users/username/python-shell

$ cd ..
$ pwd

$ type echo
echo is a shell builtin
```

### External Commands

```bash
$ ls
$ ls -la
$ whoami
$ date
$ python3 --version
```

### Environment Variables

```bash
$ export NAME=Python
$ env
$ unset NAME
```

### Input and Output Redirection

```bash
$ echo Hello World > message.txt
$ cat message.txt
Hello World

$ echo Another line >> message.txt
$ cat < message.txt
```

### Pipes

```bash
$ ls | wc -l
```

Multiple commands can also be connected:

```bash
$ ls | sort | head -5
```

## Project Structure

```text
python-shell/
│
├── main.py
└── README.md
```

The current implementation is organized into functions within a single Python file. Future improvements may separate command parsing, execution, built-ins, and file handling into individual modules.

## Concepts Learned

This project provides practical experience with:

- Read-Eval-Print Loops (REPLs).
- Command-line parsing and tokenization.
- Functions and modular programming.
- Operating system interaction.
- Environment variables and PATH.
- Process creation and execution.
- Parent and child processes.
- File descriptors.
- File input and output redirection.
- Inter-process communication.
- Pipes and process synchronization.
- Exception and error handling.

## Future Improvements

Potential extensions include:

- Command history.
- Tab autocomplete.
- Background process execution.
- Wildcard expansion.
- Shell variable expansion.
- Advanced job control.
- Multiple file descriptor redirections.
- Improved signal handling.
- Support for shell scripting.

## Platform Compatibility

Designed for macOS and Linux.

The implementation relies on Unix-specific process functionality, including `os.fork()`, so Windows is not currently supported.

## License

This project is available under the MIT License.

---

**Author:** Humza Qureshi

**Project:** Python Command-Line Shell

**Language:** Python 3
