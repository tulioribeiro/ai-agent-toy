import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write the content to a specific file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to be written to the file.",
            ),
        },
    ),
)


def write_file(working_directory, file_path, content):
    working_dir_abs = os.path.abspath(working_directory)
    file_path_abs = os.path.abspath(os.path.join(working_dir_abs, file_path))
    dir_name = os.path.dirname(file_path_abs)

    if not file_path_abs.startswith(working_dir_abs):
        return f'Error: Cannot write "{file_path}" as it is outside the permitted working directory'

    if not dir_name:
        try:
            os.makedirs(name=dir_name)
        except Exception as e:
            return f"Error: {e}"

    try:
        with open(file_path_abs, "w") as f:
            f.write(content)

        return f"Successfully wrote to {file_path} ({len(content)} characters written)"
    except Exception as e:
        return f"Error: {e}"
