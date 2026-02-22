import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types

from functions.call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise RuntimeError("NO GEMINI API KEY PROVIDED")

client = genai.Client(api_key=api_key)
parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

verbose_mode = args.verbose

messages = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
]

produced_response = False

for _ in range(20):

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0,
            tools=[available_functions],
        ),
    )

    if response is None:
        raise RuntimeError("API request failed")

    # Add model response to history
    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if verbose_mode:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        print(response.text)

    # Tool handling
    if response.function_calls:
        for function_call in response.function_calls:
            tool_result = call_function(function_call, verbose=verbose_mode)

            if not tool_result.parts or not tool_result.parts[0].function_response:
                raise Exception("Invalid tool response")

            # Append tool result correctly
            messages.append(
                types.Content(role="tool", parts=tool_result.parts)
            )

            if verbose_mode:
                print("->", tool_result.parts[0].function_response.response)

    else:
        print(response.text)
        produced_response = True
        break

if not produced_response:
    raise Exception("Model did not generate final response")
