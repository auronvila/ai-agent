import os

from config import MAX_CHARS
from google.genai import types


def get_file_content(working_directory, file_path):
    try:
        working_directory_absolute = os.path.abspath(working_directory)

        target_file = os.path.normpath(
            os.path.join(working_directory_absolute, file_path)
        )

        if os.path.commonpath([working_directory_absolute, target_file]) != working_directory_absolute:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_file, "r") as f:
            content = f.read(MAX_CHARS)

            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return content

    except Exception as e:
        return f"Error: {e}"


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets file content",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="Path of working directory",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path of the file",
            ),
        },
    ),
)
