import os
import sys
import shlex
import signal


# ==========================================
# CONFIGURATION
# ==========================================

BUILTINS = [
    "exit",
    "echo",
    "type",
    "pwd",
    "cd",
    "env",
    "export",
    "unset"
]


# ==========================================
# EXECUTABLE DISCOVERY
# ==========================================

def find_executable(command):

    # Handle commands containing a path
    if "/" in command:

        path = os.path.abspath(command)

        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path

        return None

    # Retrieve PATH
    paths = os.environ.get("PATH", "")

    # Split PATH into directories
    directories = paths.split(os.pathsep)

    # Search each directory
    for directory in directories:

        if not directory:
            directory = "."

        full_path = os.path.join(directory, command)

        if os.path.isfile(full_path) and os.access(full_path, os.X_OK):

            return os.path.abspath(full_path)

    return None


# ==========================================
# COMMAND PARSER
# ==========================================

def parse_command(line):

    lexer = shlex.shlex(
        line,
        posix=True,
        punctuation_chars="|<>"
    )

    lexer.whitespace_split = True
    lexer.commenters = ""

    tokens = list(lexer)

    commands = []
    arguments = []
    redirections = []

    i = 0

    while i < len(tokens):

        token = tokens[i]

        # Pipeline separator
        if token == "|":

            if not arguments:
                raise ValueError("missing command before pipe")

            commands.append({
                "args": arguments,
                "redirections": redirections
            })

            arguments = []
            redirections = []

        # Input redirection
        elif token == "<":

            if i + 1 >= len(tokens):
                raise ValueError("missing input filename")

            redirections.append(("<", tokens[i + 1]))
            i += 1

        # Output redirection
        elif token == ">":

            if i + 1 >= len(tokens):
                raise ValueError("missing output filename")

            redirections.append((">", tokens[i + 1]))
            i += 1

        # Append redirection
        elif token == ">>":

            if i + 1 >= len(tokens):
                raise ValueError("missing output filename")

            redirections.append((">>", tokens[i + 1]))
            i += 1

        else:

            arguments.append(token)

        i += 1

    if arguments:

        commands.append({
            "args": arguments,
            "redirections": redirections
        })

    elif tokens and tokens[-1] == "|":

        raise ValueError("missing command after pipe")

    return commands


# ==========================================
# FILE REDIRECTION
# ==========================================

def apply_redirections(redirections):

    for operator, filename in redirections:

        if operator == "<":

            fd = os.open(filename, os.O_RDONLY)

            os.dup2(fd, 0)
            os.close(fd)

        elif operator == ">":

            fd = os.open(
                filename,
                os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
                0o666
            )

            os.dup2(fd, 1)
            os.close(fd)

        elif operator == ">>":

            fd = os.open(
                filename,
                os.O_WRONLY | os.O_CREAT | os.O_APPEND,
                0o666
            )

            os.dup2(fd, 1)
            os.close(fd)


# ==========================================
# BUILT-IN COMMANDS
# ==========================================

def exit_shell(args):

    if len(args) > 1:

        try:
            return int(args[1]) % 256

        except ValueError:
            print("exit: numeric argument required", file=sys.stderr)
            return 2

    return 0


def echo_command(args):

    print(" ".join(args))
    return 0


def pwd_command(args):

    print(os.getcwd())
    return 0


def cd_command(args):

    if len(args) > 1:

        print("cd: too many arguments", file=sys.stderr)
        return 1

    if args:
        directory = args[0]
    else:
        directory = os.environ.get("HOME")

    if not directory:
        print("cd: HOME not set", file=sys.stderr)
        return 1

    directory = os.path.expanduser(
        os.path.expandvars(directory)
    )

    try:

        os.chdir(directory)
        return 0

    except OSError as error:

        print(f"cd: {error}", file=sys.stderr)
        return 1


def type_command(args):

    if not args:
        print("type: missing argument", file=sys.stderr)
        return 1

    status = 0

    for command in args:

        if command in BUILTINS:

            print(f"{command} is a shell builtin")

        else:

            path = find_executable(command)

            if path:
                print(f"{command} is {path}")

            else:
                print(f"{command}: not found")
                status = 1

    return status


def env_command(args):

    for key, value in os.environ.items():

        print(f"{key}={value}")

    return 0


def export_command(args):

    if not args:

        for key, value in os.environ.items():
            print(f"declare -x {key}={shlex.quote(value)}")

        return 0

    for assignment in args:

        if "=" not in assignment:

            if assignment in os.environ:
                continue

            print(
                f"export: invalid assignment: {assignment}",
                file=sys.stderr
            )

            return 1

        key, value = assignment.split("=", 1)

        if not key.isidentifier():
            print(f"export: invalid variable name: {key}", file=sys.stderr)
            return 1

        os.environ[key] = value

    return 0


def unset_command(args):

    for key in args:

        os.environ.pop(key, None)

    return 0


# ==========================================
# BUILT-IN COMMAND DISPATCHER
# ==========================================

