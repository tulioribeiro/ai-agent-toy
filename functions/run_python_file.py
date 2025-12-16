import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a python file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="A single command-line argument.",
                ),
                description="List of arguments, not required.",
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=[]):
    working_directory_abs = os.path.abspath(working_directory)
    file_path_abs = os.path.abspath(os.path.join(working_directory_abs, file_path))
    file_ext = file_path_abs[-3:]

    if not file_path_abs.startswith(working_directory_abs):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.exists(file_path_abs):
        return f'Error: File "{file_path}" not found.'

    if file_ext != ".py":
        return f'Error: File "{file_path}" is not a Python file.'

    try:
        cmd = ["python", file_path]
        if args is not None:
            cmd += args

        result = subprocess.run(
            cmd, cwd=working_directory, timeout=30, capture_output=True, text=True
        )

        if not result.stderr and not result.stdout:
            return "No output produced"

        if result.stderr:
            return f"STDERR: {result.stderr}"

        if result.stdout:
            return f"STDOUT: {result.stdout}"

        if result.returncode != 0:
            return f"Process exited wwith code {result.returncode}"

    except Exception as e:
        return f"Error: executing Python file: {e}"
