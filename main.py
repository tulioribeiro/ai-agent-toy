import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import call_function
from functions.get_file_content import schema_get_file_content
from functions.get_files_info import schema_get_files_info
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from prompts import system_prompt


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("missing GEMINI_API_KEY")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    client = genai.Client(api_key=api_key)
    messages = [
        types.Content(
            role="user",
            parts=[
                types.Part(text=args.user_prompt),
            ],
        )
    ]

    prompt = args.user_prompt

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ],
    )

    for i in range(20):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt,
                ),
            )

            if response.candidates:
                for candidate in response.candidates:
                    if candidate.content:
                        messages.append(candidate.content)

            has_tool_call = bool(response.function_calls)
            has_text = bool(response.text)
            is_finished = (not has_tool_call) and has_text

            if is_finished:
                print(response.text)
                break

            if args.verbose:
                print(f"User prompt: {prompt}")
                if response.usage_metadata is not None:
                    print(
                        f"Prompt tokens: {response.usage_metadata.prompt_token_count}"
                    )
                    print(
                        f"Response tokens: {response.usage_metadata.candidates_token_count}"
                    )

            print("Response:")

            fn_responses = []

            if response.function_calls is not None:
                for item in response.function_calls:
                    fn_result = call_function(item, verbose=args.verbose)

                    if not fn_result.parts or not fn_result.parts[0].function_response:
                        raise Exception(
                            "Error: Function call did not return a valid response"
                        )

                    if args.verbose:
                        print(f"-> {fn_result.parts[0].function_response.response}")

                    fn_responses.append(fn_result.parts[0])
            else:
                print(response.text)

            if fn_responses:
                message = types.Content(role="user", parts=fn_responses)
                messages.append(message)

        except Exception as e:
            return f"Error: {e}"


if __name__ == "__main__":
    main()
