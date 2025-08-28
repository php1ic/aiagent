import sys
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt

from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file


defined_functions = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
        }


def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")

    print(f" - Calling function: {function_call_part.name}")

    function_name = function_call_part.name
    function_object = defined_functions.get(function_name, None)

    args = function_call_part.args
    args["working_directory"] = "./calculator"

    if function_object is None:
        return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=function_name,
                        response={"error": f"Unknown function: {function_name}"},
                        )
                    ],
                )

    function_result = function_object(**args)

    return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": function_result},
                    )
                ],
            )


def main():
    load_dotenv()

    if len(sys.argv) == 1:
        print("ERROR: Need some arguments")
        exit(1)

    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)
    messages = [
            types.Content(role="user", parts=[types.Part(text=user_prompt)]),
            ]

    available_functions = types.Tool(
            function_declarations=[
                schema_get_files_info,
                schema_get_file_content,
                schema_run_python_file,
                schema_write_file,
                ]
            )

    for _ in range(20):
        response = client.models.generate_content(
                model='gemini-2.0-flash-001',
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt
                    ),
                )

        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], system_instruction=system_prompt
                ),
            )

            function_call_found = False

            for candidate in response.candidates:
                messages.append(candidate.content)

                for part in candidate.content.parts:
                    if hasattr(part, "function_call") and part.function_call:
                        function_call_found = True
                        function_call_result = call_function(part.function_call, verbose)
                        if not function_call_result.parts[0].function_response.response:
                            raise Exception(f"no result calling {part.function_call.name}({part.function_call.args})")

                        if verbose:
                            print(f"-> {function_call_result.parts[0].function_response.response}")

                        messages.append(function_call_result)
                        break

                if function_call_found:
                    break

            if not function_call_found:
                print('\nFinal response:')
                if response.text:
                    print(response.text)
                break

        except Exception as e:
            print(f"error: {e}")


if __name__ == "__main__":
    main()
