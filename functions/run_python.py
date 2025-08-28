import os
import subprocess

from google.genai import types


def run_python_file(working_directory, file_path, args=[]):
    abs_working_dir = os.path.abspath(working_directory)
    target_file = os.path.abspath(os.path.join(working_directory, file_path))
    if not target_file.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_file):
        return f'Error: File "{file_path}" not found.'
    if not target_file.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        process: subprocess.CompletedProcess = subprocess.run(["uv", "run", target_file, *args],
                                                              timeout=30,
                                                              capture_output=True,
                                                              cwd=working_directory
                                                              )
        if process.returncode != 0:
            return f'Process exited with code {process.returncode}'
        if process.stdout is None and process.stderr is None:
            return 'No output produced'

        return f'STDOUT: {process.stdout}, STDERR: {process.stderr}'
    except Exception as e:
        return f'Error: executing Python file: {e}'


schema_run_python_file = types.FunctionDeclaration(
        name="run_python_file",
        description="Execute the specified python file passing the additional arguments on directly, constrained to the working directory.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "file_path": types.Schema(
                    type=types.Type.STRING,
                    description="The file to execute, relative to the working directory. This is a required argument",
                    ),
                "args": types.Schema(
                    type=types.Type.ARRAY,
                    items=types.Schema(
                        type=types.Type.STRING,
                        description="Optional arguments passed to the python file.",
                        ),
                    description="Any additional argument to be passed to the script. If not given then nothing is passed on",
                    ),
                },
            required=["file_path"],
            ),
        )