def run_builtin(args, allow_exit=True):

    command = args[0]
    arguments = args[1:]

    if command == "exit":

        if allow_exit:
            return exit_shell(arguments), True

        return exit_shell(arguments), False

    elif command == "echo":

        return echo_command(arguments), False

    elif command == "type":

        return type_command(arguments), False

    elif command == "pwd":

        return pwd_command(arguments), False

    elif command == "cd":

        return cd_command(arguments), False

    elif command == "env":

        return env_command(arguments), False

    elif command == "export":

        return export_command(arguments), False

    elif command == "unset":

        return unset_command(arguments), False

    return 127, False


# ==========================================
# SINGLE BUILT-IN COMMAND EXECUTION
# ==========================================

def execute_builtin(command):

    saved_stdin = os.dup(0)
    saved_stdout = os.dup(1)

    try:

        apply_redirections(command["redirections"])

        sys.stdout.flush()
        sys.stderr.flush()

        status, should_exit = run_builtin(command["args"])

        sys.stdout.flush()
        sys.stderr.flush()

        return status, should_exit

    except OSError as error:

        print(f"shell: {error}", file=sys.stderr)
        return 1, False

    finally:

        os.dup2(saved_stdin, 0)
        os.dup2(saved_stdout, 1)

        os.close(saved_stdin)
        os.close(saved_stdout)


# ==========================================
# CHILD PROCESS EXECUTION
# ==========================================

def execute_child(command, pipe_input=None, pipe_output=None, pipes=None):

    try:

        # Connect previous pipe to stdin
        if pipe_input is not None:

            os.dup2(pipe_input, 0)

        # Connect next pipe to stdout
        if pipe_output is not None:

            os.dup2(pipe_output, 1)

        # Close inherited pipe descriptors
        if pipes:

            for read_fd, write_fd in pipes:

                os.close(read_fd)
                os.close(write_fd)

        # Apply file redirections
        apply_redirections(command["redirections"])

        args = command["args"]

        # Execute built-in commands in child
        if args[0] in BUILTINS:

            status, _ = run_builtin(args, allow_exit=False)

            sys.stdout.flush()
            sys.stderr.flush()

            os._exit(status)

        # Find external executable
        path = find_executable(args[0])

        if path is None:

            print(
                f"{args[0]}: command not found",
                file=sys.stderr
            )

            os._exit(127)

        # Reset interrupt behavior for child
        signal.signal(signal.SIGINT, signal.SIG_DFL)

        # Replace child process with external program
        os.execv(path, args)

    except OSError as error:

        print(f"shell: {error}", file=sys.stderr)
        os._exit(126)

    except Exception as error:

        print(f"shell: {error}", file=sys.stderr)
        os._exit(1)


# ==========================================
# PIPELINE EXECUTION
# ==========================================

def execute_pipeline(commands):

    if not commands:
        return 0

    # Create pipes
    pipes = []

    for i in range(len(commands) - 1):

        pipes.append(os.pipe())

    processes = []

    try:

        # Create a process for every command
        for i, command in enumerate(commands):

            pid = os.fork()

            if pid == 0:

                # Determine input pipe
                pipe_input = None

                if i > 0:
                    pipe_input = pipes[i - 1][0]

                # Determine output pipe
                pipe_output = None

                if i < len(commands) - 1:
                    pipe_output = pipes[i][1]

                execute_child(
                    command,
                    pipe_input,
                    pipe_output,
                    pipes
                )

                os._exit(1)

            else:

                processes.append(pid)

    except OSError as error:

        print(f"shell: process error: {error}", file=sys.stderr)

        for pid in processes:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass

    finally:

        # Parent closes all pipe descriptors
        for read_fd, write_fd in pipes:

            os.close(read_fd)
            os.close(write_fd)

    # Wait for children
    last_status = 0

    for i, pid in enumerate(processes):

        while True:

            try:

                waited_pid, status = os.waitpid(pid, 0)
                break

            except InterruptedError:
                continue

            except KeyboardInterrupt:
                print()
                continue

            except ChildProcessError:
                status = 0
                break

        # Return the status of the last command
        if i == len(processes) - 1:

            if os.WIFEXITED(status):
                last_status = os.WEXITSTATUS(status)

            elif os.WIFSIGNALED(status):
                last_status = 128 + os.WTERMSIG(status)

    return last_status


# ==========================================
# COMMAND EXECUTION
# ==========================================

def execute_command(line):

    try:

        commands = parse_command(line)

    except ValueError as error:

        print(f"shell: syntax error: {error}", file=sys.stderr)
        return 2, False

    if not commands:
        return 0, False

    # Single built-in command runs in parent
    if len(commands) == 1:

        command = commands[0]

        if not command["args"]:
            return 0, False

        if command["args"][0] in BUILTINS:

            return execute_builtin(command)

    # External commands and pipelines
    status = execute_pipeline(commands)

    return status, False


# ==========================================
# MAIN SHELL
# ==========================================

def main():

    last_status = 0

    while True:

        try:

            sys.stdout.write("$ ")
            sys.stdout.flush()

            line = input()

        except EOFError:

            print()
            break

        except KeyboardInterrupt:

            print()
            continue

        if not line.strip():
            continue

        status, should_exit = execute_command(line)

        last_status = status

        if should_exit:
            return last_status

    return last_status


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":

    sys.exit(main())
