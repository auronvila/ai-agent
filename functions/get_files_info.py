import os.path

from google.genai import types


def get_files_info(working_directory, directory="."):
    try:
        working_directory_absolute = os.path.abspath(working_directory)
        # print("absolute dir", working_directory_absolute)

        target_dir = os.path.normpath(os.path.join(working_directory_absolute, directory))
        # print("target dir", target_dir)

        valid_target_dir = (
                os.path.commonpath([working_directory_absolute, target_dir])
                == working_directory_absolute
        )

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        files = ""

        for name in os.listdir(target_dir):
            full_path = os.path.join(target_dir, name)

            files += (
                f"- {name}: "
                f"file_size={os.path.getsize(full_path)} bytes, "
                f"is_dir={os.path.isdir(full_path)}\n"
            )

        return files.rstrip()
    except Exception as e:
        return f"Error: {e}"


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)
