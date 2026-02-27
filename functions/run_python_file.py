import os, subprocess
from google.genai import types


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes python files with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to run, relative to the working directory. Use '.' for the current/root working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Optional args for the python file. Defaults to None",
            ),
        },
        required=["file_path"],
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_file]
        if args:
            command.extend(args)

        result = subprocess.run(
            command,
            cwd=working_dir_abs,         # Sets the working directory
            capture_output=True,     # Captures stdout and stderr
            text=True,               # Decodes bytes to strings automatically
            timeout=30               # Stops execution after 30 seconds
        )

        output_string_list = []
        if not result.returncode == 0:
            output_string_list.append(f"Process exited with code {result.returncode}")
        if not result.stdout and not result.stderr:
            output_string_list.append("No output produced")
            return '\n'.join(output_string_list)
        if result.stdout:
            output_string_list.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output_string_list.append(f"STDERR:\n{result.stderr}")
        return '\n'.join(output_string_list)
        

    except Exception as e:
        return f"Error: executing Python file: {e}"
